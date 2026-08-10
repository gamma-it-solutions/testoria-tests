# plan-007 — Make the Testoria reporter's numbers mean something

## Context

- **Type:** bug fix
- **Domain / area:** `tests/conftest.py` (`testoria_run`, `pytest_runtest_logreport`),
  `api_core/Functionality/test_runs.py`
- **Related docs:** `docs/06-generated/reporter-map.md`, tech-debt TD-010/TD-011,
  plan-006 (which surfaced all three of these)

## Problem / goal

Three defects found while auditing what the first real CI runs actually published.

**1. Every run reports a misleading pass rate.** `testoria_run` attaches *all* mapped cases to
every run, but a session only runs one layer. So `-m api` reports 23/27 (`pass_rate 0.852`) and
`-m ui` reports 3/27 (`pass_rate 0.111`) — permanently, by construction. In Testoria both read as
runs where most cases never executed. The dashboard, the per-project stats and the Reports KPI all
derive from `pass_rate`, so this poisons every aggregate that includes an automation run.

**2. Results are dropped silently.** In CI #52's UI run, `test_create_user_via_ui_modal` passed but
never reported — 3 results for 4 tests. `submit_result` returns `None` on any non-2xx without
raising, and `pytest_runtest_logreport` wraps the call in `except Exception: pass`. A transient
error loses a result and nothing anywhere says so.

**3. Failing runs are never closed.** Runs 240 and 188 (both failing CI UI runs) are still
`status=active`; every passing run reached `completed`. `close_run` returns a bool that the fixture
discards, so a failed close is invisible. A locally-forced failing session *did* close correctly, so
the trigger is not simply "the session failed" — which is exactly why the missing error reporting
matters: there is currently no evidence to diagnose from.

Goal: a run whose case set matches what actually ran, and a reporter that never loses a result
without saying so.

## Approach

- **Scope the case set to the session.** Capture the post-deselection node IDs in
  `pytest_collection_modifyitems(trylast=True)` — `trylast` so it runs after `-m` filtering has
  mutated `items` — and attach only the mapped subset. `-m ui` then produces a 4-case run whose
  pass rate is a real number. If nothing collected is mapped, skip creating a run at all rather
  than opening an empty one.
- **Make failures visible, then survive them.** One retry on result submission, and a
  `[testoria-reporter]` warning naming the test whenever a submission is finally dropped. Same for
  the close: retry, then verify by re-reading the run's status and warn if it isn't `completed`.
- **Session-end summary** — submitted / dropped counts and the final run status, so a CI log says
  in one line whether reporting was complete.

`submit_result`'s `None`-on-failure contract stays (call sites already treat it as optional); the
fix is that the caller now reacts to it instead of ignoring it.

## Tasks

- [x] Capture collected node IDs; attach only the mapped subset to the run
- [x] Skip run creation when no collected test is mapped
- [x] Retry + warn on dropped result submissions
- [x] Retry + verify + warn on run close
- [x] Session-end reporting summary line
- [x] Verify: `-m api` and `-m ui` produce runs whose totals equal the tests that ran
- [x] Fix `set_run_cases` status check *(unplanned — surfaced by the new error reporting)*
- [x] Update `reporter-map.md`, changelog, tech-debt

## Definition of Done

- [x] A `-m ui` run shows `total == 4` (run 276) and `-m api` shows `total == 23` (run 282)
- [x] `pass_rate` on an all-green run is `1.0` — was `0.111` for ui, `0.852` for api
- [x] A forced submission failure warns by name and is counted (run 280: `3 uploaded, 1 dropped`,
      `pass_rate 0.75`)
- [x] Local `pytest` 37 passed · `-m api` 33 · `-m ui` 4 · k8s api 33 · k8s ui 4
- [x] Docs updated; this plan moved to `completed/`

## Notes / decisions

**`trylast=True` is load-bearing.** `-m` deselection happens inside another implementation of
`pytest_collection_modifyitems` that mutates `items` in place. Registering ours normally is a
coin-flip on hook order; `trylast` is what makes the captured set the *selected* one rather than
everything collected. Without it a `-m ui` run would still attach all 27 cases.

**A latent bug fell out of fix 3.** The moment the fixture started checking `set_run_cases`'s
return value, it reported `failed to attach 4 cases` on a call that had plainly worked — the
endpoint answers **204** and the client only accepted **200**, so it had returned `False` on every
successful call since it was written. Nothing had ever looked. Worth noting as a pattern: the
client has several `status_code == 200` checks against endpoints documented as 204.

**Printing was the wrong channel.** The first version of the diagnostics used `print`, and none of
it appeared on a green run — pytest captures fixture stdout and replays it only when something
fails, which is precisely backwards for "did my results upload?". Switched to `logging` (pytest.ini
already sets `log_cli=true`), with the `[testoria-reporter]` prefix inside the message because the
configured `log_format` prints only asctime and message.

**Retry vs. drop, measured.** The first fault-injection probe failed a single submission and the
run still finished `4 uploaded, 0 dropped` — the retry absorbed it, which is the desired behaviour
but proves nothing about reporting. Failing *every* attempt for one case produced the warning and
the `1 dropped` count. Both paths are now exercised.

**Problem 3 is mitigated, not explained.** Runs 240 and 188 remain the only evidence that failing
CI runs can be left `active`, and a locally-forced failing session closed correctly every time.
The close is now retried and verified, so a recurrence will announce itself with
`WARNING run N did not reach 'completed'` instead of being discovered days later by inspection.
If that line never appears, the original cause was transient.

**Not done:** run retention. The automation project passed 300 runs during this work (my
verification added ~15). Nothing prunes them, and every CI build adds two.
