# Engineering Guide

Day-to-day "how do I…" entry point. Detailed setup lives in `docs/00-meta/CONTRIBUTING.md`;
this file indexes the engineering patterns and common tasks.

## Common tasks

- **Run a single test / a marker subset / the parallel suite** — see `CONTRIBUTING.md` →
  "Running tests".
- **Add a Page Object + Action for a new screen** — see `docs/02-architecture/layers/pom.md`.
- **Add an API resource group / enum** — see `docs/02-architecture/layers/api-client.md`.
- **Add a Builder or Data Provider** — see `patterns/builders.md`, `patterns/data-providers.md`.
- **Wait for a condition** — `patterns/waits.md` (`wait_until_true`).
- **Understand how results reach Testoria** — `docs/06-generated/reporter-map.md`.
- **Run the suite in a container / on Kubernetes** — `kubernetes.md`.
- **See a k8s test run end to end (diagrams)** — `k8s-run-schema.md`.

## Pattern index

`patterns/builders.md` · `patterns/data-providers.md` · `patterns/waits.md`.
Testing approach: `testing/strategy.md`, `testing/markers.md`, `testing/e2e-test-design.md`.

## The two stacks

Before editing UI code, confirm which stack you are in (`docs/02-architecture/ARCHITECTURE.md`
§7). New journeys → `tests/e2e/`; API regression + focused UI → `tests/<domain>/`.
