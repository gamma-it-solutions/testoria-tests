# E2E Test Design

This document defines the **design of the end-to-end (E2E) test layer**: its
scope, the design techniques used to choose scenarios, the data and environment
strategy, prioritization, the current coverage matrix, identified gaps, and the
roadmap. It complements:

- [`strategy.md`](strategy.md) — the overall, all-layers testing strategy.
- [`../../02-architecture/ARCHITECTURE.md`](../../02-architecture/ARCHITECTURE.md) — how the framework is built.
- [`../../TEST_CASES_E2E_REGRESSION.md`](../../TEST_CASES_E2E_REGRESSION.md) — the detailed
  test-case specifications.
- [`../../../E2E_AUTOMATION_MAPPING.md`](../../../E2E_AUTOMATION_MAPPING.md) — manual ↔ automated
  test mapping.

## 1. What "E2E" means here

An E2E test exercises a **complete user journey across the real, deployed
Testoria stack** (web UI + REST API + database), asserting that a user can
accomplish a goal and that data stays consistent across the views that present
it. E2E tests:

- Drive the browser with Playwright through real pages.
- May use the API as a **fast set-up / tear-down channel** (creating fixtures
  via API, then *verifying through the UI*) — this is the dominant pattern in the
  current suite and is deliberate: it keeps journeys fast and stable while still
  validating the user-facing surface.
- Assert **observable user outcomes** (a project appears, a result is recorded,
  a metric renders), not internal implementation details.

E2E is the **top of the test pyramid**: comparatively few, high-value, slower
tests. The bulk of coverage lives in the faster API regression layer
(`tests/<domain>/`).

## 2. Scope

### In scope

| Area | Journey examples |
|---|---|
| Authentication | login, logout, session persistence, protected-route redirects |
| Project lifecycle | create project → suite → case → run → record results → view report |
| Hierarchy & navigation | project → suite → case drill-down, cross-view navigation |
| Data consistency | data created via API is reflected correctly in every UI view |
| UI-driven creation | creating entities through forms/modals (not just API) |

### Out of scope (covered by other layers, or not yet)

- Pure field-level validation and CRUD edge cases on a single endpoint → **API layer**.
- Performance/load, security/pen-testing, accessibility audits → not automated here.
- Email/notification side effects, third-party integrations → not in scope.

## 3. Design techniques

Scenarios are selected with established black-box techniques rather than ad hoc:

- **User-journey / scenario-based** — each E2E test maps to a real task a tester
  performs end-to-end (the primary driver).
- **Risk-based prioritization** — depth follows business risk: auth and the
  core project→run→report flow are `critical`; peripheral views get lighter
  coverage. See [§6](#6-prioritization).
- **Equivalence partitioning & boundary analysis** — for inputs along a journey
  (e.g. empty username/password, valid vs invalid credentials) one representative
  per partition.
- **State transition** — session states (anonymous → authenticated → logged out)
  and entity states (run open → results recorded → run closed).
- **CRUD lifecycle** — create/read/update/delete walked through for the central
  entities (project, suite, case, run).
- **Cross-view consistency (oracle)** — the same datum is asserted in multiple
  surfaces (list, detail, search) so the test catches view-specific drift.

## 4. Test data & isolation strategy

- **Self-provisioning tests.** Every E2E test creates the data it needs and does
  not depend on data created by another test → tests are order-independent and
  parallel-safe.
- **Unique names via timestamps.** Names are suffixed with
  `datetime.now().strftime("%Y%m%d_%H%M%S")` (e.g. `E2E_Complete_<ts>`) to avoid
  collisions across runs and parallel workers.
- **API for set-up, UI for verification.** Prefer creating fixtures through the
  API (fast, reliable) and asserting through the UI.
- **Cleanup.** API-layer tests delete what they create. E2E journeys currently
  rely on unique naming rather than teardown; **adding teardown for E2E-created
  projects is a tracked improvement** (see [§8](#8-gaps--known-issues)) to keep
  the shared environment tidy.
- **Credentials** come from the environment (`.env` locally, GitHub Secrets in
  CI) — never hard-coded in tests.

## 5. Synchronization & flakiness control

E2E against a live environment is the most flake-prone layer; the design
mandates:

- **Wait on state, not on time** — `page.wait_for_load_state("networkidle")`,
  `wait_for_url(...)`, locator auto-waiting, and `wait_until_true(condition)` in
  the main stack. Replace any remaining `wait_for_timeout(...)` sleeps.
- **Stable selectors** — prefer `data-testid` / role-based locators over text
  where possible.
- **One retry in CI** — the pipeline runs E2E/UI with `--reruns 1` to absorb
  transient environment hiccups; a test that only passes on retry should be
  investigated, not ignored.
- **Artifacts on failure** — failure screenshots and per-test logs are captured
  under `reports/` and uploaded as CI artifacts.

## 6. Prioritization

| Priority | Marker | Meaning | Runs |
|---|---|---|---|
| P0 | `critical` | core revenue/usage path; must always pass | every push to main, nightly, gating |
| P1 | `e2e` (not `critical`) | important journeys | nightly + on demand |
| P2 | `slow` | long journeys, heavier setup | nightly + on demand |

## 7. Current coverage matrix

Source: `tests/e2e/` (17 tests today).

| ID | Journey | Markers | File |
|---|---|---|---|
| AUTH-001 | Successful login | e2e, auth, critical | test_authentication.py |
| AUTH-002 | Invalid password rejected | e2e, auth, critical | test_authentication.py |
| AUTH-003 | Invalid username rejected | e2e, auth | test_authentication.py |
| AUTH-004 | Empty username validation | e2e, auth | test_authentication.py |
| AUTH-005 | Empty password validation | e2e, auth | test_authentication.py |
| AUTH-006 | Logout terminates session | e2e, auth, critical | test_authentication.py |
| AUTH-007 | Session persists across pages | e2e, auth | test_authentication.py |
| AUTH-008 | Protected routes redirect | e2e, auth | test_authentication.py |
| PROJ-001..005 | Projects: list/create/search/detail/delete | e2e, projects | test_projects.py |
| E2E-001 | Complete project lifecycle | e2e, critical | test_e2e_workflows.py |
| E2E-002 | Project→suite→case hierarchy | e2e, critical | test_e2e_workflows.py |
| E2E-003 | Workflow via UI navigation | e2e, critical, slow | test_e2e_workflows.py |
| E2E-004 | Data consistency across views | e2e | test_e2e_workflows.py |

## 8. Gaps & known issues

Prioritized backlog of missing E2E coverage and design debt:

1. **Test runs & results journeys are thin.** Only the happy path is touched
   inside E2E-001. Add journeys for: recording mixed pass/fail/blocked results,
   re-running, closing a run, and the run status reflected on the dashboard.
2. **Reports/analytics** are asserted only by metric-card count. Add journeys
   validating pass-rate, trend, and export (PDF) outputs.
3. **Users & roles (RBAC).** No E2E coverage of creating a user, logging in as a
   non-admin role, and verifying permission boundaries in the UI.
4. **Milestones.** API tests exist; no E2E journey.
5. **Negative / error-path UI journeys** beyond auth (e.g. duplicate names,
   deleting an entity that is referenced, validation messages on forms).
6. **No E2E teardown** — journeys leak timestamped projects into the shared
   environment. Add fixture-based cleanup (API delete) keyed on created IDs.
7. **Duplicated stacks** — `tests/e2e/pages.py` duplicates `ui_core/Pages`. See
   convergence roadmap below.
8. **Marker hygiene** — `-m e2e` is authoritative only because of path
   selection; align markers so layer selection is marker-driven.

## 9. Convergence roadmap

Target end state: **one POM, one fixture set, one reporting path.**

1. Adopt `ui_core/Pages` + `ApiFacade` inside `tests/e2e/`, retiring
   `tests/e2e/pages.py` and the inline `requests` client.
2. Move E2E browser/auth fixtures onto the root `tests/conftest.py` fixtures so
   E2E results also flow into the Testoria live reporter.
3. Add an `e2e_project` fixture that provisions and **tears down** a per-test
   project via `ApiFacade`.
4. Backfill the gaps in [§8](#8-gaps--known-issues) (runs/results, reports,
   RBAC, milestones, negative paths) as converged journeys.
5. Make markers authoritative and add `--strict-markers` once hygiene is clean.

## 10. How to add an E2E test

See [`../../00-meta/CONTRIBUTING.md`](../../00-meta/CONTRIBUTING.md) for the step-by-step recipe
and the test-case template in [`../../TEST_CASE_TEMPLATE.md`](../../TEST_CASE_TEMPLATE.md).
