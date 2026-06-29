# GLOSSARY — Domain & Framework Terms

Canonical definitions for concepts used across this test suite. Domain terms describe the
**Testoria** platform under test; framework terms describe this repo's test machinery.

---

## System-under-test domain

**Testoria**
The test-management web application under test (app at `testoria.gammait.net`, API at
`api.testoria.gammait.net`). This suite both *tests* Testoria and *reports its own results
back into* Testoria (see **Testoria live reporter**).

**Project**
Top-level container in Testoria. Owns test suites, test cases, and test runs. Created via
`ff_client.projects` + `ProjectBuilder`.

**Test Suite**
A grouping of test cases under a project. May nest via `parent_suite_id`. Built with
`TestSuiteBuilder`; created via `ff_client.projects.create_suite(project_id, suite)`.

**Test Case**
A single specification of something to verify, belonging to a suite. Carries title,
steps, priority, type, status, tags. Managed via `ff_client.test_cases` + `TestCaseBuilder`.

**Test Run**
An execution instance that bundles selected test cases and collects results. Managed via
`ff_client.test_runs` + `TestRunBuilder`. A run is created, populated with cases, has results
submitted, then closed.

**Test Result**
The outcome (`passed` / `failed` / `skipped`) recorded for a test case within a run, with an
optional comment and attachments. Modeled by `TestResult`; submitted via
`ff_client.test_runs.submit_result(run_id, result)`.

**Milestone**
A scheduling/planning marker within a project. Managed via `ff_client.milestones` +
`MilestoneBuilder`.

**Report**
Dashboard metrics / analytics surfaced by Testoria (pass rate, trends, exports). Managed via
`ff_client.reports`.

**User / Role**
A Testoria account. Roles come from `api_core/Enums/roles.py` (`UserRole.ADMIN`,
`UserRole.TESTER`, …). The `setup` fixture exposes `users.admin_user`; additional users are
created via `ff_client.users` + `UserBuilder` using `users.default_password`.

---

## Test-framework terms

**ACTUAL_SITE**
The `.env` variable selecting the target environment: `FEATURE` or `STAGE`. Drives which
`{SITE}_LINK`, `{SITE}_API_LINK`, `{SITE}_ADMIN_*` credentials and `StaticData_{SITE}.json`
load.

**StaticData**
Pre-created, environment-specific IDs **shared across runs**, loaded from
`data/StaticData_{SITE}.json` (default project/suite, automation project, and the
node-id→case-id map). Accessed via the `StaticData` class; can persist updates back to disk.
Never assume a StaticData ID is ephemeral.

**ApiFacade / `ff_client`**
The injected API client wrapping all resource groups (`ff_client.users`, `.projects`,
`.test_cases`, `.test_runs`, `.reports`, `.milestones`, `.auth`). `ff_client.login(user)`
authenticates the underlying `ApiClient`, which auto-refreshes the token on a `401`.

**ApiClient**
The low-level `requests`-based HTTP client. Owns the session, OAuth2 password-grant auth,
token refresh, and the `send_*` verbs. TLS verification is disabled for internal test certs.

**Builder**
A data factory returning a domain object with Faker defaults and fluent `with_*` overrides
(e.g. `ProjectBuilder().with_name("X").build()`). See `api_core/Objects/Builder/`.

**Data Provider**
Orchestrates multi-step API flows that compose builders + client calls
(e.g. `TestRunDataProvider.create_full_run(...)` builds project → suite → cases → run).

**Page Object**
A `ui_core/Pages/` class holding locators, resolved via `init_element(selector)`. Created from
a Playwright `Browser`; backed by the singleton `BasePage`.

**Action**
A `ui_core/Actions/` class of `@staticmethod` methods that perform UI interactions and own
navigation/load waits. Tests call Actions; Actions return the next Page Object.

**Element**
A thin wrapper around a Playwright locator exposing click/fill/visibility/text with built-in
waits (`ui_core/Pages/Element.py`).

**`wait_until_true`**
The permitted wait primitive (`utils/test_helpers.py`). `time.sleep()` and
`page.wait_for_timeout()` are discouraged — wait on a condition/state instead.

**`log_info`**
Helper paired with `unpack_logger` that writes a message to the per-test file log; on failures
the captured log is also attached to the Testoria result comment.

---

## Reporting terms

**Testoria live reporter**
The session fixture (`testoria_run`) + `pytest_runtest_logreport` hook in `tests/conftest.py`
that creates a Testoria run, attaches the known automation cases, and submits each test's
result (and failure screenshot) in real time. No-ops silently if the automation project / case
map is not configured. See `docs/06-generated/reporter-map.md`.

**automation_test_cases (case map)**
The `StaticData` mapping of pytest **node IDs** → Testoria **test-case IDs**, used by the live
reporter to attach results to the right case.

---

## Marker vocabulary (summary)

Layer: `api` · `ui` · `e2e` · `smoke`. Domain: `auth` · `projects` · `test_cases` ·
`test_runs` · `reports`. Priority/execution: `critical` · `slow` · `serial` · `parametrize`.
Full list: `docs/06-generated/markers-map.md`.
