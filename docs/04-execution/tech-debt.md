# Tech Debt

Known issues and deferred improvements. Add an item the moment you incur debt; move it to
**Resolved** (don't delete) when fixed.

## Active

> **Scope note (2026-08-09, plan-004):** TD-001, TD-002, TD-004 and TD-005 describe `tests/e2e/`
> and `tests/ci/`, which exist only on the `Manual_scenarios_1` branch — they are not on `main`.
> They stay open (the branch is unmerged), but nothing on `main` is affected.

| ID | Area | Description | Added |
|----|------|-------------|-------|
| TD-015 | ci / reporting | **`automation_test_cases` map is now redundant for the upload path.** `scripts/upload_results.sh` (plan-008) matches results by `automation_id`, which `seed_test_cases.py` already sets to the pytest node ID. The live reporter still uses the node-id→case-id map in `StaticData_{SITE}.json`, so the map remains the thing that rots after an environment reset (TD-011) (TD-010's parametrized-variant half is now resolved — the map carries one entry per variant). Decide whether the reporter should drop its own submit path and defer to the post-session upload, then delete the map. | 2026-08-10 |
| TD-016 | ci / reporting | **The API key is not yet used by the tests' own API client.** `ApiClient` authenticates with `FEATURE_ADMIN_*` for everything, which is correct for the tests themselves (they exercise user and project management) but means the *live reporter* still posts results under admin. Only the post-session upload uses the scoped `tester` key. Giving the reporter its own key-authenticated client would remove admin from the reporting path entirely. | 2026-08-10 |
| TD-001 | ui_core / tests/e2e | **Two divergent UI stacks.** `tests/e2e/pages.py` duplicates `ui_core/Pages`, and `tests/e2e/conftest.py` defines its own browser/auth fixtures + inline `requests` client. Selectors and concepts drift. Converge onto `ui_core` + `ApiFacade` with one fixture set and one reporting path — see ADR-003 and plan-001. | 2026-06-29 |
| TD-002 | tests/e2e | **Fixed sleeps.** The standalone E2E suite uses `page.wait_for_timeout(...)` in several places (e.g. `test_e2e_workflows.py`, `test_authentication.py`). Replace with state waits (`wait_for_load_state`, locator waits, `wait_until_true`). | 2026-06-29 |
| TD-004 | tests/e2e | **No E2E teardown.** E2E journeys rely on unique timestamped names and leak projects into the shared environment. Add an `e2e_project` fixture that deletes created projects via `ApiFacade`. | 2026-06-29 |
| TD-005 | tests/ci | **CI badge endpoint not available.** `tests/ci/test_ci_integration.py::test_access_run_status_badge` is `@pytest.mark.skip` (badge endpoint not yet implemented). Un-skip once the endpoint ships. | 2026-06-29 |
| TD-006 | docs (root) | **Redundant/stale status docs at repo root** — `PROGRESS_SUMMARY.md`, `SESSION_COMPLETION_REPORT.md`, `testoria-uat-test-cases.md` overlap with the structured docs. Decide whether to archive under `docs/` or remove. | 2026-06-29 |
| TD-013 | api_core | **`status_code == 200` checks against 204 endpoints.** `set_run_cases` returned `False` on every successful call for exactly this reason (fixed in plan-007) — the endpoint answers 204. Other methods in `api_core/Functionality/` use the same narrow check; audit them against `endpoints.md` before another one is trusted for control flow. | 2026-08-10 |
| TD-014 | data / ops | **Nothing prunes Testoria automation runs.** The project passed 300 runs during plan-007; every CI build adds two, plus every local and k8s run. Left alone it becomes unusable for reading trends. Decide a retention rule (keep last N per label, or delete older than N days) and automate it. | 2026-08-10 |
| TD-012 | tests/ui (container) | **First in-Pod navigation costs a retry.** `net::ERR_NETWORK_CHANGED` hits the first Chromium in a fresh Pod (see `kubernetes.md` §11). `BaseActions._open_login_page` recovers via a backed-off retry and the Job is reliably green, but the first UI test now spends ~20s failing its mount check before the second attempt succeeds — Job wall-clock went from ~20s to ~43s. Worth revisiting if a cheaper detection (e.g. a `requestfailed` listener that fails fast instead of waiting out the mount timeout) proves reliable. | 2026-08-09 |
| TD-008 | tests (markers) | **`critical` / `smoke` registered but unapplied.** Both are documented in `markers-map.md` and `pytest.ini`, but no test carries either, so `-m smoke` and `-m critical` select nothing. Deciding what gates a build is a product call — agree the critical-path set, then apply and wire into CI. | 2026-08-09 |
| TD-011 | data / env | **Static data is environment-coupled.** Every ID in `StaticData_{SITE}.json` dies when the target DB is reset. The *silent* half is fixed (plan-006: the reporter prints a `DISABLED` banner with the repair command, and the CI summary warns when no run was recorded), but the data still has to be rebuilt by hand and the file is baked into the container image. Remaining work: source it at runtime (ConfigMap / fetch by name) instead of by committed ID. | 2026-08-09 |
| TD-009 | ui_core/Actions | **No-op waits.** `UserActions.search_user` and `ProjectActions.toggle_show_archived` call `wait_until_true(lambda: True, max_wait_time=1)`, which returns on the first poll and awaits nothing — reads as a wait, isn't one. The same pattern was fixed in `ProjectActions.search_project` (plan-003); these two have no callers in `tests/` today, so they were left alone rather than given an unverifiable wait condition. Give each a state wait when a test first needs it. | 2026-08-09 |

## Resolved

| ID | Area | Description | Resolved |
|----|------|-------------|----------|
| TD-010 | tests (reporter) | **Parametrized tests can't be reported.** Resolved by seeding one Testoria case per variant. pytest keeps the `[param]` suffix in the JUnit `name` attribute and in the node id, so `automation_id` matching resolves each variant independently — the CLI upload via `dotted(automation_id)` and the live reporter via the node-id map both work. The alternative (collapsing variants onto one case) was rejected: last-write-wins would let a passing variant mask a failing one. Node ids were cross-checked three ways before seeding — `pytest --collect-only`, the importer's own `dotted()`, and the identifiers CI run #58 reported as unmatched. | 2026-08-10 — plan-008 |
| TD-007 | infra (k8s) | **Kubernetes manifests documented but not materialized.** `kubernetes.md` carried the `Dockerfile`, `.dockerignore` and `k8s/*.yaml` inline; nothing was committed and no image had ever been built or run. `Dockerfile`, `.dockerignore`, `k8s/` and `scripts/k8s.sh` are now committed, the Playwright base image is pinned to `playwright==1.51.0`, and both Jobs have run green on a local kind cluster. | 2026-08-09 — plan-005 |
| TD-003 | tests (markers) | **Inconsistent markers.** No main-stack test carried a layer marker, so `-m api` / `-m ui` selected nothing (exit 5) and CI selected the API layer by path. Layer + domain markers now applied to all 9 test classes; `users` registered; `--strict-markers` enabled; CI API job switched to `-m api`. | 2026-08-09 — plan-003 |

---

Format: keep IDs stable and sequential (`TD-001`, `TD-002`, …). Link to the plan or PR that
introduced or resolved the item where possible.
