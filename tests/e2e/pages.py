"""
Page Object Model (POM) Classes

Defines page objects for all major Testoria pages, providing
abstraction over page elements and interactions.
"""

from playwright.sync_api import Page, expect
from typing import Optional, List


class BasePage:
    """Base page class with common functionality"""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.timeout = 30000

    def goto(self, path: str):
        """Navigate to a path"""
        self.page.goto(f"{self.base_url}{path}")
        return self

    def wait_for_url(self, path: str, timeout: int = 10000):
        """Wait for navigation to a specific URL"""
        self.page.wait_for_url(f"{self.base_url}{path}", timeout=timeout)
        return self

    def wait_for_load(self):
        """Wait for page to be fully loaded"""
        self.page.wait_for_load_state("networkidle")
        return self

    def screenshot(self, name: str):
        """Take a screenshot"""
        self.page.screenshot(path=f"screenshots/{name}.png")
        return self


class LoginPage(BasePage):
    """Login page object"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.username_field = page.locator("input[name='username']")
        self.password_field = page.locator("input[name='password']")
        self.login_button = page.locator("button:has-text('Login')")
        self.error_message = page.locator("[role='alert']")

    def navigate(self):
        """Navigate to login page"""
        self.goto("/login")
        return self

    def enter_username(self, username: str):
        """Enter username"""
        self.username_field.fill(username)
        return self

    def enter_password(self, password: str):
        """Enter password"""
        self.password_field.fill(password)
        return self

    def click_login(self):
        """Click login button"""
        self.login_button.click()
        return self

    def login(self, username: str, password: str):
        """Complete login flow"""
        self.navigate()
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
        return self

    def is_error_visible(self) -> bool:
        """Check if error message is visible"""
        try:
            self.error_message.wait_for(state="visible", timeout=5000)
            return True
        except:
            return False

    def get_error_message(self) -> str:
        """Get error message text"""
        return self.error_message.text_content()


class DashboardPage(BasePage):
    """Dashboard page object"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.project_selector = page.locator("[data-testid='project-selector']")
        self.create_project_btn = page.locator("button:has-text('Create Project')")
        self.projects_nav = page.locator("a:has-text('Projects')")
        self.user_menu = page.locator("[data-testid='user-menu']")
        self.logout_option = page.locator("button:has-text('Logout')")

    def navigate(self):
        """Navigate to dashboard"""
        self.goto("/dashboard")
        return self

    def click_create_project(self):
        """Click create project button"""
        self.create_project_btn.click()
        return self

    def click_projects_nav(self):
        """Click projects navigation"""
        self.projects_nav.click()
        return self

    def open_user_menu(self):
        """Open user menu"""
        self.user_menu.click()
        return self

    def logout(self):
        """Logout user"""
        self.open_user_menu()
        self.logout_option.click()
        return self


class ProjectsPage(BasePage):
    """Projects list page object"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.create_btn = page.locator("button:has-text('Create Project')")
        self.search_input = page.locator("input[placeholder*='Search']")
        self.project_rows = page.locator("[data-testid='project-row']")

    def navigate(self):
        """Navigate to projects page"""
        self.goto("/projects")
        return self

    def click_create(self):
        """Click create project button"""
        self.create_btn.click()
        return self

    def search(self, query: str):
        """Search for project"""
        self.search_input.fill(query)
        self.page.wait_for_timeout(500)  # Wait for filter
        return self

    def get_project_count(self) -> int:
        """Get count of visible projects"""
        return self.project_rows.count()

    def get_project_names(self) -> List[str]:
        """Get list of visible project names"""
        count = self.project_rows.count()
        names = []
        for i in range(count):
            name = self.project_rows.nth(i).locator("[data-testid='project-name']").text_content()
            names.append(name)
        return names

    def click_project_by_name(self, name: str):
        """Click on project by name"""
        self.page.locator(f"text={name}").click()
        return self


class ProjectDetailPage(BasePage):
    """Project detail/dashboard page"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.create_suite_btn = page.locator("button:has-text('Create Suite')")
        self.project_title = page.locator("[data-testid='project-title']")
        self.suites_list = page.locator("[data-testid='suite-item']")

    def click_create_suite(self):
        """Click create test suite button"""
        self.create_suite_btn.click()
        return self

    def get_project_name(self) -> str:
        """Get project name"""
        return self.project_title.text_content()

    def get_suite_count(self) -> int:
        """Get count of test suites"""
        return self.suites_list.count()


class TestCasesPage(BasePage):
    """Test cases list page"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.create_btn = page.locator("button:has-text('Create Test Case')")
        self.test_case_rows = page.locator("[data-testid='test-case-row']")
        self.search_input = page.locator("input[placeholder*='Search']")

    def navigate(self, project_id: int):
        """Navigate to test cases page"""
        self.goto(f"/projects/{project_id}/test-cases")
        return self

    def click_create(self):
        """Click create test case button"""
        self.create_btn.click()
        return self

    def get_case_count(self) -> int:
        """Get count of visible test cases"""
        return self.test_case_rows.count()


class TestRunsPage(BasePage):
    """Test runs page"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.create_btn = page.locator("button:has-text('Create Run')")
        self.test_run_rows = page.locator("[data-testid='test-run-row']")

    def navigate(self, project_id: int):
        """Navigate to test runs page"""
        self.goto(f"/projects/{project_id}/test-runs")
        return self

    def click_create(self):
        """Click create run button"""
        self.create_btn.click()
        return self

    def get_run_count(self) -> int:
        """Get count of visible test runs"""
        return self.test_run_rows.count()


class ReportsPage(BasePage):
    """Reports page"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.dashboard_metrics = page.locator("[data-testid='metrics-card']")
        self.pass_rate_chart = page.locator("[data-testid='pass-rate-chart']")

    def navigate(self):
        """Navigate to reports page"""
        self.goto("/reports")
        return self

    def get_metrics_count(self) -> int:
        """Get count of metric cards"""
        return self.dashboard_metrics.count()


class UsersPage(BasePage):
    """Users management page"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.create_btn = page.locator("button:has-text('Create User')")
        self.user_rows = page.locator("[data-testid='user-row']")
        self.search_input = page.locator("input[placeholder*='Search']")

    def navigate(self):
        """Navigate to users page"""
        self.goto("/users")
        return self

    def click_create(self):
        """Click create user button"""
        self.create_btn.click()
        return self

    def get_user_count(self) -> int:
        """Get count of visible users"""
        return self.user_rows.count()

    def search(self, query: str):
        """Search for user"""
        self.search_input.fill(query)
        self.page.wait_for_timeout(500)  # Wait for filter
        return self


class ModalDialog(BasePage):
    """Modal dialog wrapper"""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.modal = page.locator("[role='dialog']")
        self.close_btn = page.locator("button[aria-label='Close']")
        self.submit_btn = page.locator("button:has-text('Save'), button:has-text('Create'), button:has-text('Submit')")

    def fill_field(self, label: str, value: str):
        """Fill a form field by label"""
        field = self.page.locator(f"label:has-text('{label}') + input, label:has-text('{label}') + textarea")
        field.fill(value)
        return self

    def select_dropdown(self, label: str, value: str):
        """Select dropdown option"""
        # Click the dropdown
        dropdown = self.page.locator(f"label:has-text('{label}') + [role='combobox']")
        dropdown.click()
        # Select the option
        option = self.page.locator(f"[role='option']:has-text('{value}')")
        option.click()
        return self

    def click_submit(self):
        """Click submit button"""
        self.submit_btn.click()
        return self

    def click_close(self):
        """Close modal"""
        self.close_btn.click()
        return self

    def is_visible(self) -> bool:
        """Check if modal is visible"""
        try:
            self.modal.wait_for(state="visible", timeout=5000)
            return True
        except:
            return False


class FormHelper:
    """Helper class for form interactions"""

    @staticmethod
    def fill_project_form(page: Page, name: str, description: str = ""):
        """Fill project creation form"""
        page.fill("input[name='name']", name)
        if description:
            page.fill("textarea[name='description']", description)

    @staticmethod
    def fill_test_case_form(page: Page, title: str, description: str = "", steps: List[dict] = None):
        """Fill test case form"""
        page.fill("input[name='title']", title)
        if description:
            page.fill("textarea[name='description']", description)

        # Add steps if provided
        if steps:
            for i, step in enumerate(steps):
                page.fill(f"input[name='step_{i}']", step.get("step", ""))
                page.fill(f"input[name='expected_{i}']", step.get("expected", ""))

    @staticmethod
    def fill_user_form(page: Page, name: str, email: str, role: str = "User"):
        """Fill user creation form"""
        page.fill("input[name='name']", name)
        page.fill("input[name='email']", email)
        # Select role from dropdown
        page.click("[data-testid='role-select']")
        page.click(f"[role='option']:has-text('{role}')")
