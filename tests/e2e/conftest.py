"""
E2E Test Fixtures and Configuration

Provides shared fixtures for Playwright E2E tests including:
- Browser context setup/teardown
- Login helpers
- API client for test data setup
"""

import pytest
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from dotenv import load_dotenv

# Add current directory to path so pages module can be imported
sys.path.insert(0, str(Path(__file__).parent))

# Load environment variables
load_dotenv()

# Test configuration
BASE_URL = os.getenv("FEATURE_LINK", "https://testoria.gammait.net")
ADMIN_USERNAME = os.getenv("FEATURE_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("FEATURE_ADMIN_PASSWORD", "Admin123")
API_BASE_URL = os.getenv("FEATURE_API_LINK", "https://api.testoria.gammait.net")

# Default timeouts
DEFAULT_TIMEOUT = 30000  # 30 seconds
NAVIGATION_TIMEOUT = 10000  # 10 seconds


@pytest.fixture(scope="session")
def browser():
    """Provide a browser instance for the session"""
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=True)
    yield browser
    browser.close()
    playwright.stop()


@pytest.fixture
def context(browser: Browser) -> BrowserContext:
    """Provide a fresh browser context for each test"""
    context = browser.new_context()
    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext) -> Page:
    """Provide a fresh page for each test"""
    page = context.new_page()
    page.set_default_timeout(DEFAULT_TIMEOUT)
    page.set_default_navigation_timeout(NAVIGATION_TIMEOUT)
    yield page
    page.close()


@pytest.fixture
def admin_page(page: Page) -> Page:
    """Provide a page with admin user logged in"""
    page.goto(f"{BASE_URL}/login")
    page.fill("input[name='username']", ADMIN_USERNAME)
    page.fill("input[name='password']", ADMIN_PASSWORD)
    page.click("button:has-text('Login')")

    # Wait for navigation to dashboard
    page.wait_for_url(f"{BASE_URL}/dashboard", timeout=NAVIGATION_TIMEOUT)

    yield page


@pytest.fixture
def api_token():
    """Get API authentication token for test data setup"""
    import requests

    response = requests.post(
        f"{API_BASE_URL}/api/v1/auth/login",
        data={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD,
            "grant_type": "password",
        },
        verify=False,
    )

    if response.status_code == 200:
        token = response.json().get("access_token")
        yield token
    else:
        raise RuntimeError(f"Failed to authenticate: {response.status_code}")


@pytest.fixture
def api_client(api_token):
    """Provide API client with authentication for test data setup"""
    import requests

    class APIClient:
        def __init__(self, base_url: str, token: str):
            self.base_url = base_url
            self.session = requests.Session()
            self.session.headers.update({
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            })
            self.session.verify = False

        def get(self, endpoint: str, **kwargs):
            return self.session.get(f"{self.base_url}{endpoint}", **kwargs)

        def post(self, endpoint: str, **kwargs):
            return self.session.post(f"{self.base_url}{endpoint}", **kwargs)

        def put(self, endpoint: str, **kwargs):
            return self.session.put(f"{self.base_url}{endpoint}", **kwargs)

        def delete(self, endpoint: str, **kwargs):
            return self.session.delete(f"{self.base_url}{endpoint}", **kwargs)

    return APIClient(API_BASE_URL, api_token)


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "e2e: mark test as an E2E test"
    )
    config.addinivalue_line(
        "markers", "auth: mark test as authentication related"
    )
    config.addinivalue_line(
        "markers", "projects: mark test as project related"
    )
    config.addinivalue_line(
        "markers", "test_cases: mark test as test case related"
    )
    config.addinivalue_line(
        "markers", "test_runs: mark test as test run related"
    )
    config.addinivalue_line(
        "markers", "reports: mark test as report related"
    )
    config.addinivalue_line(
        "markers", "critical: mark test as critical path"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


# Helper functions
def create_project(api_client, name: str, description: str = ""):
    """Helper to create a test project via API"""
    response = api_client.post(
        "/api/v1/projects",
        json={
            "name": name,
            "description": description,
        },
    )
    if response.status_code in (200, 201):
        return response.json()
    return None


def create_test_suite(api_client, project_id: int, name: str):
    """Helper to create a test suite via API"""
    response = api_client.post(
        f"/api/v1/projects/{project_id}/test-suites",
        json={"name": name},
    )
    if response.status_code in (200, 201):
        return response.json()
    return None


def create_test_case(api_client, project_id: int, suite_id: int, test_case_data: dict):
    """Helper to create a test case via API"""
    payload = {
        "suite_id": suite_id,
        **test_case_data,
    }
    response = api_client.post(
        f"/api/v1/projects/{project_id}/test-cases",
        json=payload,
    )
    if response.status_code in (200, 201):
        return response.json()
    return None
