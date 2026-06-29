# plan-NNN — <short description>

> Copy this file to `docs/04-execution/exec-plans/active/plan-NNN-description.md`.
> NNN = next sequential number after the highest existing plan across **both** `active/` and
> `completed/`. Fill every section. Do not skip Definition of Done.

## Context

- **Type:** feature | bug fix | improvement | infra
- **Domain / area:** <e.g. tests/projects, ui_core/Actions, api_core>
- **Related docs:** <links to feature doc, ARCHITECTURE section, tech-debt item, ADR>

## Problem / goal

<What is being changed and why. One short paragraph.>

## Approach

<How. Which layers are touched (Builders/Data Providers/Actions/Pages/fixtures). Note any new
markers, enums, or static data.>

## Tasks

- [ ] <task 1>
- [ ] <task 2>
- [ ] <task 3>
- [ ] Update affected docs (markers-map / fixtures-map / feature doc / changelog / tech-debt)

## Definition of Done

- [ ] Affected tests pass locally (name the command + site used)
- [ ] Coding standards met (`docs/07-references/llm/coding-standards.txt`)
- [ ] Waits use `wait_until_true` / state waits; no fixed `sleep`
- [ ] Data built via Builders/Data Providers; created data cleaned up
- [ ] Correct markers applied
- [ ] `docs/05-quality/checklists/pr-checklist.md` reviewed
- [ ] Docs updated; this plan moved to `completed/`

## Notes / decisions

<Anything non-obvious discovered during execution. Promote real architectural decisions to an
ADR + changelog entry.>
