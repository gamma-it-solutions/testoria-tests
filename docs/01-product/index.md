# Product — What this suite covers

This repo is the automated quality gate for the **Testoria** test-management platform. It does
not contain product code; it exercises the live platform (Feature / Stage) via UI (Playwright)
and API (`requests`) tests — and reports its own results back into Testoria.

## Who relies on it

- **QA / Automation** — author and maintain coverage; triage failures.
- **Engineering** — gate changes; reproduce platform bugs.
- **Testoria itself** — receives live results, comments, and failure screenshots per run (the
  suite dogfoods the product).

## Core platform concepts

`Project → Test Suite → Test Case → Test Run → Test Result`, plus `Milestone`s for planning and
`Report`s/dashboards for analytics, and `User`s with roles. See `docs/00-meta/GLOSSARY.md`.

## Test domains (features)

Each maps to a directory under `tests/` and (over time) a file under
`docs/01-product/features/`.

| Domain | `tests/` dir | Covers |
|---|---|---|
| Auth | `auth` | Login, logout, sessions, protected routes |
| Projects | `projects` | Project + suite CRUD (API + UI) |
| Test cases | `test_cases` | Test-case management |
| Test runs | `test_runs` | Run creation, results, closing |
| Users | `users` | User management, roles |
| Reports | `reports` | Dashboard metrics / analytics |
| Milestones | `milestones` | Milestone management |
| CI | `ci` | CI integration endpoints (e.g. status badge) |
| E2E | `e2e` | Standalone cross-stack user journeys |

## How a run works

1. `ACTUAL_SITE` selects the environment; `setup` loads credentials, builds `ff_client`, logs
   in as admin, and reads `StaticData_{SITE}.json`.
2. `testoria_run` opens a Testoria run and attaches the mapped automation cases.
3. Tests compose Builders / Data Providers for data and Actions for UI; assertions read element
   visibility/text or API responses.
4. Each result (and failure screenshot) is published into Testoria in real time, and JUnit XML
   + logs/screenshots are emitted for CI.

> Per-domain detail belongs in `docs/01-product/features/<domain>.md` — see
> `features/README.md` for the writing convention.
