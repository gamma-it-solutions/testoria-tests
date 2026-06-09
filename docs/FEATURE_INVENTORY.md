# Feature Inventory: Backend APIs & Frontend Pages

**Date:** 2026-06-09  
**Scope:** Comprehensive mapping of Testoria features across API and UI layers

---

## Executive Summary

| Category | Count | Status |
|----------|-------|--------|
| **API Modules** | 14 | ✅ Documented |
| **API Endpoints** | 40+ | ✅ Extracted |
| **Frontend Pages** | 11 | ✅ Identified |
| **Core Features** | 8 | ✅ Mapped |

---

## 1. Core Feature Map

### Feature Hierarchy & API-to-UI Mapping

```
1. Authentication
   ├─ API Endpoints: /login, /refresh, /me, /logout
   ├─ Frontend Pages: auth/Login, auth/ForgotPassword
   └─ Test Coverage: ✅ 3 tests → needs 8 tests

2. User Management
   ├─ API Endpoints: /users (GET, POST, PUT, DELETE), /users/{id}
   ├─ Frontend Pages: users/UserList, users/UserForm, profile/Profile
   └─ Test Coverage: 🟡 3 tests → needs 12 tests

3. Project Management
   ├─ API Endpoints: /projects (GET, POST), /projects/{id} (GET, PUT, DELETE)
   ├─ Frontend Pages: projects/ProjectList, projects/ProjectDetail, projects/ProjectForm
   └─ Test Coverage: 🟡 10 tests → needs 15 tests

4. Test Suite Management
   ├─ API Endpoints: /test-suites/{id} (GET, PUT, DELETE)
   ├─ Frontend Pages: projects/SuiteList, test-cases/SuiteForm
   └─ Test Coverage: 🟡 8 tests → needs 12 tests

5. Test Case Management
   ├─ API Endpoints: /test-cases/{id} (GET, PUT, DELETE), /test-cases/export
   ├─ Frontend Pages: test-cases/CaseList, test-cases/CaseForm, test-cases/CaseDetail
   └─ Test Coverage: 🟡 12 tests → needs 18 tests

6. Test Execution & Results
   ├─ API Endpoints: /test-runs/{id} (GET, PUT, DELETE), /test-results/{id}
   ├─ Frontend Pages: test-runs/RunList, test-runs/RunForm, test-runs/RunDetail
   └─ Test Coverage: 🟡 9 tests → needs 18 tests

7. Reporting & Analytics
   ├─ API Endpoints: /dashboard, /metrics, /report, /custom-reports
   ├─ Frontend Pages: dashboard/Dashboard, reports/ReportList, reports/ReportDetail
   └─ Test Coverage: 🟡 6 tests → needs 15 tests

8. CI/CD Integration
   ├─ API Endpoints: /webhooks, /results/bulk, /badge
   ├─ Frontend Pages: settings/CIIntegration
   └─ Test Coverage: 🔴 1 test → needs 12 tests

9. Tags & Organization
   ├─ API Endpoints: /tags (GET, POST, DELETE)
   ├─ Frontend Pages: (integrated in test case forms)
   └─ Test Coverage: 🔴 3 tests → needs 10 tests

10. Milestones
    ├─ API Endpoints: /milestones/{id} (PUT, DELETE, restore)
    ├─ Frontend Pages: projects/MilestoneList, projects/MilestoneForm
    └─ Test Coverage: 🔴 4 tests → needs 10 tests
```

---

## 2. Backend API Inventory

### 2.1 Authentication Module (`auth.py`)

**Endpoints:**
```
POST   /api/v1/auth/login               # Login with credentials
POST   /api/v1/auth/refresh              # Refresh access token
GET    /api/v1/auth/me                   # Get current user info
POST   /api/v1/auth/logout               # Logout current user
```

**Request/Response Examples:**

```
POST /api/v1/auth/login
Request:
{
  "username": "admin",
  "password": "Admin123",
  "grant_type": "password"
}
Response (200):
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Test Scenarios:**
- ✅ Valid login
- ✅ Invalid password
- ❌ Invalid username
- ❌ Empty credentials
- ❌ SQL injection attempts
- ❌ Session timeout
- ❌ Token refresh failure

**Status:** Core feature, good API, needs more test coverage

---

### 2.2 User Management (`users.py`)

**Endpoints:**
```
GET    /api/v1/users                    # List users with pagination
POST   /api/v1/users                    # Create new user
GET    /api/v1/users/{user_id}          # Get user details
PUT    /api/v1/users/{user_id}          # Update user
DELETE /api/v1/users/{user_id}          # Delete user
GET    /api/v1/users/search             # Search users
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 50)
- `role`: Filter by role (admin, manager, user)
- `search`: Search in name/email

**Test Scenarios:**
- ✅ List users with pagination
- ❌ Create user with invalid email
- ❌ Create duplicate user
- ❌ Update user without permissions
- ❌ Delete user with active test runs
- ❌ Search with special characters
- ❌ Bulk user operations

**Status:** Partial coverage, missing edge cases and error handling

---

### 2.3 Projects (`projects.py`)

**Endpoints:**
```
GET    /api/v1/projects                 # List projects with pagination
POST   /api/v1/projects                 # Create new project
GET    /api/v1/projects/{project_id}    # Get project details
PUT    /api/v1/projects/{project_id}    # Update project
DELETE /api/v1/projects/{project_id}    # Delete project
POST   /api/v1/projects/{project_id}/restore  # Restore deleted project
GET    /api/v1/projects/{project_id}/stats    # Get project statistics
GET    /api/v1/stats                    # Get global statistics
```

**Query Parameters:**
- `page`, `page_size`: Pagination
- `archived`: Include archived projects (true/false)
- `search`: Search by name/description

**Test Scenarios:**
- ✅ Create project
- ✅ Edit project
- ✅ Delete project
- ❌ Duplicate project names
- ❌ Project name with special characters (256+ chars)
- ❌ Delete project with test suites (cascade delete)
- ❌ Restore deleted project
- ❌ Project permissions for non-admin

**Status:** Good coverage, missing edge cases

---

### 2.4 Test Suites (`test_suites.py`)

**Endpoints:**
```
GET    /api/v1/projects/{project_id}/test-suites     # List suites in project
POST   /api/v1/projects/{project_id}/test-suites     # Create suite in project
GET    /api/v1/test-suites/{suite_id}                # Get suite details
PUT    /api/v1/test-suites/{suite_id}                # Update suite
DELETE /api/v1/test-suites/{suite_id}                # Delete suite
POST   /api/v1/test-suites/{suite_id}/restore        # Restore deleted suite
```

**Test Scenarios:**
- ✅ Create suite in project
- ✅ Edit suite
- ✅ Delete suite
- ❌ Duplicate suite names in same project
- ❌ Delete suite with test cases (cascade)
- ❌ Suite ordering/positioning
- ❌ Bulk suite operations

**Status:** Partial coverage, needs integration tests

---

### 2.5 Test Cases (`test_cases.py`)

**Endpoints:**
```
GET    /api/v1/projects/{project_id}/test-cases      # List test cases
POST   /api/v1/projects/{project_id}/test-cases      # Create test case
GET    /api/v1/test-cases/{case_id}                  # Get case details
PUT    /api/v1/test-cases/{case_id}                  # Update test case
DELETE /api/v1/test-cases/{case_id}                  # Delete test case
POST   /api/v1/test-cases/{case_id}/restore          # Restore deleted case
GET    /api/v1/projects/{project_id}/test-cases/export  # Export to file
```

**Query Parameters:**
- `suite_id`: Filter by test suite
- `tag`: Filter by tag
- `search`: Search by title/description
- `page`, `page_size`: Pagination

**Request Example:**
```json
{
  "title": "User Login Flow",
  "description": "Test login with valid credentials",
  "preconditions": "User account exists",
  "steps": [
    {"step": "Click login", "expected": "Form appears"},
    {"step": "Enter credentials", "expected": "Fields filled"}
  ],
  "type": "manual",
  "priority": "high",
  "tags": ["critical", "auth"]
}
```

**Test Scenarios:**
- ✅ Create test case
- ✅ Edit test case
- ✅ Delete test case
- ❌ Very long steps (100+ steps)
- ❌ Long title/description (1000+ chars)
- ❌ Duplicate test cases
- ❌ Bulk import test cases
- ❌ Export and reimport consistency

**Status:** Partial coverage, needs data integrity tests

---

### 2.6 Test Runs (`test_runs.py`)

**Endpoints:**
```
GET    /api/v1/projects/{project_id}/test-runs       # List test runs
POST   /api/v1/projects/{project_id}/test-runs       # Create test run
GET    /api/v1/test-runs/{run_id}                    # Get run details
PUT    /api/v1/test-runs/{run_id}                    # Update run
DELETE /api/v1/test-runs/{run_id}                    # Delete run
POST   /api/v1/test-runs/{run_id}/restore            # Restore run
POST   /api/v1/test-runs/{run_id}/close              # Close run
GET    /api/v1/test-runs/{run_id}/progress           # Get run progress
PUT    /api/v1/test-runs/{run_id}/test-cases         # Add/remove test cases
```

**Test Scenarios:**
- ✅ Create test run
- ✅ Update run status
- ✅ Delete run
- ❌ Run with 0 test cases
- ❌ Run with 1000+ test cases
- ❌ Concurrent test case additions
- ❌ Progress calculation accuracy
- ❌ Run state transitions

**Status:** Partial coverage, missing edge cases

---

### 2.7 Test Results (`test_results.py`)

**Endpoints:**
```
GET    /api/v1/test-results/{result_id}              # Get result details
PUT    /api/v1/test-results/{result_id}              # Update result
POST   /api/v1/test-runs/{run_id}/test-results       # Record result
GET    /api/v1/test-runs/{run_id}/results            # List run results
```

**Request Example:**
```json
{
  "test_case_id": 123,
  "status": "passed",
  "notes": "Test executed successfully",
  "started_at": "2026-06-09T10:00:00Z",
  "ended_at": "2026-06-09T10:05:00Z",
  "duration_seconds": 300
}
```

**Test Scenarios:**
- ✅ Record pass result
- ✅ Record fail result
- ❌ Result for non-existent test case
- ❌ Multiple results for same test case
- ❌ Result status transitions
- ❌ Duration/timing accuracy

**Status:** Weak coverage, needs more tests

---

### 2.8 Reports (`reports.py`)

**Endpoints:**
```
GET    /api/v1/projects/{project_id}/dashboard       # Dashboard metrics
GET    /api/v1/projects/{project_id}/metrics         # Project metrics
GET    /api/v1/test-runs/{run_id}/report             # Run report
POST   /api/v1/reports/custom                        # Create custom report
GET    /api/v1/reports/{report_id}                   # Get report details
```

**Response Example:**
```json
{
  "total_tests": 150,
  "passed": 135,
  "failed": 10,
  "skipped": 5,
  "pass_rate": 90.0,
  "total_duration": 3600,
  "last_run": "2026-06-09T10:00:00Z"
}
```

**Test Scenarios:**
- ✅ Get dashboard metrics
- ✅ Generate run report
- ❌ Report accuracy with various pass rates
- ❌ Report generation performance (1000+ cases)
- ❌ Custom report filters
- ❌ Report exports (CSV, PDF)

**Status:** Weak coverage, needs accuracy tests

---

### 2.9 Tags (`tags.py`)

**Endpoints:**
```
GET    /api/v1/tags                                  # List all tags
POST   /api/v1/tags                                  # Create tag
DELETE /api/v1/tags/{tag_id}                         # Delete tag
GET    /api/v1/tags/{tag_id}/usage                   # Get tag usage
```

**Test Scenarios:**
- ✅ Create tag
- ❌ Duplicate tag names
- ❌ Delete tag used by many cases
- ❌ Tag with special characters
- ❌ Bulk tagging operations

**Status:** Weak coverage, needs expansion

---

### 2.10 Milestones (`milestones.py`)

**Endpoints:**
```
GET    /api/v1/projects/{project_id}/milestones      # List milestones
POST   /api/v1/projects/{project_id}/milestones      # Create milestone
PUT    /api/v1/milestones/{milestone_id}             # Update milestone
DELETE /api/v1/milestones/{milestone_id}             # Delete milestone
POST   /api/v1/milestones/{milestone_id}/restore     # Restore milestone
```

**Test Scenarios:**
- ✅ Create milestone
- ❌ Milestone with past due date
- ❌ Milestone deadline handling
- ❌ Release milestone status
- ❌ Milestone-test case associations

**Status:** Weak coverage, needs more tests

---

### 2.11 CI Integration (`ci_integration.py`)

**Endpoints:**
```
POST   /api/v1/webhooks                              # Webhook receiver
POST   /api/v1/results/bulk                          # Bulk result submission
GET    /api/v1/runs/{run_id}/badge                   # Badge generation
```

**Test Scenarios:**
- ❌ Webhook signature validation
- ❌ Bulk result submission accuracy
- ❌ Badge generation with various pass rates
- ❌ CI status update synchronization
- ❌ Webhook retry/failure handling

**Status:** Very weak coverage, needs comprehensive tests

---

### 2.12 Defects (`defects.py`)

**Endpoints:**
```
POST   /api/v1/jira                                  # JIRA integration
POST   /api/v1/github                                # GitHub integration
POST   /api/v1/gitlab                                # GitLab integration
```

**Status:** Not tested, integration-specific

---

### 2.13 Files (`files.py`)

**Endpoints:**
```
GET    /api/v1/files/legacy/{attachment_id}         # Get attachment
POST   /api/v1/files                                 # Upload file
DELETE /api/v1/files/{file_id}                       # Delete file
```

**Status:** Basic file handling, minimal test coverage

---

### 2.14 WebSocket (`websocket.py`)

**Endpoints:**
```
GET    /api/v1/connection-token                      # Get WS token
POST   /api/v1/subscription-tokens                   # Get subscription token
```

**Status:** Real-time notifications, not currently tested

---

## 3. Frontend Pages Inventory

### 3.1 Authentication Pages

```
/auth/login                    - User login form
/auth/forgot-password         - Password reset request
/auth/reset-password          - Password reset form
```

**Components:**
- Login form with username/password
- Validation error messages
- "Forgot password" link
- Session management

**Test Coverage:**
- ✅ Login with valid credentials
- ✅ Login with invalid credentials
- ❌ Password reset flow
- ❌ Token expiration handling
- ❌ Concurrent login sessions

---

### 3.2 Dashboard Page

```
/dashboard                    - Main dashboard with metrics
```

**Components:**
- Project selector dropdown
- Pass rate trend chart
- Test run status donut chart
- Recent test runs list
- Quick actions buttons
- Widgets (configurable)

**Test Coverage:**
- ✅ Dashboard loads correctly
- ✅ Project switcher works
- ✅ Quick action buttons
- ❌ Chart accuracy with various data
- ❌ Widget configuration
- ❌ Empty state handling

---

### 3.3 Project Management Pages

```
/projects                     - Project list page
/projects/create              - Create new project form
/projects/{id}                - Project detail/dashboard
/projects/{id}/settings       - Project settings
/projects/{id}/members        - Project members/permissions
```

**Components:**
- Project list with search/filter
- Create/edit project forms
- Project overview page
- Test suite list
- Project settings panel

**Test Coverage:**
- ✅ View projects list
- ✅ Create project
- ✅ Edit project
- ✅ Delete project
- ❌ Project permissions management
- ❌ Member management
- ❌ Project templates

---

### 3.4 Test Suite Pages

```
/projects/{id}/suites         - Test suites list (in project detail)
/projects/{id}/suites/create  - Create suite modal
/suites/{id}/edit             - Edit suite modal
```

**Components:**
- Suite list with counts
- Create/edit suite forms
- Test case list per suite

**Test Coverage:**
- ✅ Create suite
- ✅ Edit suite
- ✅ Delete suite
- ❌ Suite ordering
- ❌ Bulk suite operations

---

### 3.5 Test Case Management Pages

```
/projects/{id}/test-cases     - Test cases list
/test-cases/create            - Create test case form
/test-cases/{id}              - Test case detail view
/test-cases/{id}/edit         - Edit test case form
```

**Components:**
- Test case list with filters
- Test case form (steps editor)
- Test case detail view
- Tags input
- Bulk actions

**Test Coverage:**
- ✅ View test cases list
- ✅ Create test case
- ✅ Edit test case
- ✅ Delete test case
- ❌ Bulk operations
- ❌ Import/export
- ❌ Duplicate detection

---

### 3.6 Test Run Pages

```
/projects/{id}/runs           - Test runs list
/runs/create                  - Create test run wizard
/runs/{id}                    - Run detail/execution page
/runs/{id}/results            - Run results view
```

**Components:**
- Test runs list with filters
- Create run wizard (multi-step)
- Run execution page
- Result recording interface
- Progress tracking

**Test Coverage:**
- 🟡 Create test run
- 🟡 Update run status
- 🟡 Record results
- ❌ Run execution flow accuracy
- ❌ Progress tracking
- ❌ Result validation

---

### 3.7 Reports Pages

```
/reports                      - Reports list/overview
/reports/{id}                 - Report detail view
/projects/{id}/metrics        - Project metrics dashboard
```

**Components:**
- Report type selector
- Filter/drill-down options
- Charts and graphs
- Export options
- Report scheduler

**Test Coverage:**
- 🟡 View reports
- 🟡 Generate report
- ❌ Report accuracy
- ❌ Chart rendering
- ❌ Export functionality
- ❌ Report scheduling

---

### 3.8 User Management Pages

```
/users                        - Users list
/users/create                 - Create user form
/users/{id}/edit              - Edit user form
/profile                      - Current user profile
/profile/settings             - Profile settings
```

**Components:**
- Users list with search
- Create/edit user forms
- Role assignment
- Permission settings
- Profile page

**Test Coverage:**
- ✅ List users
- ❌ Create user
- ❌ Edit user
- ❌ Delete user
- ❌ Role management
- ❌ Permission inheritance

---

### 3.9 Settings Pages

```
/settings                     - General settings
/settings/integrations        - CI/CD integrations
/settings/webhooks            - Webhook management
/settings/api-keys            - API key management
```

**Components:**
- Setting forms
- Integration configs
- Webhook management
- API key generation/revocation

**Test Coverage:**
- ❌ Settings CRUD
- ❌ Integration setup
- ❌ Webhook configuration
- ❌ API key generation

---

### 3.10 Profile Pages

```
/profile                      - User profile view
/profile/edit                 - Edit profile form
```

**Components:**
- User information display
- Edit profile form
- Change password form
- Preferences

**Test Coverage:**
- ❌ View profile
- ❌ Edit profile
- ❌ Change password
- ❌ Notification preferences

---

## 4. Test Coverage Gap Analysis

### Critical Gaps (Must Address)

| Gap | Impact | Effort | Priority |
|-----|--------|--------|----------|
| E2E workflows (Project → Suite → Case → Run → Result) | High | Medium | 🔴 CRITICAL |
| Edge cases (boundary, special chars, large data) | High | Medium | 🔴 CRITICAL |
| Error handling (invalid input, permissions, not found) | High | Medium | 🔴 CRITICAL |
| Data integrity (cascade delete, consistency) | Medium | Medium | 🟠 HIGH |
| CI/CD integration tests | Medium | High | 🟠 HIGH |
| Report accuracy verification | Medium | Medium | 🟠 HIGH |

### Module-Specific Gaps

```
Authentication:        ✅ Adequate (3/8)
User Management:       🟡 Partial  (3/12)
Projects:             🟡 Partial  (10/15)
Test Suites:          🟡 Partial  (8/12)
Test Cases:           🟡 Partial  (12/18)
Test Runs:            🟡 Partial  (9/18)
Reports:              🔴 Weak     (6/15)
CI Integration:       🔴 Weak     (1/12)
Tags:                 🔴 Weak     (3/10)
Milestones:           🔴 Weak     (4/10)
```

---

## 5. Recommended Test Case Allocation

### New Test Cases to Create (by priority)

| Category | Count | Modules |
|----------|-------|---------|
| **E2E Workflows** | 8-10 | Cross-module |
| **Edge Cases** | 20-25 | All modules |
| **Error Handling** | 15-20 | All modules |
| **Data Integrity** | 10-15 | Critical modules |
| **CI Integration** | 10-12 | CI/CD module |
| **Report Validation** | 10-12 | Reports module |
| **Permission Tests** | 8-10 | All modules |
| **Performance Tests** | 5-8 | Large data scenarios |

**Total New Cases:** 100-120 tests to reach comprehensive coverage

---

## 6. Implementation Roadmap

### Week 1-2: Foundation
- [ ] Refactor existing 67 tests to new template
- [ ] Move to new project in Testoria
- [ ] Create E2E workflow tests (8-10)
- [ ] Create edge case tests (15-20)

### Week 3: Error Handling & Data Integrity
- [ ] Create error handling tests (15-20)
- [ ] Create data integrity tests (10-15)
- [ ] Fill gaps in weak modules

### Week 4: Integration & Reports
- [ ] Create CI integration tests (10-12)
- [ ] Create report validation tests (10-12)
- [ ] Permission/role-based tests (8-10)

### Week 5+: Automation
- [ ] Implement API test automation
- [ ] Implement UI test automation (Playwright)
- [ ] Set up CI/CD integration
- [ ] Create reporting dashboard

---

## Next Steps

1. ✅ Complete feature inventory (this document)
2. Create 100+ new test cases using this inventory
3. Upload to new "Automation" project
4. Set up automated test execution
5. Create CI/CD integration

