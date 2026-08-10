# plan-008 — Publish results with a scoped API key

## Context

- **Type:** infra
- **Domain / area:** CI/CD, k8s, scripts, reporting
- **Related docs:** `docs/06-generated/reporter-map.md`, api-testoria plan 050
  (`docs/01-product/features/011-cli.md`), tech-debt TD-011

## Problem / goal

The live reporter publishes results **during** the pytest session, using the
admin credentials the suite already holds. A submit dropped after a non-2xx is
logged, but the result is gone (`CI #52` uploaded 3 results for 4 passing
tests) — invisible in a green build.

**Correction (2026-08-10):** this plan originally also claimed the backstop
rescues a session killed mid-run (timeout / OOM / cancellation). It does not.
pytest writes the JUnit XML in `sessionfinish`, so a SIGKILL leaves no file to
upload — verified directly. The live reporter is what covers that case, having
already posted the tests that ran. The two mechanisms cover opposite failures. Publish the JUnit XML pytest writes
regardless, after the session, using the new `testoria` CLI and an API key that
is scoped to the automation project and capped at the `tester` role.

## Approach

`scripts/upload_results.sh` — one POSIX-sh entry point shared by CI and the k8s
Jobs so the two cannot drift.

- **Uploads into the reporter's existing run**, read from
  `reports/testoria_run_id.txt`, instead of creating a second one. Safe to
  overlap: results upsert on `(run, case)` and an unchanged resubmit writes no
  history row.
- **Falls back to creating a run** from `project_automation.id` when the reporter
  was disabled — the stale-`StaticData` case in TD-011, where results are
  currently lost silently.
- **Never fails its caller.** Always exits 0. A reporting problem must not turn a
  green suite red, nor a red suite into an infrastructure error.
- Matching is by `automation_id`, which `scripts/seed_test_cases.py` already sets
  to the pytest node ID — no `automation_test_cases` map needed for this path.

Wiring:

| Surface | How |
|---|---|
| GitHub Actions | A step after "Run tests" with `if: always()` in both jobs |
| k8s Jobs | Chained in `command:` after pytest, `exit $rc` preserving the suite's verdict |
| Image / local | `testoria-cli` added to `requirements.txt` (installed from git; both repos are public) |
| Credentials | `TESTORIA_API_KEY` in `.env` → `scripts/k8s.sh` puts it in the Secret via `--from-env-file`; a repo secret of the same name in CI |

The admin credentials stay. The suite exercises user and project management, so
the *tests* genuinely need a privileged account — what changed is that the
*reporting* path no longer does.

**Deviation from the api-testoria plan:** that plan sketched a second container
polling for the XML. Rejected — a sidecar cannot see when pytest exits, so the
wait is unbounded guesswork. Chaining in `command:` needs no polling and keeps
the exit code.

## Tasks

- [x] `scripts/upload_results.sh` — shared uploader, never fails the caller
- [x] `testoria-cli` in `requirements.txt`
- [x] Upload step in both CI jobs (`if: always()`)
- [x] Chain into `k8s/job-api.yaml` and `k8s/job-ui.yaml`, preserving `rc`
- [x] `.env.example` (the README referenced one that did not exist) with `TESTORIA_API_KEY`
- [x] README env section, `reporter-map.md` backstop section, Dockerfile comment
- [x] Log tech debt for the follow-ups this does not do

## Definition of done

- [x] `pip install 'testoria-cli @ git+…#subdirectory=cli'` works from a clean venv
- [x] Script uploads into an existing run when `reports/testoria_run_id.txt` exists
- [x] Script creates a run from `StaticData` when it does not
- [x] Script exits 0 with no key, no XML, and no CLI installed
- [x] k8s wrapper returns pytest's exit code (0/1/2 verified)
- [x] Both workflow files and both Job manifests parse as valid YAML
- [x] **Repo secret set** — key `id=4`, scoped to project 44, capped at `tester`
- [x] **Real CI run confirmed** — run #59 published 33/33 (api) and 4/4 (ui) into
      the runs the reporter opened; `matched_by` was entirely `automation_id_dotted`

## Follow-ups

Logged as tech debt rather than done here:

- Retire the `automation_test_cases` map now that `automation_id` matching works
  (TD-011's remaining half). TD-010 is closed — one case per parametrized variant.
- Decide whether the live reporter should keep its own submit path at all, or
  defer entirely to the post-session upload.
