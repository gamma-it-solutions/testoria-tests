# AI Test Generation Agent - Practical Guide

## Purpose

This guide shows how to use an AI agent to automatically generate production-quality automation test cases based on existing test patterns in the codebase, manual test specifications, and coding standards.

---

## Framework Overview

- Language: Python 3.x + Pytest
- UI: Playwright via the `browser` fixture
- Architecture: Hybrid — API setup + UI validation
- Pattern: Page Object Model across three layers

### Three-Layer Architecture

- `tests/` — Test functions only. AAA pattern, no locators, no element interactions.
- `ui_core/Actions/` — All UI business logic. Receives and returns Page Objects.
- `ui_core/Pages/` — All locators and element wrappers. Uses `BasePage` and `Element`.
- `api_core/` — All API interactions via DataProviders, Builders, and the Facade.
- `utils/` — Shared utilities: `test_helpers`, wait logic.

---

## Standard Test Signature

Every test function must be typed and return `None`. The first two lines of every test body are always the logger unpack and the setup unpack.

UI tests take `browser`, `logger`, and `setup`. API-only tests omit `browser`. Tests using a fixture add it as the last parameter.

Always call `logger, log_info = unpack_logger(logger)` and `users, link, ff_client, static_data = setup_test_context(setup)` at the top of every test before doing anything else.

The `setup` tuple provides: `users` (access via `users.ca_user`, `users.admin_user`), `link` (base URL), `ff_client` (ApiFacade for all API calls), `static_data` (reference data and enums).

---

## Imports

Group imports in this order: stdlib, third-party (`pytest`), then local in three sub-groups — `api_core`, `ui_core`, `utils`. Always import `Any` and `Tuple` from `typing`. Always import `wait_until_true` and `wait_until` from `ui_core.Pages.WaitUntil`. Always import `unpack_logger` and `setup_test_context` from `utils.test_helpers`.

---

## Fixtures

Fixtures always use `scope="function"`. They unpack `setup` the same way a test does and return the prepared data object.

Use `autouse=True` when the fixture must run for every test in the file, for example when every test in a file needs a pre-created patient.

---

## Logger

Unpack with `logger, log_info = unpack_logger(logger)` at the top of every test.

Log only critical, non-obvious information: created entity IDs, login URLs, key data inputs. Do not log navigation steps, button clicks, or confirmation of obvious actions.

---

## Waits

Only `wait_until_true` and `wait_until` are permitted. `time.sleep` and `page.wait_for_timeout` are forbidden without exception.

`wait_until_true` accepts `max_wait_time`, `retry_interval`, and `raise_exception=False`. Use `raise_exception=False` when the condition is optional or used for polling without failure.

`wait_until` is used for operations that must succeed, such as selecting a table row.

---

## Page Object Rules

All locators live in `ui_core/Pages/`. No `page.locator()` calls anywhere in tests or actions.

Every locator is defined in `__init__` via `self.init_element(selector)` and stored as an instance attribute.

Locator priority from best to last resort:
1. `data-test` attributes — always verify the exact value against the actual DOM, never guess from label text
2. Unique `id` attributes
3. CSS class selectors (e.g., `i.ff-dialog__close`)
4. Text-based selectors
5. XPath as a last resort

Vuetify toggle components render with `data-test="switch-*"`, not `checkbox-*`. A toggle that looks like a checkbox in the UI is a switch in the DOM. Always inspect before writing a locator.

Table elements are exposed as `@property` methods returning a `Table` instance, not as plain attributes.

---

## Action Rules

All UI interactions live in `ui_core/Actions/`. Every action method is `@staticmethod`.

Actions receive Page Objects as parameters and return Page Objects. They own all clicks, form fills, navigation waits, and Page Object instantiation.

**Tests must never:**
- Call `.click()`, `.sendkey()`, `.clear()`, or any other mutating method on a Page Object element
- Instantiate a Page Object directly (`SomePage(browser)`) — always receive it as a return value from an Action
- Call `wait_until_true` or `wait_until` for navigation or page-load purposes — those waits belong in the Action that triggers the navigation

**Tests may:**
- Read `.is_visible` on a Page Object element (read-only property, no side effects)
- Read `.get_text()` on a Page Object element for assertions
- Call `wait_until_true` to poll an assertion value — for example, waiting for a field to display the expected text after a background update

The boundary: if the lambda in a `wait_until_true` call triggers a side effect or waits for the page to become ready after an action, it belongs in the Action. If the lambda simply checks whether an expected value has appeared, it may stay in the test.

---

## AAA Structure

**Arrange** — Create all test data via API (DataProviders, Builders). Set any fields on the built object before any UI interaction begins.

**Act** — Log in, navigate, and perform the user flow entirely through Action method calls. No element interactions in the test.

**Assert** — Check outcomes using `.is_visible`, `.get_text()`, API re-fetches via `ff_client`, and URL inspection. Keep assertions grouped and focused on the single logical outcome being tested.

---

## Workflow for Adding New UI Coverage

When a test requires a UI element that does not yet have a locator or an action method:

1. Inspect the actual DOM to find the correct selector. Do not guess.
2. Add the locator to the appropriate Page Object in `ui_core/Pages/` as a new `self.init_element(...)` attribute.
3. Add a new `@staticmethod` to the appropriate Actions class in `ui_core/Actions/` that performs the interaction and returns the next Page Object.
4. Write the test calling only Action methods and asserting on the returned state.

---

## Pre-Generation Checklist

- Test function signature: all parameters typed with `Any`, return type `-> None`
- First two lines: `unpack_logger` and `setup_test_context`
- AAA structure clearly separated: Arrange (API), Act (Actions), Assert
- All locators in `ui_core/Pages/` — zero raw selectors in tests or actions
- Zero `.click()`, `.sendkey()`, or other element mutations in the test body
- Zero `SomePage(browser)` instantiation in the test body — received from Actions
- Navigation and load waits are inside Action methods, not in the test
- `wait_until_true` in tests only when polling an expected assertion value
- `data-test` values verified against actual DOM, not guessed
- No `time.sleep` or `wait_for_timeout` anywhere
- No comments, no docstrings, no TODOs
- No hard-coded credentials — use `users.ca_user`, `users.admin_user`, etc.
- Existing DataProviders and Builders used for data creation — no inline dicts or raw objects in tests
- `log_info` used only for meaningful events: created IDs, key inputs, non-obvious state

---

## Forbidden — Plain List

- Docstrings on any function
- Inline comments
- `time.sleep()` or `page.wait_for_timeout()`
- `page.locator()` calls in tests or actions
- Any element method call (`.click()`, `.sendkey()`, etc.) in a test function
- Instantiating a Page Object in a test function
- Navigation waits (`wait_until_true` for page readiness) in a test function
- Guessed `data-test` locator values — inspect the DOM first
- Hard-coded credentials or environment-specific values
- TODOs, placeholders, or `pass` bodies
- Inline dict/object construction instead of Builders

---

## Common DataProviders

- `PatientDataProvider` — `create_patient`, `create_patient_with_tc`, `create_patient_with_empty_dob`
- `AssessmentDataProvider` — `create_assessment`
- `EndoAssessmentDataProvider` — `create_assessment`, `create_assessment_with_image`

## Common Builders

- `AssessmentBuilder` — `create_default_magenta`, `create_default_embryo_grade`, `create_with_donor_info`
- `EndometriumAssessmentBuilder` — `create_default_endometrium`, `create_with_hormone_replacement`, `create_with_surrogate`, `create_without_thickness`
- `PatientBuilder` — `.build()`, `create_default_patient()`

## Common Actions

- `BaseActions` — `login`, `navigate_to_all_assessments`, `navigate_to_endometrium_assessments`
- `AssessmentActions` — `create_assessment`, `search_assessment_by_patient_name`, `edit_patient`, `verify_assessment_details`
- `EndometriumAssessmentActions` — `add_endo_assessment`, `fill_assessment_details`, `fill_all_fields_and_save`, `navigate_to_assessment_from_created_popup`, `edit_patient`, `verify_assessment_details`
- `PatientActions` — `navigate_to_patient`

---

## Workflow Summary

1. Read `CODING_STANDARDS_FOR_AGENT.md` for code quality rules
2. Find the closest existing test file and read it — match its exact structural pattern
3. Identify the DataProvider and Builder for the Arrange phase
4. Identify the Actions class for the Act phase — add new methods if the flow does not exist yet
5. Add any missing locators to the correct Page Object after inspecting the actual DOM
6. Write the test following AAA with zero element interactions in the test body
7. Run the pre-generation checklist before finalising
