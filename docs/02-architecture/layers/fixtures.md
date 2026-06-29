# Layer — Fixtures & environment

> The canonical table is `docs/06-generated/fixtures-map.md`; this file covers the *why* and
> the lifecycle.

## Environment resolution

`tests/conftest.py` calls `load_dotenv()`, then reads `ACTUAL_SITE` (`FEATURE`/`STAGE`,
upper-cased). From the site it derives `{SITE}_LINK`, `{SITE}_API_LINK`, and the admin
credentials, and loads `data/StaticData_{SITE}.json` into a `StaticData` instance.

## Session `setup` (autouse)

Builds the `Users` object (admin + default password), constructs `ApiFacade`, **logs in as
admin** (asserts success), and instantiates `StaticData`. Yields
`(users, link, ff_client, static_data)` to every test; closes the API session on teardown.

## `browser` (function)

Fresh Playwright Chromium per test (headless unless `--no-headless`). On teardown it always
captures a full-page screenshot under `reports/screenshots/<run_id>/`, uploads it to the
Testoria result if one exists, then closes the page/browser.

## `logger` (function)

Per-test file logger writing to `reports/logs/<run_id>/<test_name>_<site>.log`. Unpacked via
`unpack_logger(logger) -> (log, log_info)`.

## `testoria_run` (session, autouse) — the live reporter

Creates a Testoria run, attaches the known automation cases, and (via
`pytest_runtest_logreport`) submits each result in real time; closes the run on teardown.
No-ops silently when the automation project / case map is not configured. Full detail:
`docs/06-generated/reporter-map.md`.

## Scope rationale

`setup` and `testoria_run` are session-scoped (one login + one run per session). `browser` and
`logger` are function-scoped for isolation and per-test artifacts. The standalone E2E suite
(`tests/e2e/conftest.py`) defines its own `browser` (session), `context`/`page`/`admin_page`
(function), and an inline `api_client`.
