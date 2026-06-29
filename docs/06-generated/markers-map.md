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

## Priority / execution

| Marker | Meaning |
|---|---|
| `critical` | Critical-path test; must always pass (gating) |
| `slow` | Slow-running test; deselect with `-m "not slow"` |
| `serial` | Must run serially (not in parallel) |
| `parametrize` | Marks parametrized variants (with `@pytest.mark.parametrize`) |

> Note: the standalone E2E suite historically registered `e2e`, `auth`, `projects`, etc. in
> `tests/e2e/conftest.py` via `pytest_configure`; they are now also registered centrally in
> `pytest.ini`. Marker hygiene across the main stack is incomplete — see tech-debt TD-003.
