# plan-005 — Run the suite locally in a Kubernetes Pod with prepared config

## Context

- **Type:** infra
- **Domain / area:** repo root (`Dockerfile`, `.dockerignore`), new `k8s/`, `scripts/k8s-local.sh`,
  `docs/03-engineering/kubernetes.md`
- **Related docs:** `docs/03-engineering/kubernetes.md` (the guide this materializes),
  `docs/04-execution/exec-plans/completed/plan-002-run-suite-on-kubernetes.md`,
  tech-debt **TD-007** (manifests documented but not materialized), `docs/06-generated/markers-map.md`

## Problem / goal

`docs/03-engineering/kubernetes.md` is a complete 678-line guide, but every artifact in it lives
**inline in the prose**. Nothing is on disk: no `Dockerfile`, no `.dockerignore`, no `k8s/`. No
image has ever been built and no Pod has ever run the suite. So today "run it on Kubernetes"
means hand-copying YAML out of a Markdown file.

Goal: a developer with this repo can go from a clean machine to `pytest` running **inside a Pod
on a local cluster** with one command, and get the JUnit XML, logs and failure screenshots back
out. The remote cluster is explicitly out of scope — this plan is about a disposable local one.

## Environment findings (2026-08-09)

| Component | State | Consequence |
|---|---|---|
| Docker 29.6.2 | present, running | image build + `kind load` both work; no registry needed |
| `kubectl` v1.36.2 | present | fine (guide wants ≥ 1.27) |
| Helm v4.2.2 | present | unused by this plan |
| kind / minikube / microk8s / k3d | **none installed** | a local cluster runtime must be installed first |
| Current context | `arapang@microk8s` → `10.10.88.210:16443`, ns `dev-platform-arapang`, **unreachable** | **safety risk** — a bare `kubectl apply` targets a remote work cluster |
| Host | 24 cores / 60 GB RAM / 312 GB free | no capacity constraints; UI Pods can have generous limits |
| `playwright==1.51.0` | pinned in `requirements.txt` | base image must be `v1.51.0-*`, bumped in lockstep |
| Local interpreter | Python 3.14.4 | container will be **3.12** (noble) — a skew to verify, not assume |

## Approach

### Cluster choice — kind (recommended)

Docker is already present, so **kind** adds one binary and no daemon: the cluster *is* Docker
containers, `kind load docker-image` side-loads the image without a registry, and
`kind delete cluster` removes every trace. minikube and microk8s both work and stay documented in
the guide's table; microk8s would give closer parity with the remote cluster at the cost of a snap
daemon and a separate containerd image store. **Say so before execution if you want microk8s
parity instead — only §"Bootstrap" changes, the manifests are identical.**

### Context safety

Every scripted command passes `--context kind-testoria` explicitly, and `scripts/k8s-local.sh`
refuses to run if the active context is not the kind one. This is not optional: the only context
on this machine today points at a shared remote cluster.

### Layers touched

- **Repo root** — `Dockerfile` (from `mcr.microsoft.com/playwright/python:v1.51.0-noble`,
  `ENTRYPOINT ["pytest"]` so a Job's `args:` supplies only flags) and `.dockerignore` (must list
  `.env`, `venv/`, `reports/`, `.git/`).
- **`k8s/`** — `kind-cluster.yaml`, `pvc.yaml`, `job-api.yaml`, `job-ui.yaml`. Namespace,
  ConfigMap and Secret are created imperatively by the script (the Secret must never be committed).
- **`scripts/k8s-local.sh`** — the "prepared config" deliverable: `up | build | deploy | api | ui |
  logs | reports | down`.
- **Docs** — rewrite `kubernetes.md` §3–§5 to reference the real files instead of inlining them.

### Corrections to carry over from the guide

The inline manifests predate plan-003 and are stale in two ways:

1. `CMD` / `job-api.yaml args` use `-m "not ui"` and `--ignore=tests/e2e`. With `--strict-markers`
   and a layer marker on all 10 test classes, `-m api` is authoritative. `tests/e2e` exists only
   on `Manual_scenarios_1`, so `--ignore` of a non-existent path is dead weight.
2. `imagePullPolicy: Always` + a `localhost:32000/...` image is the MicroK8s-registry path. A
   side-loaded kind image **must** be `IfNotPresent` or the kubelet tries Docker Hub and lands in
   `ImagePullBackOff`.

## Tasks

- [x] Install kind; create the cluster from `k8s/kind-cluster.yaml` as context `kind-testoria`
- [x] Add `Dockerfile` + `.dockerignore`; verify `.env` is excluded from the build context
- [x] Build `testoria-tests:0.1.0`; smoke-test with `--collect-only` (37 collected)
- [x] Confirm the container's Python 3.12 installs the pinned requirements and drives Chromium
- [x] `kind load docker-image` the image
- [x] Add `k8s/pvc.yaml`; confirmed Bound on kind's default `standard` StorageClass
- [x] Create namespace + Secret from `.env` (`--from-env-file`, 6 keys), never committed
- [x] Add `k8s/job-api.yaml` (`-m api`, `IfNotPresent`, `backoffLimit: 0`); green in-cluster
- [x] Add `k8s/job-ui.yaml` (`-m ui`, memory-backed `/dev/shm`); green in-cluster
- [x] Add `scripts/k8s.sh` with the context guard and the subcommands above
- [x] Pull `reports/` off the PVC via a helper Pod; JUnit + logs + screenshots confirmed
- [x] Make CPU/memory/`/dev/shm`/timeouts configurable via `k8s/config.env` *(added mid-plan)*
- [x] Diagnose and fix `net::ERR_NETWORK_CHANGED` on the first in-Pod navigation *(unplanned)*
- [x] Rewrite `kubernetes.md` §0/§11/§13 to point at the committed files; resolve TD-007
- [x] Update affected docs (ARCHITECTURE codemap, changelog, tech-debt)

## Definition of Done

- [x] `./scripts/k8s.sh up && ./scripts/k8s.sh api` takes a clean machine to a green API run
      inside a Pod, with no manual YAML copying — **33 passed in 28.5s**
- [x] `./scripts/k8s.sh ui` runs the 4 UI tests headless in-cluster and passes — **11/11
      consecutive Job runs green** after the network fix (was ~50% failing)
- [x] Local runs unaffected — `pytest` still **37 passed in 47.3s**
- [x] JUnit XML, per-test logs and failure screenshots are retrievable from the PVC
- [x] The script refuses to act against any context other than `kind-*` (verified against
      `arapang@microk8s`)
- [x] No credential is committed; `.env` is excluded by `.dockerignore`
- [x] `docs/05-quality/checklists/pr-checklist.md` reviewed
- [x] Docs updated; TD-007 moved to Resolved; this plan moved to `completed/`

## Risks / open questions

- **Python skew.** Local runs are 3.14.4; the Playwright base image is 3.12. Every pin in
  `requirements.txt` should resolve on both, but this is verified in task 4, not assumed.
- **The live reporter fires from inside the Pod too.** Each in-cluster run creates a real Testoria
  run in project 44 and posts results. That is correct behaviour, but a CronJob would accumulate
  runs — out of scope here, worth deciding before any scheduled use.
- **`data/StaticData_FEATURE.json` is baked into the image.** Its IDs are environment-specific, so
  an environment reset silently invalidates an already-built image (the failure mode from
  plan-004 / TD-011). Either rebuild after a reset or mount the file — decide during execution.
- **Egress.** The suite talks to the public `testoria.gammait.net`; from kind that is just the
  host's network, so no NetworkPolicy work is expected. Verify with the guide's `netcheck` Pod
  before blaming the suite.
- **Disk.** The Playwright image is ~2 GB and kind keeps its own copy — ~4-5 GB total. Ample here.

## Notes / decisions

**The Python skew was a non-issue.** The container runs 3.12 against a local 3.14.4; every pin
installed and Chromium drove fine. Verified, not assumed.

**`ERR_NETWORK_CHANGED` was the real work.** The first Chromium in a fresh Pod failed ~50% of Job
runs. It presented as a bad selector — blank-page screenshot, `wait_for_selector` timeout on the
login field — which is exactly the shape of the bug plan-004 had just fixed, so it was tempting to
call it a regression. It wasn't. A throwaway diagnostic Pod logging `requestfailed` showed the SPA's
JS bundles being dropped with `net::ERR_NETWORK_CHANGED` while `goto()` still returned OK.

Three fixes were measured in order, and two were discarded:

| Attempt | Result |
|---|---|
| Raise timeout 30s → 60s | **No effect.** Not a slow load — a dropped one. |
| Retry navigation immediately | **No effect on case 1.** Three attempts all raise inside ~2s. |
| `--disable-features=AsyncDns --disable-background-networking` | Reduced, did not eliminate (5/6). Not enabled. |
| Retry with 3s/6s back-off + explicit mount assertion | **Fixed: 11/11 green.** |

The back-off is a fixed `time.sleep`, which the coding standards otherwise forbid. It is justified
here and commented as such: there is no observable "network healthy again" state to poll, and the
measurement shows instant retries fail instantly. This is the one place a wall-clock wait is the
mechanism rather than a shortcut.

**Cost of the fix:** the first UI test now spends ~20s failing its mount check before attempt 2
succeeds, so Job wall-clock went ~20s → ~43s. Logged as **TD-012** with a cheaper idea (fail fast
off a `requestfailed` listener instead of waiting out the mount timeout).

**Deviations from the plan as written:**

- Named the script `scripts/k8s.sh`, not `k8s-local.sh` — it drives remote clusters too, so
  "local" in the name would have been wrong.
- Added `k8s/config.env` mid-plan on request: resource limits (default **4Gi / 2 cores**), 
  `/dev/shm`, timeouts and image, with env-var-wins precedence. Manifests keep valid literals so
  `kubectl apply -f` still works standalone.
- No ConfigMap. The whole `.env` becomes one Secret, which the guide already offers as the quick
  path; a second object carrying three non-secret URLs earned nothing.
- Skipped `cronjob-nightly.yaml`. Scheduled runs post a Testoria run per execution and the
  retention story isn't decided — noted in §13 rather than shipped half-considered.

**Left as-is deliberately:** `data/StaticData_FEATURE.json` is baked into the image, so an
environment reset invalidates an already-built image (TD-011's failure mode). Mounting it as a
ConfigMap would fix that, but it's a change to how static data is sourced everywhere, not a k8s
detail — worth its own plan.
