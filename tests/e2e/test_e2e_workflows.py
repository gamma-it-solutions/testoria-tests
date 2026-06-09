"""
E2E Workflow Tests - Complete User Journeys

Tests cover:
- Complete project lifecycle (create -> suite -> case -> run -> results -> report)
- Multi-user workflows
- Test execution flow
- End-to-end data consistency
"""

import pytest
from playwright.sync_api import Page
from pages import (
    DashboardPage,
    ProjectsPage,
    ProjectDetailPage,
    TestCasesPage,
    TestRunsPage,
    ReportsPage,
)
from datetime import datetime
import os

BASE_URL = os.getenv("FEATURE_LINK", "https://testoria.gammait.net")


@pytest.mark.e2e
@pytest.mark.critical
def test_e2e_001_complete_project_lifecycle(admin_page: Page, api_client):
    """
    E2E-001: Complete Project Lifecycle

    Full workflow: Create Project -> Create Suite -> Create Case -> Create Run -> Record Results -> View Report
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"E2E_Complete_{timestamp}"
    suite_name = "Test Suite 1"
    case_title = "Sample Test Case"

    # STEP 1: Create Project via API
    project_resp = api_client.post(
        "/api/v1/projects",
        json={
            "name": project_name,
            "description": "E2E test project",
        },
    )
    assert project_resp.status_code in (200, 201), "Should create project"
    project_id = project_resp.json().get("id")
    print(f"✓ Created project {project_id}: {project_name}")

    # STEP 2: Create Test Suite via API
    suite_resp = api_client.post(
        f"/api/v1/projects/{project_id}/test-suites",
        json={"name": suite_name},
    )
    assert suite_resp.status_code in (200, 201), "Should create test suite"
    suite_id = suite_resp.json().get("id")
    print(f"✓ Created suite {suite_id}: {suite_name}")

    # STEP 3: Create Test Case via API
    case_resp = api_client.post(
        f"/api/v1/projects/{project_id}/test-cases",
        json={
            "suite_id": suite_id,
            "title": case_title,
            "description": "Test case for E2E workflow",
            "preconditions": "User is logged in",
            "steps": [
                {"step": "Navigate to page", "expected": "Page loads"},
                {"step": "Click button", "expected": "Action completes"},
            ],
            "priority": "high",
            "type": "manual",
            "status": "active",
            "tags": ["e2e", "critical"],
        },
    )
    assert case_resp.status_code in (200, 201), "Should create test case"
    case_id = case_resp.json().get("id")
    print(f"✓ Created test case {case_id}: {case_title}")

    # STEP 4: Navigate to project in UI and verify structure
    admin_page.goto(f"{BASE_URL}/projects/{project_id}")
    admin_page.wait_for_load_state("networkidle")

    detail_page = ProjectDetailPage(admin_page, BASE_URL)
    project_name_ui = detail_page.get_project_name()
    suite_count = detail_page.get_suite_count()

    assert project_name in project_name_ui, f"Project name should be '{project_name}'"
    assert suite_count >= 1, "Should have at least 1 test suite"
    print(f"✓ Verified project UI: {suite_count} suites")

    # STEP 5: Navigate to test cases page
    admin_page.goto(f"{BASE_URL}/projects/{project_id}/test-cases")
    admin_page.wait_for_load_state("networkidle")

    cases_page = TestCasesPage(admin_page, BASE_URL)
    case_count = cases_page.get_case_count()
    assert case_count >= 1, "Should have at least 1 test case"
    print(f"✓ Verified test cases UI: {case_count} cases")

    # STEP 6: Create Test Run via API
    run_resp = api_client.post(
        f"/api/v1/projects/{project_id}/test-runs",
        json={
            "name": f"Run for {project_name}",
            "description": "E2E test run",
            "test_case_ids": [case_id],
        },
    )

    if run_resp.status_code in (200, 201):
        run_id = run_resp.json().get("id")
        print(f"✓ Created test run {run_id}")

        # STEP 7: Record test result via API
        result_resp = api_client.post(
            f"/api/v1/test-runs/{run_id}/test-results",
            json={
                "test_case_id": case_id,
                "status": "passed",
                "notes": "Test passed successfully",
                "duration_seconds": 300,
            },
        )
        assert result_resp.status_code in (200, 201), "Should record test result"
        print(f"✓ Recorded test result")

    # STEP 8: Verify in UI
    admin_page.goto(f"{BASE_URL}/projects/{project_id}/test-runs")
    admin_page.wait_for_load_state("networkidle")

    runs_page = TestRunsPage(admin_page, BASE_URL)
    run_count = runs_page.get_run_count()
    assert run_count >= 1, "Should have at least 1 test run"
    print(f"✓ Verified test runs UI: {run_count} runs")

    # STEP 9: Check reports page
    admin_page.goto(f"{BASE_URL}/reports")
    admin_page.wait_for_load_state("networkidle")

    reports_page = ReportsPage(admin_page, BASE_URL)
    metric_count = reports_page.get_metrics_count()
    assert metric_count >= 1, "Should display metrics"
    print(f"✓ Verified reports UI: {metric_count} metric cards")

    print(f"\n✓ E2E Workflow Complete: All steps successful!")


@pytest.mark.e2e
@pytest.mark.critical
def test_e2e_002_project_suite_case_hierarchy(admin_page: Page, api_client):
    """
    E2E-002: Project -> Suite -> Case Hierarchy

    Validates the hierarchical structure and navigation between levels.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"E2E_Hierarchy_{timestamp}"

    # Create project
    project_resp = api_client.post(
        "/api/v1/projects",
        json={"name": project_name, "description": "Hierarchy test"},
    )
    project_id = project_resp.json().get("id")

    # Create multiple suites
    suites = []
    for i in range(3):
        suite_resp = api_client.post(
            f"/api/v1/projects/{project_id}/test-suites",
            json={"name": f"Suite {i+1}"},
        )
        suites.append(suite_resp.json().get("id"))

    # Create test cases in each suite
    test_cases = {}
    for suite_id in suites:
        cases_for_suite = []
        for j in range(2):
            case_resp = api_client.post(
                f"/api/v1/projects/{project_id}/test-cases",
                json={
                    "suite_id": suite_id,
                    "title": f"Case {j+1} in Suite {suite_id}",
                    "priority": "medium",
                    "type": "manual",
                    "status": "active",
                },
            )
            cases_for_suite.append(case_resp.json().get("id"))
        test_cases[suite_id] = cases_for_suite

    # Navigate and verify structure in UI
    admin_page.goto(f"{BASE_URL}/projects/{project_id}")
    admin_page.wait_for_load_state("networkidle")

    detail_page = ProjectDetailPage(admin_page, BASE_URL)
    suite_count = detail_page.get_suite_count()
    assert suite_count >= 3, "Should have 3 test suites"

    # Navigate to test cases
    admin_page.goto(f"{BASE_URL}/projects/{project_id}/test-cases")
    admin_page.wait_for_load_state("networkidle")

    cases_page = TestCasesPage(admin_page, BASE_URL)
    case_count = cases_page.get_case_count()
    expected_case_count = 3 * 2  # 3 suites * 2 cases each
    assert case_count >= expected_case_count, f"Should have at least {expected_case_count} test cases"

    print(f"✓ Verified hierarchy: {suite_count} suites with {case_count} test cases")


@pytest.mark.e2e
@pytest.mark.critical
@pytest.mark.slow
def test_e2e_003_workflow_with_ui_navigation(admin_page: Page, api_client):
    """
    E2E-003: Complete Workflow Using UI Navigation

    Uses UI to navigate through the entire workflow instead of API.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"E2E_UI_Nav_{timestamp}"

    # Create project via API (faster than UI)
    project_resp = api_client.post(
        "/api/v1/projects",
        json={
            "name": project_name,
            "description": "UI navigation test",
        },
    )
    project_id = project_resp.json().get("id")

    # Navigate to project
    admin_page.goto(f"{BASE_URL}/projects/{project_id}")
    admin_page.wait_for_load_state("networkidle")

    detail_page = ProjectDetailPage(admin_page, BASE_URL)

    # Create suite using UI
    detail_page.click_create_suite()
    admin_page.wait_for_timeout(1000)

    # Fill suite form
    suite_name = f"UI_Suite_{timestamp}"
    admin_page.fill("input[name='name']", suite_name)

    # Submit
    submit_btn = admin_page.locator("button:has-text('Create'), button:has-text('Save')")
    submit_btn.click()

    admin_page.wait_for_timeout(2000)
    admin_page.wait_for_load_state("networkidle")

    # Verify suite was created
    detail_page_refreshed = ProjectDetailPage(admin_page, BASE_URL)
    suite_count = detail_page_refreshed.get_suite_count()
    assert suite_count >= 1, "Suite should be created"

    print(f"✓ Created suite via UI: {suite_name}")
    print(f"✓ Verified suite count: {suite_count}")


@pytest.mark.e2e
def test_e2e_004_data_consistency(admin_page: Page, api_client):
    """
    E2E-004: Data Consistency Across Views

    Creates data via API and verifies it appears consistently in UI.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"E2E_Consistency_{timestamp}"
    unique_case_title = f"Unique_Case_{timestamp}"

    # Create project and test case via API
    project_resp = api_client.post(
        "/api/v1/projects",
        json={"name": project_name},
    )
    project_id = project_resp.json().get("id")

    suite_resp = api_client.post(
        f"/api/v1/projects/{project_id}/test-suites",
        json={"name": "Suite for consistency test"},
    )
    suite_id = suite_resp.json().get("id")

    case_resp = api_client.post(
        f"/api/v1/projects/{project_id}/test-cases",
        json={
            "suite_id": suite_id,
            "title": unique_case_title,
            "priority": "high",
            "type": "manual",
        },
    )
    case_id = case_resp.json().get("id")

    # View in multiple places in UI
    # View 1: Test cases list
    admin_page.goto(f"{BASE_URL}/projects/{project_id}/test-cases")
    admin_page.wait_for_load_state("networkidle")

    cases_page = TestCasesPage(admin_page, BASE_URL)
    search_input = admin_page.locator("input[placeholder*='Search']")
    search_input.fill(unique_case_title)
    admin_page.wait_for_timeout(500)

    # Should find the case
    search_results = admin_page.locator(f"text={unique_case_title}")
    assert search_results.count() > 0, f"Case '{unique_case_title}' should be found in search"

    # View 2: Navigate to project detail
    admin_page.goto(f"{BASE_URL}/projects/{project_id}")
    admin_page.wait_for_load_state("networkidle")

    # Case should still exist
    cases_link = admin_page.locator("a:has-text('Test Cases')")
    if cases_link.count() > 0:
        cases_link.click()
        admin_page.wait_for_load_state("networkidle")

        case_found = admin_page.locator(f"text={unique_case_title}")
        assert case_found.count() > 0, "Case should be visible in all views"

    print(f"✓ Data consistency verified for: {unique_case_title}")
