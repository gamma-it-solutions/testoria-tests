from typing import Any
import pytest
from api_core.Objects.Builder.project_builder import ProjectBuilder, TestSuiteBuilder
from api_core.Objects.Builder.test_case_builder import TestCaseBuilder
from api_core.Objects.General.test_case import TestStep
from api_core.Enums.test_status import Priority
from utils.test_helpers import unpack_logger, setup_test_context
from utils.path_utils import get_project_directory


class TestTestCasesAPI:
    @pytest.fixture(autouse=True)
    def project_and_suite(self, setup: Any):
        """Create a fresh project + suite for each test class instance."""
        users, link, ff_client, static_data = setup_test_context(setup)
        ff_client.login(users.admin_user)

        project = ff_client.projects.create_project(ProjectBuilder().build())
        suite = ff_client.projects.create_suite(project.id, TestSuiteBuilder().build())
        self.project_id = project.id
        self.suite_id = suite.id
        self.ff_client = ff_client
        self.users = users

        yield

        ff_client.login(users.admin_user)
        ff_client.projects.delete_project(project.id)

    def test_create_test_case_with_steps(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        tc = (
            TestCaseBuilder()
            .with_suite(self.suite_id)
            .with_title("Login with valid credentials")
            .with_priority(Priority.HIGH)
            .with_steps([
                TestStep(step="Navigate to /login", expected="Login page is displayed"),
                TestStep(step="Enter valid credentials", expected="User is authenticated"),
            ])
            .with_tags(["smoke", "auth"])
            .build()
        )
        created = self.ff_client.test_cases.create_test_case(self.project_id, tc)
        assert created is not None
        assert created.title == "Login with valid credentials"
        assert len(created.steps) == 2
        log_info(log, f"Created test case id={created.id}")

    def test_list_test_cases_for_project(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        for i in range(3):
            tc = TestCaseBuilder().with_suite(self.suite_id).with_title(f"TC {i}").build()
            self.ff_client.test_cases.create_test_case(self.project_id, tc)

        cases = self.ff_client.test_cases.list_test_cases(self.project_id)
        assert len(cases) >= 3
        log_info(log, f"Found {len(cases)} test cases")

    def test_update_test_case_priority(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        tc = TestCaseBuilder().with_suite(self.suite_id).build()
        created = self.ff_client.test_cases.create_test_case(self.project_id, tc)
        assert created is not None

        created.priority = Priority.CRITICAL.value
        updated = self.ff_client.test_cases.update_test_case(created.id, created)
        assert updated is not None
        assert updated.priority == Priority.CRITICAL.value
        log_info(log, f"Updated test case {created.id} priority to CRITICAL")

    def test_delete_test_case(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        tc = TestCaseBuilder().with_suite(self.suite_id).build()
        created = self.ff_client.test_cases.create_test_case(self.project_id, tc)
        assert created is not None

        deleted = self.ff_client.test_cases.delete_test_case(created.id)
        assert deleted, "Delete returned False"
        log_info(log, f"Test case {created.id} deleted")

    @pytest.mark.parametrize("priority", [Priority.LOW, Priority.MEDIUM, Priority.HIGH, Priority.CRITICAL])
    def test_create_test_case_all_priorities(self, priority: Priority, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        tc = TestCaseBuilder().with_suite(self.suite_id).with_priority(priority).build()
        created = self.ff_client.test_cases.create_test_case(self.project_id, tc)
        assert created is not None
        assert created.priority == priority.value
        log_info(log, f"Created test case with priority '{priority.value}' id={created.id}")


class TestTestCasesImportExportUI:
    @pytest.fixture(autouse=True)
    def project_and_suite(self, setup: Any):
        users, link, ff_client, static_data = setup_test_context(setup)
        ff_client.login(users.admin_user)

        project = ff_client.projects.create_project(ProjectBuilder().build())
        suite = ff_client.projects.create_suite(project.id, TestSuiteBuilder().build())
        self.project_id = project.id
        self.suite_id = suite.id
        self.ff_client = ff_client
        self.users = users
        self.link = link

        yield

        ff_client.login(users.admin_user)
        ff_client.projects.delete_project(project.id)

    @pytest.mark.ui
    def test_import_test_cases_from_file(self, browser: Any, logger: Any) -> None:
        """TC-CASE-009: Import test cases from a valid JSON file and verify they appear with correct fields."""
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.TestCaseActions import TestCaseActions

        log, log_info = unpack_logger(logger)
        import_file = str(get_project_directory("tests/fixtures") / "test_cases_import.json")
        log_info(log, f"Import file: {import_file}")

        dashboard = BaseActions.login(browser, self.users.admin_user, self.link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        tc_page = TestCaseActions.navigate_to_project_test_cases(browser, self.link, self.project_id)
        log_info(log, f"Action: Navigated to project test cases | project_id={self.project_id}")

        TestCaseActions.import_test_cases_from_file(tc_page, import_file)
        log_info(log, "Action: Uploaded import file and confirmed")

        assert tc_page.import_success_notification.is_visible, "Import success notification not shown"
        log_info(log, "Assertion: Success notification is visible")

        cases = self.ff_client.test_cases.list_test_cases(self.project_id)
        imported_titles = {tc.title for tc in cases}
        expected_titles = {
            "Import TC - Login with valid credentials",
            "Import TC - Login with invalid credentials",
            "Import TC - Create a new project",
        }
        for title in expected_titles:
            assert title in imported_titles, f"Imported test case not found in list: {title!r}"
        log_info(log, f"Assertion: All {len(expected_titles)} imported titles present in project")

        for tc in cases:
            if tc.title in expected_titles:
                assert tc.priority in ("low", "medium", "high", "critical"), \
                    f"Unexpected priority value for {tc.title!r}: {tc.priority!r}"
        log_info(log, "Assertion: Imported cases have valid field values")

    @pytest.mark.ui
    @pytest.mark.skip(reason="TO BE IMPLEMENTED - export functionality is not yet available in the application")
    def test_export_test_cases(self, browser: Any, logger: Any) -> None:
        """TC-CASE-010: Export project test cases and verify a file is downloaded in a supported format."""
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.TestCaseActions import TestCaseActions

        log, log_info = unpack_logger(logger)

        for i in range(3):
            tc = TestCaseBuilder().with_suite(self.suite_id).with_title(f"Export TC {i + 1}").build()
            self.ff_client.test_cases.create_test_case(self.project_id, tc)
        log_info(log, "Setup: Created 3 test cases for export")

        dashboard = BaseActions.login(browser, self.users.admin_user, self.link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        tc_page = TestCaseActions.navigate_to_project_test_cases(browser, self.link, self.project_id)
        log_info(log, f"Action: Navigated to project test cases | project_id={self.project_id}")

        with tc_page.get_current_page().expect_download() as download_info:
            tc_page.export_btn.click()
        download = download_info.value
        log_info(log, f"Action: Clicked Export | filename={download.suggested_filename}")

        assert download.suggested_filename, "No file was downloaded after clicking Export"
        assert download.suggested_filename.endswith((".csv", ".json")), \
            f"Downloaded file has unsupported format: {download.suggested_filename!r}"
        log_info(log, f"Assertion: Export file downloaded in supported format | filename={download.suggested_filename}")
