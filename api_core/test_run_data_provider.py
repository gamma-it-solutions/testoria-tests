from typing import Callable, Any, Tuple, List
from api_core.api_facade import ApiFacade
from api_core.Objects.General.test_run import TestRun, TestResult
from api_core.Objects.General.user import AuthUser
from api_core.Objects.Builder.test_run_builder import TestRunBuilder
from api_core.Enums.test_status import ResultStatus
from api_core.project_data_provider import ProjectDataProvider


class TestRunDataProvider:

    @staticmethod
    def create_run_with_cases(user: AuthUser, ff_client: ApiFacade, project_id: int,
                              test_case_ids: List[int], log_info: Callable,
                              logger: Any) -> TestRun:
        ff_client.login(user)
        run = TestRunBuilder().build()
        created = ff_client.test_runs.create_run(project_id, run)
        assert created is not None, "Test run creation failed"

        if test_case_ids:
            ff_client.test_runs.set_run_cases(created.id, test_case_ids)
            log_info(logger, f"Added {len(test_case_ids)} cases to run {created.id}")

        log_info(logger, f"Created test run '{created.name}' (id={created.id})")
        return created

    @staticmethod
    def create_full_run(user: AuthUser, ff_client: ApiFacade, case_count: int = 3,
                        log_info: Callable = lambda l, m: None,
                        logger: Any = None) -> Tuple[Any, Any, Any, TestRun]:
        """Creates project + suite + test cases + run with all cases attached."""
        project, suite, cases = ProjectDataProvider.create_project_with_test_cases(
            user, ff_client, case_count, log_info, logger
        )
        case_ids = [c.id for c in cases]
        run = TestRunDataProvider.create_run_with_cases(user, ff_client, project.id, case_ids, log_info, logger)
        return project, suite, cases, run

    @staticmethod
    def submit_all_results(user: AuthUser, ff_client: ApiFacade, run_id: int,
                           test_case_ids: List[int], status: ResultStatus,
                           log_info: Callable = lambda l, m: None,
                           logger: Any = None) -> List[TestResult]:
        ff_client.login(user)
        results = []
        for tc_id in test_case_ids:
            result = TestResult(test_case_id=tc_id, status=status.value, comment="Automated result")
            submitted = ff_client.test_runs.submit_result(run_id, result)
            if submitted:
                results.append(submitted)
        log_info(logger, f"Submitted {len(results)} results with status '{status.value}' for run {run_id}")
        return results
