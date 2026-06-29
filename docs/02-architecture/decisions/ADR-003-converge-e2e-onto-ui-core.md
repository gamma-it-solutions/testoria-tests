# ADR-003 — Converge the standalone E2E stack onto `ui_core` + `ApiFacade`

- **Status:** Proposed
- **Date:** 2026-06-29

> ADRs are append-only. To change this decision, add a new ADR that supersedes it.

## Context

The repo currently has **two UI implementations** (see `ARCHITECTURE.md` §7): the main stack
(`ui_core/` + `tests/<domain>/`, with the Testoria live reporter) and a standalone E2E stack
(`tests/e2e/` with its own `pages.py`, `conftest.py`, and inline `requests` client). They
duplicate selectors and concepts, have drifted apart, and the E2E stack's results are not
reported into Testoria.

## Decision (proposed)

Converge on **one POM, one fixture set, one reporting path**:

1. Migrate `tests/e2e/` to use `ui_core/Pages` + `ui_core/Actions` and `ApiFacade`, retiring
   `tests/e2e/pages.py` and the inline `APIClient`.
2. Move E2E browser/auth fixtures onto the root `tests/conftest.py` fixtures so E2E results
   flow into the live reporter.
3. Introduce an `e2e_project` fixture that provisions **and tears down** a per-test project via
   `ApiFacade`.

Tracked by the convergence plan under `docs/04-execution/exec-plans/active/` and tech-debt
item TD-001.

## Consequences

- **Positive:** a single source of truth for selectors/fixtures; E2E results reported into
  Testoria; less duplication and drift.
- **Negative:** one-time migration cost; E2E tests temporarily touch both stacks during the
  transition.
- **Status note:** Proposed — not yet executed. Supersede this ADR with an *Accepted* one once
  the migration approach is finalized.
