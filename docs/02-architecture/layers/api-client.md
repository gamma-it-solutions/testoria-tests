# Layer — API client (`api_core/`)

> The codemap lives in `ARCHITECTURE.md`; this file is the deeper walkthrough of the API layer.

## The three tiers

| Tier | File(s) | Responsibility |
|---|---|---|
| Transport | `api_client.py` | One `requests.Session`; auth, token refresh, HTTP verbs |
| Facade | `api_facade.py` | `ff_client` — one attribute per resource group; `login(user)` |
| Resource groups | `Functionality/*.py` | Endpoint wrappers returning typed domain objects |

## `ApiClient`

- `auth(username, password)` performs the OAuth2 **password grant** against
  `/api/v1/auth/login`, stores `access_token` + `refresh_token`, and builds the bearer headers.
- `perform_request` transparently **refreshes on `401`** (replays via `/api/v1/auth/refresh`)
  and retries once.
- Exposes `send_get`, `send_post`, `send_put`, `send_patch`, `send_delete`.
- TLS verification is disabled (`verify=False`) because test environments use internal certs.

## `ApiFacade` (`ff_client`)

Constructed with the API base URL; instantiates one functionality object per domain:

```python
ff_client = ApiFacade(base_url=api_link)
ff_client.login(users.admin_user)
project = ff_client.projects.create_project(ProjectBuilder().build())
run     = ff_client.test_runs.create_run(project.id, TestRunBuilder().build())
```

Groups: `auth`, `users`, `projects`, `test_cases`, `test_runs`, `reports`, `milestones`.

## Adding a resource group

1. Create `api_core/Functionality/<group>.py` with a class taking `(base_url, api_client)`.
2. Wrap each endpoint as a method that returns a domain object from `Objects/General/`.
3. Expose it on `ApiFacade.__init__`.
4. Add any new constants as an enum under `api_core/Enums/` (never hardcode).
5. Update the `ARCHITECTURE.md` codemap.

See also: `docs/03-engineering/patterns/builders.md`,
`docs/03-engineering/patterns/data-providers.md`.
