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
        self.create_project_btn = self.init_element('button[aria-label="Create Project"]')
        self.search_input = self.init_element('input[placeholder="Search projects..."]')
        self.show_archived_checkbox = self.init_element('[data-testid="show-archived-checkbox"]')

        # Project list — rendered as a PrimeVue DataTable, one <tr> per project
        self.project_rows = self.init_element('.p-datatable-tbody > tr')
        self.first_project = self.init_element('.p-datatable-tbody > tr:first-child')

        # Create Project modal
        # aria-label, not :has-text — "Create" is a substring of the page-level
        # "Create Project" button behind the overlay, which matches 3 elements.
        self.modal_project_name = self.init_element('#create-name')
        self.modal_description = self.init_element('#create-description')
        self.modal_cancel_btn = self.init_element('button[aria-label="Cancel"]')
        self.modal_create_btn = self.init_element('button[aria-label="Create"]')

    def project_row_by_name(self, name: str):
        """Row for a specific project, for presence/absence assertions after a search."""
        return self.init_element(f'.p-datatable-tbody > tr:has-text("{name}")')


class ProjectDetailPage(BasePage):
    """
    URL: /projects/{id}

    Reached either by clicking a row on the Projects list or by creating a project —
    ProjectListView.handleCreateProject ends with router.push('/projects/{id}').
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar (same as all pages)
        self.nav_dashboard = self.init_element('.nav-item:has-text("Dashboard")')
        self.nav_projects = self.init_element('.nav-item:has-text("Projects")')

        # Header — the project name is the page <h1>.
        # Scoped to .project-detail-view on purpose: the Projects *list* uses the
        # same `.page-header h1` markup for its own "Projects" heading, so an
        # unscoped selector matches the page being navigated away from and any
        # wait on it returns instantly against the wrong view.
        self.project_title = self.init_element('.project-detail-view .page-header h1')

        # Action bar
        self.back_to_projects_btn = self.init_element('button[aria-label="Back to Projects"]')
        self.test_cases_btn = self.init_element('button[aria-label="Test Cases"]')
        self.new_test_suite_btn = self.init_element('button[aria-label="New Test Suite"]')
        self.new_test_run_btn = self.init_element('button[aria-label="New Test Run"]')
        self.edit_btn = self.init_element('[data-testid="project-detail-edit-btn"]')
        self.delete_btn = self.init_element('[data-testid="project-detail-delete-btn"]')
