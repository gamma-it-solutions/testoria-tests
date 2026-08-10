# Running the suite on Kubernetes

How to package `testoria-tests` as a container image and run it inside a Kubernetes cluster —
as a one-shot `Job`, as a nightly `CronJob`, and as parallel shards.

This guide assumes **no prior Kubernetes knowledge**. §1 is the primer; if you already know
Kubernetes, jump to §3.

For the diagram version — every step from `./scripts/k8s.sh api` to a verdict, on one page — see
`docs/03-engineering/k8s-run-schema.md`.

Local runs are documented in `docs/00-meta/CONTRIBUTING.md`; the GitHub Actions path is
`.github/workflows/tests.yml`. Kubernetes is a third execution surface, not a replacement.

---

## 0. Quick start — run the suite in a Pod on a local cluster

Everything in this guide is committed: `Dockerfile`, `.dockerignore`, `k8s/*.yaml`, and
`scripts/k8s.sh` which ties them together. From a clean machine you need only Docker,
`kubectl`, and [kind](https://kind.sigs.k8s.io/):

```bash
./scripts/k8s.sh up        # create the local kind cluster (context: kind-testoria)
./scripts/k8s.sh build     # build testoria-tests:0.1.0
./scripts/k8s.sh load      # side-load the image into the cluster (no registry needed)
./scripts/k8s.sh deploy    # namespace + Secret from .env + PVC for reports
./scripts/k8s.sh api       # run the API layer as a Job; streams logs, exits with its result
./scripts/k8s.sh ui        # run the UI layer (Chromium headless in-Pod)
./scripts/k8s.sh reports   # copy reports/ off the PVC to ./reports-k8s/
./scripts/k8s.sh down      # delete the cluster
```

`./scripts/k8s.sh all` chains build → load → deploy → api → ui.

### Resource limits and other settings

Non-secret settings live in **`k8s/config.env`** (committed). Credentials stay in `.env` and reach
the Pod as a Secret — the two files never mix.

| Setting | Default | Meaning |
|---|---|---|
| `CPU_REQUEST` / `CPU_LIMIT` | `500m` / `2` | Reserved vs. hard ceiling. Exceeding the limit only throttles. |
| `MEM_REQUEST` / `MEM_LIMIT` | `1Gi` / `4Gi` | Exceeding the limit is an **OOMKill**, not a test failure — it surfaces as a mid-test crash with no Python traceback. |
| `SHM_SIZE` | `1Gi` | Chromium's `/dev/shm` (UI Job). Memory-backed, so it counts **against** `MEM_LIMIT`, not on top of it. |
| `IMAGE` | `testoria-tests:0.1.0` | Bare name → side-loaded into kind; with a registry host → pushed. |
| `NS`, `KIND_CLUSTER` | `testoria-tests`, `testoria` | Namespace and local cluster name. |

Precedence is **environment variable > `k8s/config.env` > built-in default**, so a one-off needs no
edit:

```bash
MEM_LIMIT=8Gi CPU_LIMIT=4 ./scripts/k8s.sh ui
```

The values are substituted into the Job manifests at apply time. The literals committed in
`k8s/job-*.yaml` are kept valid and in sync with the defaults, so `kubectl apply -f
k8s/job-api.yaml` still works on its own without the script.

> Keep `SHM_SIZE` comfortably below `MEM_LIMIT`. A 4Gi limit with a 1Gi `/dev/shm` leaves Chromium
> 3Gi of actual heap; setting them equal guarantees an OOMKill the moment the browser starts.

> **Context safety.** The script refuses to act on any context that is not `kind-*` unless you
> pass `ALLOW_REMOTE=1`. That guard is deliberate: a developer machine here already carries a
> context pointing at a shared remote cluster, and a stray `kubectl apply` against it is
> expensive to undo.

### Running it on a real cluster later (k3s/EKS on an EC2 box)

The manifests are cluster-agnostic — the only things that change are the image reference and the
context. `imagePullPolicy: IfNotPresent` is what makes one file work both side-loaded and pulled
from a registry.

```bash
K8S_CONTEXT=my-eks ALLOW_REMOTE=1 \
IMAGE=123456789012.dkr.ecr.eu-west-1.amazonaws.com/testoria-tests:0.1.0 \
  ./scripts/k8s.sh build load deploy api
```

`load` switches from `kind load docker-image` to `docker push` as soon as `IMAGE` carries a
registry host, and `down` deletes the namespace instead of the cluster. Sections 1–13 below
explain what each object does and how to debug it.

---

## 1. Kubernetes in ten minutes (for this suite)

### 1.1 The mental model

A Kubernetes **cluster** is a pool of machines (**nodes**) plus a control plane you talk to through
`kubectl`. You never say "run this process on that machine". You submit a **desired state** as YAML;
the control plane makes reality match it and keeps it matching.

The unit of execution is a **Pod**: one or more containers that share a network address and can
share volumes. Pods are disposable — they get killed, evicted, rescheduled. You almost never create
a Pod directly; you create a higher-level object that creates Pods for you.

The critical fork for us:

| You want… | Object | Restart semantics |
|---|---|---|
| A service that runs forever (the Testoria app itself) | `Deployment` | Pod dies → recreated, forever |
| A batch task that runs once and finishes (**a test run**) | `Job` | Pod exits 0 → done. Exits non-zero → retried up to `backoffLimit`, then the Job is marked failed |
| The same batch task on a schedule (nightly regression) | `CronJob` | Creates a `Job` per tick |

**A pytest run is a `Job`, never a `Deployment`.** A Deployment would restart your suite in an
infinite loop the moment it finished.

### 1.2 The seven objects you need

| Object | What it is | Why this suite needs it |
|---|---|---|
| **Namespace** | A folder that scopes names and quotas | Keep test runs out of everyone else's resources |
| **Pod** | One or more containers scheduled together | Where `pytest` actually executes |
| **Job** | Runs Pods until N succeed | One test run = one Job |
| **CronJob** | Creates Jobs on a cron schedule | Nightly regression, mirroring the CI `schedule:` trigger |
| **ConfigMap** | Key/value config, plain text | `ACTUAL_SITE`, `FEATURE_LINK`, `FEATURE_API_LINK` |
| **Secret** | Key/value config, base64-encoded, RBAC-gated | `*_ADMIN_USERNAME`, `*_ADMIN_PASSWORD`, `DEFAULT_PASSWORD` |
| **PersistentVolumeClaim (PVC)** | A request for disk that outlives the Pod | Keeping `reports/` (JUnit XML, logs, failure screenshots) after the Pod is gone |

Two more you'll meet in error messages: **Service** (a stable DNS name + virtual IP in front of
Pods) and **Ingress** (HTTP routing from outside the cluster). This suite doesn't create either —
it *calls* them if the Testoria environment under test lives in the same cluster.

### 1.3 How the pieces fit for a test run

```
        kubectl apply -f k8s/job-api.yaml
                    │
                    ▼
        ┌──────────────────────────────┐
        │ Job  testoria-api-tests      │  backoffLimit: 0
        └──────────────┬───────────────┘
                       │ creates
                       ▼
        ┌──────────────────────────────┐
        │ Pod  testoria-api-tests-xxxxx│
        │  container: pytest           │
        │   image: testoria-tests:0.1.0│
        │   env  ◀── ConfigMap + Secret│
        │   /app/reports ◀── PVC       │
        └──────────────┬───────────────┘
                       │ HTTPS egress
                       ▼
        live Testoria environment (FEATURE / STAGE)
```

Nothing here boots the application under test. Exactly as in CI, **every test runs against a live,
deployed Testoria environment** — the cluster only supplies compute for the test process.

### 1.4 The `kubectl` you'll actually type

```bash
kubectl config get-contexts                 # which clusters do I know about?
kubectl config use-context <name>           # point kubectl at one
kubectl config set-context --current --namespace=<ns>   # stop typing -n everywhere

kubectl apply -f <file.yaml>                # create or update objects (idempotent)
kubectl get jobs,pods                       # what exists and in what state
kubectl describe pod <pod>                  # events — the first stop when a Pod won't start
kubectl logs -f job/<job>                   # stream test output
kubectl exec -it <pod> -- bash              # shell inside a running container
kubectl delete -f <file.yaml>               # remove what that file created
```

`kubectl get` shows state; `kubectl describe` shows *why* (the Events section at the bottom);
`kubectl logs` shows what your process printed. Nearly every problem is diagnosed by those three.

---

## 2. Prerequisites

| Requirement | Check | Notes |
|---|---|---|
| `kubectl` ≥ 1.27 | `kubectl version --client` | 1.27+ for `CronJob.spec.timeZone` |
| A cluster + a working context | `kubectl cluster-info` | MicroK8s, kind, minikube, or a shared cluster |
| A container builder | `docker --version` | Or `podman`, `nerdctl` |
| A place to put the image | see §3.2 | Registry, or a direct load into the cluster's runtime |
| Cluster egress to the SUT | see §7 | Pods must reach `FEATURE_LINK` / `FEATURE_API_LINK` |

Check where you're pointed **before every apply** — the most common Kubernetes accident is applying
to the wrong cluster:

```bash
kubectl config get-contexts
```

The examples below use `NS=testoria-tests`. Substitute your own namespace if you have one assigned
(e.g. a personal `dev-platform-*` namespace on a shared cluster).

---

## 3. Step 1 — Containerize the suite

### 3.1 `Dockerfile` (repo root)

Use the official Playwright Python image: it already contains the browsers *and* their OS
dependencies, so no `playwright install` is needed at build time.

```dockerfile
# The tag MUST match `playwright==1.51.0` in requirements.txt.
# Bump both together, otherwise Playwright refuses to drive the bundled browsers.
FROM mcr.microsoft.com/playwright/python:v1.51.0-noble

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Dependencies first — this layer is cached until requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# conftest.py writes reports/{junit,logs,screenshots}/ relative to the project root.
RUN mkdir -p reports/junit reports/logs reports/screenshots

ENTRYPOINT ["pytest"]
CMD ["--ignore=tests/e2e", "-m", "not ui", "-v"]
```

`ENTRYPOINT`/`CMD` split matters: a Job's `args:` replaces `CMD` only, so every manifest below
just supplies pytest flags.

> If `v1.51.0-noble` doesn't resolve, use `v1.51.0-jammy`. Verify with
> `docker manifest inspect mcr.microsoft.com/playwright/python:v1.51.0-noble`.

### 3.2 `.dockerignore` (repo root)

```
venv/
reports/
.git/
.github/
.pytest_cache/
__pycache__/
*.pyc
.env
.env.*
.vscode/
docs/
```

**`.env` must be listed.** Credentials belong in a Kubernetes `Secret`, not baked into an image
layer that anyone with pull access can extract. `load_dotenv()` in `tests/conftest.py` is a no-op
when no `.env` exists, so the suite falls back to real environment variables — which is exactly
what the Pod injects.

### 3.3 Build and make the image reachable from the cluster

The cluster pulls images by name; it cannot see your local Docker daemon. Pick the row that
matches your setup:

| Cluster | Commands |
|---|---|
| **MicroK8s** (built-in registry) | `microk8s enable registry`<br>`docker build -t localhost:32000/testoria-tests:0.1.0 .`<br>`docker push localhost:32000/testoria-tests:0.1.0` |
| **MicroK8s** (no registry) | `docker build -t testoria-tests:0.1.0 .`<br>`docker save testoria-tests:0.1.0 \| microk8s ctr image import -` |
| **kind** | `docker build -t testoria-tests:0.1.0 .`<br>`kind load docker-image testoria-tests:0.1.0` |
| **minikube** | `docker build -t testoria-tests:0.1.0 .`<br>`minikube image load testoria-tests:0.1.0` |
| **Shared / cloud cluster** | `docker build -t <registry>/<org>/testoria-tests:0.1.0 .`<br>`docker push <registry>/<org>/testoria-tests:0.1.0`<br>plus an `imagePullSecret` if the registry is private |

Two rules that save an hour of `ImagePullBackOff`:

- **Never use the `latest` tag.** Use a version or a git SHA (`0.1.0`, `sha-7ad9f3f`). With
  `latest`, nodes silently keep a stale cached image.
- For side-loaded images (`ctr import`, `kind load`, `minikube image load`) set
  `imagePullPolicy: IfNotPresent`, otherwise the kubelet tries to pull from Docker Hub and fails.
  For registry-hosted images use `Always`.

Sanity-check the image locally before it ever touches the cluster:

```bash
docker run --rm --env-file .env testoria-tests:0.1.0 --collect-only -q | tail -5
```

---

## 4. Step 2 — Configuration and credentials

```bash
export NS=testoria-tests
kubectl create namespace "$NS"
```

Non-secret configuration → `ConfigMap`:

```bash
kubectl -n "$NS" create configmap testoria-env \
  --from-literal=ACTUAL_SITE=FEATURE \
  --from-literal=FEATURE_LINK=https://testoria.gammait.net \
  --from-literal=FEATURE_API_LINK=https://api.testoria.gammait.net
```

Credentials → `Secret`:

```bash
kubectl -n "$NS" create secret generic testoria-credentials \
  --from-literal=FEATURE_ADMIN_USERNAME='<admin>' \
  --from-literal=FEATURE_ADMIN_PASSWORD='<password>' \
  --from-literal=DEFAULT_PASSWORD='<default-password>'
```

Quick path for a personal cluster — push your whole `.env` as one Secret:

```bash
kubectl -n "$NS" create secret generic testoria-credentials --from-env-file=.env
```

…then drop the `configMapRef` from the manifests, since the Secret now carries the URLs too.

The variables consumed by `tests/conftest.py` and `data/StaticData.py` are exactly those in the
CONTRIBUTING env table: `ACTUAL_SITE`, `{SITE}_LINK`, `{SITE}_API_LINK`, `{SITE}_ADMIN_USERNAME`,
`{SITE}_ADMIN_PASSWORD`, `DEFAULT_PASSWORD`. Switching to STAGE means changing `ACTUAL_SITE` and
supplying the `STAGE_*` keys — no image rebuild.

> **A `Secret` is base64, not encryption.** Anyone who can `kubectl get secret -o yaml` in the
> namespace can read the password. That's an RBAC boundary, so use a namespace you control and
> never commit a populated Secret manifest. `kubectl create secret --dry-run=client -o yaml` is
> handy for review, but the output is just as sensitive as the plaintext.

Storage for reports — a `PersistentVolumeClaim` (`k8s/pvc.yaml`):

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: testoria-reports
spec:
  accessModes: ["ReadWriteOnce"]     # one node at a time; fine for a single-node cluster
  resources:
    requests:
      storage: 1Gi
```

```bash
kubectl -n "$NS" apply -f k8s/pvc.yaml
kubectl -n "$NS" get pvc            # STATUS must reach Bound (Pending = no default StorageClass)
```

On MicroK8s: `microk8s enable hostpath-storage`. On kind/minikube a default StorageClass ships
enabled. The PVC is optional — skip it and drop the volume blocks if you only care about
`kubectl logs`.

---

## 5. Step 3 — Run the API layer as a Job

`k8s/job-api.yaml`:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: testoria-api-tests
spec:
  backoffLimit: 0                 # a failing suite is a result, not a transient error — don't retry
  activeDeadlineSeconds: 3600     # hard kill after 1h so a hung run can't occupy the namespace
  ttlSecondsAfterFinished: 86400  # auto-delete the Job (and its Pod) 24h after it finishes
  template:
    metadata:
      labels:
        app: testoria-tests
        layer: api
    spec:
      restartPolicy: Never        # Jobs allow only Never or OnFailure
      containers:
        - name: pytest
          image: localhost:32000/testoria-tests:0.1.0
          imagePullPolicy: Always
          args:
            - "--ignore=tests/e2e"
            - "-m"
            - "not ui"
            - "-v"
            - "--junitxml=reports/junit/api.xml"
            - "--reruns=1"
            - "--reruns-delay=5"
          envFrom:
            - configMapRef:
                name: testoria-env
            - secretRef:
                name: testoria-credentials
          resources:
            requests: { cpu: "250m", memory: "512Mi" }
            limits:   { cpu: "1",    memory: "1Gi" }
          volumeMounts:
            - name: reports
              mountPath: /app/reports
      volumes:
        - name: reports
          persistentVolumeClaim:
            claimName: testoria-reports
```

The args mirror the `api-tests` job in `.github/workflows/tests.yml` — same selection
(`--ignore=tests/e2e -m "not ui"`, see TD-003 for why it isn't `-m api`), same reruns.

Run it and watch:

```bash
kubectl -n "$NS" apply -f k8s/job-api.yaml
kubectl -n "$NS" get pods -w                    # Pending → ContainerCreating → Running → Completed
kubectl -n "$NS" logs -f job/testoria-api-tests # live pytest output (log_cli=true in pytest.ini)
```

Block until it's over, then read the verdict:

```bash
kubectl -n "$NS" wait --for=condition=complete --timeout=45m job/testoria-api-tests \
  || kubectl -n "$NS" describe job testoria-api-tests | tail -20
```

`kubectl wait` only resolves on the condition you name, so a failed Job hangs until the timeout.
For scripts, poll both:

```bash
while :; do
  s=$(kubectl -n "$NS" get job testoria-api-tests \
        -o jsonpath='{.status.conditions[?(@.status=="True")].type}')
  [ -n "$s" ] && { echo "Job $s"; [ "$s" = Complete ] || exit 1; break; }
  sleep 10
done
```

Re-running: a Job's spec is immutable, so `apply` over a finished Job errors. Delete first —
`kubectl -n "$NS" delete job testoria-api-tests` — or use `kubectl create -f k8s/job-api.yaml`
with `metadata.generateName: testoria-api-tests-` instead of `name:` to get a fresh name each run.

---

## 6. Step 4 — Run the browser layers (UI and E2E)

Chromium in a container needs two things the API job doesn't:

1. **A real `/dev/shm`.** Docker/Kubernetes default it to 64 MB; Chromium fills that and dies with
   opaque `Target closed` / `Browser closed unexpectedly` errors. Mount a memory-backed `emptyDir`
   over `/dev/shm`.
2. **More memory.** Budget ≥ 2 GiB. A container that exceeds its `limits.memory` is `OOMKilled`
   by the kernel, which surfaces as a mid-test crash with no Python traceback.

`k8s/job-ui.yaml`:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: testoria-ui-tests
spec:
  backoffLimit: 0
  activeDeadlineSeconds: 5400
  ttlSecondsAfterFinished: 86400
  template:
    metadata:
      labels:
        app: testoria-tests
        layer: ui
    spec:
      restartPolicy: Never
      containers:
        - name: pytest
          image: localhost:32000/testoria-tests:0.1.0
          imagePullPolicy: Always
          args: ["-m", "ui", "-v", "--junitxml=reports/junit/ui.xml",
                 "--reruns=1", "--reruns-delay=5"]
          envFrom:
            - configMapRef: { name: testoria-env }
            - secretRef:    { name: testoria-credentials }
          resources:
            requests: { cpu: "500m", memory: "1Gi" }
            limits:   { cpu: "2",    memory: "3Gi" }
          volumeMounts:
            - name: reports
              mountPath: /app/reports
            - name: dshm
              mountPath: /dev/shm
      volumes:
        - name: reports
          persistentVolumeClaim: { claimName: testoria-reports }
        - name: dshm
          emptyDir:
            medium: Memory
            sizeLimit: 1Gi
```

For the standalone E2E suite, copy the file and swap the selection args:

```yaml
          args: ["tests/e2e", "-v", "--junitxml=reports/junit/e2e.xml",
                 "--reruns=1", "--reruns-delay=5"]
```

Headless is already the default — `--no-headless` is opt-in (`tests/conftest.py`), and there is no
display server in the Pod, so never pass it here.

> `emptyDir: { medium: Memory }` counts against the container's memory limit. The 1 GiB `/dev/shm`
> above is part of the 3 GiB limit, not on top of it.

---

## 7. Reaching the environment under test

The Pod must resolve and reach `FEATURE_LINK` / `FEATURE_API_LINK`.

- **SUT outside the cluster** (public URL): the cluster needs egress and working DNS. Verify from
  inside the namespace before blaming the suite:

  ```bash
  kubectl -n "$NS" run netcheck --rm -it --restart=Never --image=curlimages/curl:8.10.1 \
    -- curl -sS -o /dev/null -w '%{http_code}\n' https://api.testoria.gammait.net
  ```

- **SUT inside the same cluster**: don't route out through the Ingress and back. Point at the
  Service's cluster DNS name — `http://<service>.<namespace>.svc.cluster.local:<port>` — which is
  faster and skips TLS/ingress flakiness. Change the ConfigMap only; no rebuild.

- **NetworkPolicies**: on a locked-down shared cluster, egress may be denied by default. Symptom is
  connection timeouts (not DNS failures) and `assert ff_client.login(...)` failing in the `setup`
  fixture. Ask the cluster admin for an egress policy.

---

## 8. Getting reports out

`conftest.py` writes JUnit XML, per-test logs and failure screenshots under `reports/`. When the
Pod is deleted, anything not on the PVC is gone.

```bash
# 1. Park a helper Pod on the same PVC.
kubectl -n "$NS" apply -f - <<'YAML'
apiVersion: v1
kind: Pod
metadata:
  name: reports-shell
spec:
  restartPolicy: Never
  containers:
    - name: shell
      image: alpine:3.20
      command: ["sleep", "3600"]
      volumeMounts:
        - name: reports
          mountPath: /reports
  volumes:
    - name: reports
      persistentVolumeClaim: { claimName: testoria-reports }
YAML

# 2. Stream the directory out (works with busybox tar; kubectl cp needs tar in the image too).
kubectl -n "$NS" wait --for=condition=ready pod/reports-shell --timeout=2m
mkdir -p reports-from-k8s
kubectl -n "$NS" exec reports-shell -- tar cf - -C /reports . | tar xf - -C reports-from-k8s

# 3. Tidy up.
kubectl -n "$NS" delete pod reports-shell
```

Cheaper alternatives:

- **Logs only** — `kubectl -n "$NS" logs job/testoria-api-tests > api-run.log`. Enough for triage,
  but loses screenshots. Note that logs vanish with the Pod, so capture before `ttlSecondsAfterFinished`
  expires.
- **Testoria itself** — the live reporter in `tests/conftest.py` already pushes every result, and
  uploads failure screenshots as attachments, to a Testoria run while the suite executes. In a
  cluster this is usually the *primary* report; the PVC is for post-mortem detail. See
  `docs/06-generated/reporter-map.md`.

---

## 9. Nightly regression as a CronJob

`k8s/cronjob-nightly.yaml` — the cluster equivalent of the `schedule:` trigger in CI:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: testoria-nightly
spec:
  schedule: "0 6 * * *"
  timeZone: "Etc/UTC"          # requires Kubernetes >= 1.27; omit and the node's UTC is used
  concurrencyPolicy: Forbid    # never let a slow run overlap the next tick
  startingDeadlineSeconds: 600
  successfulJobsHistoryLimit: 3
  failedJobsHistoryLimit: 3
  jobTemplate:
    spec:
      backoffLimit: 0
      activeDeadlineSeconds: 7200
      template:
        spec:
          restartPolicy: Never
          containers:
            - name: pytest
              image: localhost:32000/testoria-tests:0.1.0
              imagePullPolicy: Always
              args: ["-v", "--junitxml=reports/junit/nightly.xml",
                     "--reruns=1", "--reruns-delay=5"]
              envFrom:
                - configMapRef: { name: testoria-env }
                - secretRef:    { name: testoria-credentials }
              resources:
                requests: { cpu: "500m", memory: "1Gi" }
                limits:   { cpu: "2",    memory: "3Gi" }
              volumeMounts:
                - { name: reports, mountPath: /app/reports }
                - { name: dshm,    mountPath: /dev/shm }
          volumes:
            - name: reports
              persistentVolumeClaim: { claimName: testoria-reports }
            - name: dshm
              emptyDir: { medium: Memory, sizeLimit: 1Gi }
```

Useful controls:

```bash
kubectl -n "$NS" get cronjob testoria-nightly
kubectl -n "$NS" create job nightly-manual --from=cronjob/testoria-nightly   # trigger now
kubectl -n "$NS" patch cronjob testoria-nightly -p '{"spec":{"suspend":true}}'  # pause
```

---

## 10. Parallelism and sharding

**Inside one Pod** — `pytest-xdist` is already a dependency. Add `-n 4` to `args:` and raise the CPU
limit to match. Simplest option, and the one to reach for first:

```yaml
          args: ["-m", "ui", "-n", "4", "-v", "--junitxml=reports/junit/ui.xml"]
          resources:
            limits: { cpu: "4", memory: "6Gi" }
```

**Across Pods** — an **Indexed Job** runs N Pods, each with `JOB_COMPLETION_INDEX` in its
environment, and the Job succeeds only when all indices succeed:

```yaml
spec:
  completions: 3
  parallelism: 3
  completionMode: Indexed
  template:
    spec:
      containers:
        - name: pytest
          command: ["/bin/sh", "-c"]
          args:
            - |
              set -e
              case "$JOB_COMPLETION_INDEX" in
                0) exec pytest tests/projects tests/users -v --junitxml=reports/junit/shard-0.xml ;;
                1) exec pytest tests/test_runs tests/test_cases -v --junitxml=reports/junit/shard-1.xml ;;
                2) exec pytest tests/auth tests/reports -v --junitxml=reports/junit/shard-2.xml ;;
              esac
```

(`command:` overrides the image `ENTRYPOINT`, so the shard script calls `pytest` itself.)

Read these three constraints before sharding:

| Constraint | Consequence |
|---|---|
| The live reporter creates **one Testoria run per pytest session** (`testoria_run`, session-scoped) | N shards = N runs in Testoria, each holding a slice of results. Either accept that, or set the shards' `ACTUAL_SITE`-driven reporting off by pointing them at a project without `automation_test_cases` |
| `@pytest.mark.serial` tests share state | Keep the whole `serial` set on one shard: `-m "serial"` on shard 0, `-m "not serial"` split across the rest |
| All shards hit **one shared live environment** | Concurrency multiplies data collisions and load on the SUT. Scale up gradually and watch for new flakiness (`docs/05-quality/RELIABILITY.md`) |

A PVC with `ReadWriteOnce` can only be mounted by Pods on a single node. Multi-node sharding needs
`ReadWriteMany` (NFS/CephFS) or per-shard subpaths — or just skip the PVC and rely on the Testoria
reporter plus `kubectl logs`.

---

## 11. Troubleshooting

| Symptom (`kubectl get pods`) | Cause | Fix |
|---|---|---|
| `ImagePullBackOff` / `ErrImagePull` | Cluster can't fetch the image | `kubectl describe pod` for the exact registry error. Side-loaded image → `imagePullPolicy: IfNotPresent`. Private registry → add an `imagePullSecret` |
| `CreateContainerConfigError` | ConfigMap/Secret named in `envFrom` doesn't exist in this namespace | `kubectl -n $NS get cm,secret` — check names *and* namespace |
| `Pending` forever | Nothing can schedule it | `kubectl describe pod` → `Insufficient cpu/memory`, or PVC `Pending` because there's no default StorageClass |
| `Error` immediately, logs show `Login failed for None` | Env vars not reaching the container | The `setup` fixture read empty `{SITE}_ADMIN_USERNAME`. Verify `ACTUAL_SITE` matches the key prefix: `kubectl exec <pod> -- env \| grep -E 'ACTUAL_SITE\|_LINK'` |
| Tests hang, then Job fails at `activeDeadlineSeconds` | No egress to the SUT | Run the `curlimages/curl` check in §7 |
| `OOMKilled` (in `kubectl describe pod`) | Chromium exceeded `limits.memory` | Raise the limit; lower `-n` |
| `Target page/context/browser has been closed` | 64 MB `/dev/shm` | Add the `dshm` `emptyDir` from §6 |
| `Evicted` | Node under disk/memory pressure | Set `requests` realistically; clean old Jobs and PVC contents |
| Logs stop mid-run, Pod restarted | `restartPolicy: OnFailure` + a retry | Jobs must use `restartPolicy: Never` with `backoffLimit: 0` here — a retry re-creates data and opens a second Testoria run |
| First UI test fails, screenshot is a **blank page**, log shows only "Login user:" | `net::ERR_NETWORK_CHANGED` — see below | Already handled by `BaseActions._open_login_page`; if it resurfaces, raise `attempts` / `NETWORK_SETTLE_DELAY_S` |

### `net::ERR_NETWORK_CHANGED` on the first navigation

Measured on kind (plan-005): the **first** Chromium launched in a fresh Pod hit this on roughly
half of all Job runs. It lands in two different ways, which is why one fix alone wasn't enough:

1. `page.goto()` raises `net::ERR_NETWORK_CHANGED` outright, or
2. `goto()` returns **OK** — the 975-byte HTML shell is served — but the SPA's JS bundles are
   dropped, so Vue never mounts. Every locator then times out against a blank page, and the
   failure looks like a bad selector.

Diagnosis came from a throwaway Pod that ran the same navigation while logging `requestfailed`
and console events:

```
REQFAIL https://testoria.gammait.net/assets/axios-*.js     :: net::ERR_NETWORK_CHANGED
REQFAIL https://testoria.gammait.net/assets/primevue-*.js  :: net::ERR_NETWORK_CHANGED
```

Three things were measured, in order:

- **Raising the timeout to 60s: no effect.** It is not a slow load, it is a dropped one.
- **Retrying immediately: no effect on case 1.** Back-to-back attempts all raise within ~2s.
- **Retrying with a back-off: fixes it.** Chromium needs wall-clock time to settle its network
  state. `_open_login_page` now makes 3 attempts with a 3s, then 6s pause, and asserts the app
  actually mounted rather than trusting `goto()`'s return. **8/8 consecutive Job runs green**,
  against ~50% failure before.

`--disable-features=AsyncDns --disable-background-networking` was also tried (via the
`BROWSER_ARGS` knob, which remains available in `k8s/config.env`): it reduced but did not
eliminate the failures, so it is **not** enabled by default.

Universal first three commands:

```bash
kubectl -n "$NS" get pods
kubectl -n "$NS" describe pod <pod>          # read the Events block at the bottom
kubectl -n "$NS" logs <pod> --previous       # logs from the crashed attempt, if it restarted
```

---

## 12. Cleanup

```bash
kubectl -n "$NS" delete job --all                     # all finished/running test Jobs
kubectl -n "$NS" delete job -l app=testoria-tests     # or only ours, by label
kubectl -n "$NS" delete cronjob testoria-nightly
kubectl -n "$NS" delete pvc testoria-reports          # deletes the reports with it
kubectl delete namespace "$NS"                        # nuclear: everything above at once
```

`ttlSecondsAfterFinished` in the manifests handles routine cleanup automatically; these commands
are for resets.

---

## 13. Repo layout

These files are committed (plan-005 resolved **TD-007**):

```
Dockerfile              # playwright/python:v1.51.0-noble + requirements; ENTRYPOINT pytest
.dockerignore           # excludes .env, venv/, reports/, .git/
scripts/k8s.sh          # up | build | load | deploy | api | ui | all | reports | status | down
k8s/
├── config.env          # non-secret settings: CPU/MEM limits, SHM_SIZE, IMAGE, NS
├── kind-cluster.yaml   # local single-node cluster (context kind-testoria)
├── pvc.yaml            # 1Gi RWO for reports/
├── job-api.yaml        # pytest -m api
└── job-ui.yaml         # pytest -m ui  (+ memory-backed /dev/shm)
```

Still to write when needed: `job-e2e.yaml` (the `tests/e2e` suite lives on
`Manual_scenarios_1`, not `main`) and `cronjob-nightly.yaml` (§9) — note that a scheduled run
posts a Testoria run per execution, so decide the retention story first.

`ConfigMap` and `Secret` stay out of the repo — create them with `kubectl create` (§4) so no
credential is ever committed.

When you outgrow copy-pasted YAML, the next steps are **Kustomize** (`kubectl apply -k`, overlays
per environment — bundled with `kubectl`) or **Helm** (templated charts with values). Both replace
the duplication between `job-api.yaml` / `job-ui.yaml` / `cronjob-nightly.yaml`; neither changes
anything in this guide's model.

---

## Related

| Topic | Doc |
|---|---|
| Local setup, env vars, running tests | `docs/00-meta/CONTRIBUTING.md` |
| CI equivalents of these Jobs | `.github/workflows/tests.yml` |
| Markers used in `-m` selections | `docs/06-generated/markers-map.md` |
| Fixtures that read the env vars | `docs/06-generated/fixtures-map.md` |
| Live reporter (one run per session) | `docs/06-generated/reporter-map.md` |
| Flakiness policy before scaling parallelism | `docs/05-quality/RELIABILITY.md` |
