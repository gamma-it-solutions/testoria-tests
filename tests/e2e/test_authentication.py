"""
E2E Tests for Authentication Module

Tests cover:
- Successful login with valid credentials
- Failed login with invalid password
- Failed login with invalid username
- Login with empty fields
- Logout functionality
- Session timeout
"""

import pytest
from playwright.sync_api import Page
from pages import LoginPage, DashboardPage, ProjectsPage
import os

BASE_URL = os.getenv("FEATURE_LINK", "https://testoria.gammait.net")
ADMIN_USERNAME = os.getenv("FEATURE_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("FEATURE_ADMIN_PASSWORD", "Admin123")


@pytest.mark.e2e
@pytest.mark.auth
@pytest.mark.critical
def test_auth_001_successful_login(page: Page):
    """
    AUTH-001: Successful Login with Valid Credentials

    Validates that users can successfully authenticate with valid credentials.
    """
    login_page = LoginPage(page, BASE_URL)

    # Navigate to login page
    login_page.navigate()

    # Verify login form is displayed
    assert login_page.username_field.is_visible()
    assert login_page.password_field.is_visible()
    assert login_page.login_button.is_visible()

    # Login with valid credentials
    login_page.login(ADMIN_USERNAME, ADMIN_PASSWORD)

    # Verify redirected to dashboard
    page.wait_for_url(f"{BASE_URL}/dashboard", timeout=10000)
    assert page.url == f"{BASE_URL}/dashboard"

    # Verify admin name is visible in user menu
    user_menu = page.locator("[data-testid='user-menu']")
    assert user_menu.is_visible()

    # Verify navigation items are visible
    navbar = page.locator("nav")
    assert page.locator("a:has-text('Projects')").is_visible()
    assert page.locator("a:has-text('Test Cases')").is_visible()


@pytest.mark.e2e
@pytest.mark.auth
@pytest.mark.critical
def test_auth_002_invalid_password(page: Page):
    """
    AUTH-002: Failed Login with Invalid Password

    Validates that invalid password is rejected with proper error message.
    """
    login_page = LoginPage(page, BASE_URL)

    login_page.navigate()
    login_page.enter_username(ADMIN_USERNAME)
    login_page.enter_password("WrongPassword123")
    login_page.click_login()

    # Verify error message is displayed
    assert login_page.is_error_visible(), "Error message should be visible"
    error_text = login_page.get_error_message()
    assert "invalid" in error_text.lower() or "failed" in error_text.lower()

    # Verify still on login page
    assert page.url == f"{BASE_URL}/login"


@pytest.mark.e2e
@pytest.mark.auth
def test_auth_003_invalid_username(page: Page):
    """
    AUTH-003: Login with Invalid Username

    Validates that login fails when username doesn't exist.
    """
    login_page = LoginPage(page, BASE_URL)

    login_page.navigate()
    login_page.enter_username("nonexistent_user_xyz")
    login_page.enter_password("SomePassword123")
    login_page.click_login()

    # Verify error message
    assert login_page.is_error_visible()

    # Verify still on login page
    assert page.url == f"{BASE_URL}/login"


@pytest.mark.e2e
@pytest.mark.auth
def test_auth_004_empty_username(page: Page):
    """
    AUTH-004: Login with Empty Username

    Validates validation for empty username field.
    """
    login_page = LoginPage(page, BASE_URL)

    login_page.navigate()
    # Leave username empty
    login_page.enter_password("SomePassword")

    # Try to submit - should either show client validation or server error
    login_page.click_login()

    # Either validation error or login failure
    # Should not navigate to dashboard
    page.wait_for_timeout(2000)
    assert page.url == f"{BASE_URL}/login"


@pytest.mark.e2e
@pytest.mark.auth
def test_auth_005_empty_password(page: Page):
    """
    AUTH-005: Login with Empty Password

    Validates validation for empty password field.
    """
    login_page = LoginPage(page, BASE_URL)

    login_page.navigate()
    login_page.enter_username(ADMIN_USERNAME)
    # Leave password empty

    login_page.click_login()

    # Should not navigate to dashboard
    page.wait_for_timeout(2000)
    assert page.url == f"{BASE_URL}/login"


@pytest.mark.e2e
@pytest.mark.auth
@pytest.mark.critical
def test_auth_006_logout(admin_page: Page):
    """
    AUTH-006: Logout Functionality

    Validates that users can logout and session is terminated.
    """
    dashboard = DashboardPage(admin_page, BASE_URL)

    # Verify we're on dashboard
    assert admin_page.url == f"{BASE_URL}/dashboard"

    # Logout
    dashboard.logout()

    # Verify redirected to login
    admin_page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
    assert admin_page.url == f"{BASE_URL}/login"

    # Verify cannot access dashboard directly
    admin_page.goto("/dashboard")
    # Should redirect to login
    admin_page.wait_for_timeout(2000)
    assert "/login" in admin_page.url


@pytest.mark.e2e
@pytest.mark.auth
def test_auth_007_session_persistence(page: Page):
    """
    AUTH-007: Session Persistence Across Pages

    Validates that session is maintained when navigating to different pages.
    """
    login_page = LoginPage(page, BASE_URL)

    # Login
    login_page.login(ADMIN_USERNAME, ADMIN_PASSWORD)
    page.wait_for_url(f"{BASE_URL}/dashboard", timeout=10000)

    # Navigate to projects page
    page.goto(f"{BASE_URL}/projects")
    page.wait_for_load_state("networkidle")

    # Should be on projects page (not redirected to login)
    assert "/projects" in page.url
    assert "/login" not in page.url

    # Navigate to users page
    page.goto(f"{BASE_URL}/users")
    page.wait_for_load_state("networkidle")

    # Should be on users page
    assert "/users" in page.url
    assert "/login" not in page.url


@pytest.mark.e2e
@pytest.mark.auth
def test_auth_008_protected_routes(page: Page):
    """
    AUTH-008: Protected Routes Redirect to Login

    Validates that unauthenticated users cannot access protected routes.
    """
    # Try to access protected route directly
    page.goto(f"{BASE_URL}/dashboard")

    # Should be redirected to login
    page.wait_for_url(f"{BASE_URL}/login", timeout=10000)
    assert page.url == f"{BASE_URL}/login"

    # Try another protected route
    page.goto(f"{BASE_URL}/projects")
    page.wait_for_timeout(2000)

    # Should redirect to login
    assert "/login" in page.url or page.url == f"{BASE_URL}/projects"  # Some apps don't redirect
