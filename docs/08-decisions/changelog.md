# Decision Changelog

Chronological record of significant architectural/process decisions. One line per decision;
link to the ADR when there is one. Newest first.

| Date | Decision | ADR / link |
|------|----------|-----------|
| 2026-08-10 | A Testoria run carries only the cases the session actually selected, so `pass_rate` means something — attaching the full map pinned `-m api` at 23/27 and `-m ui` at 3/27 and skewed every dashboard aggregate that included an automation run | plan-007 |
| 2026-08-10 | The reporter reports its own failures: result submissions retry then warn by name, the close is verified by reading the run back, and a session-end line states uploaded/dropped counts | plan-007 |
| 2026-08-10 | Reporter diagnostics are logged rather than printed — pytest replays captured fixture stdout only on failure, hiding them on the green runs where upload confidence is the question | plan-007 |
| 2026-08-10 | Detail-page readiness waits on the scoped `<h1>` (`.project-detail-view .page-header h1`), not the always-rendered action bar, and `Element.get_text()` now waits like every other accessor instead of returning `""` for an unrendered element | plan-006 follow-up, first CI run |
| 2026-08-10 | Dropped the `tests/e2e` CI step and the `e2e` dispatch option: the suite lives on `Manual_scenarios_1`, and `pytest tests/e2e` exits 4 on main, which failed the browser job on every push and every nightly run regardless of results | plan-006 |
| 2026-08-10 | A test run is traceable to its origin: optional `RUN_LABEL` is appended to the Testoria run name, set per job by CI and by the k8s Jobs, unset locally | plan-006, `06-generated/reporter-map.md` |
| 2026-08-10 | CI publishes a job summary with pass/fail counts and a direct link to the Testoria run, rendered by a stdlib script rather than a third-party action — no supply-chain dependency for a table | plan-006, `scripts/ci_summary.py` |
| 2026-08-10 | A disabled reporter is now loud, not silent: stale static data prints a `DISABLED` banner and the CI summary warns that results were not uploaded | plan-006, TD-011 |
| 2026-08-09 | Kubernetes became a real execution surface, not just a documented one: `Dockerfile`, `k8s/` and `scripts/k8s.sh` committed and both Jobs verified green on a local kind cluster | plan-005, resolves TD-007 |
| 2026-08-09 | One manifest set serves local and remote clusters — `imagePullPolicy: IfNotPresent` (the only policy valid both side-loaded and registry-pulled) plus an `IMAGE` override, so the EC2/EKS path is the same commands with two env vars | plan-005, `03-engineering/kubernetes.md` §0 |
| 2026-08-09 | Non-secret run settings (CPU/memory limits, `/dev/shm`, timeouts) live in committed `k8s/config.env` with env-var precedence; credentials stay in `.env` and reach the Pod only as a Secret | plan-005 |
| 2026-08-09 | Containerized UI runs assert the SPA actually mounted and retry the login navigation with a back-off, rather than trusting `goto()` — `net::ERR_NETWORK_CHANGED` in a Pod otherwise fails ~50% of Job runs as a fake selector bug | plan-005, TD-012 |
| 2026-08-09 | Page Objects/Actions model the app's real navigation: creating a project routes to `/projects/{id}`, so `ProjectActions.submit_create_form` returns a `ProjectDetailPage` and `back_to_projects` returns to the list. UI tests use timestamped names so a leaked row can't be mistaken for the one under test | plan-004 |
| 2026-08-09 | Assertions and the reporter follow `api-testoria/docs/06-generated/endpoints.md` as the contract of record: run status `completed` (no `closed`), result status `no_run` (not `skipped`), `/test-runs/{id}/results` parsed as a bare list | plan-004 |
| 2026-08-09 | `StaticData_{SITE}.json` is fully reproducible from `scripts/setup_automation_project.py` + `scripts/seed_test_cases.py`, including `project_default` — an environment reset is recovered by re-running them, not by hand-editing IDs | plan-004, TD-011 |
| 2026-08-09 | Made marker selection authoritative: layer + domain markers on every main-stack test class, `--strict-markers` enabled, CI API job switched from path-based selection to `-m api` | plan-003, resolves TD-003 |
| 2026-08-09 | Documented Kubernetes as a third execution surface (container image + `Job`/`CronJob`), alongside local venv and GitHub Actions; manifests documented, not yet committed | `03-engineering/kubernetes.md`, plan-002 |
| 2026-06-29 | Adopted the numbered `docs/` structure (00-meta → 08-decisions) + 5-phase work cycle, mirrored from the shared repo convention | this docs tree |
| 2026-06-29 | Proposed converging the standalone `tests/e2e/` stack onto `ui_core` + `ApiFacade` (one POM, one fixture set, one reporting path) | `02-architecture/decisions/ADR-003-converge-e2e-onto-ui-core.md` |
| 2026-06-29 | Added GitHub Actions CI: API regression on push/PR, UI+E2E on main/nightly/dispatch; credentials via GitHub Secrets | `.github/workflows/tests.yml` |
| 2026-06-29 | Registered all in-use markers centrally in `pytest.ini` | `06-generated/markers-map.md` |
| (predates log) | Hybrid API + UI framework with an `ApiFacade` over a shared `ApiClient` | `02-architecture/decisions/ADR-001-hybrid-api-ui-framework.md` |
| (predates log) | Singleton Page Object Model with an `@staticmethod` Actions tier | `02-architecture/decisions/ADR-002-singleton-pom-actions.md` |
