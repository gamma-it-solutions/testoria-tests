# Test Case Template

Use this template for all new E2E regression test cases. Copy the entire section and fill in all required fields.

---

## Test Case ID Format

- **Format**: `[SUITE-NNNN]` where SUITE is a module code (e.g., AUTH, PROJ, SUITE, CASE, RUN, REPORT, USER, E2E)
- **Examples**: `AUTH-0001`, `PROJ-0025`, `E2E-CRITICAL-001`

---

## Complete Template

```markdown
## [TEST_CASE_ID]: [Test Case Title]

**Suite:** [Which module/suite this belongs to]
**Category:** [Happy Path | Edge Case | Error Handling | Data Integrity | Integration]
**Priority:** [Critical | High | Medium | Low]
**Feature:** [Which feature(s) this tests]
**Related Features:** [Other related features]
**Updated:** [YYYY-MM-DD]

### Test Purpose
One or two sentences describing what this test validates and why it's important.

### Preconditions
- [Precondition 1 - describe initial state]
- [Precondition 2]
- [Any data/users that must exist]
- [Any permissions required]

### Test Steps

| # | Action | Expected Result |
|---|--------|-----------------|
| 1 | [Clear, specific action user takes] | [What happens immediately after this action] |
| 2 | [Next action] | [Expected result] |
| 3 | [Continue...] | [Continue...] |

**Example Format:**
| # | Action | Expected Result |
|---|--------|-----------------|
| 1 | Click [Create Project] button on dashboard | Modal form appears with empty Name and Description fields |
| 2 | Enter "Test Project" in Name field | Text appears in field |
| 3 | Click [Save] button | Modal closes, new project appears in project list with name "Test Project" |

### Verification Points
- [ ] [Primary assertion - what should be true after test completes]
- [ ] [Secondary assertion - additional validation]
- [ ] [Optional - data consistency check]

**Example:**
- [ ] New project is visible in project list with correct name
- [ ] Project has correct creation timestamp
- [ ] User can navigate into project and create test suites

### Postconditions
- [State after test completes]
- [Data cleanup instructions if needed]
- [Any resets required for next test]

**Example:**
- Delete created project via project settings
- Verify project no longer in project list

### Notes
- [Any special considerations]
- [Browser/OS specific requirements if any]
- [Links to related tests or documentation]
- [Known issues or limitations]

---
```

## Filled Example

```markdown
## AUTH-0001: Successful Login with Valid Credentials

**Suite:** Authentication & User Management
**Category:** Happy Path
**Priority:** Critical
**Feature:** User Authentication
**Related Features:** Session Management, Dashboard Access
**Updated:** 2026-06-09

### Test Purpose
Validates that users can successfully authenticate with valid credentials and access the authenticated portion of the application.

### Preconditions
- User account exists with username: "admin" and password: "Admin123"
- User is logged out (not on authenticated pages)
- Browser cookies/session storage is cleared

### Test Steps

| # | Action | Expected Result |
|---|--------|-----------------|
| 1 | Navigate to https://testoria.gammait.net | Login page displays with username and password fields |
| 2 | Enter "admin" in username field | Username appears in field |
| 3 | Enter "Admin123" in password field | Password field shows dots (masked) |
| 4 | Click [Login] button | Page shows loading indicator briefly |
| 5 | Wait for page load | Redirected to Dashboard, shows "Welcome Admin" in top-right |
| 6 | Verify left sidebar | Sidebar shows: Dashboard, Projects, Test Cases, Test Runs, Reports, Users |

### Verification Points
- [ ] Successfully redirected to Dashboard URL
- [ ] User name "Admin" visible in top-right user menu
- [ ] All expected navigation items visible in left sidebar
- [ ] No error messages displayed
- [ ] Page fully loaded without console errors

### Postconditions
- User remains logged in for subsequent tests
- Session cookie is set and valid

### Notes
- Test uses admin credentials by default
- If testing with non-admin users, adjust expected navigation items accordingly
- Related tests: AUTH-0002 (failed login), AUTH-0003 (logout)

---
```

## Test Case Checklist

Before submitting a test case, verify:

- [ ] **ID Format**: Follows `[SUITE-NNNN]` format
- [ ] **Title**: Action-oriented, describes what is being tested
- [ ] **Suite**: Clearly categorized
- [ ] **Category**: Correctly labeled (Happy Path, Edge Case, Error, Data, Integration)
- [ ] **Priority**: Set appropriately (Critical for core features, High for important features, etc.)
- [ ] **Purpose**: Clear one-liner explaining why this test matters
- [ ] **Preconditions**: Specific and repeatable (not vague like "system is ready")
- [ ] **Steps**: Numbered, clear actions → expected results
- [ ] **Verification**: Specific assertions that can be checked
- [ ] **Postconditions**: Clear cleanup and final state
- [ ] **Notes**: Any relevant context or gotchas documented
- [ ] **No Dependencies**: Test doesn't require other tests to run first (data setup in preconditions)
- [ ] **Clarity**: A new person could run this test without asking questions

## Common Mistakes to Avoid

❌ **Vague Steps**
- "Create a project" → ✅ "Click [Create Project], enter name, click [Save]"

❌ **Missing Expected Results**
- Step says "Click button" without saying what should happen

❌ **Dependent Tests**
- "Run after AUTH-0001" → ✅ Set up own authentication in preconditions

❌ **Unclear Assertions**
- "Works correctly" → ✅ "New project visible in list with correct name and timestamp"

❌ **Environment-Specific**
- "Use the test database" → ✅ Specify which environment in notes if critical

---

## Test Case Statistics Goal

Target distribution for 100+ test cases:

- **Happy Path**: ~40-50 tests
- **Edge Cases**: ~20-25 tests  
- **Error Handling**: ~15-20 tests
- **Data Integrity**: ~10-15 tests
- **Integration/E2E**: ~5-10 tests

**Total**: 100+ comprehensive test cases

