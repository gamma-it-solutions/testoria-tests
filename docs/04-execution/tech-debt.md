# Tech Debt

Known issues and deferred improvements. Add an item the moment you incur debt; move it to
**Resolved** (don't delete) when fixed.

## Active

| ID | Area | Description | Added |
|----|------|-------------|-------|
| TD-001 | ui_core / tests/e2e | **Two divergent UI stacks.** `tests/e2e/pages.py` duplicates `ui_core/Pages`, and `tests/e2e/conftest.py` defines its own browser/auth fixtures + inline `requests` client. Selectors and concepts drift. Converge onto `ui_core` + `ApiFacade` with one fixture set and one reporting path — see ADR-003 and plan-001. | 2026-06-29 |
| TD-002 | tests/e2e | **Fixed sleeps.** The standalone E2E suite uses `page.wait_for_timeout(...)` in several places (e.g. `test_e2e_workflows.py`, `test_authentication.py`). Replace with state waits (`wait_for_load_state`, locator waits, `wait_until_true`). | 2026-06-29 |
| TD-003 | tests (markers) | **Inconsistent markers.** Several API tests carry no `api` marker, so `-m api` is not authoritative; CI selects the API layer by path (`--ignore=tests/e2e -m "not ui"`). Apply layer markers everywhere, then enable `--strict-markers`. | 2026-06-29 |
| TD-004 | tests/e2e | **No E2E teardown.** E2E journeys rely on unique timestamped names and leak projects into the shared environment. Add an `e2e_project` fixture that deletes created projects via `ApiFacade`. | 2026-06-29 |
| TD-005 | tests/ci | **CI badge endpoint not available.** `tests/ci/test_ci_integration.py::test_access_run_status_badge` is `@pytest.mark.skip` (badge endpoint not yet implemented). Un-skip once the endpoint ships. | 2026-06-29 |
| TD-006 | docs (root) | **Redundant/stale status docs at repo root** — `PROGRESS_SUMMARY.md`, `SESSION_COMPLETION_REPORT.md`, `testoria-uat-test-cases.md` overlap with the structured docs. Decide whether to archive under `docs/` or remove. | 2026-06-29 |

## Resolved

| ID | Area | Description | Resolved |
|----|------|-------------|----------|
| _none yet_ | | | |

---

Format: keep IDs stable and sequential (`TD-001`, `TD-002`, …). Link to the plan or PR that
introduced or resolved the item where possible.
