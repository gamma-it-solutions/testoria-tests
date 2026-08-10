import time
from typing import Optional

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

    # How long to wait for the SPA to actually mount before deciding the asset
    # fetch failed and the page is worth reloading.
    APP_MOUNT_TIMEOUT_MS = 20000

    # Base back-off between login navigation attempts, multiplied per attempt.
    NETWORK_SETTLE_DELAY_S = 3

    @staticmethod
    def login(browser: Browser, auth_user: AuthUser, url: str) -> DashboardPage:
        login_page = LoginPage(browser)
        BaseActions._open_login_page(login_page, url)
        login_page.username_field.fill(auth_user.username)
        login_page.password_field.fill(auth_user.password)
        login_page.sign_in_button.click()
        dashboard = DashboardPage(browser)
        wait_until_true(lambda: dashboard.dashboard_view.is_visible, max_wait_time=15)
        return dashboard

    @staticmethod
    def _open_login_page(login_page: LoginPage, url: str, attempts: int = 3) -> None:
        """
        Open /login and wait for the app to mount, reloading if it didn't.

        Chromium inside a container intermittently hits net::ERR_NETWORK_CHANGED,
        which lands in one of two ways:

          1. goto() itself raises with that error, or
          2. goto() returns OK — the HTML shell is served — but the JS bundles are
             dropped, so Vue never mounts, the form never renders, and every
             locator times out against a blank page.

        Case 2 is invisible from goto()'s return value, so mount is asserted
        explicitly rather than inferred. Both cases are retried by navigating
        again (not reload(): after a failed goto the page may still be at
        about:blank, which reload would faithfully re-render). On a healthy page
        the first attempt succeeds and this costs nothing.
        """
        page = login_page.get_current_page()
        last_error: Optional[Exception] = None
        for attempt in range(attempts):
            try:
                page.goto(f"{url}/login", wait_until="networkidle")
                login_page.username_field.wait_for_visible(
                    timeout_ms=BaseActions.APP_MOUNT_TIMEOUT_MS
                )
                return
            except Exception as exc:
                last_error = exc
                # A fixed back-off, not a state wait — deliberately. There is no
                # observable "network is healthy again" condition to poll: case 1
                # raises instantly, so retrying instantly just re-raises instantly
                # (measured: three back-to-back attempts all fail inside 2s).
                # Chromium needs wall-clock time to settle its network state.
                if attempt < attempts - 1:
                    time.sleep(BaseActions.NETWORK_SETTLE_DELAY_S * (attempt + 1))
        raise last_error  # type: ignore[misc]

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
