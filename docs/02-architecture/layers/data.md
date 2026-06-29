# Layer — Data & static fixtures (`data/`)

> How environment-specific IDs and the automation case map are stored and accessed.

## `StaticData`

`data/StaticData.py` loads `data/StaticData_{SITE}.json` and exposes typed accessors. The JSON
holds IDs **pre-created once** (via `scripts/`) and **shared across runs** — never assume one
is ephemeral.

| Key | Accessor | Meaning |
|---|---|---|
| `project_default` | `.project_id`, `.project_name`, `.suite_id` | A standing project/suite for tests that need an existing target |
| `project_automation` | `.automation_project_id`, `.automation_project` | The Testoria project the live reporter writes runs into |
| `automation_test_cases` | `.automation_test_cases` | Map of pytest **node ID** → Testoria **test-case ID** |

`StaticData.get(key)` reads any top-level key; `StaticData.update(key, value)` persists a key
back to the JSON on disk.

## Builders vs StaticData

- **StaticData** = long-lived, shared IDs that exist before the run.
- **Builders / Data Providers** = ephemeral data created *during* a test (and cleaned up).

Prefer creating ephemeral data with Builders; reach for StaticData only when a test genuinely
needs a pre-existing, stable entity.

## The automation case map

The reporter uses `automation_test_cases` to attach each pytest result to the right Testoria
case. When you add an automated test that should report into Testoria, add its node ID → case
ID entry to `StaticData_{SITE}.json`. See `docs/06-generated/reporter-map.md`.
