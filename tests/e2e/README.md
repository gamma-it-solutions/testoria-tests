# Testoria E2E Test Suite

Comprehensive end-to-end test suite using Playwright for the Testoria test management platform.

## Quick Start

### Prerequisites

```bash
# Install dependencies
pip install -r requirements.txt
playwright install

# Set up environment
cp .env.example .env
# Edit .env with your test environment details
```

### Run All E2E Tests

```bash
# Run all E2E tests
pytest tests/e2e/ -v

# Run with headless browser (default)
pytest tests/e2e/ -v --headless

# Run with visible browser (for debugging)
pytest tests/e2e/ -v --no-headless

# Run specific test file
pytest tests/e2e/test_authentication.py -v

# Run specific test function
pytest tests/e2e/test_authentication.py::test_auth_001_successful_login -v

# Run tests matching pattern
pytest tests/e2e/ -k "auth" -v

# Run with custom timeout
pytest tests/e2e/ -v --timeout=60
```

### Run by Category

```bash
# Run only authentication tests
pytest tests/e2e/ -m auth -v

# Run only critical tests
pytest tests/e2e/ -m critical -v

# Run only project tests
pytest tests/e2e/ -m projects -v

# Run all E2E tests
pytest tests/e2e/ -m e2e -v

# Run non-slow tests
pytest tests/e2e/ -m "not slow" -v
```

## Test Structure

### Files

- **conftest.py** - Pytest fixtures and configuration
- **pages.py** - Page Object Model (POM) classes
- **test_authentication.py** - Auth tests (8 tests)
- **test_projects.py** - Project management tests (5 tests)
- **test_e2e_workflows.py** - End-to-end workflow tests (4 tests)

### Total Tests

- **17 E2E tests** covering critical user workflows
- **8 authentication tests**
- **5 project management tests**
- **4 end-to-end workflow tests**

## Test Coverage

### Authentication (8 tests)
- ✅ AUTH-001: Successful login
- ✅ AUTH-002: Invalid password
- ✅ AUTH-003: Invalid username
- ✅ AUTH-004: Empty username
- ✅ AUTH-005: Empty password
- ✅ AUTH-006: Logout
- ✅ AUTH-007: Session persistence
- ✅ AUTH-008: Protected routes

### Projects (5 tests)
- ✅ PROJ-001: View projects list
- ✅ PROJ-002: Create project
- ✅ PROJ-003: Search projects
- ✅ PROJ-004: Project details
- ✅ PROJ-005: Delete project

### E2E Workflows (4 tests)
- ✅ E2E-001: Complete project lifecycle
- ✅ E2E-002: Hierarchy navigation
- ✅ E2E-003: UI-based workflow
- ✅ E2E-004: Data consistency

## Configuration

### Environment Variables (.env)

```ini
# Testoria URLs
FEATURE_LINK=https://testoria.gammait.net
FEATURE_API_LINK=https://api.testoria.gammait.net

# Test credentials
FEATURE_ADMIN_USERNAME=admin
FEATURE_ADMIN_PASSWORD=Admin123
```

### Pytest Configuration

Located in `pytest.ini`:

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
timeout = 300
markers =
    e2e: E2E tests
    auth: Authentication tests
    projects: Project management tests
    critical: Critical path tests
    slow: Slow running tests
```

## Page Object Model (POM)

The test suite uses POM pattern for maintainability:

```python
from pages import LoginPage, ProjectsPage

# Usage
login_page = LoginPage(page, BASE_URL)
login_page.navigate()
login_page.login("admin", "password")

projects_page = ProjectsPage(page, BASE_URL)
projects_page.click_create()
```

### Available Page Objects

- **BasePage** - Base class with common methods
- **LoginPage** - Login/logout functionality
- **DashboardPage** - Main dashboard
- **ProjectsPage** - Projects list
- **ProjectDetailPage** - Project detail view
- **TestCasesPage** - Test cases list
- **TestRunsPage** - Test runs list
- **ReportsPage** - Reports view
- **UsersPage** - Users management
- **ModalDialog** - Modal dialog interactions
- **FormHelper** - Form filling utilities

## Fixtures

### Session Fixtures

- **browser** - Chromium browser instance (session-scoped)

### Test Fixtures

- **context** - Browser context (test-scoped, auto-cleanup)
- **page** - Fresh page instance (test-scoped, auto-cleanup)
- **admin_page** - Pre-authenticated admin page
- **api_token** - Admin API authentication token
- **api_client** - HTTP client with auth for API calls

## Running Tests in CI/CD

### GitHub Actions

```yaml
- name: Run E2E Tests
  run: |
    pytest tests/e2e/ -v --junit-xml=test-results.xml
```

### Docker

```bash
docker run -it testoria-tests pytest tests/e2e/ -v
```

## Debugging

### View Browser

```bash
# Run with visible browser for debugging
pytest tests/e2e/test_authentication.py::test_auth_001_successful_login -v --no-headless
```

### Take Screenshots

```python
# In test code
page.screenshot(path="screenshots/debug.png")
```

### Enable Trace

```bash
# Record trace for debugging
pytest tests/e2e/ --trace=on
```

### Print Debug Info

```python
# In test code
print(f"Current URL: {page.url}")
print(f"Page content: {page.content()}")
```

## Troubleshooting

### Tests fail with timeout

- Increase timeout in pytest.ini
- Check if Testoria is responding
- Verify network connectivity

### Tests fail on navigation

- Check BASE_URL in .env
- Verify login credentials are correct
- Check if page selectors have changed

### Tests fail intermittently (flaky)

- Add explicit waits: `page.wait_for_timeout(1000)`
- Use `page.wait_for_load_state("networkidle")`
- Verify test data is unique (use timestamps)

### API calls fail

- Verify API_BASE_URL in .env
- Check authentication token
- Verify test user has permissions

## Best Practices

1. **Use Page Objects** - Encapsulate page interactions
2. **Independent Tests** - Each test creates own test data
3. **Clear Assertions** - Specific expected results
4. **Proper Waits** - Use `wait_for_load_state()` not `sleep()`
5. **Unique Data** - Use timestamps to avoid conflicts
6. **Error Handling** - Handle missing elements gracefully
7. **Screenshots** - Take on failure for debugging

## Performance

- **Test suite runtime**: ~2-3 minutes (17 tests)
- **Single test**: ~10-30 seconds average
- **Critical tests**: <30 seconds

## Next Steps

1. ✅ Run tests locally
2. ⏭️ Add to CI/CD pipeline
3. ⏭️ Expand test coverage
4. ⏭️ Create test reports

## Files & Resources

- **conftest.py** - Pytest configuration and fixtures
- **pages.py** - Page Object Model classes
- **test_*.py** - Test files
- **pytest.ini** - Pytest configuration (root)
- **requirements.txt** - Python dependencies
- **.env** - Environment configuration

## Support

For issues or questions:
1. Check test output and screenshots
2. Review docs/TESTING_STRATEGY.md
3. Check conftest.py fixtures
4. See pages.py for available page objects

---

**Ready to test?** Run:
```bash
pytest tests/e2e/ -v
```
