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
   node ID in the case map, maps the outcome to `passed` / `failed` / `skipped`, builds a
   comment (captured log + traceback on failure), and submits it via
   `ff_client.test_runs.submit_result(run_id, result)`. The returned `result_id` is cached.
4. **On teardown of `browser`** — a full-page screenshot is captured and, if a `result_id`
   exists for the test, uploaded as an attachment.
5. **Session end** — `testoria_run` closes the run.

## Configuration (`StaticData_{SITE}.json`)

| Key | Used for |
|---|---|
| `project_automation.id` | The Testoria project the run is created in |
| `automation_test_cases` | `{ "<pytest node id>": <testoria case id>, ... }` |

## Adding a test to the reporter

Add the test's pytest **node ID** → Testoria **case ID** to `automation_test_cases` in
`StaticData_{SITE}.json`. Tests not in the map run normally but are not reported.

## Related

`docs/02-architecture/layers/fixtures.md` (fixture lifecycle),
`docs/02-architecture/layers/data.md` (StaticData).
