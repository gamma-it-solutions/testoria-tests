from typing import Any
import pytest
from api_core.Enums.test_status import ResultStatus
from api_core.test_run_data_provider import TestRunDataProvider
from utils.test_helpers import unpack_logger, setup_test_context


class TestCIIntegrationAPI:
    @pytest.mark.api
    @pytest.mark.skip(reason="TO BE IMPLEMENTED - CI badge endpoint is not yet available")
    def test_access_run_status_badge(self, setup: Any, logger: Any) -> None:
        """TC-CI-001: Badge URL returns an SVG image reflecting the correct completed run status."""
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project, suite, cases, run = TestRunDataProvider.create_full_run(
            user=users.admin_user,
            ff_client=ff_client,
            case_count=3,
            log_info=log_info,
            logger=log,
        )
        log_info(log, f"Setup: Created run id={run.id} with {len(cases)} cases")

        results = TestRunDataProvider.submit_all_results(
            users.admin_user, ff_client, run.id,
            [c.id for c in cases], ResultStatus.PASSED, log_info, log,
        )
        assert len(results) == len(cases)
        log_info(log, f"Setup: Submitted {len(results)} PASSED results")

        closed = ff_client.test_runs.close_run(run.id)
        assert closed, "Failed to close the test run"
        log_info(log, f"Setup: Closed run id={run.id}")

        badge_url = f"{link}/api/v1/test-runs/{run.id}/badge"
        log_info(log, f"Action: Requesting badge | URL: {badge_url}")

        resp = ff_client.api_client.send_get(badge_url)

        assert resp is not None, "No response from badge endpoint"
        assert resp.status_code == 200, \
            f"Expected 200, got {resp.status_code}"
        log_info(log, f"Assertion: Badge endpoint returned HTTP {resp.status_code}")

        content_type = resp.headers.get("Content-Type", "")
        assert "svg" in content_type.lower(), \
            f"Expected SVG content type, got: {content_type!r}"
        log_info(log, f"Assertion: Content-Type is SVG | {content_type}")

        body = resp.text
        assert "<svg" in body, "Response body does not contain an SVG element"
        assert "passed" in body.lower(), \
            f"Expected 'passed' status in SVG body. Body excerpt: {body[:300]}"
        log_info(log, "Assertion: SVG body contains correct 'passed' status text")

        # Cleanup
        ff_client.projects.delete_project(project.id)
        log_info(log, f"Cleanup: Deleted project id={project.id}")
