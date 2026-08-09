# plan-003 — Marker hygiene + replace non-asserting assertions

## Context

- **Type:** bug fix
- **Domain / area:** `tests/**`, `pytest.ini`, `ui_core/Pages/Projects`, `ui_core/Actions`
- **Related docs:** tech-debt `TD-003` (inconsistent markers),
  `docs/05-quality/RELIABILITY.md` (forbidden flake-masks),
  `docs/06-generated/markers-map.md`, `.github/workflows/tests.yml`

## Problem / goal

No test in the main stack carries a layer marker, so `pytest -m api` and `pytest -m ui` both
select nothing and exit 5 — the CI "UI (main suite)" step fails on every run, and the API step
falls back to `-m "not ui"`, which sweeps the four browser tests into the browserless job.

Separately, three assertions cannot fail: one wraps a call that never raises, and two are
tautologies (`X is None or X.id == id`, `count() > 0 or True`). They report green regardless of
product behaviour, which `RELIABILITY.md` explicitly forbids.

## Approach

Apply a layer marker (`api` / `ui`) and a domain marker to every test class in `tests/`, at class
level, so selection is authoritative. `users` is not currently registered in `pytest.ini` — add
it alongside the existing domain markers and mirror it into `markers-map.md`. With markers
complete, enable `--strict-markers` so an unregistered marker fails collection instead of
silently deselecting (the second half of TD-003).

Rewrite the three assertions to assert the behaviour each test name claims:

- invalid-credential login → assert `login()` returns `False` (`ApiFacade.login` catches and
  returns a bool; it never raises, so `pytest.raises` could only ever fail).
- delete project → assert the project is absent from `list_projects()`. This holds whether the
  backend hard-deletes or soft-deletes, since `list_projects` defaults to
  `include_archived=False`. Asserting on `get_project()` would be wrong under soft-delete.
- create project via UI → assert the new project is visible in the UI list before cleaning it up
  via API. The current test deletes the project *before* looking for it.

That last assertion needs a real wait: `ProjectActions.search_project` calls
`wait_until_true(lambda: True, ...)`, which returns on the first poll and awaits nothing. Give it
a state wait on the searched-for card, with the locator in `ProjectsPage` per POM rules.

Out of scope, logged as debt instead: the identical no-op wait in `UserActions.search_user`
(no test depends on it today).

## Tasks

- [x] Register the `users` domain marker in `pytest.ini`
- [x] Enable `--strict-markers` in `pytest.ini`
- [x] Apply layer + domain markers to all 9 test classes in `tests/`
- [x] Fix `test_login_with_invalid_credentials_fails` to assert the returned bool
- [x] Fix `test_delete_project_removes_it_from_list` to assert absence from the project list
- [x] Fix `test_create_project_via_ui` to assert UI visibility before API cleanup
- [x] Add `ProjectsPage.project_card_by_name()` locator + real wait in
      `ProjectActions.search_project`
- [x] Update affected docs (markers-map / tech-debt / changelog)

## Definition of Done

- [ ] **Affected tests pass locally — NOT VERIFIED.** No working credentials were available for
      the FEATURE environment at the time of this change (the `.env` values on hand are rejected
      with HTTP 401), so the suite could not be executed. Selection, collection and
      `--strict-markers` enforcement were verified; assertion behaviour was not. Run
      `pytest -m api -v` against FEATURE once credentials are restored and tick this.
- [x] Coding standards met (`docs/07-references/llm/coding-standards.txt`)
- [x] Waits use `wait_until_true` / state waits; no fixed `sleep`
- [x] Data built via Builders/Data Providers; created data cleaned up
- [x] Correct markers applied
- [x] `docs/05-quality/checklists/pr-checklist.md` reviewed
- [x] Docs updated; this plan moved to `completed/`

## Notes / decisions

- **Verified:** `-m api` → 33, `-m ui` → 4 (37 total, every test carrying both a layer and a
  domain marker, checked programmatically); both exit 0 where they previously exited 5. An
  unregistered marker now fails collection with exit 2.
- **Not verified:** actual test outcomes — see Definition of Done.
- `critical` / `smoke` markers deliberately not applied. Both change what gates a build, which is
  a product-owner call rather than a mechanical fix; layer + domain markers are what CI needs.
  Logged as TD-008.
- `--strict-markers` is what stops this class of bug recurring: without it, a typo'd or
  unregistered marker silently deselects tests and the suite reports green having run nothing.
- CI's API job moved from `--ignore=tests/e2e -m "not ui"` to `-m api`. The old form worked only
  because the E2E suite is absent from this branch; once it lands, `-m "not ui"` would have swept
  E2E tests into the browserless job.
- **CI is not fully green after this change.** The `Run standalone E2E suite` step still calls
  `pytest tests/e2e`, which exits 4 on this branch because the directory does not exist. That
  belongs to TD-001 / plan-001, not here.
- The same no-op wait fixed in `ProjectActions.search_project` also exists in
  `UserActions.search_user`; left alone as no test depends on it, logged as TD-009.
