# Testoria Live-Reporter Map

How this suite reports its own results back into Testoria. Synced with `tests/conftest.py`
(`testoria_run`, `pytest_runtest_logreport`) and `data/StaticData_{SITE}.json`.

## Flow

1. **Session start** — `testoria_run` reads `static_data.project_automation` (the target
   project) and `static_data.automation_test_cases` (the node-id→case-id map). If either is
   missing, the reporter **no-ops** and the session proceeds normally.
2. It creates a Testoria run (`TestRunBuilder().with_name(...).with_environment(site)`) and
   attaches all mapped case IDs via `set_run_cases`.
3. **Per test** — `pytest_runtest_logreport` fires on the `call` phase, looks up the test's
   node ID in the case map, maps the outcome to `passed` / `failed` / `no_run`, builds a
   comment (captured log + traceback on failure), and submits it via
   `ff_client.test_runs.submit_result(run_id, result)`. The returned `result_id` is cached.
   (`no_run`, not `skipped`: the API's result statuses are `passed|failed|blocked|no_run`
   and `skipped` is a compat shim it normalises away.)
4. **On teardown of `browser`** — a full-page screenshot is captured and, if a `result_id`
   exists for the test, uploaded as an attachment.
5. **Session end** — `testoria_run` closes the run.

## Configuration (`StaticData_{SITE}.json`)

| Key | Used for |
|---|---|
| `project_automation.id` | The Testoria project the run is created in |
| `project_automation.suites` | `{ "<domain key>": <suite id> }` — where `seed_test_cases.py` files each case |
| `automation_test_cases` | `{ "<pytest node id>": <testoria case id>, ... }` |
| `project_default` | Standing project/suite for tests that need pre-existing data (`.project_id`, `.project_name`, `.suite_id`) |

## Adding a test to the reporter

Define the case in `scripts/seed_test_cases.py` under the matching suite key and run
`python -m scripts.seed_test_cases` — it creates the case in Testoria and writes the
**node ID → case ID** entry into `automation_test_cases` in `StaticData_{SITE}.json`
(re-runs are idempotent; existing node IDs are skipped). Tests not in the map run normally
but are not reported.

**Parametrized tests are not reportable.** Their node IDs carry a `[param]` suffix
(`...::test_create_user_all_roles[UserRole.TESTER]`) that no single case ID can represent, so
the lookup misses and the result is dropped — see tech-debt TD-010. Currently unmapped for
this reason: `test_create_user_all_roles`, `test_submit_result_statuses`,
`test_create_test_case_all_priorities`.

## Rebuilding after an environment reset

Every ID in `StaticData_{SITE}.json` is environment-specific. If the target database is reset,
`project_automation.id` 404s, `testoria_run` no-ops and **all results are silently dropped**.
Rebuild with:

```bash
python -m scripts.setup_automation_project   # project + suites + project_default
python -m scripts.seed_test_cases            # cases + node-id map
```

## Related

`docs/02-architecture/layers/fixtures.md` (fixture lifecycle),
`docs/02-architecture/layers/data.md` (StaticData).
