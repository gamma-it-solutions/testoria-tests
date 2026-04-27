from ui_core.Pages.BasePage import BasePage


class DashboardPage(BasePage):
    """
    URL: /
    Nav: Dashboard (role="link" class="nav-item active")
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar navigation items
        self.nav_dashboard = self.init_element('.nav-item:has-text("Dashboard")')
        self.nav_projects = self.init_element('.nav-item:has-text("Projects")')
        self.nav_test_cases = self.init_element('.nav-item:has-text("Test Cases")')
        self.nav_test_runs = self.init_element('.nav-item:has-text("Test Runs")')
        self.nav_reports = self.init_element('.nav-item:has-text("Reports")')
        self.nav_users = self.init_element('.nav-item:has-text("Users")')

        # User avatar / profile menu
        self.user_avatar = self.init_element('[aria-label="User menu for admin"]')

        # Dashboard content
        self.dashboard_view = self.init_element('[data-testid="dashboard-view"]')
        self.new_test_run_btn = self.init_element('button:has-text("New Test Run")')
        self.view_all_reports_btn = self.init_element('button:has-text("View all in Reports")')
        self.view_all_btn = self.init_element('button:has-text("View All")')
        self.browse_projects_btn = self.init_element('button:has-text("Browse Projects")')
        self.create_test_case_btn = self.init_element('button:has-text("Create Test Case")')
        self.view_reports_btn = self.init_element('button:has-text("View Reports")')
        self.start_new_run_btn = self.init_element('button:has-text("Start New Run")')
