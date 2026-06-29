# Pattern — Waits

Wait on **state**, never on wall-clock time. The permitted primitive is `wait_until_true`
(`utils/test_helpers.py`).

## `wait_until_true`

```python
from utils.test_helpers import wait_until_true

wait_until_true(lambda: element.is_visible, max_wait_time=15)
wait_until_true(lambda: page.create_project_btn.is_visible, max_wait_time=10)
wait_until_true(lambda: ff_client.projects.get_project(pid) is None, max_wait_time=30)
```

Signature: `wait_until_true(condition, max_wait_time=30, poll_interval=0.5)` — polls
`condition()` until it returns truthy or the deadline passes; swallows exceptions raised by the
condition while polling and returns `False` on timeout.

## In the UI layer

Navigation and load waits belong **inside the Action** that triggers them (Actions already use
`wait_until_true` after a navigation). A `wait_until_true` in a test should only poll an
expected **assertion** value.

Playwright's own auto-waiting (locator actionability, `wait_for_url`,
`wait_for_load_state("networkidle")`) is fine for navigation/readiness.

## Discouraged

- `time.sleep(...)` and `page.wait_for_timeout(...)` — fixed sleeps mask races and slow the
  suite. The standalone `tests/e2e/` suite still contains some `wait_for_timeout` calls; these
  are tech debt (TD-002) to be replaced with state waits.
