# Testoria Live-Reporter Map

How this suite reports its own results back into Testoria. Synced with `tests/conftest.py`
(`testoria_run`, `pytest_runtest_logreport`) and `data/StaticData_{SITE}.json`.

## Flow

1. **Session start** — `testoria_run` reads `static_data.project_automation` (the target
   project) and `static_data.automation_test_cases` (the node-id→case-id map). If either is
   missing the reporter no-ops, but it now says so loudly on stdout
   (`[testoria-reporter] DISABLED …`) with the command to rebuild the static data — silence used
   to look identical to success.
2. It creates a Testoria run (`TestRunBuilder().with_name(...).with_environment(site)`) and
   attaches all mapped case IDs via `set_run_cases`. The run id and URL are printed
   (`[testoria-reporter] run <id> — <url>`) **and** written to
   `reports/testoria_run_id.txt`, which is what `scripts/ci_summary.py` links from the CI job
   summary.
3. **Per test** — `pytest_runtest_logreport` fires on the `call` phase, looks up the test's
   node ID in the case map, maps the outcome to `passed` / `failed` / `no_run`, builds a
   comment (captured log + traceback on failure), and submits it via
   `ff_client.test_runs.submit_result(run_id, result)`. The returned `result_id` is cached.
   (`no_run`, not `skipped`: the API's result statuses are `passed|failed|blocked|no_run`
   and `skipped` is a compat shim it normalises away.)
4. **On teardown of `browser`** — a full-page screenshot is captured and, if a `result_id`
   exists for the test, uploaded as an attachment.
5. **Session end** — `testoria_run` closes the run.

## Where results end up

The reporter is **not** CI-specific — it fires from any pytest session that has credentials and a
valid `StaticData_{SITE}.json`. A laptop run, a GitHub Actions job and a Kubernetes Job all upload
identically; only the run *name* differs.

| Surface | What you get |
|---|---|
| Testoria | One run per pytest session, results posted live, failure screenshots attached |
| CI job summary | Pass/fail table + a direct link to the Testoria run (`scripts/ci_summary.py`) |
| CI artifacts | `reports/` — JUnit XML, per-test logs, screenshots |
| k8s PVC | The same `reports/`, retrieved with `./scripts/k8s.sh reports` |

**One session = one run.** The two CI jobs (api, ui) are separate pytest sessions, so one workflow
run produces **two** Testoria runs. Worth knowing before adding scheduled runs — they accumulate.

### `RUN_LABEL` — tying a run back to its origin

Optional env var appended to the run name. Unset locally (name unchanged); set by CI and by the
k8s Jobs:

| Origin | Resulting run name |
|---|---|
| Laptop | `Automation Run 2026-08-10 07:41 [FEATURE]` |
| GitHub Actions | `Automation Run 2026-08-10 10:48 [FEATURE] CI #999 api (main)` |
| k8s Job | `Automation Run 2026-08-10 07:49 [FEATURE] k8s api` |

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
