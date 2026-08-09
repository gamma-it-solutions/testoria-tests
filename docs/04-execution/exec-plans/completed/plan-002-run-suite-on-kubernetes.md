# plan-002 — Document running the suite on Kubernetes

## Context

- **Type:** infra (documentation)
- **Domain / area:** `docs/03-engineering`, container + cluster execution of the whole suite
- **Related docs:** `docs/00-meta/CONTRIBUTING.md` (local run), `.github/workflows/tests.yml` (CI run),
  `docs/06-generated/reporter-map.md` (live reporter — affects sharding)

## Problem / goal

The suite can be run locally (venv) and in GitHub Actions, but there is no documented way to run it
inside a Kubernetes cluster. Add a self-contained, teaching-oriented guide so an engineer new to
Kubernetes can containerize the suite and run API / UI / E2E layers as `Job`s and a nightly
`CronJob`, and get reports back out.

## Approach

Documentation only — no framework code changes. New guide at
`docs/03-engineering/kubernetes.md` containing:

1. A short concept primer (Pod / Job / CronJob / ConfigMap / Secret / PVC / Namespace) framed
   around this suite.
2. Copy-pasteable `Dockerfile`, `.dockerignore` and `k8s/*.yaml` manifests.
3. Image build/push paths for MicroK8s, kind, minikube and a real registry.
4. Run / watch / collect-reports / clean-up commands.
5. Suite-specific hazards: `/dev/shm` for Chromium, one Testoria live run per pytest session
   (so N shards = N runs), `serial` tests against a shared live environment, egress to the SUT.

Cross-link from `ENGINEERING.md`, `DOCS_GUIDE.md`, root `CLAUDE.md`; add a changelog line.

## Tasks

- [x] Write `docs/03-engineering/kubernetes.md`
- [x] Link it from `docs/03-engineering/ENGINEERING.md` (common tasks)
- [x] Add it to the `docs/00-meta/DOCS_GUIDE.md` directory tree
- [x] Add a row to the root `CLAUDE.md` quick-orientation table
- [x] Update affected docs (changelog entry; tech-debt item for the un-materialized manifests)

## Definition of Done

- [x] Affected tests pass locally — n/a, documentation-only change (no Python touched)
- [x] Coding standards met — n/a; markdown follows `DOCS_GUIDE.md` format conventions
- [x] Waits use `wait_until_true` / state waits; no fixed `sleep` — n/a
- [x] Data built via Builders/Data Providers; created data cleaned up — n/a
- [x] Correct markers applied — n/a
- [x] `docs/05-quality/checklists/pr-checklist.md` reviewed
- [x] Docs updated; this plan moved to `completed/`

## Notes / decisions

- Manifests are documented inline rather than committed under `k8s/`. Nothing in the repo builds a
  container today, so committing untested YAML would create a second source of truth that drifts.
  Logged as **TD-007** — materialize `Dockerfile` + `k8s/` once the image is actually built and a
  Job has run green against a real cluster.
- Base image pinned to `mcr.microsoft.com/playwright/python:v1.51.0-*` to match
  `playwright==1.51.0` in `requirements.txt`. These two must be bumped together.
- Not an architectural decision about the framework itself, so no ADR — only a changelog line.
