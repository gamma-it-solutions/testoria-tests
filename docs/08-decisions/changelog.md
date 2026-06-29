# Decision Changelog

Chronological record of significant architectural/process decisions. One line per decision;
link to the ADR when there is one. Newest first.

| Date | Decision | ADR / link |
|------|----------|-----------|
| 2026-06-29 | Adopted the numbered `docs/` structure (00-meta → 08-decisions) + 5-phase work cycle, mirrored from the shared repo convention | this docs tree |
| 2026-06-29 | Proposed converging the standalone `tests/e2e/` stack onto `ui_core` + `ApiFacade` (one POM, one fixture set, one reporting path) | `02-architecture/decisions/ADR-003-converge-e2e-onto-ui-core.md` |
| 2026-06-29 | Added GitHub Actions CI: API regression on push/PR, UI+E2E on main/nightly/dispatch; credentials via GitHub Secrets | `.github/workflows/tests.yml` |
| 2026-06-29 | Registered all in-use markers centrally in `pytest.ini` | `06-generated/markers-map.md` |
| (predates log) | Hybrid API + UI framework with an `ApiFacade` over a shared `ApiClient` | `02-architecture/decisions/ADR-001-hybrid-api-ui-framework.md` |
| (predates log) | Singleton Page Object Model with an `@staticmethod` Actions tier | `02-architecture/decisions/ADR-002-singleton-pom-actions.md` |
