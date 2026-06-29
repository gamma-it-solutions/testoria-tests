# Fixtures Map

Manually synced with `tests/conftest.py` (main stack) and `tests/e2e/conftest.py` (standalone
E2E). Update when a shared fixture is added, removed, or its scope changes.

## Main stack — `tests/conftest.py`

| Fixture | Scope | Provides |
|---|---|---|
| `project_root` | session | Repo root `Path` |
| `setup` | session (autouse) | `(users, link, ff_client, static_data)` — loads env, logs in as admin, loads `StaticData_{SITE}.json` |
| `browser` | function | Fresh Playwright Chromium (headless unless `--no-headless`); screenshot + cleanup on teardown |
| `logger` | function | Per-test file logger under `reports/logs/<run_id>/` |
| `testoria_run` | session (autouse) | The Testoria live reporter — creates/attaches/closes the run; results submitted by `pytest_runtest_logreport` |

### Unpacking convention

```python
log, log_info = unpack_logger(logger)
users, link, ff_client, static_data = setup_test_context(setup)
```

`setup_test_context(setup)` returns `setup` unchanged — it exists for readable unpacking.

## Standalone E2E — `tests/e2e/conftest.py`

| Fixture | Scope | Provides |
|---|---|---|
| `browser` | session | Playwright Chromium (headless) |
| `context` | function | Fresh browser context |
| `page` | function | Fresh page with default timeouts |
| `admin_page` | function | A `page` already logged in as admin |
| `api_token` | function | Admin API bearer token |
| `api_client` | function | Inline `requests` client with auth headers |

> The two fixture sets are independent. Converging them is plan-001 / TD-001.
