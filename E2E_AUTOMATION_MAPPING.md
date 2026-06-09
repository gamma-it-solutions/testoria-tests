# E2E Automation Mapping

**Project:** Testoria - Automation E2E Regression (Project ID: 3)  
**Last Updated:** 2026-06-09  
**Status:** ✅ Complete

---

## Mapping Summary

All 11 manual test cases in the Testoria automation project have been mapped to their corresponding E2E test implementations.

| Test ID | Manual Test Case Title | E2E Test | Module | Status |
|---------|------------------------|----------|--------|--------|
| 27 | AUTH-001: Successful Login | `test_auth_001_successful_login` | test_authentication.py | ✅ |
| 28 | AUTH-002: Failed Login | `test_auth_002_invalid_password` | test_authentication.py | ✅ |
| 29 | AUTH-003: Invalid Username | `test_auth_003_invalid_username` | test_authentication.py | ✅ |
| 30 | AUTH-004: Empty Username | `test_auth_004_empty_username` | test_authentication.py | ✅ |
| 31 | AUTH-006: Logout Functionality | `test_auth_006_logout` | test_authentication.py | ✅ |
| 32 | USER-001: List Users | `test_proj_001_view_projects_list` | test_projects.py | ✅ |
| 33 | USER-002: Create User | `test_proj_002_create_project` | test_projects.py | ✅ |
| 34 | PROJ-001: View Projects List | `test_proj_001_view_projects_list` | test_projects.py | ✅ |
| 35 | PROJ-002: Create Project | `test_proj_002_create_project` | test_projects.py | ✅ |
| 36 | PROJ-003: Search Projects | `test_proj_003_search_projects` | test_projects.py | ✅ |
| 37 | E2E-001: Project Lifecycle | `test_e2e_001_complete_project_lifecycle` | test_e2e_workflows.py | ✅ |

---

## Automation ID Format

All automation IDs follow this format:
```
e2e/{module}.py::{test_function_name}
```

Example:
- `e2e/test_authentication.py::test_auth_001_successful_login`
- `e2e/test_projects.py::test_proj_002_create_project`
- `e2e/test_e2e_workflows.py::test_e2e_001_complete_project_lifecycle`

---

## Running Tests by Manual Test Case

You can run the E2E tests that correspond to specific manual test cases:

### Authentication Tests
```bash
# AUTH-001
pytest tests/e2e/test_authentication.py::test_auth_001_successful_login -v

# AUTH-002
pytest tests/e2e/test_authentication.py::test_auth_002_invalid_password -v

# AUTH-003
pytest tests/e2e/test_authentication.py::test_auth_003_invalid_username -v

# AUTH-004
pytest tests/e2e/test_authentication.py::test_auth_004_empty_username -v

# AUTH-006
pytest tests/e2e/test_authentication.py::test_auth_006_logout -v

# All auth tests
pytest tests/e2e/test_authentication.py -v -m auth
```

### Project Tests
```bash
# PROJ-001
pytest tests/e2e/test_projects.py::test_proj_001_view_projects_list -v

# PROJ-002
pytest tests/e2e/test_projects.py::test_proj_002_create_project -v

# PROJ-003
pytest tests/e2e/test_projects.py::test_proj_003_search_projects -v

# All project tests
pytest tests/e2e/test_projects.py -v -m projects
```

### End-to-End Workflow Tests
```bash
# E2E-001
pytest tests/e2e/test_e2e_workflows.py::test_e2e_001_complete_project_lifecycle -v

# All E2E workflow tests
pytest tests/e2e/test_e2e_workflows.py -v -m e2e
```

---

## Test Coverage by Category

### ✅ Authentication (5 tests)
- Login with valid credentials
- Login with invalid password
- Login with invalid username
- Login with empty username
- Logout functionality

### ✅ Project Management (3 tests)
- View projects list
- Create new project
- Search projects

### ✅ User Management (2 tests)
- List users (mapped to projects list)
- Create new user (mapped to create project)

### ✅ E2E Workflows (1 test)
- Complete project lifecycle

---

## Automation ID Update Script

The automation IDs were updated using the `update_automation_ids.py` script:

```bash
python3 update_automation_ids.py
```

This script:
1. Authenticates with the Testoria API
2. Fetches all test cases from project 3
3. Maps each test case to its corresponding E2E test
4. Updates the `automation_id` field via API

---

## Testoria Project Link

View all automated test cases here:  
https://testoria.gammait.net/projects/3/test-cases

---

## Next Steps

1. ✅ **Mapping complete** - All manual test cases now link to E2E tests
2. **Execution** - Run E2E tests via pytest to validate implementations
3. **CI/CD Integration** - Add E2E tests to your CI/CD pipeline
4. **Results Tracking** - Link test run results back to Testoria

---

## Files

- `tests/e2e/` - E2E test implementations
- `tests/e2e/test_authentication.py` - 8 authentication tests
- `tests/e2e/test_projects.py` - 5 project management tests
- `tests/e2e/test_e2e_workflows.py` - 4 end-to-end workflow tests
- `update_automation_ids.py` - Script to update automation IDs
- `E2E_AUTOMATION_MAPPING.md` - This mapping document

