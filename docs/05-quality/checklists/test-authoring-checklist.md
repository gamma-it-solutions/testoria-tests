# Test Authoring Checklist

Quick pre-flight when writing a new test. (Merge-time checks live in `pr-checklist.md`.)

- [ ] Correct `tests/<domain>/` directory (or `tests/e2e/` for a full journey).
- [ ] Two boilerplate lines first (`unpack_logger`, `setup_test_context`) for main-stack tests.
- [ ] Data via Builders / Data Providers.
- [ ] UI via Actions only; assertions read element visibility / text.
- [ ] `wait_until_true` / state waits for any waiting.
- [ ] `ff_client.login(user)` before user switches.
- [ ] Cleans up created data (or unique timestamped names for E2E).
- [ ] Layer + domain markers applied.
- [ ] Logging is IDs / key inputs only.
- [ ] Ran the test locally against the intended site and it passes.
