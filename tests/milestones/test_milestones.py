from datetime import datetime, timedelta
from typing import Any
import pytest
from api_core.Objects.Builder.project_builder import ProjectBuilder, TestSuiteBuilder
from api_core.Objects.Builder.test_run_builder import TestRunBuilder
from api_core.Objects.Builder.milestone_builder import MilestoneBuilder
from utils.test_helpers import unpack_logger, setup_test_context


class TestMilestonesAPI:
    @pytest.fixture(autouse=True)
    def project(self, setup: Any):
        users, link, ff_client, static_data = setup_test_context(setup)
        ff_client.login(users.admin_user)

        project = ff_client.projects.create_project(ProjectBuilder().build())
        self.project_id = project.id
        self.ff_client = ff_client
        self.users = users

        yield

        ff_client.login(users.admin_user)
        ff_client.projects.delete_project(project.id)

    @pytest.mark.api
    def test_create_milestone(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        milestone = MilestoneBuilder().with_name("v1.0 Release").build()
        created = self.ff_client.milestones.create_milestone(self.project_id, milestone)

        assert created is not None
        assert created.id is not None
        assert created.name == "v1.0 Release"
        log_info(log, f"Created milestone id={created.id} name={created.name!r}")

    @pytest.mark.api
    def test_list_milestones(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        for i in range(3):
            m = MilestoneBuilder().with_name(f"Sprint {i + 1}").build()
            self.ff_client.milestones.create_milestone(self.project_id, m)

        milestones = self.ff_client.milestones.list_milestones(self.project_id)
        assert len(milestones) >= 3
        log_info(log, f"Found {len(milestones)} milestones")

    @pytest.mark.api
    def test_update_milestone(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        created = self.ff_client.milestones.create_milestone(
            self.project_id, MilestoneBuilder().with_name("Before Update").build()
        )
        assert created is not None

        created.name = "After Update"
        created.due_date = (datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d")
        updated = self.ff_client.milestones.update_milestone(created.id, created)

        assert updated is not None
        assert updated.name == "After Update"
        log_info(log, f"Updated milestone {created.id} | name={updated.name!r}")

    @pytest.mark.api
    def test_delete_milestone(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        created = self.ff_client.milestones.create_milestone(
            self.project_id, MilestoneBuilder().build()
        )
        assert created is not None

        deleted = self.ff_client.milestones.delete_milestone(created.id)
        assert deleted, "Delete returned False"
        log_info(log, f"Deleted milestone id={created.id}")

        milestones = self.ff_client.milestones.list_milestones(self.project_id)
        ids = {m.id for m in milestones}
        assert created.id not in ids, "Deleted milestone still appears in list"
        log_info(log, "Assertion: Milestone no longer present in list after delete")

    @pytest.mark.api
    def test_associate_milestone_with_test_run(self, logger: Any) -> None:
        log, log_info = unpack_logger(logger)

        milestone = self.ff_client.milestones.create_milestone(
            self.project_id, MilestoneBuilder().with_name("Release Milestone").build()
        )
        assert milestone is not None
        log_info(log, f"Created milestone id={milestone.id}")

        suite = self.ff_client.projects.create_suite(
            self.project_id, TestSuiteBuilder().build()
        )
        assert suite is not None

        run = self.ff_client.test_runs.create_run(
            self.project_id,
            TestRunBuilder().with_name("Run for Milestone").with_milestone(milestone.id).build(),
        )
        assert run is not None
        assert run.milestone_id == milestone.id
        log_info(log, f"Created test run id={run.id} linked to milestone id={milestone.id}")


class TestMilestonesUI:
    @pytest.fixture(autouse=True)
    def project(self, setup: Any):
        users, link, ff_client, static_data = setup_test_context(setup)
        ff_client.login(users.admin_user)

        proj = ff_client.projects.create_project(ProjectBuilder().build())
        self.project_id = proj.id
        self.ff_client = ff_client
        self.users = users
        self.link = link

        yield

        ff_client.login(users.admin_user)
        ff_client.projects.delete_project(proj.id)

    @pytest.mark.ui
    def test_create_milestone_via_ui(self, browser: Any, logger: Any) -> None:
        """TC-MILE-001: Create a milestone for a project and verify it appears in the list."""
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.MilestoneActions import MilestoneActions

        log, log_info = unpack_logger(logger)
        milestone_name = f"Sprint 1 - {datetime.now().strftime('%Y%m%d_%H%M%S')}"
        due_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

        dashboard = BaseActions.login(browser, self.users.admin_user, self.link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        ms_page = MilestoneActions.navigate_to_project_milestones(browser, self.link, self.project_id)
        log_info(log, f"Action: Navigated to milestones | project_id={self.project_id}")

        MilestoneActions.create_milestone(ms_page, name=milestone_name, due_date=due_date)
        log_info(log, f"Action: Submitted create form | name={milestone_name!r} due={due_date}")

        assert ms_page.success_notification.is_visible, "Create success notification not shown"
        log_info(log, "Assertion: Success notification is visible")

        milestones = self.ff_client.milestones.list_milestones(self.project_id)
        names = {m.name for m in milestones}
        assert milestone_name in names, f"Milestone {milestone_name!r} not found via API. Found: {names}"
        log_info(log, f"Assertion: Milestone {milestone_name!r} present in project list")

    @pytest.mark.ui
    def test_edit_milestone_via_ui(self, browser: Any, logger: Any) -> None:
        """TC-MILE-002: Edit an existing milestone and verify the update is reflected."""
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.MilestoneActions import MilestoneActions

        log, log_info = unpack_logger(logger)

        original = self.ff_client.milestones.create_milestone(
            self.project_id, MilestoneBuilder().with_name("Original Milestone").build()
        )
        assert original is not None, "Pre-condition failed: could not create milestone via API"
        log_info(log, f"Setup: Created milestone id={original.id} name={original.name!r}")

        updated_name = f"Updated Milestone {datetime.now().strftime('%Y%m%d_%H%M%S')}"
        new_due_date = (datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d")

        dashboard = BaseActions.login(browser, self.users.admin_user, self.link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        ms_page = MilestoneActions.navigate_to_project_milestones(browser, self.link, self.project_id)
        log_info(log, f"Action: Navigated to milestones | project_id={self.project_id}")

        MilestoneActions.edit_milestone(ms_page, new_name=updated_name, new_due_date=new_due_date)
        log_info(log, f"Action: Saved edit | new_name={updated_name!r} new_due={new_due_date}")

        assert ms_page.success_notification.is_visible, "Edit success notification not shown"
        log_info(log, "Assertion: Success notification is visible")

        fetched = self.ff_client.milestones.get_milestone(original.id)
        assert fetched is not None
        assert fetched.name == updated_name, \
            f"Expected name {updated_name!r}, got {fetched.name!r}"
        log_info(log, f"Assertion: Milestone name updated to {fetched.name!r} via API")

    @pytest.mark.ui
    @pytest.mark.skip(reason="TO BE IMPLEMENTED - milestone delete functionality is not yet available in the UI")
    def test_delete_milestone_via_ui(self, browser: Any, logger: Any) -> None:
        """TC-MILE-003: Delete a milestone and verify it is removed from the list."""
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.MilestoneActions import MilestoneActions

        log, log_info = unpack_logger(logger)

        target = self.ff_client.milestones.create_milestone(
            self.project_id, MilestoneBuilder().with_name("Milestone To Delete").build()
        )
        assert target is not None, "Pre-condition failed: could not create milestone via API"
        log_info(log, f"Setup: Created milestone id={target.id} name={target.name!r}")

        dashboard = BaseActions.login(browser, self.users.admin_user, self.link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        ms_page = MilestoneActions.navigate_to_project_milestones(browser, self.link, self.project_id)
        log_info(log, f"Action: Navigated to milestones | project_id={self.project_id}")

        MilestoneActions.delete_milestone(ms_page)
        log_info(log, f"Action: Confirmed delete for milestone id={target.id}")

        assert ms_page.success_notification.is_visible, "Delete success notification not shown"
        log_info(log, "Assertion: Success notification is visible")

        milestones = self.ff_client.milestones.list_milestones(self.project_id)
        ids = {m.id for m in milestones}
        assert target.id not in ids, f"Milestone id={target.id} still present after delete"
        log_info(log, "Assertion: Deleted milestone no longer in list")
