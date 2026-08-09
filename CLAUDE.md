# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Documentation system

Structured docs live under `docs/` (numbered `00-meta` → `08-decisions`). Map: `docs/00-meta/DOCS_GUIDE.md`.

**Agents read first:** `docs/00-meta/AGENTS.md` → `docs/07-references/llm/coding-standards.txt` + `pom-rules.txt` → `docs/02-architecture/ARCHITECTURE.md`.

Quick orientation:

| Need | Doc |
|---|---|
| Codemap + layer rules | `docs/02-architecture/ARCHITECTURE.md` |
| Domain/framework terms | `docs/00-meta/GLOSSARY.md` |
| Markers | `docs/06-generated/markers-map.md` |
| Fixtures | `docs/06-generated/fixtures-map.md` |
| Testoria live reporter | `docs/06-generated/reporter-map.md` |
| Patterns (builders, data providers, waits) | `docs/03-engineering/patterns/` |
| E2E test design | `docs/03-engineering/testing/e2e-test-design.md` |
| Container / Kubernetes execution | `docs/03-engineering/kubernetes.md` |
| Tech debt / flaky tests | `docs/04-execution/tech-debt.md`, `docs/05-quality/RELIABILITY.md` |

The detailed architecture and command sections below remain authoritative; the `docs/` tree expands and cross-links them.

## Standard work cycle

Every piece of work — new test, fix, or refactor — follows five phases.

**Phase 1 — Orient.** Check `docs/04-execution/exec-plans/active/` (in-progress plans) and `docs/04-execution/tech-debt.md` (relevant open items).

**Phase 2 — Plan.** Read the relevant `ARCHITECTURE.md`, `GLOSSARY.md`, pattern docs, and existing feature doc. Copy `docs/04-execution/exec-plans/templates/plan-template.md` to `docs/04-execution/exec-plans/active/plan-NNN-description.md`, where `NNN` is the next sequential number after the highest existing plan across **both** `active/` and `completed/`. Fill every section.

**Phase 3 — Execute.** Implement, following `docs/07-references/llm/pom-rules.txt` and `coding-standards.txt`. Tick plan checkboxes as tasks complete.

**Phase 4 — Quality check.** Run the affected tests; review `docs/05-quality/checklists/pr-checklist.md`.

**Phase 5 — Update docs.** Sync `markers-map.md` / `fixtures-map.md` if those changed; create/update the `docs/01-product/features/<domain>.md`; update the `ARCHITECTURE.md` codemap for any new Builder/Provider/Action/Page; add an ADR + `docs/08-decisions/changelog.md` entry for architectural decisions; log/resolve tech debt; then move the plan from `active/` to `completed/`.

## Architecture Overview

**testoria-tests** is a hybrid test automation framework combining API and UI testing for the Testoria application. It uses pytest with Playwright for browser automation.

### Core Components

**API Testing Layer (`api_core/`):**
- `ApiFacade`: Centralized API client providing access to all API operations (users, projects, test runs, reports)
- Structured around Functionality modules (auth, users, projects, test_cases, test_runs, reports)
- Data Providers: Specific classes handling API interactions for each domain (UserDataProvider, ProjectDataProvider, TestRunDataProvider)
- ApiClient: Low-level HTTP client handling authentication and requests

**UI Testing Layer (`ui_core/`):**
- Page Object Model pattern: BasePage is the root, with feature-specific pages in subdirectories (Dashboard, Projects, Reports, TestCases, TestRuns, Users)
- Element wrapper class for Playwright interactions
- Singleton pattern: BasePage maintains a single browser context/page instance across test execution
- Actions classes paired with Pages: ProjectActions, TestRunActions, UserActions for complex multi-step UI interactions

**Test Organization (`tests/`):**
- Organized by feature domain: auth, projects, test_runs, users, reports
- Each subdirectory contains test cases for that domain
- conftest.py provides session-wide and function-level fixtures

**Test Data & Utilities:**
- `data/StaticData.py`: Environment-specific static test data
- `utils/`: Helper functions (path utilities, test helpers)

### Fixture Scope & Initialization

The test framework uses a session-scoped setup fixture that:
1. Loads environment configuration (ACTUAL_SITE, URLs, credentials)
2. Creates a Users object with admin and default password credentials
3. Initializes ApiFacade and authenticates as admin
4. Initializes StaticData with environment-specific values
5. Provides these to all tests via dependency injection

Function-scoped fixtures provide:
- `browser`: Fresh Playwright browser instance per test with auto-cleanup and failure screenshots
- `logger`: Test-specific logging to `reports/logs/{timestamp}/`

## Common Commands

```bash
# Install dependencies
pip install -r requirements.txt
playwright install

# Run all tests
pytest

# Run API tests only (no browser required)
pytest -m api

# Run UI tests only (requires browser)
pytest -m ui

# Run smoke tests (fast sanity checks)
pytest -m smoke

# Run serial-only tests (tests marked as requiring serial execution)
pytest -m serial

# Run tests in a specific directory
pytest tests/users/

# Run a single test file
pytest tests/users/test_user_creation.py

# Run a single test function
pytest tests/users/test_user_creation.py::test_create_user

# Run with verbose output
pytest -v

# Run with visible browser (non-headless for debugging)
pytest --no-headless

# Run with verbose output and visible browser
pytest -v --no-headless

# Run tests in parallel (requires pytest-xdist)
pytest -n auto

# Run a specific marker combination
pytest -m "api and not serial"
```

## Development Guidelines

### Adding New Tests

1. **For API tests**: Create test file in appropriate `tests/{domain}/` subdirectory
   - Use `setup` fixture to access ApiFacade and Users
   - Call ApiFacade methods (e.g., `ff_client.users.create_user()`)
   - Mark with `@pytest.mark.api`

2. **For UI tests**: Create test file in `tests/{domain}/`
   - Use `browser` fixture for Playwright browser
   - Use appropriate Page classes from `ui_core/Pages/`
   - Use Actions classes for multi-step workflows
   - Mark with `@pytest.mark.ui`
   - Example: `ProjectActions(browser, link).create_project_workflow()`

### Creating New Pages

1. Create new Page class in `ui_core/Pages/{Feature}/` inheriting from BasePage
2. Define page selectors/locators as class attributes or properties
3. Implement methods for page interactions
4. Optionally create corresponding Actions class for complex workflows

### Configuration

Environment variables are read from `.env` file:
- `ACTUAL_SITE`: Environment to test (FEATURE or STAGE)
- `{SITE}_LINK`: Web application URL
- `{SITE}_API_LINK`: API endpoint URL
- `{SITE}_ADMIN_USERNAME`, `{SITE}_ADMIN_PASSWORD`: Admin credentials
- `DEFAULT_PASSWORD`: Default password for newly created test users

Test configuration is in `pytest.ini`:
- 300-second timeout per test
- CLI logging at INFO level
- Pytest paths and Python path settings
- Test markers defined for categorizing tests

### Testing Patterns

**Parametrized Tests**: Use `@pytest.mark.parametrize` for testing multiple variations

**Serial Tests**: Mark tests with `@pytest.mark.serial` if they:
- Must run in specific order
- Rely on shared state
- Create/clean up resources that can't be parallelized

**API-Only Tests**: Mark with `@pytest.mark.api` - no browser needed, faster execution

### Reporting

- **Failure Screenshots**: Automatically saved to `reports/screenshots/{timestamp}/` when tests fail
- **Logs**: Per-test logs saved to `reports/logs/{timestamp}/{test_name}.log`
- **Test Reports**: HTML reports generated in `reports/` directory
