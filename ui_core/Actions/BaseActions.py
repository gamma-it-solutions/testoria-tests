from playwright.sync_api import Browser
from api_core.Objects.General.user import AuthUser
from ui_core.Pages.LoginPage import LoginPage
from ui_core.Pages.Dashboard.DashboardPage import DashboardPage
from ui_core.Pages.Projects.ProjectsPage import ProjectsPage
from ui_core.Pages.TestCases.TestCasesPage import TestCasesPage
from ui_core.Pages.TestRuns.TestRunsPage import TestRunsPage
from ui_core.Pages.Reports.ReportsPage import ReportsPage
from ui_core.Pages.Users.UsersPage import UsersPage
from utils.test_helpers import wait_until_true


class BaseActions:

    @staticmethod
    def login(browser: Browser, auth_user: AuthUser, url: str) -> DashboardPage:
        login_page = LoginPage(browser)
        login_page.get_current_page().goto(f"{url}/login", wait_until="networkidle")
        login_page.username_field.fill(auth_user.username)
        login_page.password_field.fill(auth_user.password)
        login_page.sign_in_button.click()
        dashboard = DashboardPage(browser)
        wait_until_true(lambda: dashboard.dashboard_view.is_visible, max_wait_time=15)
        return dashboard

    @staticmethod
    def logout(dashboard: DashboardPage) -> None:
        dashboard.user_avatar.click()
        logout_btn = dashboard.init_element('button:has-text("Logout"), [aria-label*="logout"], [aria-label*="Logout"]')
        if logout_btn.is_visible:
            logout_btn.click()

    @staticmethod
    def navigate_to_projects(dashboard: DashboardPage) -> ProjectsPage:
        dashboard.nav_projects.click()
        page = ProjectsPage(dashboard.browser)
        wait_until_true(lambda: page.create_project_btn.is_visible, max_wait_time=10)
        return page

    @staticmethod
    def navigate_to_test_cases(dashboard: DashboardPage) -> TestCasesPage:
        dashboard.nav_test_cases.click()
        page = TestCasesPage(dashboard.browser)
        wait_until_true(lambda: page.view_test_cases_btn.is_visible or page.add_test_case_btn.is_visible,
                        max_wait_time=10)
        return page

    @staticmethod
    def navigate_to_test_runs(dashboard: DashboardPage) -> TestRunsPage:
        dashboard.nav_test_runs.click()
        page = TestRunsPage(dashboard.browser)
        wait_until_true(lambda: page.create_run_btn.is_visible, max_wait_time=10)
        return page

    @staticmethod
    def navigate_to_reports(dashboard: DashboardPage) -> ReportsPage:
        dashboard.nav_reports.click()
        page = ReportsPage(dashboard.browser)
        wait_until_true(lambda: page.export_pdf_btn.is_visible, max_wait_time=10)
        return page

    @staticmethod
    def navigate_to_users(dashboard: DashboardPage) -> UsersPage:
        dashboard.nav_users.click()
        page = UsersPage(dashboard.browser)
        wait_until_true(lambda: page.create_user_btn.is_visible, max_wait_time=10)
        return page
