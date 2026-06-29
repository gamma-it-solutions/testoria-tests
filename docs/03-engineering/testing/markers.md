# Testing — Markers (usage)

> The authoritative list is `docs/06-generated/markers-map.md` (synced with `pytest.ini`).
> This file is about *how to choose* markers.

## Rules of thumb

- **Layer marker (required):** apply `api` to API-layer tests and `ui` to browser tests in the
  main stack; apply `e2e` to standalone journey tests. CI selects browserless vs browser jobs
  partly by these.
- **Domain marker:** add the matching domain marker (`auth`, `projects`, `test_cases`,
  `test_runs`, `reports`) so the test is selectable by area.
- **`critical`:** core path that must always pass — included in gating runs.
- **`smoke`:** only fast, high-signal sanity checks.
- **`slow`:** long journeys / heavy setup — excludable with `-m "not slow"`.
- **`serial`:** only when the test genuinely cannot run in parallel (shared state / ordering).
- **`parametrize`:** marks parametrized variants (used alongside `@pytest.mark.parametrize`).

## Known gap

Marker hygiene is inconsistent — some API tests carry no `api` marker, so CI selects the API
layer by path (`--ignore=tests/e2e -m "not ui"`) rather than by `-m api` alone. Apply the layer
marker on new tests; making markers authoritative is tracked in `docs/04-execution/tech-debt.md`.
