"""
Seed script: creates natural-language test cases with steps in each sub-suite
of the Testoria Automation project and saves the node-id → case-id mapping
to StaticData_{ENV}.json.

Run after setup_automation_project.py:
    python -m scripts.seed_test_cases
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from api_core.api_facade import ApiFacade
from api_core.Objects.General.user import AuthUser
from api_core.Objects.General.test_case import TestCase, TestStep
from data.StaticData import StaticData


# ---------------------------------------------------------------------------
# Test case definitions
# Each entry: (pytest_node_id, title, priority, type, preconditions, steps)
# steps: list of (action, expected_result) tuples
# ---------------------------------------------------------------------------

def _steps(*pairs):
    return [TestStep(step=a, expected=e) for a, e in pairs]


AUTH_CASES = [
    (
        "tests/auth/test_auth.py::TestAuth::test_login_with_valid_credentials_returns_token",
        "Login with valid credentials returns authenticated user",
        "high", "automated",
        "Admin user exists with valid credentials configured in .env",
        _steps(
            ("Call GET /auth/me using the admin credentials",
             "Response is 200 OK with a user object"),
            ("Verify the returned username matches the configured admin username",
             "username field in response equals the admin username"),
        ),
    ),
    (
        "tests/auth/test_auth.py::TestAuth::test_login_with_invalid_credentials_fails",
        "Login with invalid credentials is rejected",
        "high", "automated",
        "API endpoint is accessible",
        _steps(
            ("Attempt to authenticate with username='wrong_user' and password='wrong_password'",
             "API returns 401 Unauthorized"),
            ("Verify the client raises an exception and no auth token is stored",
             "An exception is raised; no subsequent authenticated requests succeed"),
        ),
    ),
]

PROJECT_CASES = [
    (
        "tests/projects/test_projects.py::TestProjectsAPI::test_create_project_returns_valid_object",
        "Create project via API returns valid project object",
        "critical", "automated",
        "User is authenticated as admin",
        _steps(
            ("POST /api/v1/projects with payload {name: 'API Test Project'}",
             "Response is 201 Created with a project object"),
            ("Verify the returned object has a non-null id and name equals 'API Test Project'",
             "id is set; name matches the input value"),
            ("Delete the created project to clean up",
             "DELETE returns 200 or 204"),
        ),
    ),
    (
        "tests/projects/test_projects.py::TestProjectsAPI::test_list_projects_returns_non_empty",
        "List projects returns at least one project",
        "high", "automated",
        "At least one project exists in the system",
        _steps(
            ("GET /api/v1/projects",
             "Response is 200 OK"),
            ("Verify the items array contains at least one element",
             "len(projects) > 0"),
        ),
    ),
    (
        "tests/projects/test_projects.py::TestProjectsAPI::test_get_project_by_id",
        "Get project by ID returns the correct project",
        "medium", "automated",
        "User is authenticated as admin",
        _steps(
            ("Create a project and record its id",
             "Project created successfully with a valid id"),
            ("GET /api/v1/projects/{id}",
             "Response is 200 OK with project data"),
            ("Verify fetched project id matches the created project id",
             "fetched.id == created.id"),
        ),
    ),
    (
        "tests/projects/test_projects.py::TestProjectsAPI::test_update_project_name",
        "Update project name persists the new value",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("Create a project and save its id",
             "Project created successfully"),
            ("PUT /api/v1/projects/{id} with {name: 'Updated Project Name'}",
             "Response is 200 OK"),
            ("Verify the name field in the response equals 'Updated Project Name'",
             "name matches the updated value"),
        ),
    ),
    (
        "tests/projects/test_projects.py::TestProjectsAPI::test_delete_project_removes_it_from_list",
        "Delete project removes it from the system",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("Create a project to be deleted",
             "Project created successfully"),
            ("DELETE /api/v1/projects/{id}",
             "Response is 200 or 204; method returns True"),
            ("Verify the project is no longer accessible via GET /api/v1/projects/{id}",
             "Project is gone or returns archived/null state"),
        ),
    ),
    (
        "tests/projects/test_projects.py::TestProjectsAPI::test_create_suite_under_project",
        "Create a test suite nested under a project",
        "medium", "automated",
        "User is authenticated as admin; a project exists",
        _steps(
            ("Create a project via POST /api/v1/projects",
             "Project created with valid id"),
            ("POST /api/v1/projects/{id}/test-suites with {name: 'Regression Suite'}",
             "Response is 201 Created with suite object"),
            ("Verify suite name equals 'Regression Suite'",
             "name field matches the input"),
        ),
    ),
    (
        "tests/projects/test_projects.py::TestProjectsUI::test_create_project_via_ui",
        "Create project via UI and verify it appears in the list",
        "high", "automated",
        "Admin is logged in; Projects page is accessible",
        _steps(
            ("Navigate to the Projects page and open the Create Project modal",
             "Modal opens with an empty form"),
            ("Fill in a unique project name and a description",
             "Fields accept input"),
            ("Submit the form",
             "Modal closes and the app routes to /projects/{id}; the detail heading shows the new name"),
            ("Click 'Back to Projects' and search for the project by name",
             "The project row is visible in the list"),
            ("Take a screenshot of the final state",
             "Screenshot captures the project list with the new project visible"),
        ),
    ),
]

TEST_CASE_CASES = [
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_create_test_case_with_steps",
        "Create test case with multiple steps",
        "critical", "automated",
        "A project and suite exist; user is authenticated as admin",
        _steps(
            ("Build a TestCase with title='Login with valid credentials', priority=HIGH, and 2 steps",
             "TestCase object is constructed correctly"),
            ("POST /api/v1/projects/{id}/test-cases with the payload",
             "Response is 201 Created with test case object"),
            ("Verify the returned test case has 2 steps and title matches",
             "steps array length is 2; title equals 'Login with valid credentials'"),
        ),
    ),
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_list_test_cases_for_project",
        "List test cases returns all cases for a project",
        "medium", "automated",
        "A project and suite exist; user is authenticated as admin",
        _steps(
            ("Create 3 test cases under the project suite",
             "3 test cases created successfully"),
            ("GET /api/v1/projects/{id}/test-cases",
             "Response is 200 OK"),
            ("Verify items array contains at least 3 entries",
             "len(cases) >= 3"),
        ),
    ),
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_update_test_case_priority",
        "Update test case priority to CRITICAL",
        "medium", "automated",
        "A test case exists; user is authenticated as admin",
        _steps(
            ("Create a test case with default medium priority",
             "Test case created"),
            ("PUT /api/v1/test-cases/{id} with {priority: 'critical'}",
             "Response is 200 OK"),
            ("Verify the priority field in the response equals 'critical'",
             "priority matches the updated value"),
        ),
    ),
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_delete_test_case",
        "Delete test case removes it permanently",
        "medium", "automated",
        "A test case exists; user is authenticated as admin",
        _steps(
            ("Create a test case and save its id",
             "Test case created with valid id"),
            ("DELETE /api/v1/test-cases/{id}",
             "Response is 200 or 204; method returns True"),
            ("Verify the test case is no longer retrievable",
             "GET /api/v1/test-cases/{id} returns 404 or null"),
        ),
    ),
    # Parametrized tests: one case per variant (plan-008 / TD-010).
    # The pytest node id carries the '[param]' suffix, and JUnit XML keeps it in
    # the `name` attribute, so `automation_id` matching resolves each variant
    # independently. Collapsing them onto one case was the alternative — rejected
    # because last-write-wins would let a passing variant mask a failing one.
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_create_test_case_all_priorities[Priority.LOW]",
        "Create test case with priority Low",
        "medium", "automated",
        "User is authenticated as admin; a project and suite exist",
        _steps(
            ("POST /api/v1/projects/{id}/test-cases with priority='low'",
             "Test case is created with a valid id"),
            ("Verify the returned priority",
             "priority field equals 'low'"),
        ),
    ),
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_create_test_case_all_priorities[Priority.MEDIUM]",
        "Create test case with priority Medium",
        "medium", "automated",
        "User is authenticated as admin; a project and suite exist",
        _steps(
            ("POST /api/v1/projects/{id}/test-cases with priority='medium'",
             "Test case is created with a valid id"),
            ("Verify the returned priority",
             "priority field equals 'medium'"),
        ),
    ),
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_create_test_case_all_priorities[Priority.HIGH]",
        "Create test case with priority High",
        "medium", "automated",
        "User is authenticated as admin; a project and suite exist",
        _steps(
            ("POST /api/v1/projects/{id}/test-cases with priority='high'",
             "Test case is created with a valid id"),
            ("Verify the returned priority",
             "priority field equals 'high'"),
        ),
    ),
    (
        "tests/test_cases/test_test_cases.py::TestTestCasesAPI::test_create_test_case_all_priorities[Priority.CRITICAL]",
        "Create test case with priority Critical",
        "medium", "automated",
        "User is authenticated as admin; a project and suite exist",
        _steps(
            ("POST /api/v1/projects/{id}/test-cases with priority='critical'",
             "Test case is created with a valid id"),
            ("Verify the returned priority",
             "priority field equals 'critical'"),
        ),
    ),
]

TEST_RUN_CASES = [
    (
        "tests/test_runs/test_test_runs.py::TestTestRunsAPI::test_create_run_and_submit_results",
        "Create test run, submit results, and verify progress",
        "critical", "automated",
        "User is authenticated as admin",
        _steps(
            ("Create a project, suite, 3 test cases, and a test run linked to those cases",
             "All objects created successfully; run id is valid"),
            ("Submit PASSED status for all 3 test case results",
             "3 result objects returned, each with status='passed'"),
            ("GET /api/v1/test-runs/{id}/progress",
             "passed count equals 3; total equals 3"),
        ),
    ),
    (
        "tests/test_runs/test_test_runs.py::TestTestRunsAPI::test_close_run_changes_status",
        "Close test run transitions status to completed",
        "high", "automated",
        "A test run exists",
        _steps(
            ("Create a test run with 1 test case",
             "Run created with status='planned' (runs flip to 'active' on the first result)"),
            ("POST /api/v1/test-runs/{id}/close",
             "Response is 200 OK; method returns True"),
            ("GET /api/v1/test-runs/{id} and check status field",
             "status is 'completed' — /close is the only path to that state"),
        ),
    ),
    (
        "tests/test_runs/test_test_runs.py::TestTestRunsUI::test_create_test_run_via_ui_wizard",
        "Create test run via UI multi-step wizard",
        "high", "automated",
        "Admin is logged in; Test Runs page is accessible; a project with test cases exists",
        _steps(
            ("Navigate to the Test Runs page and open the Create Run wizard",
             "Wizard step 1 is shown with basic info fields"),
            ("Fill in run name, project, environment 'staging', build 'v1.0.0'",
             "Fields accept the values"),
            ("Proceed to case selection step and skip it",
             "Wizard advances to the final step"),
            ("Submit the wizard",
             "Run is created; take a screenshot of the confirmation or run detail"),
        ),
    ),
    # Parametrized tests: one case per variant (plan-008 / TD-010).
    # The pytest node id carries the '[param]' suffix, and JUnit XML keeps it in
    # the `name` attribute, so `automation_id` matching resolves each variant
    # independently. Collapsing them onto one case was the alternative — rejected
    # because last-write-wins would let a passing variant mask a failing one.
    (
        "tests/test_runs/test_test_runs.py::TestTestRunsAPI::test_submit_result_statuses[ResultStatus.PASSED]",
        "Submit test result with status passed",
        "high", "automated",
        "User is authenticated as admin; a run with at least one case exists",
        _steps(
            ("POST /api/v1/test-runs/{id}/results with status='passed'",
             "Result is created and returned"),
            ("Verify the persisted status",
             "status field equals 'passed'"),
        ),
    ),
    (
        "tests/test_runs/test_test_runs.py::TestTestRunsAPI::test_submit_result_statuses[ResultStatus.FAILED]",
        "Submit test result with status failed",
        "high", "automated",
        "User is authenticated as admin; a run with at least one case exists",
        _steps(
            ("POST /api/v1/test-runs/{id}/results with status='failed'",
             "Result is created and returned"),
            ("Verify the persisted status",
             "status field equals 'failed'"),
        ),
    ),
    (
        "tests/test_runs/test_test_runs.py::TestTestRunsAPI::test_submit_result_statuses[ResultStatus.BLOCKED]",
        "Submit test result with status blocked",
        "high", "automated",
        "User is authenticated as admin; a run with at least one case exists",
        _steps(
            ("POST /api/v1/test-runs/{id}/results with status='blocked'",
             "Result is created and returned"),
            ("Verify the persisted status",
             "status field equals 'blocked'"),
        ),
    ),
]

REPORT_CASES = [
    (
        "tests/reports/test_reports.py::TestReportsAPI::test_get_project_dashboard",
        "Get project dashboard returns summary data",
        "medium", "automated",
        "At least one project exists; user is authenticated",
        _steps(
            ("GET the dashboard endpoint for a known project id",
             "Response is 200 OK"),
            ("Verify the response body is a non-empty dict",
             "dashboard is not None and contains at least one key"),
        ),
    ),
    (
        "tests/reports/test_reports.py::TestReportsAPI::test_get_run_report_after_results_submitted",
        "Get run report reflects submitted results",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("Create a run with 2 cases and submit PASSED results for both",
             "Results submitted; run contains 2 passed results"),
            ("GET the run report endpoint for the run id",
             "Response is 200 OK"),
            ("Verify the report dict is non-empty and contains summary information",
             "report contains at least one key with run statistics"),
        ),
    ),
    (
        "tests/reports/test_reports.py::TestReportsAPI::test_get_project_metrics",
        "Get project metrics for the last 30 days",
        "medium", "automated",
        "At least one project exists; user is authenticated",
        _steps(
            ("GET /api/v1/projects/{id}/metrics?days=30",
             "Response is 200 OK"),
            ("Verify the metrics object is not None",
             "metrics dict is non-empty"),
        ),
    ),
    (
        "tests/reports/test_reports.py::TestReportsAPI::test_custom_report_returns_results",
        "Custom report with status filter returns matching results",
        "medium", "automated",
        "At least one project with test results exists; user is authenticated",
        _steps(
            ("Call the custom report endpoint with status filter=['passed']",
             "Response is 200 OK"),
            ("Verify the total field in the response is a non-negative integer",
             "report.get('total', 0) >= 0"),
        ),
    ),
    (
        "tests/reports/test_reports.py::TestReportsUI::test_reports_page_loads_with_export_buttons",
        "Reports page loads with Export PDF and Export Excel buttons",
        "medium", "automated",
        "Admin is logged in; at least one project with data exists",
        _steps(
            ("Navigate to the Reports page",
             "Reports page loads without errors"),
            ("Verify the Export PDF button is visible",
             "Export PDF button is present in the DOM and visible"),
            ("Verify the Export Excel button is visible",
             "Export Excel button is present in the DOM and visible"),
            ("Take a screenshot of the reports page",
             "Screenshot captures the full reports page with both export buttons"),
        ),
    ),
]

USER_CASES = [
    (
        "tests/users/test_users.py::TestUsersAPI::test_create_user_with_tester_role",
        "Create a user with the tester role",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("POST /api/v1/users with a unique username/email and role='tester'",
             "Response is 201 Created with a user object"),
            ("Verify the role field of the response equals 'tester'",
             "role == 'tester'"),
            ("DELETE /api/v1/users/{id} to clean up",
             "Response is 204 No Content"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersAPI::test_create_user_with_admin_role",
        "Create a user with the admin role",
        "high", "automated",
        "User is authenticated as admin (only an Admin may create Admins)",
        _steps(
            ("POST /api/v1/users with a unique username/email and role='admin'",
             "Response is 201 Created with a user object"),
            ("Verify the role field of the response equals 'admin'",
             "role == 'admin'"),
            ("DELETE /api/v1/users/{id} to clean up",
             "Response is 204 No Content"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersAPI::test_list_users_returns_results",
        "List users returns a non-empty page",
        "medium", "automated",
        "User is authenticated as admin; at least one user exists",
        _steps(
            ("GET /api/v1/users",
             "Response is 200 OK with a PaginatedResponse envelope"),
            ("Verify the items array is non-empty",
             "len(items) > 0"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersAPI::test_update_own_user_email",
        "Admin updates their own profile",
        "medium", "automated",
        "User is authenticated as admin",
        _steps(
            ("GET /api/v1/auth/me to resolve the authenticated user id",
             "Response is 200 OK with the admin user"),
            ("PUT /api/v1/users/{id} with a changed full_name",
             "Response is 200 OK and full_name reflects the new value"),
            ("Restore the original full_name",
             "Profile is left as it was found"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersAPI::test_delete_user_removes_from_list",
        "Delete a user",
        "medium", "automated",
        "User is authenticated as admin; a deletable (non-lead) user exists",
        _steps(
            ("Create a user with role='tester'",
             "User is created with a valid id"),
            ("DELETE /api/v1/users/{id}",
             "Response is 204 No Content (soft delete sets deleted_at)"),
        ),
    ),
    # Parametrized tests: one case per variant (plan-008 / TD-010).
    # The pytest node id carries the '[param]' suffix, and JUnit XML keeps it in
    # the `name` attribute, so `automation_id` matching resolves each variant
    # independently. Collapsing them onto one case was the alternative — rejected
    # because last-write-wins would let a passing variant mask a failing one.
    (
        "tests/users/test_users.py::TestUsersAPI::test_create_user_all_roles[UserRole.TESTER]",
        "Create user with role Tester",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("POST /api/v1/users with role='tester'",
             "User is created with a valid id"),
            ("Verify the returned role",
             "role field equals 'tester'"),
            ("Delete the created user",
             "User is soft-deleted"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersAPI::test_create_user_all_roles[UserRole.ADMIN]",
        "Create user with role Admin",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("POST /api/v1/users with role='admin'",
             "User is created with a valid id"),
            ("Verify the returned role",
             "role field equals 'admin'"),
            ("Delete the created user",
             "User is soft-deleted"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersAPI::test_create_user_all_roles[UserRole.READ_ONLY]",
        "Create user with role Read Only",
        "high", "automated",
        "User is authenticated as admin",
        _steps(
            ("POST /api/v1/users with role='read_only'",
             "User is created with a valid id"),
            ("Verify the returned role",
             "role field equals 'read_only'"),
            ("Delete the created user",
             "User is soft-deleted"),
        ),
    ),
    (
        "tests/users/test_users.py::TestUsersUI::test_create_user_via_ui_modal",
        "Create user via UI modal form",
        "high", "automated",
        "Admin is logged in; Users page is accessible",
        _steps(
            ("Navigate to the Users page and open the Create User modal",
             "Modal opens with an empty form"),
            ("Fill in username, email, and full name",
             "All fields accept the input without validation errors — accounts are "
             "invite-only, so the modal has no password field"),
            ("Submit the form",
             "Modal closes; new user appears in the users list"),
            ("Take a screenshot of the final state",
             "Screenshot captures the users list with the newly created user visible"),
        ),
    ),
]

SUITE_CASES = {
    "auth":       AUTH_CASES,
    "projects":   PROJECT_CASES,
    "test_cases": TEST_CASE_CASES,
    "test_runs":  TEST_RUN_CASES,
    "reports":    REPORT_CASES,
    "users":      USER_CASES,
}


def main() -> None:
    site = os.getenv("ACTUAL_SITE", "FEATURE").upper()
    api_link = os.getenv(f"{site}_API_LINK")
    admin_username = os.getenv(f"{site}_ADMIN_USERNAME")
    admin_password = os.getenv(f"{site}_ADMIN_PASSWORD")

    static_data = StaticData(site)
    automation = static_data.get("project_automation")
    project_id = automation.get("id")
    suite_ids = automation.get("suites", {})

    if not project_id:
        print("[seed] ERROR: project_automation.id is null in StaticData.")
        print("[seed] Run setup_automation_project.py first.")
        sys.exit(1)

    print(f"[seed] Seeding test cases into project id={project_id}")

    client = ApiFacade(base_url=api_link)
    admin = AuthUser(username=admin_username, password=admin_password)
    assert client.login(admin), "Login failed"

    # Load existing map so re-runs are idempotent
    case_map: dict = dict(static_data.automation_test_cases)
    created_count = 0

    for suite_key, cases in SUITE_CASES.items():
        suite_id = suite_ids.get(suite_key)
        if not suite_id:
            print(f"[seed] WARNING: suite '{suite_key}' has no id — skipping")
            continue

        for node_id, title, priority, tc_type, preconditions, steps in cases:
            if node_id in case_map:
                print(f"[seed]   [{suite_key}] '{title}' already exists id={case_map[node_id]} — skip")
                continue

            tc = TestCase(
                suite_id=suite_id,
                title=title,
                description=f"Automated by: {node_id}",
                preconditions=preconditions,
                steps=steps,
                priority=priority,
                type=tc_type,
                status="active",
                automation_id=node_id,
            )
            created = client.test_cases.create_test_case(project_id, tc)
            if created and created.id:
                case_map[node_id] = created.id
                created_count += 1
                print(f"[seed]   [{suite_key}] '{title}' → id={created.id}")
            else:
                print(f"[seed]   [{suite_key}] FAILED to create '{title}'")

    static_data.update("automation_test_cases", case_map)
    print(f"\n[seed] {created_count} new test cases created ({len(case_map)} total). StaticData_{site}.json updated.")


if __name__ == "__main__":
    main()
