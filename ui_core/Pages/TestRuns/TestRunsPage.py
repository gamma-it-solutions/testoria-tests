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
        self.back_btn = self.init_element('[data-testid="create-back-btn"]')

        # Stepper tabs. The panels for all three steps are in the DOM at once and the
        # step buttons carry PrimeVue-generated ids (pv_id_<n>_step_<i>) that change
        # between renders — match on the visible step label instead.
        self.step_basic_info = self.init_element('button:has-text("Basic Information")')
        self.step_select_cases = self.init_element('button:has-text("Select Test Cases")')
        self.step_review = self.init_element('button:has-text("Review & Create")')

        # Step 1 — Basic Information
        self.project_select = self.init_element('[data-testid="create-project-select"]')
        self.name_input = self.init_element('[data-testid="create-name-input"]')
        self.environment_input = self.init_element('input[placeholder="Select environment"]')
        self.browser_input = self.init_element('input[placeholder="Select browser"]')
        self.build_input = self.init_element('#build')

        # Step navigation. Every step panel renders its own create-next-btn /
        # create-cancel-btn, so these testids match 2-3 elements at once — the
        # hidden ones belong to the steps that are not on screen. Scope to :visible.
        self.next_btn = self.init_element('[data-testid="create-next-btn"]:visible')
        self.cancel_btn = self.init_element('[data-testid="create-cancel-btn"]:visible')
        self.skip_cases_btn = self.init_element('[data-testid="create-skip-cases-btn"]:visible')
        self.empty_cases_message = self.init_element('[data-testid="create-empty-message"]:visible')

        # Step 3 — Review & Create
        self.create_run_btn = self.init_element('[data-testid="create-submit-btn"]:visible')

    def project_option(self, name: str):
        """Option in the project dropdown overlay."""
        return self.init_element(f'[role="option"]:has-text("{name}")')
