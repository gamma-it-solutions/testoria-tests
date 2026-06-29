# Testing Strategy

How coverage is layered and chosen across this suite. For E2E specifics see
`e2e-test-design.md`; for marker usage see `markers.md`.

## Test pyramid

| Layer | Where | Speed | Browser | Purpose |
|---|---|---|---|---|
| API regression | `tests/<domain>/` (`Test…API`) | fast | no | The bulk of coverage — endpoints, data rules, CRUD lifecycles |
| Focused UI | `tests/<domain>/` (`Test…UI`) | medium | yes | Key screens/forms via `ui_core` Actions |
| E2E journeys | `tests/e2e/` | slow | yes | Few, high-value cross-stack user journeys |

Most coverage lives at the API level (cheap and deterministic). UI and E2E sit at the top of
the pyramid — fewer tests, higher value.

## API-for-setup, UI-for-assertion

Prefer creating fixtures through the **API** (fast, reliable) and asserting through the **UI**.
This keeps journeys fast while still validating the user-facing surface. Stay API-only when the
behaviour under test is purely a data/endpoint concern.

## Parallelism & reruns

- The suite is parallel-safe when tests are self-provisioning and uniquely named
  (`pytest -n auto`).
- Mark `serial` any test that must not run in parallel (shared state / ordering).
- CI runs UI/E2E with `--reruns 1` to absorb transient environment hiccups; a test that only
  passes on rerun is suspect (see `docs/05-quality/RELIABILITY.md`).

## Environments

`ACTUAL_SITE` (`FEATURE` / `STAGE`) selects the target. All tests run against a **live deployed
environment** — there is no local app. Credentials come from `.env` locally and GitHub Secrets
in CI.

## Reporting

Results flow back into Testoria via the live reporter (`docs/06-generated/reporter-map.md`) and
are also emitted as JUnit XML + log/screenshot artifacts in CI.

## Prioritization

`critical` marks the core paths that must always pass (auth, project→run→report). `smoke` is a
fast cross-domain sanity subset. `slow` marks long journeys. See `markers.md`.
