# Schema — how a `kubectl` test run works

A visual walkthrough of what happens between typing `./scripts/k8s.sh api` and reading a verdict.
Every arrow below corresponds to something committed in this repo; file and line references are
real, not illustrative.

This is the **map**. The **manual** — prerequisites, troubleshooting, CronJobs, sharding — is
`docs/03-engineering/kubernetes.md`. Read this first if you want to know *what moves*; read that
one when something breaks.

---

## 1. The one-screen version

```
YOU                    CONTROL PLANE                 NODE                      OUTSIDE
───                    ─────────────                 ────                      ───────
k8s.sh build ──────────────────────────────────▶ docker image
k8s.sh load  ──────────────────────────────────▶ image in cluster runtime
k8s.sh deploy ──▶ Namespace + Secret + PVC
k8s.sh api ─────▶ Job ──creates──▶ Pod ────────▶ container `pytest`
                                                  │  env ◀── Secret
                                                  │  /app/reports ◀── PVC
                                                  │  pytest -m api ──HTTPS──▶ live Testoria env
                                                  │  upload_results.sh ─────▶ Testoria run
                                                  ▼
                    Job.status ◀── exit code ── container exits
k8s.sh api  ◀── exit 0 / 1 ── read Job.status
k8s.sh reports ─▶ helper Pod ─▶ PVC ──kubectl cp──▶ ./reports-k8s/
```

Two invariants hold the whole thing together:

1. **The Pod's exit code is the suite's verdict.** `backoffLimit: 0` means Kubernetes never retries,
   so a red suite is a failed Job, not a flaky infrastructure event.
2. **Nothing in the cluster is the application under test.** The Pod makes outbound HTTPS calls to a
   live FEATURE/STAGE environment. The cluster supplies CPU and disk, nothing else.

---

## 2. Full flow

```mermaid
flowchart TD
    subgraph L["Your machine"]
        CFG["k8s/config.env<br/>+ real env vars<br/>(env var wins)"]
        ENV[".env<br/>credentials"]
        SH["scripts/k8s.sh"]
        OUT["./reports-k8s/"]
    end

    subgraph CP["Cluster — control plane"]
        NSO["Namespace<br/>testoria-tests"]
        SEC["Secret<br/>testoria-credentials"]
        PVC["PVC<br/>testoria-reports (1Gi, RWO)"]
        JOB["Job<br/>testoria-api-tests<br/>backoffLimit 0"]
    end

    subgraph N["Cluster — node"]
        IMG["image<br/>testoria-tests:0.1.0"]
        POD["Pod<br/>container: pytest"]
        SHM["emptyDir Memory<br/>/dev/shm — UI Job only"]
    end

    SUT["Live Testoria env<br/>FEATURE_LINK / FEATURE_API_LINK"]

    CFG --> SH
    ENV -->|"create secret --from-env-file"| SEC
    SH -->|"up: kind create cluster"| CP
    SH -->|"build: docker build"| IMG
    SH -->|"load: kind load / docker push"| IMG
    SH -->|"deploy"| NSO
    SH -->|"deploy"| PVC
    SH -->|"api / ui: sed-substitute, then apply"| JOB
    JOB -->|creates| POD
    IMG --> POD
    SEC -->|envFrom| POD
    PVC -->|"mount /app/reports"| POD
    SHM --> POD
    POD -->|"HTTPS egress"| SUT
    POD -->|"exit code"| JOB
    JOB -->|"status.succeeded / status.failed"| SH
    PVC -->|"reports: helper Pod + kubectl cp"| OUT
```

---

## 3. Phase by phase

Each row is one `./scripts/k8s.sh` subcommand: what it does, which files it reads, and what exists
afterwards that did not exist before.

| # | Command | Does | Reads | Leaves behind |
|---|---|---|---|---|
| 0 | *(any)* | Loads `k8s/config.env`, then `guard_context` refuses any non-`kind-*` context unless `ALLOW_REMOTE=1` | `k8s/config.env` | — |
| 1 | `up` | `kind create cluster` (local only), waits for node Ready | `k8s/kind-cluster.yaml` | Context `kind-testoria`; host mount `./reports-k8s` ↔ `/var/local-path-provisioner` |
| 2 | `build` | `docker build -t $IMAGE .`, then a `pytest --collect-only` smoke test — catches an import error before the cluster is involved | `Dockerfile` | Image `testoria-tests:0.1.0` |
| 3 | `load` | kind → `kind load docker-image`; registry → `docker push` (refuses a bare `name:tag`, which no remote cluster can pull) | — | Image resolvable by the node |
| 4 | `deploy` | Namespace (idempotent apply), Secret **deleted and recreated** so rotated credentials take effect, PVC applied | `.env`, `k8s/pvc.yaml` | `Namespace`, `Secret testoria-credentials`, `PVC testoria-reports` (Pending until first consumer) |
| 5 | `api` / `ui` | See §4 | `k8s/job-api.yaml` / `k8s/job-ui.yaml` | `Job` + `Pod`, and an exit code |
| 6 | `reports` | Runs a `busybox` helper Pod mounting the PVC, `kubectl cp` to the host | — | `./reports-k8s/` populated; helper Pod deleted |
| 7 | `status` | `kubectl get jobs,pods,pvc` | — | — |
| 8 | `down` | kind → deletes the cluster; remote → deletes the **namespace** only | — | Nothing |

`./scripts/k8s.sh all` = `build → load → deploy → api → ui`.

### Where each setting comes from

```
real environment variable  ──▶ wins
        k8s/config.env     ──▶ then this
    built-in default in    ──▶ then this
      scripts/k8s.sh
```

So `MEM_LIMIT=8Gi CPU_LIMIT=4 ./scripts/k8s.sh ui` needs no file edit. Credentials never travel this
path — they live only in `.env` and reach the Pod as a Secret.

---

## 4. Inside `run_job` — the part that actually runs tests

```
run_job api
 │
 ├─ 1. kubectl delete job testoria-api-tests --wait=true
 │       (a Job's pod template is immutable; re-apply over a live Job is rejected)
 │
 ├─ 2. sed k8s/job-api.yaml ──▶ substitutes IMAGE, cpu/mem requests+limits,
 │       SHM_SIZE, UI_WAIT_TIMEOUT_MS, BROWSER_ARGS ──▶ kubectl apply -f -
 │       (the literals in the file stay valid, so plain `kubectl apply -f k8s/job-api.yaml` works too)
 │
 ├─ 3. poll ≤120s for a Pod with label job-name=testoria-api-tests
 │
 ├─ 4. kubectl wait --for phase=Running (≤300s)   ← without this, `logs -f` races the image pull
 │
 ├─ 5. kubectl logs -f <pod>                       ← live pytest output on your terminal
 │
 └─ 6. poll ≤60s on Job .status.succeeded / .status.failed
         succeeded ≥1 → exit 0
         failed    ≥1 → print the Pod's Events and exit 1
```

**Step 6 is the verdict, not step 5.** A log stream can end because the connection dropped; only the
Job's own status says whether the suite passed.

### What the container runs

`ENTRYPOINT` is `pytest`, but both Jobs override `command` so the upload can be chained while
preserving the exit code:

```sh
pytest -m api -v --junitxml=reports/junit/api.xml; rc=$?
scripts/upload_results.sh reports/junit/api.xml "k8s api"
exit $rc                       # ← the suite's verdict, never the uploader's
```

`upload_results.sh` always exits 0 by design — a reporting problem must not turn a green suite red.

### API Job vs UI Job

| | `job-api.yaml` | `job-ui.yaml` |
|---|---|---|
| Selector | `pytest -m api` | `pytest -m ui` |
| JUnit XML | `reports/junit/api.xml` | `reports/junit/ui.xml` |
| `RUN_LABEL` | `k8s api` | `k8s ui` |
| Deadline | `activeDeadlineSeconds: 3600` | `activeDeadlineSeconds: 5400` |
| `/dev/shm` | default (64MB) — no browser | `emptyDir{medium: Memory}`, `sizeLimit: $SHM_SIZE` |
| Extra env | — | `UI_WAIT_TIMEOUT_MS=60000`, `BROWSER_ARGS` |

Shared by both: `backoffLimit: 0`, `restartPolicy: Never`, `ttlSecondsAfterFinished: 86400`
(Job + Pod self-delete after 24h), `imagePullPolicy: IfNotPresent`, `envFrom` the Secret, and the
`testoria-reports` PVC at `/app/reports`.

`/dev/shm` is memory-backed, so it counts **against** `MEM_LIMIT` rather than adding to it. A 4Gi
limit with a 1Gi shm leaves Chromium ~3Gi.

---

## 5. What crosses the Pod boundary

```
                    ┌─────────────────── Pod ───────────────────┐
  Secret ──envFrom──▶ ACTUAL_SITE, FEATURE_LINK, FEATURE_API_LINK,
  (from .env)       │ *_ADMIN_USERNAME/PASSWORD, DEFAULT_PASSWORD,
                    │ TESTORIA_API_KEY …
                    │
  Job manifest ─env─▶ RUN_LABEL, UI_WAIT_TIMEOUT_MS, BROWSER_ARGS
                    │
                    │  pytest  ──────────HTTPS egress─────────▶  live Testoria env
                    │     │                                       (API + web app)
                    │     ├─ live reporter posts per test ──────▶ Testoria run
                    │     └─ writes /app/reports/{junit,logs,screenshots}
                    │              │
                    └──────────────┼────────────────────────────┘
                                   ▼
                          PVC testoria-reports  ──(kind)──▶ host ./reports-k8s
                                   │
                                   └── `k8s.sh reports` ── kubectl cp ──▶ ./reports-k8s
```

`kubectl logs` only ever shows stdout. Screenshots, per-test logs, and the JUnit XML survive the Pod
solely because of the PVC.

---

## 6. Reading a failure

The three commands that diagnose nearly everything:

```bash
kubectl -n testoria-tests get jobs,pods        # what state
kubectl -n testoria-tests describe pod <pod>   # why  (read the Events section at the bottom)
kubectl -n testoria-tests logs <pod>           # what your process printed
```

| Symptom | Where it comes from in this flow |
|---|---|
| Pod `Pending`, never starts | PVC unbound (no default StorageClass), or `requests` exceed the node's capacity |
| `ImagePullBackOff` | Step 3 skipped, or `imagePullPolicy` changed to `Always` on a side-loaded image |
| `CreateContainerConfigError` | Secret missing — `deploy` was not run in this namespace |
| Mid-test crash, no Python traceback | OOMKill: the container exceeded `MEM_LIMIT`. Confirm in `describe pod` → `Last State: Terminated, Reason: OOMKilled` |
| `Target closed` / `Browser closed unexpectedly` | `/dev/shm` too small — UI Job only, raise `SHM_SIZE` |
| Job exists but no Pod | Check `kubectl describe job/<name>` — usually a rejected pod template |
| `refusing to act on non-kind context` | The `guard_context` safety gate. Intentional; re-run with `ALLOW_REMOTE=1` only if you truly mean the remote cluster |
| Blank-page screenshot on the first UI test | Cold-Pod first load exceeded the wait — raise `UI_WAIT_TIMEOUT_MS` |

---

## 7. Going remote changes exactly two things

The manifests are cluster-agnostic. Moving from kind to k3s/EKS changes the **context** and the
**image reference**; nothing in the YAML:

```bash
K8S_CONTEXT=my-eks ALLOW_REMOTE=1 \
IMAGE=123456789012.dkr.ecr.eu-west-1.amazonaws.com/testoria-tests:0.1.0 \
  ./scripts/k8s.sh build load deploy api
```

Behaviour that flips automatically: `load` pushes instead of side-loading, and `down` deletes the
namespace instead of the cluster. `imagePullPolicy: IfNotPresent` is what lets one file serve both.

---

## Related

- `docs/03-engineering/kubernetes.md` — the full guide (Kubernetes primer, CronJobs, sharding, troubleshooting)
- `docs/06-generated/reporter-map.md` — the in-process live reporter the upload backs up
- `docs/06-generated/markers-map.md` — what `-m api` / `-m ui` actually select
- `.github/workflows/tests.yml` — the same suite on the CI execution surface
