from ui_core.Pages.BasePage import BasePage


class TestRunsPage(BasePage):
    """
    URL: /test-runs
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar
        self.nav_test_runs = self.init_element('.nav-item:has-text("Test Runs")')

        # Page controls
        self.create_run_btn = self.init_element('button:has-text("Create Test Run")')
        self.row_actions_btn = self.init_element('[data-testid="row-actions-btn"]')

        # Test run table rows
        self.run_rows = self.init_element('tbody tr')


class CreateTestRunPage(BasePage):
    """
    URL: /test-runs/create  (stepper wizard)
    Steps: Basic Information → Select Test Cases → Review & Create
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Back navigation
        self.back_btn = self.init_element('button:has-text("Back to Test Runs")')

        # Stepper tabs
        self.step_basic_info = self.init_element('#pv_id_251_step_0')
        self.step_select_cases = self.init_element('#pv_id_251_step_1')
        self.step_review = self.init_element('#pv_id_251_step_2')

        # Step 1 — Basic Information
        self.project_select = self.init_element('[data-testid="create-project-select"]')
        self.name_input = self.init_element('[data-testid="create-name-input"]')
        self.environment_input = self.init_element('input[placeholder="Select environment"]')
        self.build_input = self.init_element('#build')

        # Step navigation buttons
        self.next_btn = self.init_element('[data-testid="create-next-btn"]')
        self.back_step_btn = self.init_element('button:has-text("Back")')
        self.skip_cases_btn = self.init_element('[data-testid="create-skip-cases-btn"]')
        self.next_with_cases_btn = self.init_element('[data-testid="create-next-btn"]')

        # Step 3 — Review & Create
        self.create_run_btn = self.init_element('[data-testid="create-submit-btn"]')
