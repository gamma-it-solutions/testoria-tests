# Features — writing convention

One file per test domain, named `<domain>.md` (matching the `tests/<domain>/` directory).
Create the file when a domain gains its first meaningful coverage; update it when behaviour
changes.

## Template per feature file

```markdown
# <Domain>

## What it covers
<One paragraph: which platform behaviour these tests exercise.>

## Key flows
- <flow 1> — entry point test(s)
- <flow 2>

## Data setup
<Which Builders / Data Providers / fixtures the domain relies on.>

## Markers
<Layer + domain markers typically applied.>

## Gotchas
<Known flake sources, env requirements, ordering constraints.>
```

> Status: convention only. No per-domain files written yet — add them as domains are touched.
> Domains: auth, projects, test_cases, test_runs, users, reports, milestones, ci, e2e.
