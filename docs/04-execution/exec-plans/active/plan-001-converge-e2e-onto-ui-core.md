# plan-001 — Converge the standalone E2E stack onto `ui_core` + `ApiFacade`

## Context

- **Type:** improvement (infra / refactor)
- **Domain / area:** `tests/e2e/`, `ui_core/`, `tests/conftest.py`, `api_core` (`ApiFacade`)
- **Related docs:** `docs/02-architecture/decisions/ADR-003-converge-e2e-onto-ui-core.md`,
  `docs/02-architecture/ARCHITECTURE.md` §7, tech-debt TD-001/TD-002/TD-004,
  `docs/03-engineering/testing/e2e-test-design.md` §9 (convergence roadmap)

## Problem / goal

The repo has two divergent UI stacks: the main stack (`ui_core/` + `ApiFacade` + the Testoria
live reporter) and the standalone E2E stack (`tests/e2e/pages.py` + its own fixtures + inline
`requests` client). They duplicate selectors and concepts, and E2E results are **not** reported
into Testoria. Goal: one POM, one fixture set, one reporting path.

## Approach

Incrementally migrate `tests/e2e/` onto the main stack without breaking existing journeys.

### Layers touched

- **ui_core** — ensure Pages/Actions cover the screens the E2E journeys need (Login, Dashboard,
  Projects, ProjectDetail, TestCases, TestRuns, Reports). Add any missing Actions.
- **tests/conftest.py** — add an `admin_browser` (logged-in) helper and an `e2e_project`
  fixture that provisions and **tears down** a per-test project via `ApiFacade` (closes TD-004).
- **tests/e2e** — rewrite journeys to use `ui_core` Actions + `ApiFacade`; replace
  `wait_for_timeout` with state waits (closes TD-002); retire `tests/e2e/pages.py` and the
  inline `APIClient` once no test imports them.
- **reporter** — register the migrated E2E node IDs in `StaticData_{SITE}.automation_test_cases`
  so results flow into Testoria.

## Tasks

- [ ] Inventory E2E journeys vs available `ui_core` Pages/Actions; list gaps
- [ ] Add missing Pages/Actions in `ui_core/`
- [ ] Add `e2e_project` provision+teardown fixture to `tests/conftest.py`
- [ ] Migrate `test_authentication.py` journeys onto `ui_core` Actions
- [ ] Migrate `test_projects.py` and `test_e2e_workflows.py`
- [ ] Replace all `wait_for_timeout` with state waits (TD-002)
- [ ] Retire `tests/e2e/pages.py` + inline `APIClient`
- [ ] Add migrated E2E node IDs to the automation case map
- [ ] Apply layer/domain markers consistently (supports TD-003)
- [ ] Update affected docs (fixtures-map / e2e-test-design / changelog / tech-debt)

## Definition of Done

- [ ] `pytest tests/e2e -v` passes against `ACTUAL_SITE=FEATURE`
- [ ] No `wait_for_timeout` / `time.sleep` remain in `tests/e2e/`
- [ ] E2E projects are torn down (no leaked `E2E_*` projects after a run)
- [ ] E2E results appear in the Testoria automation run
- [ ] `docs/05-quality/checklists/pr-checklist.md` reviewed
- [ ] Docs updated; TD-001/TD-002/TD-004 moved to Resolved; this plan moved to `completed/`

## Notes / decisions

- If "logged-in browser" wiring becomes the standard for all UI tests, promote it to an ADR.
- Migrate one journey end-to-end first as a reference before doing the rest.
