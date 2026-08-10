# DOCS GUIDE — How this documentation is organized

This `docs/` tree mirrors the layered structure used across our repos, adapted for a
Python **pytest + Playwright** test-automation suite (not an application). "Product"
here means the system under test (the **Testoria** test-management platform) and the
coverage this suite provides; "features" are test domains, not app screens.

---

## Directory structure

```
docs/
├── 00-meta/          Guides about the docs and repo itself
│   ├── AGENTS.md       — How LLMs/agents should work here
│   ├── CONTRIBUTING.md — Developer onboarding and workflow
│   ├── DOCS_GUIDE.md   — This file
│   └── GLOSSARY.md     — Canonical domain + framework term definitions
│
├── 01-product/       What the suite covers
│   ├── index.md        — What the SUT is, the test domains, how a run works
│   └── features/       — One file per test domain (projects, test_runs, …)
│
├── 02-architecture/  Test-framework architecture
│   ├── ARCHITECTURE.md — Authoritative codemap + layer rules (read this first)
│   ├── layers/         — Deep-dives into specific layers
│   │   ├── api-client.md
│   │   ├── pom.md
│   │   ├── fixtures.md
│   │   └── data.md
│   └── decisions/      — Architecture Decision Records (ADRs, append-only)
│
├── 03-engineering/   Implementation guides and patterns
│   ├── ENGINEERING.md  — Dev guide (setup, env, common tasks)
│   ├── kubernetes.md   — Containerizing the suite and running it as k8s Jobs/CronJobs
│   ├── k8s-run-schema.md — Diagrams: what happens during a kubectl test run, end to end
│   ├── patterns/       — How specific patterns are implemented
│   │   ├── builders.md
│   │   ├── data-providers.md
│   │   └── waits.md
│   └── testing/        — Test authoring approach
│       ├── strategy.md
│       ├── markers.md
│       └── e2e-test-design.md
│
├── 04-execution/     Active project state
│   ├── tech-debt.md    — Known issues and deferred improvements
│   └── exec-plans/     — Work execution plans
│       ├── templates/    — plan-template.md (copy from here)
│       ├── active/       — Plans currently in progress
│       └── completed/    — Finished plans (moved here when DoD met)
│
├── 05-quality/       Quality standards and checklists
│   ├── RELIABILITY.md  — Flaky-test policy and known flake sources
│   └── checklists/
│       ├── pr-checklist.md
│       └── test-authoring-checklist.md
│
├── 06-generated/     Manually-synced reference docs
│   ├── markers-map.md  — All pytest markers (sync with pytest.ini)
│   ├── fixtures-map.md — All shared fixtures (sync with conftest.py)
│   └── reporter-map.md — Testoria live-reporter integration reference
│
├── 07-references/    Quick-reference material
│   └── llm/            — Context files for LLM-assisted development
│       ├── coding-standards.txt — Python/pytest hard rules
│       └── pom-rules.txt        — Page Object Model hard rules
│
└── 08-decisions/     Decision log
    └── changelog.md   — Record of significant decisions
```

---

## What to read first

**New developer**: `CONTRIBUTING.md` → `ARCHITECTURE.md` → `GLOSSARY.md`

**LLM agent**: `AGENTS.md` → `docs/07-references/llm/` (both files) → `ARCHITECTURE.md`

**Debugging a flaky test**: `docs/05-quality/RELIABILITY.md` → `ARCHITECTURE.md` (codemap) → the relevant `02-architecture/layers/` doc

**Adding a test**: `AGENTS.md` (checklist) → `docs/03-engineering/patterns/` → `07-references/llm/pom-rules.txt`

---

## Keeping docs up to date

The full update checklist lives in `docs/05-quality/checklists/pr-checklist.md`. Short version:

| Trigger | Doc to update |
|---|---|
| New/changed pytest marker | `docs/06-generated/markers-map.md` + `pytest.ini` |
| New/changed shared fixture | `docs/06-generated/fixtures-map.md` |
| New test domain added | Create `docs/01-product/features/<domain>.md` |
| Existing domain behaviour changed | Update `docs/01-product/features/<domain>.md` |
| New Builder / DataProvider / Action / Page added | Update `docs/02-architecture/ARCHITECTURE.md` codemap |
| Architectural decision made | Add an ADR + `docs/08-decisions/changelog.md` entry |
| New tech debt | `docs/04-execution/tech-debt.md` (Active section) |
| Tech debt resolved | `docs/04-execution/tech-debt.md` (move to Resolved) |
| Plan finished | Move from `exec-plans/active/` → `exec-plans/completed/` |

**Invariant rules:**
- ADRs in `docs/02-architecture/decisions/` are append-only — never edit a closed ADR.
- LLM reference files in `docs/07-references/llm/` must be updated whenever coding/POM rules change. They mirror the rules in the root `CLAUDE.md`.
- `docs/06-generated/` files are manually synced — they are not auto-generated.

---

## Document format conventions

- All markdown files use ATX headings (`#`, `##`, `###`).
- Code blocks specify language (`python`, `bash`, `json`, etc.).
- Tables preferred over bullet lists for structured comparisons.
- Keep files focused — one clear topic per file, cross-link rather than duplicate.
