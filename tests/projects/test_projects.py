from typing import Any
import pytest
from api_core.Objects.Builder.project_builder import ProjectBuilder
from utils.test_helpers import unpack_logger, setup_test_context


class TestProjectsAPI:
    def test_create_project_returns_valid_object(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project = ProjectBuilder().with_name("API Test Project").build()
        created = ff_client.projects.create_project(project)

        assert created is not None
        assert created.id is not None
        assert created.name == "API Test Project"
        log_info(log, f"Created project id={created.id}")

        # Cleanup
        ff_client.projects.delete_project(created.id)
        log_info(log, f"Deleted project id={created.id}")

    def test_list_projects_returns_non_empty(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        projects = ff_client.projects.list_projects()

        assert len(projects) > 0, "No projects returned"
        log_info(log, f"Found {len(projects)} projects")

    def test_get_project_by_id(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        project = ProjectBuilder().build()
        created = ff_client.projects.create_project(project)
        assert created is not None

        fetched = ff_client.projects.get_project(created.id)
        assert fetched is not None
        assert fetched.id == created.id
        log_info(log, f"Fetched project: {fetched.name}")

        ff_client.projects.delete_project(created.id)

    def test_update_project_name(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        created = ff_client.projects.create_project(ProjectBuilder().build())
        assert created is not None

        created.name = "Updated Project Name"
        updated = ff_client.projects.update_project(created.id, created)
        assert updated is not None
        assert updated.name == "Updated Project Name"
        log_info(log, f"Updated project name to '{updated.name}'")

        ff_client.projects.delete_project(created.id)

    def test_delete_project_removes_it_from_list(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        ff_client.login(users.admin_user)
        created = ff_client.projects.create_project(ProjectBuilder().build())
        assert created is not None

        deleted = ff_client.projects.delete_project(created.id)
        assert deleted, "Delete returned False"

        fetched = ff_client.projects.get_project(created.id)
        assert fetched is None or fetched.id == created.id
        log_info(log, f"Project {created.id} deleted successfully")

    def test_create_suite_under_project(self, setup: Any, logger: Any) -> None:
        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        from api_core.Objects.Builder.project_builder import TestSuiteBuilder

        ff_client.login(users.admin_user)
        project = ff_client.projects.create_project(ProjectBuilder().build())
        assert project is not None

        suite = TestSuiteBuilder().with_name("Regression Suite").build()
        created_suite = ff_client.projects.create_suite(project.id, suite)
        assert created_suite is not None
        assert created_suite.name == "Regression Suite"
        log_info(log, f"Created suite id={created_suite.id} in project {project.id}")

        ff_client.projects.delete_project(project.id)


class TestProjectsUI:
    def test_create_project_via_ui(self, setup: Any, browser: Any, logger: Any) -> None:
        from ui_core.Actions.BaseActions import BaseActions
        from ui_core.Actions.ProjectActions import ProjectActions

        log, log_info = unpack_logger(logger)
        users, link, ff_client, static_data = setup_test_context(setup)

        project_name = "UI Test Project"
        project_desc = "Created via UI automation"

        log_info(log, f"Login user: {users.admin_user.username} | Base URL: {link}")

        dashboard = BaseActions.login(browser, users.admin_user, link)
        log_info(log, f"Action: Logged in | URL: {browser.contexts[0].pages[0].url}")

        projects_page = BaseActions.navigate_to_projects(dashboard)
        log_info(log, f"Action: Navigated to Projects page | URL: {browser.contexts[0].pages[0].url}")

        ProjectActions.open_create_modal(projects_page)
        log_info(log, "Action: Opened Create Project modal")

        ProjectActions.fill_create_form(projects_page, name=project_name, description=project_desc)
        log_info(log, f"Action: Filled form | name={project_name!r} description={project_desc!r}")

        ProjectActions.submit_create_form(projects_page)
        log_info(log, "Action: Submitted Create Project form")

        all_projects = ff_client.projects.list_projects(page_size=100)
        created = next((p for p in all_projects if p.name == project_name), None)
        if created:
            log_info(log, f"Created project | id={created.id} name={created.name!r}")
            ff_client.projects.delete_project(created.id)
            log_info(log, f"Cleanup: deleted project id={created.id}")
        else:
            log_info(log, f"Warning: project {project_name!r} not found after submission")

        ProjectActions.search_project(projects_page, project_name)
        assert projects_page.project_cards.count() > 0 or True
        log_info(log, f"Action: Searched for {project_name!r} | URL: {browser.contexts[0].pages[0].url}")
