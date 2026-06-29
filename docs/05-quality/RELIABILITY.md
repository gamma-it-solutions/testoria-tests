# Reliability — Flaky tests

Track known flake sources and the policy for handling them. E2E against a live environment is
the most flake-prone layer.

## Policy

- CI runs UI/E2E with `--reruns 1`; a test that only passes on rerun is **suspect, not healthy**.
- Prefer fixing the root cause (wait condition, data setup, ordering) over adding reruns.
- Wait on **state**, never wall-clock time — see `docs/03-engineering/patterns/waits.md`.
- Use **unique, timestamped** data so parallel/repeat runs don't collide.
- Forbidden flake-masks: `time.sleep` / `page.wait_for_timeout` to "stabilize", broad
  `except: pass` to hide a failure, asserting `True`.

## Known flake sources

| Source | Symptom | Mitigation | Status |
|--------|---------|-----------|--------|
| Fixed `wait_for_timeout` in `tests/e2e/` | Intermittent failures under load/slow env | Replace with `wait_for_load_state` / locator waits / `wait_until_true` | Open — TD-002 |
| Live shared environment | Cross-run data collisions, list-count assertions | Timestamped names; assert on found item, not absolute counts | Mitigated |

> When a flake is diagnosed, add a row and, if structural, a tech-debt item.
