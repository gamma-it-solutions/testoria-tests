# ADR-001 — Hybrid API + UI framework with a facade

- **Status:** Accepted
- **Date:** documented 2026-06-29 (decision predates this docs system)

> ADRs are append-only. To change this decision, add a new ADR that supersedes it.

## Context

Testoria must be validated at two levels: its REST API (fast, deterministic) and its web UI
(user-facing behaviour). Tests need a fast way to provision data and a maintainable way to
drive the browser. Spreading raw `requests` calls and Playwright locators across test bodies
produces brittle, duplicated tests.

## Decision

Adopt a **hybrid framework** with a clear API/UI split:

- **API layer** (`api_core/`) behind a single **`ApiFacade`** (`ff_client`) that exposes one
  object per resource group, over a shared `ApiClient` (auth, token refresh, verbs). Test data
  is produced by **Builders** and **Data Providers**, not inline dicts.
- **UI layer** (`ui_core/`) as a **Page Object Model** with a separate **Actions** tier (see
  ADR-002).
- Tests inject both via the session `setup` fixture and prefer the API for set-up and the UI
  for user-facing assertions.

## Consequences

- **Positive:** fast, reliable data provisioning; UI tests read as user flows; endpoints and
  selectors each live in one place.
- **Negative:** more layers/indirection than a flat script suite.
- **Enforced by:** `docs/07-references/llm/coding-standards.txt` and the PR checklist.
