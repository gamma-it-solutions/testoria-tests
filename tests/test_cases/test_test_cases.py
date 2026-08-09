from typing import Any
import pytest
from api_core.Objects.Builder.project_builder import ProjectBuilder, TestSuiteBuilder
from api_core.Objects.Builder.test_case_builder import TestCaseBuilder
from api_core.Objects.General.test_case import TestStep
from api_core.Enums.test_status import Priority
from utils.test_helpers import unpack_logger, setup_test_context


@pytest.mark.api
@pytest.mark.test_cases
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
