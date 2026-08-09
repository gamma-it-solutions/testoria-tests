# plan-004 — Re-sync the suite with the api-testoria / web-testoria contracts

## Context

- **Type:** bug fix
- **Domain / area:** `tests/projects`, `ui_core/Pages/Projects`, `ui_core/Actions/ProjectActions`,
  `api_core/Functionality/test_runs.py`, `tests/conftest.py`, `data/StaticData_FEATURE.json`
- **Related docs:** `../../../../api-testoria/docs/06-generated/endpoints.md`,
  `../../../../web-testoria/docs/06-generated/routes-map.md`,
  `docs/02-architecture/ARCHITECTURE.md`, `docs/06-generated/reporter-map.md`, tech-debt TD-009

## Problem / goal

`pytest -m ui` is red on FEATURE: `TestProjectsUI::test_create_project_via_ui` times out waiting
for the Projects search box. The app is not broken — `ProjectListView.handleCreateProject` ends
with `router.push('/projects/{id}')`, so submitting the create dialog now leaves the list view for
the project detail view. The page object still assumes the test stays on `/projects`.

Three further drifts surfaced while diagnosing it:

1. `ProjectDetailPage` locators (`Add Test Case` / `View Test Cases`) match nothing on the live
   detail view, whose action bar is `Back to Projects | Test Cases | New Test Suite | New Test Run |
   Edit | Delete`.
2. The FEATURE database has been reset. Every id in `StaticData_FEATURE.json` is a 404
   (`project_automation.id=148`, cases `188–228`), so the Testoria live reporter silently
   no-ops — `testoria_run` bails out and every result is dropped.
3. Two assertions contradict `endpoints.md`: run status is `planned|active|completed|aborted`
   (no `closed`), and result status is `passed|failed|blocked|no_run` (`skipped` is a
   compat shim being removed). `TestRuns.list_results` also parses the bare
   `TestResultResponse[]` list as if it were a paginated envelope.

Goal: `pytest -m api` and `pytest -m ui` both green against FEATURE, with results flowing into
Testoria again.

## Approach

- **Pages** — refresh `ProjectsPage` / `ProjectDetailPage` against the live DOM, preferring the
  `data-testid` hooks the frontend already ships (`project-detail-edit-btn`,
  `project-detail-delete-btn`). Add a `project_title` heading element so the detail view can be
  asserted on.
- **Actions** — `ProjectActions.submit_create_form` waits for the `/projects/{id}` redirect that
  the app actually performs; add `back_to_projects` to return to the list view.
- **Test** — `test_create_project_via_ui` gets a timestamped name (the fixed `"UI Test Project"`
  collided with leaked rows from earlier red runs and `next()` could match a stale one), asserts
  the detail view, then goes back and asserts the row is searchable in the list.
- **api_core** — align `close_run` / `list_results` with `endpoints.md`.
- **conftest** — reporter submits `no_run` instead of the deprecated `skipped`.
- **Static data** — re-run `scripts/setup_automation_project.py` + `scripts/seed_test_cases.py`
  to repopulate `StaticData_FEATURE.json`; delete the projects leaked by earlier red runs.

No new markers, enums, or fixtures.

## Tasks

- [x] Refresh `ProjectsPage` / `ProjectDetailPage` locators against the live UI
- [x] Model the post-create redirect in `ProjectActions`; add `back_to_projects`
- [x] Rewrite `test_create_project_via_ui` (unique name, detail assertion, list assertion)
- [x] Align `close_run` status assertion and `TestRuns.list_results` with `endpoints.md`
- [x] Reporter submits `no_run` for skipped tests
- [x] Regenerate `StaticData_FEATURE.json`; remove leaked projects
- [x] Update affected docs (tech-debt / changelog / reporter-map / ARCHITECTURE codemap)

## Definition of Done

- [x] `pytest -m api` and `pytest -m ui` pass locally on `ACTUAL_SITE=FEATURE`
      (`pytest` → **37 passed in 47.52s**, of which 4 UI in a real Chromium)
- [x] Coding standards met (`docs/07-references/llm/coding-standards.txt`)
- [x] Waits use `wait_until_true` / state waits; no fixed `sleep`
- [x] Data built via Builders/Data Providers; created data cleaned up
- [x] Correct markers applied (unchanged — no new tests)
- [x] `docs/05-quality/checklists/pr-checklist.md` reviewed
- [x] Docs updated; this plan moved to `completed/`

## Notes / decisions

- **The failure was navigation, not a selector rename.** `input[placeholder="Search projects..."]`
  is still in `ProjectListView.vue` — the test had simply left the page. Confirmed by driving a
  headless Chromium through the flow and dumping the DOM at each step before changing any code.
- **`ProjectDetailPage` was stale in the same direction.** Its `Add Test Case` / `View Test Cases`
  locators match nothing; the live action bar is `Back to Projects | Test Cases | New Test Suite |
  New Test Run | Edit | Delete`. `open_first_project` waited on one of the dead locators, so it
  would have failed the moment a test used it. Now anchored on `back_to_projects_btn` and the
  frontend's own `data-testid` hooks.
- **Seed layout corrected while regenerating.** All four UI cases previously sat under the `users`
  suite; each now sits in its domain suite (`projects` / `test_runs` / `reports` / `users`), and
  the six `TestUsersAPI` tests — which had no cases at all — were added. 22 → 27 mapped cases.
- **Parametrized tests were left unmapped**, following the existing convention. Collapsing
  `test_x[a]` and `test_x[b]` onto one case would let a passing variant overwrite a failing one.
  Raised as TD-010 rather than papered over.
- **Environment reset was the root cause of the silent reporter.** Recorded as TD-011: the
  reporter should warn or fail when `project_automation.id` doesn't resolve, instead of no-opping.
- **Docs drift found in passing:** the `ARCHITECTURE.md` codemap listed `milestones`, `ci`, `e2e/`,
  `MilestoneActions` and a Milestones page as if they were on `main`; they exist only on
  `Manual_scenarios_1`. Codemap corrected and a scope note added above the tech-debt table.
- **Leaked data removed:** three projects left behind by earlier red runs (two `UI Test Project`,
  one from this session's DOM probe) were deleted via the API.
