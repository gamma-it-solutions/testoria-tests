# plan-006 — Fix the CI pipeline and make Testoria results traceable from a run

## Context

- **Type:** bug fix / infra
- **Domain / area:** `.github/workflows/tests.yml`, `tests/conftest.py` (reporter), `docs/06-generated/reporter-map.md`
- **Related docs:** `docs/03-engineering/kubernetes.md` (the third execution surface),
  `docs/06-generated/reporter-map.md`, tech-debt TD-011

## Problem / goal

Two problems, one broken and one invisible.

**1. The browser job is always red.** `ui-e2e-tests` ends with `pytest tests/e2e`, but `tests/e2e`
exists only on `Manual_scenarios_1` — not on `main`. pytest exits **4** (usage error, "file or
directory not found"), which fails the step and therefore the job, on *every* push to main and
*every* nightly schedule, no matter how the UI tests actually did. The `e2e` choice in
`workflow_dispatch` has the same problem.

**2. Where results go is undiscoverable.** The Testoria live reporter already fires from CI — it
needs only `data/StaticData_{SITE}.json` (committed) and the credentials (already secrets), and
neither is gated. So results *are* being uploaded today. But nothing in the workflow says so:
there is no run id, no link, and no way to get from a red build to the Testoria run that recorded
it. Worse, if the static IDs go stale the reporter silently no-ops (TD-011) and CI looks
identically healthy.

Goal: a green-when-green pipeline, and one click from a CI run to its Testoria run.

## Approach

- **Workflow** — remove the E2E step and the `e2e` dispatch option, with a comment pointing at the
  branch that owns that suite. Add `timeout-minutes` so a hung browser can't burn 6h of runner
  time. Fail fast and legibly when a required secret is missing, instead of the current cryptic
  `Login failed for None` from the `setup` fixture.
- **Reporter** — an optional `RUN_LABEL` env var appended to the Testoria run name, so a run is
  traceable to the CI build (or the k8s Job) that produced it. Write the created run id to
  `reports/testoria_run_id.txt` and log it, so any surface can pick it up.
- **Workflow, part 2** — publish a per-job summary to `$GITHUB_STEP_SUMMARY`: pass/fail counts
  parsed from the JUnit XML plus a direct link to the Testoria run. Done with a stdlib Python
  step, deliberately not a third-party action — this repo shouldn't take a supply-chain dependency
  to render a table.

No new markers or fixtures. `RUN_LABEL` is optional everywhere, so local runs are unchanged.

## Tasks

- [x] Remove the `tests/e2e` step and the `e2e` dispatch option
- [x] Add `timeout-minutes` (20 api / 45 ui) and a required-secrets preflight check
- [x] `RUN_LABEL` support + run id written to `reports/testoria_run_id.txt` + logged
- [x] Set `RUN_LABEL` per job in CI; added to both k8s Jobs for the same traceability
- [x] Publish JUnit counts + the Testoria run link to the GitHub step summary
- [x] Verify locally: `RUN_LABEL` lands in the run name and the id file is written
- [x] Update `reporter-map.md`, changelog, tech-debt

## Definition of Done

- [x] The workflow's browser job can pass — no step references a path absent from `main`
- [x] Workflow YAML validates (`yaml.safe_load`); 2 jobs, dispatch options `all|api|ui`
- [x] A local run writes `reports/testoria_run_id.txt` and the run name carries `RUN_LABEL` —
      verified as Testoria run 168, `… [FEATURE] CI #999 api (main)`
- [x] Local `pytest` **37 passed**; k8s **api 33 passed**, **ui 4 passed**; k8s run named
      `… [FEATURE] k8s api` (run 169)
- [x] Docs updated; this plan moved to `completed/`

## Notes / decisions

**The browser job had never been able to pass.** `pytest tests/e2e` exits **4** — a usage error,
not a test failure — so `ui-e2e-tests` went red on every push to main and every nightly run no
matter what the UI tests did. Verified by running it: `ERROR: file or directory not found:
tests/e2e`. The job is now `ui-tests` and runs only what exists on this branch.

**Results were already reaching Testoria — nothing needed enabling.** The reporter has no
CI-specific gate: it needs the committed `StaticData_{SITE}.json` plus credentials, both of which
CI already had. The real gap was traceability and trust: no run id, no link, and a stale-static-data
no-op that looked exactly like success. Both are now visible — `RUN_LABEL` in the run name, the id
in `reports/testoria_run_id.txt`, a link in the job summary, and a `DISABLED` banner plus a summary
warning when nothing was uploaded.

**Summary rendering is stdlib, on purpose.** `dorny/test-reporter` and friends would do this in
three lines of YAML, but a test-automation repo taking a third-party action that reads build output
is a supply-chain dependency for a Markdown table. `scripts/ci_summary.py` uses
`xml.etree` + `$GITHUB_STEP_SUMMARY`, runs with `if: always()` so it reports on failures, and never
fails the build itself — a malformed report is a caught exception, not a red job.

**Missing secrets now fail in the preflight**, with the names listed. Previously the `setup`
fixture surfaced them as `Login failed for None`, which reads like a broken environment rather than
unconfigured CI.

**Not done, deliberately:** one workflow run still produces **two** Testoria runs (api and ui are
separate pytest sessions). Merging them would mean either one job running both layers — losing the
fast-PR-feedback split — or a cross-job run id handoff. Both are real designs; neither is a
side-effect to slip into a CI fix. Noted in `reporter-map.md`, alongside the fact that runs
accumulate (54 in the automation project at time of writing).

**Not done:** a containerized CI job reusing `Dockerfile`/`k8s/` for runner-vs-cluster parity. It's
attractive — same image everywhere — but it trades ~10s of pip install for a multi-minute image
build unless a registry cache is set up, so it deserves its own decision.
