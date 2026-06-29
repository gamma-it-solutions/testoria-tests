# PR Checklist

Run through this before opening or merging a PR.

## Code

- [ ] Type hints on new functions; clear names; consistent with surrounding code.
- [ ] No silent `except: pass` (the reporter's best-effort hooks are the only exception).
- [ ] Logging is IDs / key inputs / non-obvious state — not click/navigation noise.

## Test correctness

- [ ] API/UI tests start with the two boilerplate lines (`unpack_logger`, `setup_test_context`).
- [ ] Data built via Builders / Data Providers, not inline dicts.
- [ ] `ff_client.login(user)` before any mid-test user switch.
- [ ] Waits use `wait_until_true` / state waits — no fixed `sleep` / `wait_for_timeout`.
- [ ] Test is independent, order-agnostic, and **cleans up** what it creates (or uses unique
      timestamped data for E2E).

## POM separation (UI, main stack)

- [ ] Locators live in Page Objects; tests call Actions; assertions read visibility/text.
- [ ] New locators prefer `data-testid`, verified against the real DOM.

## Markers

- [ ] Layer marker applied (`api` / `ui` / `e2e`).
- [ ] Domain marker applied (`auth`, `projects`, …); `critical` / `slow` where relevant.

## Verification

- [ ] Affected tests run and pass locally (note the command + site).
- [ ] Flaky behaviour checked against `docs/05-quality/RELIABILITY.md`.

## Docs

- [ ] `docs/06-generated/markers-map.md` + `pytest.ini` updated if markers changed.
- [ ] `docs/06-generated/fixtures-map.md` updated if fixtures changed.
- [ ] Feature doc under `docs/01-product/features/` created/updated.
- [ ] `ARCHITECTURE.md` codemap updated if a Builder/Provider/Action/Page was added.
- [ ] ADR + `docs/08-decisions/changelog.md` entry for any architectural decision.
- [ ] New tech debt logged / resolved debt moved in `docs/04-execution/tech-debt.md`.
- [ ] Plan moved from `exec-plans/active/` → `completed/`.

## Git

- [ ] On a branch (not `main`); commit/push only with explicit approval.
