# AGENTS — How to work in this repo

Instructions for LLM agents (Claude, Copilot, etc.) operating in the `testoria-tests`
API/UI test suite. The root `CLAUDE.md` is authoritative; this file is the orientation
map. When the two disagree, `CLAUDE.md` wins.

---

## Read these first

Before doing anything, load and internalize:

1. `CLAUDE.md` (repo root) — single source of truth for architecture and coding standards
2. `docs/02-architecture/ARCHITECTURE.md` — codemap and layer rules
3. `docs/07-references/llm/coding-standards.txt` — Python/pytest hard rules
4. `docs/07-references/llm/pom-rules.txt` — Page Object Model hard rules

---

## Orientation: "where is X?"

| Question | Where to look |
|----------|--------------|
| What does this suite cover? | `docs/01-product/index.md` |
| Where is the code for test domain X? | `tests/<domain>/` and `ARCHITECTURE.md` codemap |
| What API resource groups exist? | `api_core/Functionality/` (one file per group) |
| What builders / data providers exist? | `api_core/Objects/Builder/`, `api_core/*_data_provider.py` |
| What page objects / actions exist? | `ui_core/Pages/`, `ui_core/Actions/` |
| What markers exist? | `docs/06-generated/markers-map.md` or `pytest.ini` |
| What fixtures exist? | `docs/06-generated/fixtures-map.md` or `tests/conftest.py` |
| What enums exist? | `api_core/Enums/` (`roles`, `test_status`) |
| How are results reported back to Testoria? | `docs/06-generated/reporter-map.md` |
| Known tech debt / flaky tests? | `docs/04-execution/tech-debt.md`, `docs/05-quality/RELIABILITY.md` |

---

## How to navigate the codebase

```
api_core/   → ApiClient, ApiFacade, Functionality/ (resource groups), Builders, Data Providers, Enums
ui_core/    → Playwright POM: Pages/ (locators) + Actions/ (interactions, @staticmethod)
tests/      → Test cases, one subdirectory per domain; tests/e2e/ is the standalone E2E suite
utils/      → path_utils, test_helpers (wait_until_true, unpack_logger, setup_test_context)
data/       → StaticData.py + StaticData_{ENV}.json (env-specific IDs + node-id→case-id map)
scripts/    → One-off setup/seeding scripts
```

Start from a test in `tests/<domain>/` to see how Actions/Builders/DataProviders compose.

---

## The two test stacks (read before touching UI code)

This repo has **two UI implementations** (see `ARCHITECTURE.md` §7):

1. **Main stack** — `ui_core/` (singleton `BasePage`, `Element`, `Actions`) + `tests/<domain>/`,
   wired by the root `tests/conftest.py` (with the Testoria live reporter).
2. **Standalone E2E stack** — `tests/e2e/` (its own `pages.py` + `conftest.py`).

Know which one you are editing. New full user-journeys go in `tests/e2e/`; API regression
and focused UI checks go in `tests/<domain>/`. Convergence is tracked in
`docs/04-execution/exec-plans/active/`.

---

## Work cycle

All work follows the five-phase cycle defined in `CLAUDE.md` → "Standard work cycle". Short:

1. **Orient** — check `docs/04-execution/exec-plans/active/` and `docs/04-execution/tech-debt.md`
2. **Plan** — read relevant docs, create plan in `docs/04-execution/exec-plans/active/plan-NNN-description.md` (NNN = next number after the highest plan across both `active/` and `completed/`)
3. **Execute** — implement, tick plan checkboxes as tasks complete
4. **Quality check** — run the relevant tests + `docs/05-quality/checklists/pr-checklist.md`
5. **Update docs** — markers-map, fixtures-map, feature doc, changelog, tech-debt; move plan to `completed/`

---

## Adding a new test (checklist)

1. Pick/confirm the domain directory under `tests/<domain>/` (or `tests/e2e/` for a journey).
2. Start API/UI tests with the two boilerplate lines (see `ARCHITECTURE.md`).
3. Build data through **Builders** and **Data Providers** — never hand-assemble payloads inline.
4. Drive the API through `ff_client.<group>` and the UI through `ui_core/Actions` only.
5. Apply the correct markers (`docs/06-generated/markers-map.md`).
6. Clean up everything the test creates (delete via `ff_client`, or use a teardown fixture).
7. If a new domain, create `docs/01-product/features/<domain>.md`.

---

## What NOT to do

- Do not use `time.sleep()` or `page.wait_for_timeout()` — only `wait_until_true`.
- Do not put locators in tests or Actions — locators live in Page Objects.
- Do not hand-assemble request payloads inline — use Builders/Data Providers.
- Do not leave created data behind — clean up, or rely on unique timestamped names for E2E.
- Do not swallow exceptions silently (`except: pass`) outside the reporter's best-effort hooks.
- Do not commit or push without explicit user approval; never push directly to `main`.

---

## Running the suite

```bash
pytest tests/path/to/test_file.py::test_function_name   # single test
pytest --ignore=tests/e2e -m "not ui"                   # all browserless (API regression)
pytest -m ui                                            # UI tests (main stack)
pytest tests/e2e -v                                     # standalone E2E suite
pytest -n auto                                          # parallel (pytest-xdist)
```

Set `ACTUAL_SITE` in `.env` (`FEATURE` or `STAGE`) before running.

---

## Key invariants (never break these)

1. Tests build data via **Builders/Data Providers**; UI runs through **Actions**.
2. API/UI tests start with `unpack_logger` + `setup_test_context` boilerplate.
3. Waits use `wait_until_true` exclusively.
4. `ff_client.login(user)` before switching users mid-test.
5. Tests clean up the data they create.
6. `StaticData` IDs are shared across runs — never assume they are ephemeral.
