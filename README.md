# testoria-tests

Test automation suite for the [Testoria](https://testoria.gammait.net) platform. Covers both REST API and browser-based UI flows from a single pytest project.

## Stack

- **pytest 8.3** with `pytest-xdist` (parallel), `pytest-timeout`, `pytest-rerunfailures`
- **Playwright 1.51** for UI automation (Chromium by default)
- **requests 2.32** for the API layer
- **python-dotenv** for environment configuration, **Faker** for data generation, **openpyxl** for spreadsheet fixtures

## Project layout

```
testoria-tests/
├── api_core/          # API client, facade, builders, data providers
│   ├── api_client.py      # HTTP client with token refresh
│   ├── api_facade.py      # ApiFacade — unified entry point
│   ├── Functionality/     # auth, users, projects, test_cases, test_runs, reports
│   ├── Objects/Builder/   # Project/User/TestCase/TestRun builders
│   └── Objects/General/   # Domain models
├── ui_core/           # Page Object Model
│   ├── Pages/             # BasePage, Element, LoginPage, Dashboard, ...
│   └── Actions/           # Reusable user-flow actions
├── tests/             # Test cases grouped by domain
│   ├── conftest.py        # setup, browser, logger fixtures
│   ├── auth/  projects/  reports/  test_cases/  test_runs/  users/
├── utils/             # test_helpers.py, path_utils.py
├── data/              # Static per-environment JSON (e.g. StaticData_FEATURE.json)
├── reports/           # logs/{run_id}/, screenshots/{run_id}/
├── pytest.ini
└── requirements.txt
```

## Setup

```bash
git clone <repo-url>
cd testoria-tests

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium

cp _env.example .env
# edit .env with your credentials
```

## Configuration

Environment variables are loaded from `.env`. See `_env.example`:

| Variable | Purpose |
|----------|---------|
| `ACTUAL_SITE` | Active environment: `FEATURE` or `STAGE` |
| `FEATURE_LINK` | UI base URL |
| `FEATURE_API_LINK` | API base URL |
| `FEATURE_ADMIN_USERNAME` / `FEATURE_ADMIN_PASSWORD` | Admin credentials used by the `setup` fixture |
| `DEFAULT_PASSWORD` | Password assigned to users created during tests |

## Running tests

```bash
pytest                            # all tests, headless
pytest tests/auth                 # only the auth suite
pytest -m api                     # API-only (no browser)
pytest -m ui --no-headless        # UI tests with a visible browser
pytest -k "login"                 # filter by test name
pytest -n auto                    # parallel via pytest-xdist
pytest --reruns 2                 # retry flaky failures
```

### Markers

Defined in `pytest.ini`:

- `smoke` — fast sanity checks
- `api` — API-only tests (no browser)
- `ui` — UI automation tests (require browser)
- `serial` — must not run in parallel- ]ыукшфд] — ьгые тще кгт шт зфкфддуд

- `parametrize` — parametrized variants

### Custom CLI options

- `--no-headless` — launch Chromium with a visible window (useful for debugging)

## Fixtures

Defined in `tests/conftest.py`:

| Fixture | Scope | What it provides |
|---------|-------|------------------|
| `setup` | session | Admin login, `ApiFacade` instance, environment link, loaded `StaticData` |
| `browser` | function | Playwright Chromium context; auto-screenshots failures to `reports/screenshots/{run_id}/` |
| `logger` | function | Per-test file logger writing to `reports/logs/{run_id}/{test_name}_{site}.log` |
| `project_root` | session | Absolute project path |

Common pattern in tests:

```python
def test_login_with_valid_credentials_returns_token(self, setup, logger):
    log, log_info = unpack_logger(logger)
    users, link, ff_client, static_data = setup_test_context(setup)

    me = ff_client.auth.me()
    assert me["username"] == users.admin_user.username
```

## Architecture

### API layer — Facade + Builders

`ApiFacade` exposes one attribute per resource (`auth`, `users`, `projects`, `test_cases`, `test_runs`, `reports`), each backed by a functional module. Underneath, `ApiClient` handles HTTP, session reuse, and automatic refresh on `401`. Builders (`ProjectBuilder`, `UserBuilder`, ...) construct request payloads with sensible defaults.

### UI layer — Page Object Model

`BasePage` owns the Playwright `context`/`page`. `Element` wraps a Playwright locator with waiters and high-level actions. Page classes (`LoginPage`, `Dashboard`, `ProjectsPage`, ...) declare elements via `self.init_element(selector)` and expose user-facing methods. Reusable multi-step flows live in `ui_core/Actions/`.

### Data

`data/StaticData_<ENV>.json` holds pre-created IDs and resources per environment, loaded once per session by `StaticData` and exposed through the `setup` fixture.

### Reports

Every run gets its own `run_id` directory under `reports/logs/` and `reports/screenshots/`. Failures during UI tests automatically capture a screenshot before teardown.

## License

MIT — see [LICENSE](LICENSE).
