from typing import Callable, Any, Tuple, Optional
from api_core.api_facade import ApiFacade
from api_core.Objects.General.project import Project, TestSuite
from api_core.Objects.General.test_case import TestCase, TestStep
from api_core.Objects.General.user import AuthUser
from api_core.Objects.Builder.project_builder import ProjectBuilder, TestSuiteBuilder
from api_core.Objects.Builder.test_case_builder import TestCaseBuilder


class ProjectDataProvider:

    @staticmethod
    def create_project(user: AuthUser, ff_client: ApiFacade,
                       log_info: Callable, logger: Any) -> Project:
        ff_client.login(user)
        project = ProjectBuilder().build()
        created = ff_client.projects.create_project(project)
        assert created is not None, "Project creation failed"
        log_info(logger, f"Created project '{created.name}' (id={created.id})")
        return created

    @staticmethod
    def create_project_with_suite(user: AuthUser, ff_client: ApiFacade,
                                  log_info: Callable, logger: Any) -> Tuple[Project, TestSuite]:
        project = ProjectDataProvider.create_project(user, ff_client, log_info, logger)
        suite = TestSuiteBuilder().build()
        created_suite = ff_client.projects.create_suite(project.id, suite)
        assert created_suite is not None, "Suite creation failed"
        log_info(logger, f"Created suite '{created_suite.name}' (id={created_suite.id})")
        return project, created_suite

    @staticmethod
    def create_project_with_test_cases(user: AuthUser, ff_client: ApiFacade,
                                       case_count: int, log_info: Callable,
                                       logger: Any) -> Tuple[Project, TestSuite, list[TestCase]]:
        project, suite = ProjectDataProvider.create_project_with_suite(user, ff_client, log_info, logger)
        cases = []
        for i in range(case_count):
            tc = (
                TestCaseBuilder()
                .with_suite(suite.id)
                .with_title(f"Test Case {i + 1}")
                .with_steps([
                    TestStep(step=f"Step {i + 1}", expected=f"Expected result {i + 1}")
                ])
                .build()
            )
            created_tc = ff_client.test_cases.create_test_case(project.id, tc)
            assert created_tc is not None, f"Test case {i + 1} creation failed"
            cases.append(created_tc)
        log_info(logger, f"Created {len(cases)} test cases in project {project.id}")
        return project, suite, cases
