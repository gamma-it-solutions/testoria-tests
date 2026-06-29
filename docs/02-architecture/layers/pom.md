# Layer — UI / Page Object Model (`ui_core/`)

> The hard rules live in `docs/07-references/llm/pom-rules.txt` and
> `decisions/ADR-002-singleton-pom-actions.md`; this file is the worked walkthrough.

## Three roles

| Role | Location | Responsibility |
|---|---|---|
| Page Object | `ui_core/Pages/` | Locators, resolved via `init_element(selector)` |
| Action | `ui_core/Actions/` | UI interactions + navigation/load waits; every method `@staticmethod` |
| Test | `tests/` | Call Actions; assert via element visibility/text |

## `BasePage` — the singleton

`BasePage(browser)` creates the `BrowserContext` (1920×1080, downloads + insecure certs
allowed, `navigator.webdriver` masked) and `Page` on first use, and reuses the existing
context/page afterwards. Every Page Object is constructed from a Playwright `Browser` and
resolves locators with `init_element(locator)`.

## `Element`

A thin wrapper around a Playwright locator exposing click/fill/`is_visible`/`get_text` with
built-in waits. Page Objects expose `Element`s as attributes; Actions act on them.

## Navigation chains through Actions

```python
dashboard      = BaseActions.login(browser, users.admin_user, link)   # -> DashboardPage
projects_page  = BaseActions.navigate_to_projects(dashboard)          # -> ProjectsPage
ProjectActions.open_create_modal(projects_page)
ProjectActions.fill_create_form(projects_page, name="X", description="…")
ProjectActions.submit_create_form(projects_page)
```

Each Action performs the interaction, owns the wait (`wait_until_true`), and returns the next
Page Object.

## Adding a screen

1. Add a Page class under `ui_core/Pages/<Feature>/` inheriting `BasePage`; declare elements
   via `init_element` (prefer `data-testid` — verify the exact value in the real DOM).
2. Add a matching `Actions` class for multi-step flows (`@staticmethod` methods).
3. Update the `ARCHITECTURE.md` codemap.

## Locator priority

`data-testid` → unique `id` → CSS class → role selector → text. See `ARCHITECTURE.md`.

> Note: the standalone `tests/e2e/pages.py` stack does **not** use this layer — it is a
> separate, self-contained POM. See `ARCHITECTURE.md` §7.
