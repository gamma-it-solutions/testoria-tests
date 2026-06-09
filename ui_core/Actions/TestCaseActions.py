from playwright.sync_api import Browser
from ui_core.Pages.TestCases.TestCasesPage import TestCasesPage
from utils.test_helpers import wait_until_true


class TestCaseActions:

    @staticmethod
    def navigate_to_project_test_cases(browser: Browser, link: str, project_id: int) -> TestCasesPage:
        tc_page = TestCasesPage(browser)
        tc_page.navigate_to_url(f"{link}/projects/{project_id}/test-cases")
        wait_until_true(
            lambda: tc_page.add_test_case_btn.is_visible or tc_page.import_btn.is_visible,
            max_wait_time=10,
        )
        return tc_page

    @staticmethod
    def import_test_cases_from_file(tc_page: TestCasesPage, file_path: str) -> None:
        tc_page.import_btn.click()
        wait_until_true(lambda: tc_page.import_file_input.is_visible, max_wait_time=10)
        tc_page.import_file_input.set_input_files(file_path)
        tc_page.import_confirm_btn.click()
        wait_until_true(lambda: tc_page.import_success_notification.is_visible, max_wait_time=15)
