# ARCHITECTURE — Testoria API/UI Test Suite

The authoritative codemap and layer rules. Read this before changing anything. The root
`CLAUDE.md` holds the same rules in condensed form; this file is the detailed map.

---

## What this repo is

A **hybrid API + UI test-automation suite** for the **Testoria** test-management platform,
built with **pytest** and **Playwright**. There is no application code here — the "system
under test" is a separately deployed platform; this repo only exercises it against live
environments (Feature, Stage) via a `requests`-based API client and Playwright UI automation.

A distinctive trait: the suite **dogfoods Testoria** — it reports its own pass/fail results
back into Testoria via the live reporter (see `docs/06-generated/reporter-map.md`).

---

## Layer overview

```
api_core/   — API client, resource groups (Functionality/), builders, data providers, enums
ui_core/    — Playwright page objects (Pages/) and action helpers (Actions/)
tests/      — Test cases, one subdirectory per domain
utils/      — path_utils, test_helpers (wait_until_true, unpack_logger, setup_test_context)
data/       — StaticData.py + StaticData_{SITE}.json (env IDs + node-id→case-id map)
scripts/    — Setup/seeding scripts + k8s.sh (run the suite in a Pod)
k8s/         — kind cluster config, PVC, and the API/UI Jobs
reports/    — Test output (logs, screenshots, junit) — git-ignored
```

Three execution surfaces, same suite: a local venv (`pytest`), GitHub Actions
(`.github/workflows/tests.yml`), and a container in a Kubernetes Pod
(`Dockerfile` + `k8s/`, driven by `scripts/k8s.sh` — see
`docs/03-engineering/kubernetes.md`).

Data flow for a UI test: `test → Action → Page Object (locators) → Element (Playwright) → browser`
Data flow for an API test: `test → ff_client.<group> → ApiClient (requests) → backend`

---

## Codemap

### `api_core/`

| Path | Holds |
|---|---|
| `api_core/api_client.py` | `ApiClient` — `requests` session, OAuth2 password-grant auth, 401 auto-refresh, `send_get/post/put/patch/delete` |
| `api_core/api_facade.py` | `ApiFacade` (injected as `ff_client`) — wraps all resource groups; `login(user)` |
| `api_core/Functionality/` | One module per resource group: `auth`, `users`, `projects`, `test_cases`, `test_runs`, `reports`, `milestones` |
| `api_core/Objects/General/` | Domain models — `project` (Project, TestSuite), `user` (AuthUser, …), `test_case`, `test_run` (TestRun, TestResult), `milestone` |
| `api_core/Objects/Builder/` | Data factories — `ProjectBuilder`, `TestSuiteBuilder`, `UserBuilder`, `TestCaseBuilder`, `TestRunBuilder`, `MilestoneBuilder` |
| `api_core/*_data_provider.py` | Multi-step orchestration — `ProjectDataProvider`, `TestRunDataProvider`, `UserDataProvider` |
| `api_core/Enums/` | `roles` (`UserRole`), `test_status` (`ResultStatus`) |

`ApiClient` auto-retries on `401` by replaying the last auth call — call `ff_client.login(user)`
before switching users mid-test.

### `ui_core/`

| Path | Holds |
|---|---|
| `ui_core/Pages/BasePage.py` | Singleton `browser`/`context`/`page`; `init_element(selector)`, `navigate_to_url`, `wait_for_url` |
| `ui_core/Pages/Element.py` | `Element` — locator wrapper (click/fill/visibility/text) with built-in waits |
| `ui_core/Pages/LoginPage.py`, `<Feature>/` | Page Objects: `DashboardPage`, `ProjectsPage` + `ProjectDetailPage`, `TestCasesPage`, `TestRunsPage`, `ReportsPage`, `UsersPage` |
| `ui_core/Actions/` | Action classes (`@staticmethod`): `BaseActions`, `ProjectActions`, `TestRunActions`, `UserActions` |

`BasePage` holds a singleton `browser`/`context`/`page`. Navigation chains: an Action performs
an interaction and returns the next Page Object (e.g. `BaseActions.login()` → `DashboardPage`).

### `tests/`

One subdirectory per domain: `auth`, `projects`, `test_cases`, `test_runs`, `users`,
`reports`. Root `tests/conftest.py` provides the session/function fixtures and the Testoria
live reporter.

The `milestones` / `ci` domains and the standalone `e2e/` journey suite (its own `conftest.py`
+ `pages.py`) live on the `Manual_scenarios_1` branch and are **not** on `main` — plan-001 and
tech-debt TD-001/TD-002/TD-004/TD-005 describe that branch.

### `utils/` & `data/`

`utils/test_helpers.py` (`wait_until_true`, `unpack_logger`, `setup_test_context`),
`utils/path_utils.py`. `data/StaticData.py` loads `data/StaticData_{SITE}.json` (default
project/suite IDs, automation project, node-id→case-id map).

---

## "Where is the thing that does X?"

| I need to… | Look here |
|---|---|
| Create a project / suite / case / run via API | `ff_client.projects` / `.test_cases` / `.test_runs`; build with the matching `*Builder` |
| Orchestrate a multi-step setup flow | the relevant `*DataProvider` (e.g. `TestRunDataProvider.create_full_run`) |
| Drive a UI screen | the matching `ui_core/Actions/*Actions` class |
| Add/inspect a locator | the matching `ui_core/Pages/.../*Page` class |
| Wait for a condition | `wait_until_true` from `utils/test_helpers.py` |
| Read an environment ID | `static_data` (from `setup`) |
| Report a result into Testoria | handled automatically by the live reporter (`tests/conftest.py`) |

---

## Standard test boilerplate

Every API/UI test (main stack) starts with these two lines:

```python
log, log_info = unpack_logger(logger)
users, link, ff_client, static_data = setup_test_context(setup)
```

`setup_test_context` is a passthrough (returns `setup` unchanged) for readable unpacking.
`log_info(log, msg)` writes to the per-test file log; on failure the captured log is attached
to the Testoria result comment.

---

## Invariants (never break these)

1. **POM separation** — locators live in Page Objects; UI interactions + navigation waits live
   in Actions; tests call Actions and assert via element visibility/text. (Softer in the
   standalone `tests/e2e/` stack — see §7.)
2. **Waits** — `wait_until_true` for conditions; avoid `time.sleep` / `wait_for_timeout`.
3. **Data via factories** — build domain objects with Builders/Data Providers, not inline dicts.
4. **Auth** — `ff_client.login(user)` before switching users mid-test.
5. **Cleanup** — delete data the test creates; E2E journeys use unique timestamped names.
6. **StaticData is shared** — never assume a StaticData ID is ephemeral.

---

## Locator priority (best → last resort)

1. `data-testid` attributes — verify the exact value in the real DOM, never guess.
2. Unique `id` attributes.
3. CSS class selectors.
4. Role-based selectors (`[role='dialog']`, `[role='option']`).
5. Text-based selectors.

**Scope a selector to its view root when the markup is shared.** Several views reuse
`.page-header h1`, so an unscoped `.page-header h1` on the Projects *detail* page also matches
the Projects *list* heading. A wait built on it returns instantly against the page you are
navigating away from — it looks like a passing wait and yields the wrong text. Prefer
`.project-detail-view .page-header h1`.

**Wait on the element you are about to read, and pick one that proves the state you need.**
On the project detail view "Back to Projects" renders unconditionally while the `<h1>` sits
behind `v-if="currentProject"`, so waiting on the button returns a page whose title is still
empty. That race is invisible locally and reproducible on a CI runner (plan-006).

---

## Fixture scopes (summary)

`setup` (session, autouse) · `browser` (function) · `logger` (function) ·
`testoria_run` (session, autouse — the live reporter). Full descriptions:
`docs/06-generated/fixtures-map.md`. The standalone E2E suite defines its own `browser`,
`context`, `page`, `admin_page`, `api_token`, `api_client` in `tests/e2e/conftest.py`.

---

## 7. The two test stacks (important)

The repository contains **two independent UI implementations**.

| | Main stack | Standalone E2E stack |
|---|---|---|
| Location | `ui_core/` + `tests/<domain>/` | `tests/e2e/` |
| Page objects | `ui_core/Pages/**` (singleton `BasePage`, `Element`, `Actions`) | `tests/e2e/pages.py` (self-contained) |
| Fixtures | root `tests/conftest.py` (`setup`, `browser`, `logger`, live reporter) | `tests/e2e/conftest.py` (`browser`, `context`, `page`, `admin_page`, `api_client`) |
| API access | `ApiFacade` | inline `requests` `APIClient` helper |
| Result reporting | reports into Testoria | none |

These stacks duplicate selectors and concepts and have drifted apart — a known piece of tech
debt (`docs/04-execution/tech-debt.md`). The target end state (one POM, one fixture set, one
reporting path) is captured in `ADR-003` and the convergence plan under
`docs/04-execution/exec-plans/active/`. Until then: full journeys go in `tests/e2e/`; API
regression and focused UI checks go in `tests/<domain>/`.

---

## Test selection model

Every main-stack test class carries a **layer** marker (`api` / `ui`) and a **domain** marker, and
`pytest.ini` runs with `--strict-markers`, so marker selection is authoritative — an unregistered
marker fails collection rather than silently deselecting tests (see `.github/workflows/tests.yml`):

| Layer | Selection | Browser? |
|---|---|---|
| API regression | `pytest -m api` | no |
| UI (main stack) | `pytest -m ui` | yes |
| Standalone E2E | `pytest tests/e2e` | yes |

The standalone E2E suite is still selected by path; it will move to `-m e2e` when it converges
onto `ui_core` (ADR-003, plan-001). Marker coverage per selection is tabulated in
`docs/06-generated/markers-map.md`.
