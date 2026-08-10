# testoria-tests

[![Tests](https://github.com/gamma-it-solutions/testoria-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/gamma-it-solutions/testoria-tests/actions/workflows/tests.yml)

A comprehensive **hybrid API + UI test automation framework** for the Testoria
test-management application, built with **pytest** and **Playwright**. Tests run
against a live, deployed Testoria environment via its REST API and web UI.

> New here? Start with [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) to see how
> the framework fits together, then [`CONTRIBUTING.md`](CONTRIBUTING.md) to add a
> test.

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd testoria-tests
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables**
   - Copy the example environment file:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` and update the configuration values as needed:
     ```
     ACTUAL_SITE=FEATURE or STAGE
     FEATURE_LINK=<your-feature-environment-url>
     FEATURE_API_LINK=<your-api-endpoint>
     FEATURE_ADMIN_USERNAME=<admin-username>
     FEATURE_ADMIN_PASSWORD=<admin-password>
     DEFAULT_PASSWORD=<default-password-for-new-users>
     TESTORIA_API_KEY=<api-key-that-publishes-results>
     ```
   - `TESTORIA_API_KEY` is optional. It publishes results to Testoria and is
     scoped to the automation project and capped at the `tester` role, so unlike
     the admin credentials above a leak cannot reach user management. Mint one in
     the web UI under **Profile → API keys**, or with the CLI:
     ```bash
     testoria auth login
     testoria key create --name testoria-tests-ci --project <automation project id>
     ```
     Leave it blank to skip publishing — see `docs/06-generated/reporter-map.md`.

6. **Install Playwright browsers**
   ```bash
   playwright install
   ```

## Running Tests

```bash
pytest                                  # run everything
pytest -m api                           # API-marked tests only (no browser)
pytest --ignore=tests/e2e -m "not ui"   # all browserless tests (CI api job)
pytest -m ui                            # UI tests, main stack (browser)
pytest tests/e2e -v                     # standalone E2E suite (browser)
pytest -n auto                          # run in parallel (pytest-xdist)
pytest --no-headless                    # visible browser for debugging
pytest tests/projects/test_projects.py  # a single file
```

See `pytest.ini` for additional configuration and the registered markers.

## Project Structure

- `api_core/` - API testing layer (`ApiClient`, `ApiFacade`, domain modules, Builders)
- `ui_core/` - UI testing layer (Page Object Model + Actions)
- `tests/` - Test cases (`<domain>/` packages + standalone `e2e/` suite)
- `data/` - Environment-specific static test data
- `utils/` - Utility/helper functions
- `scripts/` - One-off setup/seeding scripts
- `docs/` - Strategy, design and architecture documentation
- `reports/` - Generated logs, screenshots and JUnit output (git-ignored)

## Documentation

Structured docs live under `docs/`, organized in a numbered taxonomy
(`00-meta` → `08-decisions`). Start with the docs guide:

| Doc | What it covers |
|---|---|
| [docs/00-meta/DOCS_GUIDE.md](docs/00-meta/DOCS_GUIDE.md) | How the documentation tree is organized + what to read first |
| [docs/00-meta/CONTRIBUTING.md](docs/00-meta/CONTRIBUTING.md) | Setup + how to add API / UI / E2E tests |
| [docs/00-meta/AGENTS.md](docs/00-meta/AGENTS.md) | How LLM agents should work in this repo |
| [docs/00-meta/GLOSSARY.md](docs/00-meta/GLOSSARY.md) | Domain + framework term definitions |
| [docs/02-architecture/ARCHITECTURE.md](docs/02-architecture/ARCHITECTURE.md) | Codemap, layer rules, the two test stacks |
| [docs/03-engineering/testing/strategy.md](docs/03-engineering/testing/strategy.md) | Overall testing strategy across layers |
| [docs/03-engineering/testing/e2e-test-design.md](docs/03-engineering/testing/e2e-test-design.md) | E2E scope, design techniques, coverage matrix, gaps, roadmap |
| [docs/04-execution/exec-plans/](docs/04-execution/exec-plans/) | Work execution plans (active / completed / template) |
| [docs/04-execution/tech-debt.md](docs/04-execution/tech-debt.md) | Known issues and deferred improvements |
| [docs/06-generated/markers-map.md](docs/06-generated/markers-map.md) · [fixtures-map.md](docs/06-generated/fixtures-map.md) · [reporter-map.md](docs/06-generated/reporter-map.md) | Synced references |

Earlier flat docs (`docs/TESTING_STRATEGY.md`, `docs/FEATURE_INVENTORY.md`,
`docs/TEST_CASES_E2E_REGRESSION.md`, `docs/TEST_CASE_TEMPLATE.md`) remain for reference and are
cross-linked from the structured tree.

## Continuous Integration

CI runs via GitHub Actions ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)):

- **API regression** on every push and pull request (no browser).
- **UI & E2E** on pushes to `main`, a nightly schedule, and manual dispatch.

Because tests target a live environment, CI reads credentials from **GitHub
Secrets** (`FEATURE_LINK`, `FEATURE_API_LINK`, `FEATURE_ADMIN_USERNAME`,
`FEATURE_ADMIN_PASSWORD`, `DEFAULT_PASSWORD`). Use the Actions tab → *Run
workflow* to run a specific layer on demand.

## License

See LICENSE file for details.
