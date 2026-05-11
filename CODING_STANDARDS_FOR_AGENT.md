# Test Automation Coding Standards

Generate **production-quality test automation code** following senior-level Python QA best practices.

---

## 1. Code Quality Rules

### 1.1 Self-Documenting Code - NO Comments/Docstrings

**🔴 ZERO TOLERANCE: NO comments or docstrings under ANY circumstances.**

**FORBIDDEN:**
- ❌ Inline comments
- ❌ Docstrings (functions, classes, methods)
- ❌ TODO/FIXME/NOTE/HACK
- ❌ Commented-out code

**✓ USE INSTEAD:**
- Clear, descriptive names (functions, variables, parameters)
- Type hints
- Small, focused functions

**Example:**
```python
def verify_assessment_linked_to_correct_patient(assessment_id: str, expected_patient_id: str, ff_client) -> bool:
    assessment = ff_client.assessments.get_assessment_by_id(assessment_id)
    return assessment.patient_id == expected_patient_id
```

### 1.2 Type Hints Required

```python
from typing import List, Dict, Optional, Tuple

def create_assessments_for_products(
    patient_id: str,
    products: List[Products],
    ff_client: ApiFacade
) -> List[AssessmentDetails]:
    return [AssessmentDataProvider.create_assessment(ff_client, user, product)[0] for product in products]
```

### 1.3 Explicit Over Clever

```python
def is_qc_approval_required(error_ratio: float, warning_ratio: float) -> bool:
    high_error_threshold = 0.30
    return error_ratio > high_error_threshold or warning_ratio > high_error_threshold
```

---

## 2. SOLID Principles

### Single Responsibility

```python
def create_patient(user: AuthUser, ff_client: ApiFacade) -> Patient:
    patient = PatientBuilder().create_default_patient()
    return ff_client.patients.create_patient(patient, user)

def create_patient_with_treatment(user: AuthUser, ff_client: ApiFacade) -> Tuple[Patient, Treatment]:
    patient = create_patient(user, ff_client)
    treatment = create_treatment_cycle(patient.external_id, ff_client)
    return patient, treatment
```

### DRY - Use Fixtures

```python
@pytest.fixture(scope="function")
def patient_with_assessment(setup) -> Tuple[Patient, AssessmentDetails]:
    users, link, ff_client, static_data = setup_test_context(setup)
    return AssessmentDataProvider.create_assessment(ff_client, users.ca_user, Products.Magenta_IVF)
```

---

## 3. Testing Best Practices

### 3.1 Descriptive Test Names

```python
def test_reassign_assessment_to_different_patient_updates_patient_id()
def test_cannot_delete_assessment_with_generated_report()
def test_qc_approval_required_when_error_ratio_exceeds_30_percent()
```

### 3.2 Arrange-Act-Assert Pattern

```python
def test_update_patient_dob_persists_to_database(browser, logger, setup):
    logger, log_info = unpack_logger(logger)
    users, link, ff_client, static_data = setup_test_context(setup)

    patient = PatientDataProvider.create_patient_with_tc(users.ca_user, ff_client)
    new_dob = "1990-05-15"

    home_page = BaseActions.login(browser, users.ca_user, link)
    PatientActions.update_dob(home_page, patient.external_id, new_dob)

    updated_patient = ff_client.patients.get_patient(patient.external_id)
    assert updated_patient.date_of_birth == new_dob
```

### 3.3 Parametrize for Data-Driven Tests

```python
@pytest.mark.parametrize("product", [Products.Magenta_IVF, Products.Violet_Cryo, Products.Rose])
def test_assessment_creation_for_product(product: Products, setup, ff_client):
    users, link, ff_client, static_data = setup_test_context(setup)
    patient, assessment = AssessmentDataProvider.create_assessment(ff_client, users.ca_user, product)
    assert assessment.product.product_type_id == product.value[0]
```

---

## 4. Playwright - Page Object Model (MANDATORY)

### 4.1 Three-Layer Architecture

**CRITICAL RULES:**

1. **ALL locators** → Page Objects (`ui_core/Pages/`)
2. **ALL UI interactions** → Actions (`ui_core/Actions/`)
3. **Tests** → Call Actions + verify outcomes
4. **NO `page.locator()` or `browser.page` in Actions/Tests**
5. **NO comments/docstrings**

**✓ GOOD:**

```python
class AssessmentDetailedPage(BasePage):
    def __init__(self, browser):
        super().__init__(browser)
        self.delete_button = self.init_element("button[data-testid='delete-assessment']")
        self.first_oocyte_more_action = self.init_element('xpath=(//span[@class="oocyte-image-more-action"])[1]')


class AssessmentActions:
    @staticmethod
    def delete_assessment(assessment_page):
        assessment_page.delete_button.click()
        wait_until_true(lambda: assessment_page.confirm_dialog.is_visible, max_wait_time=5)
        assessment_page.confirm_button.click()


def test_delete_assessment(browser, setup):
    assessment_page = AssessmentActions.navigate_to_assessment(...)
    AssessmentActions.delete_assessment(assessment_page)
    assert not assessment_page.delete_button.is_visible
```

**✗ FORBIDDEN:**

```python
# Direct page.locator() in Actions
assessment_page.page.locator('text="Delete"').click()  # WRONG

# Direct element interaction in test
browser.click("button[data-testid='delete']")  # WRONG
```

### 4.2 Explicit Waits - MANDATORY

**🔴 CRITICAL: Use `wait_until_true` ONLY. NO `sleep()` or `wait_for_timeout()`**

**✓ REQUIRED:**
```python
from ui_core.Pages.WaitUntil import wait_until_true

wait_until_true(lambda: self.table_body.is_visible(), max_wait_time=5)
wait_until_true(lambda: upload_button.is_enabled(), max_wait_time=15)
wait_until_true(lambda: not self.modal.is_visible(), max_wait_time=30)
wait_until_true(lambda: self.get_row_count() > 0, max_wait_time=10)
```

**✗ ABSOLUTELY FORBIDDEN:**
```python
import time
time.sleep(5)  # REJECTED
self.page.wait_for_timeout(1000)  # REJECTED
```

### 4.3 Stable Locators Priority

1. `data-testid` (best)
2. Unique IDs
3. Text content (stable labels)
4. XPath (last resort)

```python
self.submit_button = self.init_element("[data-testid='submit-form']")
self.patient_name = self.init_element("#patient-name-input")
self.save_button = self.init_element("button:has-text('Save')")
```

---

## 5. API Testing

### Builder Pattern
```python
assessment = (
    AssessmentBuilder(patient.external_id, treatment.cycle_id, static_data)
    .with_product(Products.Magenta_IVF)
    .with_images(image_list)
    .build()
)
```

### Use Facade Pattern
```python
assessment = ff_client.assessments.get_assessment_by_id(assessment_id)
```

---

## 6. Logging

**Log critical information only:**

```python
log_info(logger, f"Created assessment {assessment.id} for patient {patient.external_id}")
log_info(logger, f"QC approval required: error_ratio={error_ratio:.2%}")
```

**Avoid verbose logging:**
```python
log_info(logger, "Starting test")  # NO
log_info(logger, "Users retrieved")  # NO
```

---

## 7. Forbidden Patterns

### ✗ NO Placeholder Code
```python
def test_new_feature():
    # TODO: Implement
    pass
```

### ✗ NO time.sleep() or wait_for_timeout()
```python
time.sleep(5)  # FORBIDDEN
page.wait_for_timeout(1000)  # FORBIDDEN
```

### ✗ NO Hard-coded Credentials
```python
username = "admin@example.com"  # FORBIDDEN
users, link, ff_client, _ = setup_test_context(setup)  # CORRECT
```

### ✗ NO Commented-out Code

### ✗ NO Silent Exception Swallowing

```python
try:
    do_something()
except Exception:
    pass  # FORBIDDEN — hides bugs silently
```

**✓ USE INSTEAD:**
```python
try:
    return self.page.evaluate("() => window.__value || null")
except Exception:
    return None

try:
    element.click()
except TimeoutError:
    return False
```

- Use specific exception types when possible (`TimeoutError`, `ValueError`)
- Always return a meaningful value or re-raise — never bare `pass`
- Limit `try` blocks to the single call that can realistically fail

---

## 8. PEP 8

- **Line length**: Max 120 characters
- **Naming**: `snake_case` (functions/vars), `PascalCase` (classes), `UPPER_SNAKE_CASE` (constants)
- **Imports**: Grouped (stdlib, third-party, local)
- **Whitespace**: 2 blank lines between functions

---

## 9. Project Structure

```
tests/              # Test functions only
api_core/           # API interactions
ui_core/Pages/      # Locators + element operations
ui_core/Actions/    # Business logic using Pages
utils/              # Shared utilities
```

---

## 10. Production Template

```python
from typing import Tuple
import pytest
from api_core.PatientDataProvider import PatientDataProvider
from api_core.AssessmentDataProvider import AssessmentDataProvider
from api_core.Enums.Products import Products
from ui_core.Actions.BaseActions import BaseActions
from ui_core.Actions.AssessmentActions import AssessmentActions
from utils.test_helpers import unpack_logger, setup_test_context


def test_reassign_assessment_updates_patient_linkage(browser, logger, setup):
    logger, log_info = unpack_logger(logger)
    users, link, ff_client, static_data = setup_test_context(setup)

    patient_original = PatientDataProvider.create_patient_with_tc(users.ca_user, ff_client)
    patient_target = PatientDataProvider.create_patient_with_tc(users.ca_user, ff_client)
    _, assessment = AssessmentDataProvider.create_assessment(ff_client, users.ca_user, Products.Magenta_IVF, patient_original)

    home_page = BaseActions.login(browser, users.ca_user, link)
    assessment_page = AssessmentActions.navigate_to_assessment(home_page, assessment.id)
    AssessmentActions.reassign_to_patient(assessment_page, patient_target.external_id)

    updated_assessment = ff_client.assessments.get_assessment_by_id(assessment.id)
    assert updated_assessment.patient_id == patient_target.external_id
```

---

## Pre-Generation Checklist

- [ ] Descriptive test name
- [ ] Type hints on all functions
- [ ] AAA pattern (Arrange-Act-Assert)
- [ ] **POM strictly followed** (locators in Pages, interactions in Actions)
- [ ] No `page.locator()` in Actions/Tests
- [ ] `wait_until_true` with conditions (NO `sleep`/`wait_for_timeout`)
- [ ] **NO comments, docstrings, or TODOs**
- [ ] No hard-coded credentials
- [ ] Fixtures for setup/teardown
- [ ] Existing utilities reused
- [ ] Production-ready (no placeholders)

---

## Summary

**Generate code that is:**

✓ Self-documenting through naming
✓ Production-ready
✓ Type-hinted
✓ AAA pattern
✓ SOLID/DRY principles
✓ Senior-level Python quality

**Zero tolerance for:**

✗ Comments or docstrings
✗ `time.sleep()` or `wait_for_timeout()`
✗ Placeholders/TODOs
✗ Hard-coded values
✗ Poor naming
