# ADR-002 — Singleton Page Object Model with an Actions tier

- **Status:** Accepted
- **Date:** documented 2026-06-29 (decision predates this docs system)

> ADRs are append-only. To change this decision, add a new ADR that supersedes it.

## Context

UI automation against Testoria uses Playwright. Without strict layering, locators,
interactions, waits, and assertions leak into test bodies, producing brittle tests and
duplicated selectors. Tests also need a single browser/page to chain navigation across screens.

## Decision

Enforce a layered Page Object Model with an **Actions** tier:

| Layer | Location | Responsibility |
|---|---|---|
| Page Objects | `ui_core/Pages/` | Locators, via `init_element(selector)` |
| Actions | `ui_core/Actions/` | UI interactions + navigation/load waits; every method `@staticmethod` |
| Tests | `tests/` | Call Actions; assert via element visibility/text |

A singleton `BasePage` owns the `browser`/`context`/`page`; navigation chains by having each
Action return the next Page Object. Waits use `wait_until_true`.

## Consequences

- **Positive:** selectors live in one place per screen; tests read as user flows; waits are
  centralized in Actions.
- **Negative:** more files/indirection; adding a screen touches Pages + Actions.
- **Caveat:** the standalone `tests/e2e/` suite predates strict enforcement and uses its own
  self-contained POM — reconciled in ADR-003.
- **Enforced by:** `docs/07-references/llm/pom-rules.txt` and the PR checklist.
