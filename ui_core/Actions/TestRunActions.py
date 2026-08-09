from ui_core.Pages.TestRuns.TestRunsPage import TestRunsPage, CreateTestRunPage
from utils.test_helpers import wait_until_true


class TestRunActions:

    @staticmethod
    def open_create_run(page: TestRunsPage) -> CreateTestRunPage:
        page.create_run_btn.click()
        create_page = CreateTestRunPage(page.browser)
        wait_until_true(lambda: create_page.name_input.is_visible, max_wait_time=10)
        return create_page

    @staticmethod
    def select_project(page: CreateTestRunPage, name: str) -> None:
        """Pick a project in step 1. The wizard cannot advance without one."""
        page.project_select.click()
        option = page.project_option(name)
        wait_until_true(lambda: option.is_visible, max_wait_time=10)
        option.click()
        wait_until_true(lambda: not option.is_visible, max_wait_time=10)

    @staticmethod
    def fill_basic_info(page: CreateTestRunPage, name: str, project: str = "",
                        environment: str = "", build: str = "") -> None:
        if project:
            TestRunActions.select_project(page, project)
        page.name_input.fill(name)
        if environment:
            page.environment_input.fill(environment)
        if build:
            page.build_input.fill(build)

    @staticmethod
    def proceed_to_select_cases(page: CreateTestRunPage) -> None:
        page.next_btn.click()
        wait_until_true(lambda: page.skip_cases_btn.is_visible, max_wait_time=10)

    @staticmethod
    def skip_case_selection(page: CreateTestRunPage) -> None:
        page.skip_cases_btn.click()
        wait_until_true(lambda: page.create_run_btn.is_visible, max_wait_time=10)

    @staticmethod
    def submit_create_run(page: CreateTestRunPage) -> None:
        page.create_run_btn.click()
        wait_until_true(lambda: not page.create_run_btn.is_visible, max_wait_time=15)

    @staticmethod
    def get_run_row_count(page: TestRunsPage) -> int:
        return page.run_rows.count()
