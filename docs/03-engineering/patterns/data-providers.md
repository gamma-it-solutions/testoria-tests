# Pattern — Data Providers

Data Providers **orchestrate multi-step API flows** that compose Builders + `ff_client` calls
into a single ready-to-use fixture. They live in `api_core/*_data_provider.py`.

## When to use

Reach for a Data Provider when a test needs a fully-populated graph (project → suite → cases →
run) and you don't want to repeat that wiring in every test.

## Example

```python
project, suite, cases, run = TestRunDataProvider.create_full_run(
    user=users.admin_user,
    ff_client=ff_client,
    case_count=3,
    log_info=log_info,
    logger=log,
)

results = TestRunDataProvider.submit_all_results(
    users.admin_user, ff_client, run.id,
    [c.id for c in cases], ResultStatus.PASSED, log_info, log,
)
```

## Available providers

`ProjectDataProvider`, `TestRunDataProvider`, `UserDataProvider`.

## Rules

- A Data Provider composes Builders + `ff_client`; it does not contain inline payload dicts.
- Pass `log`/`log_info` through so setup steps are logged (and attached to Testoria results).
- The test still owns **cleanup** of what the provider created (delete the root project).
- When adding a provider, update the `ARCHITECTURE.md` codemap.
