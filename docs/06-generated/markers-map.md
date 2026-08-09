# Markers Map

Manually synced with `pytest.ini`. Update both together whenever a marker is added, removed, or
its meaning changes.

## Layer

| Marker | Meaning |
|---|---|
| `api` | API-only test (no browser) |
| `ui` | UI automation test (requires a browser) — main stack |
| `e2e` | End-to-end journey (browser) — standalone suite under `tests/e2e/` |
| `smoke` | Fast cross-domain sanity subset; run with `-m smoke` |

## Domain

| Marker | Meaning |
|---|---|
| `auth` | Authentication-related tests |
| `projects` | Project-management tests |
| `test_cases` | Test-case-management tests |
| `test_runs` | Test-run-management tests |
| `reports` | Reporting / dashboard tests |
| `users` | User-management tests |

## Priority / execution

| Marker | Meaning |
|---|---|
| `critical` | Critical-path test; must always pass (gating) |
| `slow` | Slow-running test; deselect with `-m "not slow"` |
| `serial` | Must run serially (not in parallel) |
| `parametrize` | Marks parametrized variants (with `@pytest.mark.parametrize`) |

> Note: the standalone E2E suite historically registered `e2e`, `auth`, `projects`, etc. in
> `tests/e2e/conftest.py` via `pytest_configure`; they are now also registered centrally in
> `pytest.ini`.

## Application rules

Every test class in `tests/` carries **one layer marker** (`api` / `ui` / `e2e`) and **one domain
marker**, applied at class level. `pytest.ini` sets `addopts = --strict-markers`, so a marker that
is not registered here and in `pytest.ini` fails collection (exit 2) instead of silently
deselecting tests.

Current coverage of the main stack — 37 tests, all carrying both marker kinds:

| Selection | Tests |
|---|---|
| `-m api` | 33 |
| `-m ui` | 4 |
| `-m auth` | 2 |
| `-m projects` | 7 |
| `-m users` | 9 |
| `-m test_cases` | 8 |
| `-m test_runs` | 6 |
| `-m reports` | 5 |

`critical` and `smoke` are registered but not yet applied — see tech-debt TD-008.
