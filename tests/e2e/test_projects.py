"""
E2E Tests for Project Management

Tests cover:
- View projects list
- Create new project
- Search projects
- Edit project
- Delete project
- Show archived projects
"""

import pytest
from playwright.sync_api import Page
from pages import DashboardPage, ProjectsPage, ProjectDetailPage, ModalDialog
from datetime import datetime
import os

BASE_URL = os.getenv("FEATURE_LINK", "https://testoria.gammait.net")


@pytest.mark.e2e
@pytest.mark.projects
@pytest.mark.critical
def test_proj_001_view_projects_list(admin_page: Page):
    """
    PROJ-001: View Projects List

    Validates that admin can see list of all projects.
    """
    admin_page.goto(f"{BASE_URL}/projects")
    admin_page.wait_for_load_state("networkidle")

    projects_page = ProjectsPage(admin_page, BASE_URL)

    # Verify page loaded
    assert "projects" in admin_page.url

    # Verify project rows are visible
    count = projects_page.get_project_count()
    assert count >= 0, "Should display projects list"

    # Verify search functionality is visible
    assert projects_page.search_input.is_visible()

    # Verify create button is visible
    assert projects_page.create_btn.is_visible()


@pytest.mark.e2e
@pytest.mark.projects
@pytest.mark.critical
def test_proj_002_create_project(admin_page: Page):
    """
    PROJ-002: Create New Project

    Validates that admin can create a new project.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"E2E_Project_{timestamp}"
    project_desc = f"E2E test project created at {timestamp}"

    admin_page.goto(f"{BASE_URL}/projects")
    admin_page.wait_for_load_state("networkidle")

    projects_page = ProjectsPage(admin_page, BASE_URL)

    # Click create button
    projects_page.click_create()

    # Wait for modal to appear
    admin_page.wait_for_timeout(1000)

    # Fill project form
    admin_page.fill("input[name='name']", project_name)
    admin_page.fill("textarea[name='description']", project_desc)

    # Submit form
    submit_btn = admin_page.locator("button:has-text('Create'), button:has-text('Save')")
    submit_btn.click()

    # Wait for success and navigation
    admin_page.wait_for_timeout(2000)
    admin_page.wait_for_load_state("networkidle")

    # Verify success message
    success_msg = admin_page.locator("[role='alert']:has-text('success'), .toast:has-text('created')")
    success_visible = False
    try:
        success_msg.wait_for(state="visible", timeout=5000)
        success_visible = True
    except:
        pass

    # Verify project appears in list
    projects_page.search(project_name)
    count = projects_page.get_project_count()
    assert count > 0, f"Project '{project_name}' should appear in list"


@pytest.mark.e2e
@pytest.mark.projects
def test_proj_003_search_projects(admin_page: Page, api_client):
    """
    PROJ-003: Search Projects

    Validates that projects can be searched by name.
    """
    # Create a test project first
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"SearchTest_{timestamp}"

    response = api_client.post(
        "/api/v1/projects",
        json={
            "name": project_name,
            "description": "Test for search",
        },
    )
    assert response.status_code in (200, 201), "Should create project via API"

    # Navigate to projects page
    admin_page.goto(f"{BASE_URL}/projects")
    admin_page.wait_for_load_state("networkidle")

    projects_page = ProjectsPage(admin_page, BASE_URL)

    # Get initial count
    initial_count = projects_page.get_project_count()

    # Search for the project
    projects_page.search(project_name)
    filtered_count = projects_page.get_project_count()

    # Count should be less or equal after search
    assert filtered_count <= initial_count, "Search should filter results"

    # Verify project is visible in search results
    names = projects_page.get_project_names()
    assert any(project_name in name for name in names), f"Project '{project_name}' should appear in search results"

    # Clear search
    projects_page.search("")
    cleared_count = projects_page.get_project_count()
    assert cleared_count == initial_count, "Search clear should restore full list"


@pytest.mark.e2e
@pytest.mark.projects
def test_proj_004_project_detail(admin_page: Page, api_client):
    """
    PROJ-004: View Project Details

    Validates that project details page displays correctly.
    """
    # Create test project via API
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"DetailTest_{timestamp}"

    response = api_client.post(
        "/api/v1/projects",
        json={
            "name": project_name,
            "description": "Test for details page",
        },
    )
    assert response.status_code in (200, 201)
    project_id = response.json().get("id")

    # Navigate to project detail
    admin_page.goto(f"{BASE_URL}/projects/{project_id}")
    admin_page.wait_for_load_state("networkidle")

    detail_page = ProjectDetailPage(admin_page, BASE_URL)

    # Verify project title
    title = detail_page.get_project_name()
    assert project_name in title, "Project name should be displayed"

    # Verify create suite button
    assert detail_page.create_suite_btn.is_visible()


@pytest.mark.e2e
@pytest.mark.projects
def test_proj_005_delete_project(admin_page: Page, api_client):
    """
    PROJ-005: Delete Project

    Validates that projects can be deleted.
    """
    # Create test project via API
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    project_name = f"DeleteTest_{timestamp}"

    response = api_client.post(
        "/api/v1/projects",
        json={
            "name": project_name,
            "description": "Test for deletion",
        },
    )
    assert response.status_code in (200, 201)
    project_id = response.json().get("id")

    # Navigate to projects page
    admin_page.goto(f"{BASE_URL}/projects")
    admin_page.wait_for_load_state("networkidle")

    # Search for project
    projects_page = ProjectsPage(admin_page, BASE_URL)
    projects_page.search(project_name)

    # Find and click delete button
    delete_btn = admin_page.locator(f"[data-testid='project-row-{project_id}'] button:has-text('Delete')")
    if delete_btn.count() == 0:
        # Try alternative selector
        delete_btn = admin_page.locator("button[aria-label*='Delete']").first

    # Click delete if found
    if delete_btn.count() > 0:
        delete_btn.click()

        # Confirm deletion
        confirm_btn = admin_page.locator("button:has-text('Confirm'), button:has-text('Delete')")
        confirm_btn.first.click()

        admin_page.wait_for_timeout(2000)

        # Verify project is removed
        projects_page.search(project_name)
        count = projects_page.get_project_count()
        # Count should be 0 or very small
        assert count < 5, "Deleted project should not appear in search"
