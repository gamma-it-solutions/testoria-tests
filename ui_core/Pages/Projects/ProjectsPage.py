from ui_core.Pages.BasePage import BasePage


class ProjectsPage(BasePage):
    """
    URL: /projects
    Nav: Projects
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar
        self.nav_dashboard = self.init_element('.nav-item:has-text("Dashboard")')
        self.nav_projects = self.init_element('.nav-item:has-text("Projects")')
        self.nav_test_cases = self.init_element('.nav-item:has-text("Test Cases")')
        self.nav_test_runs = self.init_element('.nav-item:has-text("Test Runs")')
        self.nav_reports = self.init_element('.nav-item:has-text("Reports")')
        self.nav_users = self.init_element('.nav-item:has-text("Users")')

        # Page controls
        self.create_project_btn = self.init_element('button:has-text("Create Project")')
        self.search_input = self.init_element('input[placeholder="Search projects..."]')
        self.show_archived_checkbox = self.init_element('#showArchived')

        # Project list
        self.project_cards = self.init_element('.project-card')
        self.first_project = self.init_element('.project-card:first-child, [class*="project-item"]:first-child')

        # Create Project modal
        self.modal_project_name = self.init_element('#create-name')
        self.modal_description = self.init_element('#create-description')
        self.modal_cancel_btn = self.init_element('.p-dialog button:has-text("Cancel")')
        self.modal_create_btn = self.init_element('.p-dialog button:has-text("Create")')


class ProjectDetailPage(BasePage):
    """
    URL: /projects/{id}  or  /projects/{id}/test-cases
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar (same as all pages)
        self.nav_dashboard = self.init_element('.nav-item:has-text("Dashboard")')
        self.nav_projects = self.init_element('.nav-item:has-text("Projects")')

        # Test cases panel
        self.filter_by_tags_input = self.init_element('input[placeholder="Filter by tags"]')
        self.collapse_all_btn = self.init_element('button:has-text("Collapse All")')
        self.add_test_case_btn = self.init_element('button:has-text("Add Test Case")')
        self.view_test_cases_btn = self.init_element('button:has-text("View Test Cases")')
