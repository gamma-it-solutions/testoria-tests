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
   attaches **only the cases for the tests this session selected** — captured post-deselection
   by `pytest_collection_modifyitems(trylast=True)`. The run id and URL are logged
   (`[testoria-reporter] run <id> — <url>`) **and** written to
   `reports/testoria_run_id.txt`, which is what `scripts/ci_summary.py` links from the CI job
   summary. If nothing selected is mapped, no run is created at all.

   *Scoping matters for more than tidiness.* Attaching the full map made `-m api` report 23/27
   and `-m ui` 3/27 permanently — and `pass_rate` feeds the project dashboard, `/projects/stats`
   and the Reports KPI, so every aggregate containing an automation run was skewed. A green
   layer run now reports `1.0`.
3. **Per test** — `pytest_runtest_logreport` fires on the `call` phase, looks up the test's
   node ID in the case map, maps the outcome to `passed` / `failed` / `no_run`, builds a
   comment (captured log + traceback on failure), and submits it via
   `ff_client.test_runs.submit_result(run_id, result)`. The returned `result_id` is cached.
   (`no_run`, not `skipped`: the API's result statuses are `passed|failed|blocked|no_run`
   and `skipped` is a compat shim it normalises away.)
4. **On teardown of `browser`** — a full-page screenshot is captured and, if a `result_id`
   exists for the test, uploaded as an attachment.
5. **Session end** — `testoria_run` closes the run, **reads it back** to confirm it reached
   `completed`, and logs a one-line summary:

   ```
   [testoria-reporter] run 276 finished — status=completed, 4 result(s) uploaded, 0 dropped
   ```

## Failures are reported, never swallowed

A result submission is retried once; if it still fails the test is named and counted:

```
[testoria-reporter] WARNING dropped result for test_reports_page_loads_with_export_buttons (case 61) — API returned no result object
[testoria-reporter] WARNING 1 result(s) were NOT uploaded: test_reports_page_loads_with_export_buttons
```

This matters because `submit_result` returns `None` on any non-2xx instead of raising, and the
old handler wrapped it in `except Exception: pass`. A transient error lost a result with nothing
recording the loss — CI #52 uploaded 3 results for 4 passing tests and looked perfectly healthy.
The close is likewise retried and verified rather than assumed.

Diagnostics are **logged**, not printed: pytest captures fixture stdout and replays it only on
failure, so a `print` is invisible on exactly the green runs where "did my results upload?" is
the question. `pytest.ini` sets `log_cli=true`, so the logger reaches the terminal.

## The CLI backstop (api-testoria plan 050)

The live reporter publishes **during** the session, so a submit dropped after a
non-2xx is logged but the result is gone — `CI #52` uploaded 3 results for 4
passing tests. `scripts/upload_results.sh` recovers exactly that: pytest still
writes every result to the JUnit XML at session end, so re-uploading fills the
gaps, using the `testoria` CLI and a scoped API key (`TESTORIA_API_KEY`).

**What it does not cover.** A hard-killed session — job timeout,
`activeDeadlineSeconds`, OOM, a cancelled workflow — writes **no XML at all**,
because pytest emits it in `sessionfinish`. Verified: SIGKILL mid-run leaves no
file. There the *live reporter* is the one that helps, because it has already
posted the tests that ran. The two mechanisms cover opposite failures; neither
replaces the other.
It runs **after** pytest in CI (`if: always()`) and in the k8s Jobs (chained in
`command:`, preserving pytest's exit code).

It uploads into the run the reporter already opened, read from
`reports/testoria_run_id.txt` — one run per session, not two. That overlap is
safe: results upsert on `(run, case)` and an unchanged resubmit writes no history
row. If the reporter was disabled (stale `StaticData` — TD-011) it creates a run
from `project_automation.id` instead, so results survive the exact failure the
reporter warns about.

**It never fails its caller.** A reporting problem must not turn a green suite
red or a red suite into an infrastructure error; everything is logged and the
script exits 0. Without `TESTORIA_API_KEY` it prints how to mint one and skips.

Matching is by `automation_id`, which `scripts/seed_test_cases.py` already sets to
the pytest node ID — so the backstop needs no `automation_test_cases` map. That
map is still what the *live reporter* uses; retiring it is a separate decision.

## Where results end up

The reporter is **not** CI-specific — it fires from any pytest session that has credentials and a
valid `StaticData_{SITE}.json`. A laptop run, a GitHub Actions job and a Kubernetes Job all upload
identically; only the run *name* differs.

| Surface | What you get |
|---|---|
| Testoria | One run per pytest session, results posted live, failure screenshots attached; the CLI backstop re-uploads the same run from the JUnit XML after the session ends |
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

**Parametrized tests get one case per variant** (plan-008, closing TD-010). The node ID's
`[param]` suffix is part of the map key and of `automation_id`, so
`...::test_create_user_all_roles[UserRole.TESTER]` and `[UserRole.ADMIN]` report
independently. Collapsing them onto a single case was rejected: last-write-wins would let a
passing variant mask a failing one. Add a new variant the same way as any other test — list
it in `scripts/seed_test_cases.py` and re-run the seeder.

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
