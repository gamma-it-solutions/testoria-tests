from ui_core.Pages.BasePage import BasePage


class TestCasesPage(BasePage):
    """
    URL: /test-cases  (global view — project selector)
    URL: /projects/{id}/test-cases  (project-scoped view)
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar
        self.nav_test_cases = self.init_element('.nav-item:has-text("Test Cases")')
        self.nav_projects = self.init_element('.nav-item:has-text("Projects")')

        # Global test cases list — project picker
        self.project_search_input = self.init_element('input[placeholder="Search projects..."], input.search-input')
        self.view_test_cases_btn = self.init_element('button:has-text("View Test Cases")')

        # Project-scoped test cases list
        self.filter_by_tags_input = self.init_element('input[placeholder="Filter by tags"]')
        self.collapse_all_btn = self.init_element('button:has-text("Collapse All")')
        self.add_test_case_btn = self.init_element('button:has-text("Add Test Case")')

        # Test case rows
        self.test_case_rows = self.init_element('[class*="test-case-row"], tbody tr')

        # Import
        self.import_btn = self.init_element('button:has-text("Import")')
        self.import_file_input = self.init_element('input[type="file"]')
        self.import_confirm_btn = self.init_element(
            '[role="dialog"] button:has-text("Import"), '
            '[class*="modal"] button:has-text("Import"), '
            '[class*="modal"] button[type="submit"]'
        )
        self.import_success_notification = self.init_element('[class*="success"], [role="alert"]')

        # Export
        self.export_btn = self.init_element('button:has-text("Export")')
