from typing import Any
import pytest
from api_core.Enums.test_status import ResultStatus
from api_core.test_run_data_provider import TestRunDataProvider
from utils.test_helpers import unpack_logger, setup_test_context


class TestTestRunsAPI:
    def test_create_run_and_submit_results(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project, suite, cases, run = TestRunDataProvider.create_full_run(
            user=users.admin_user, ff_client=ff_client, case_count=3,
            log_info=log_info, logger=log,
        )

        assert run is not None
        assert run.id is not None
        log_info(log, f"Created run id={run.id} with {len(cases)} cases")

        # Submit passed results for all cases
        results = TestRunDataProvider.submit_all_results(
            users.admin_user, ff_client, run.id,
            [c.id for c in cases], ResultStatus.PASSED, log_info, log,
        )
        assert len(results) == 3
        log_info(log, f"Submitted {len(results)} PASSED results")

        # Verify progress
        progress = ff_client.test_runs.get_progress(run.id)
        assert progress is not None
        assert progress.get("passed", 0) == 3
        log_info(log, f"Run progress: {progress}")

        # Cleanup
        ff_client.projects.delete_project(project.id)

    def test_close_run_changes_status(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project, suite, cases, run = TestRunDataProvider.create_full_run(
            users.admin_user, ff_client, 1, log_info, log
        )

        closed = ff_client.test_runs.close_run(run.id)
        assert closed, "Close run returned False"

        fetched = ff_client.test_runs.get_run(run.id)
        assert fetched is not None
        assert fetched.status in ("closed", "completed")
        log_info(log, f"Run {run.id} closed successfully")

        ff_client.projects.delete_project(project.id)

    @pytest.mark.parametrize("status", [ResultStatus.PASSED, ResultStatus.FAILED, ResultStatus.BLOCKED])
    def test_submit_result_statuses(self, setup: Any, logger: Any, status: ResultStatus) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project, suite, cases, run = TestRunDataProvider.create_full_run(
            users.admin_user, ff_client, 1, log_info, log
        )

        results = TestRunDataProvider.submit_all_results(
            users.admin_user, ff_client, run.id, [cases[0].id], status, log_info, log
        )
        assert len(results) == 1
        assert results[0].status == status.value
        log_info(log, f"Result submitted with status '{status.value}'")

        ff_client.projects.delete_project(project.id)


class TestTestRunsUI:
    def test_create_test_run_via_ui_wizard(self, setup: Any, browser: Any, logger: Any) -> None:
        import re
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.TestRunActions import TestRunActions

        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        run_name = "UI Smoke Run"

        log_info(log, f"Login user: {users.admin_user.username} | Base URL: {link}")

        dashboard = BaseActions.login(browser, users.admin_user, link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        runs_page = BaseActions.navigate_to_test_runs(dashboard)
        log_info(log, f"Action: Navigated to Test Runs page | URL: {browser.contexts[0].pages[0].url}")

        create_page = TestRunActions.open_create_run(runs_page)
        log_info(log, "Action: Opened Create Test Run wizard")

        TestRunActions.fill_basic_info(create_page, name=run_name, environment="staging", build="v1.0.0")
        log_info(log, f"Action: Filled basic info | name={run_name!r} environment='staging' build='v1.0.0'")

        TestRunActions.proceed_to_select_cases(create_page)
        log_info(log, "Action: Proceeded to case selection step")

        TestRunActions.skip_case_selection(create_page)
        log_info(log, "Action: Skipped case selection")

        TestRunActions.submit_create_run(create_page)

        current_url = browser.contexts[0].pages[0].url
        log_info(log, f"Action: Submitted run | URL: {current_url}")

        run_id_match = re.search(r'/test-runs/(\d+)', current_url)
        if run_id_match:
            log_info(log, f"Created run | id={run_id_match.group(1)} name={run_name!r}")
        else:
            all_runs = ff_client.test_runs.list_runs(project_id=static_data.project_id)
            created_run = next((r for r in all_runs if r.name == run_name), None)
            if created_run:
                log_info(log, f"Created run | id={created_run.id} name={created_run.name!r}")
