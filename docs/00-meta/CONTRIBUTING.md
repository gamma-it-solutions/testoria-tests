# CONTRIBUTING — testoria-tests

How to work in the API/UI test suite for the Testoria platform. Read
`docs/02-architecture/ARCHITECTURE.md` first to understand the layers and the
[two test stacks](../02-architecture/ARCHITECTURE.md#7-the-two-test-stacks-important).

---

## Prerequisites

- Python 3.8+ (CI uses 3.12) with a virtualenv
- Playwright browsers installed (`playwright install`)
- Access to a target environment (Feature / Stage) and its credentials

---

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install
cp .env.example .env               # then edit credentials / URLs
```

Verify with a fast, no-browser run:

```bash
pytest --ignore=tests/e2e -m "not ui" -v
```

---

## Environment variables

| Variable | Description |
|----------|-------------|
| `ACTUAL_SITE` | `FEATURE` or `STAGE` — drives all credential and static-data loading |
| `{SITE}_LINK` | Web application URL for the selected site |
| `{SITE}_API_LINK` | API endpoint URL for the selected site |
| `{SITE}_ADMIN_USERNAME` / `{SITE}_ADMIN_PASSWORD` | Admin credentials |
| `DEFAULT_PASSWORD` | Password for newly created test users |

In CI, `.env` is not used — the same variables are injected from GitHub Secrets.

---

## Where does my test go?

| I am testing… | Put it in | Use |
|---|---|---|
| An API endpoint / data rule | `tests/<domain>/` | `setup` fixture → `ApiFacade`, Builders, Data Providers |
| A focused UI interaction | `tests/<domain>/` (a `Test…UI` class) | `browser` fixture → `ui_core` Actions/Pages |
| A full cross-stack user journey | `tests/e2e/` | `admin_page` / `page` / `api_client` from `tests/e2e/conftest.py` |

---

## Branching

- `main` — protected. **Never commit or push directly.** All merges via PR.
- Work branches: descriptive names (e.g. `Manual_scenarios_1`, `fix/<short-description>`).
- Branch off `main` and open a PR. Commits/pushes happen only with explicit approval.

---

## Development workflow

1. Branch off `main`.
2. Make changes following `docs/07-references/llm/coding-standards.txt` and `pom-rules.txt`.
3. Run the affected tests locally (see below).
4. Tick the items in `docs/05-quality/checklists/pr-checklist.md`.
5. Open a PR against `main`.

---

## Adding an API test (main stack)

```python
import pytest
from api_core.Objects.Builder.project_builder import ProjectBuilder
from utils.test_helpers import unpack_logger, setup_test_context

class TestProjectsAPI:
    @pytest.mark.api
    def test_create_project(self, setup, logger):
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        created = ff_client.projects.create_project(
            ProjectBuilder().with_name("API Test Project").build()
        )
        assert created and created.id
        log_info(log, f"Created project id={created.id}")

        ff_client.projects.delete_project(created.id)   # always clean up
```

Rules: build data with **Builders**, **clean up** everything created, log meaningful state.

---

## Adding a UI test (main stack)

Drive the UI through **Actions**, not raw page pokes:

```python
def test_create_project_via_ui(self, setup, browser, logger):
    log, log_info = unpack_logger(logger)
    users, link, ff_client, static_data = setup_test_context(setup)

    dashboard     = BaseActions.login(browser, users.admin_user, link)
    projects_page = BaseActions.navigate_to_projects(dashboard)
    ProjectActions.open_create_modal(projects_page)
    ProjectActions.fill_create_form(projects_page, name="UI Project", description="…")
    ProjectActions.submit_create_form(projects_page)
```

New screen? Add a Page class under `ui_core/Pages/<Feature>/` (inherit `BasePage`, expose
elements via `init_element`) and a matching `Actions` class for multi-step flows. See
`docs/02-architecture/layers/pom.md`.

---

## Adding an E2E journey (standalone stack)

```python
import pytest
from playwright.sync_api import Page
from pages import ProjectsPage      # tests/e2e/pages.py
from datetime import datetime

@pytest.mark.e2e
@pytest.mark.projects
def test_proj_xxx_something(admin_page: Page, api_client):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")   # unique data
    name = f"E2E_Something_{ts}"
    # set up via api_client, verify through admin_page (the UI)
```

Follow `docs/03-engineering/testing/e2e-test-design.md`: self-provisioning data, unique
timestamped names, wait on state (never `sleep`), assert user-observable outcomes.

---

## Running tests

```bash
pytest                                  # everything
pytest -m api                           # API-marked tests only (no browser)
pytest --ignore=tests/e2e -m "not ui"   # all browserless (CI api job)
pytest -m ui                            # UI tests (main stack)
pytest tests/e2e -v                     # standalone E2E suite
pytest -n auto                          # parallel (pytest-xdist)
pytest --no-headless                    # visible browser for debugging
```

---

## Adding new code

- **New API resource group:** add a module under `api_core/Functionality/` and expose it on
  `ApiFacade`. Add an enum under `api_core/Enums/` for any new constants.
- **New Builder / Data Provider:** add under `api_core/Objects/Builder/` or a
  `*_data_provider.py`. Update the `ARCHITECTURE.md` codemap.
- **New Page Object / Action:** locators in `ui_core/Pages/`, interactions in
  `ui_core/Actions/` as `@staticmethod`.

---

## CI

`.github/workflows/tests.yml` runs the **API job** on every push/PR and the **UI/E2E job** on
pushes to `main`, nightly, and manual dispatch. CI reads credentials from GitHub Secrets
(`FEATURE_LINK`, `FEATURE_API_LINK`, `FEATURE_ADMIN_USERNAME`, `FEATURE_ADMIN_PASSWORD`,
`DEFAULT_PASSWORD`) — never commit a real `.env`. Use the Actions tab → *Run workflow* to run
a specific layer on demand.
