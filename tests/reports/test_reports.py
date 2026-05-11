from typing import Any
import pytest
from api_core.test_run_data_provider import TestRunDataProvider
from api_core.Enums.test_status import ResultStatus
from utils.test_helpers import unpack_logger, setup_test_context


def _get_any_project_id(ff_client, users) -> int:
    """Return the first available project id for reporting tests."""
    ff_client.login(users.admin_user)
    projects = ff_client.projects.list_projects()
    assert projects, "No projects available for reports tests"
    return projects[0].id


@pytest.mark.api
class TestReportsAPI:
    def test_get_project_dashboard(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        project_id = _get_any_project_id(ff_client, users)
        dashboard = ff_client.reports.get_dashboard(project_id)
        assert dashboard is not None
        log_info(log, f"Dashboard data: {list(dashboard.keys())}")

    def test_get_run_report_after_results_submitted(
        self, setup: Any, logger: Any
    ) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project, suite, cases, run = TestRunDataProvider.create_full_run(
            users.admin_user, ff_client, 2, log_info, log
        )

        TestRunDataProvider.submit_all_results(
            users.admin_user,
            ff_client,
            run.id,
            [c.id for c in cases],
            ResultStatus.PASSED,
            log_info,
            log,
        )

        report = ff_client.reports.get_run_report(run.id)
        assert report is not None
        log_info(log, f"Run report keys: {list(report.keys())}")

        ff_client.projects.delete_project(project.id)

    def test_get_project_metrics(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        project_id = _get_any_project_id(ff_client, users)
        metrics = ff_client.reports.get_project_metrics(project_id, days=30)
        assert metrics is not None
        log_info(log, f"Metrics for last 30 days: {metrics}")

    def test_custom_report_returns_results(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        project_id = _get_any_project_id(ff_client, users)
        report = ff_client.reports.run_custom_report(
            project_id=project_id,
            status=[ResultStatus.PASSED.value],
        )
        assert report is not None
        log_info(log, f"Custom report: {report.get('total', 0)} results")


@pytest.mark.ui
class TestReportsUI:
    def test_reports_page_loads_with_export_buttons(
        self, setup: Any, browser: Any, logger: Any
    ) -> None:
        from ui_core.Actions.BaseActions import BaseActions

        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        dashboard = BaseActions.login(browser, users.admin_user, link)
        reports_page = BaseActions.navigate_to_reports(dashboard)
        log_info(log, f"Dumped reports page HTML and screenshot to {debug_dir}")

        # 1. Сначала открываем выпадающий список (Dropdown)
        reports_page.project_dropdown.click()

        # 2. Выбираем проект (это действие подгружает кнопки на страницу)
        reports_page.select_project("Testoria Automation")

        # 3. Теперь ждем, пока кнопки станут видимыми
        reports_page.export_pdf_btn.wait_for_visible()
        reports_page.export_excel_btn.wait_for_visible()

        # 4. Проверяем их наличие (финальный аккорд)
        assert reports_page.export_pdf_btn.is_visible
        assert reports_page.export_excel_btn.is_visible

        log_info(
            log, "Reports page loaded with Export PDF and Export Excel buttons visible"
        )
