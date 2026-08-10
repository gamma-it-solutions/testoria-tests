from ui_core.Pages.Projects.ProjectsPage import ProjectsPage, ProjectDetailPage
from utils.test_helpers import wait_until_true


class ProjectActions:

    @staticmethod
    def search_project(page: ProjectsPage, name: str) -> bool:
        """Search for a project; returns whether its row became visible."""
        page.search_input.fill(name)
        return wait_until_true(lambda: page.project_row_by_name(name).is_visible, max_wait_time=10)

    @staticmethod
    def open_create_modal(page: ProjectsPage) -> None:
        page.create_project_btn.click()
        wait_until_true(lambda: page.modal_project_name.is_visible, max_wait_time=10)

    @staticmethod
    def fill_create_form(page: ProjectsPage, name: str, description: str = "") -> None:
        page.modal_project_name.fill(name)
        if description:
            page.modal_description.fill(description)

    @staticmethod
    def submit_create_form(page: ProjectsPage) -> ProjectDetailPage:
        """
        Submit the Create Project dialog.

        The app does not return to the list: handleCreateProject closes the dialog and
        router.push()es to /projects/{id}, so the detail view is the landing page.

        Readiness is the <h1>, not the action bar. "Back to Projects" renders
        unconditionally, but the heading sits behind `v-if="currentProject"` — so
        waiting on the button returns a page whose title is still empty, which is a
        race the local environment is fast enough to hide and CI is not.
        """
        page.modal_create_btn.click()
        detail_page = ProjectDetailPage(page.browser)
        wait_until_true(lambda: detail_page.project_title.is_visible, max_wait_time=15)
        return detail_page

    @staticmethod
    def back_to_projects(page: ProjectDetailPage) -> ProjectsPage:
        page.back_to_projects_btn.click()
        projects_page = ProjectsPage(page.browser)
        wait_until_true(lambda: projects_page.search_input.is_visible, max_wait_time=10)
        return projects_page

    @staticmethod
    def cancel_create_form(page: ProjectsPage) -> None:
        page.modal_cancel_btn.click()
        wait_until_true(lambda: not page.modal_cancel_btn.is_visible, max_wait_time=10)

    @staticmethod
    def toggle_show_archived(page: ProjectsPage) -> None:
        page.show_archived_checkbox.click()
        wait_until_true(lambda: True, max_wait_time=1)

    @staticmethod
    def open_first_project(page: ProjectsPage) -> ProjectDetailPage:
        page.first_project.click()
        detail_page = ProjectDetailPage(page.browser)
        # Same reason as submit_create_form: the heading, not the action bar.
        wait_until_true(lambda: detail_page.project_title.is_visible, max_wait_time=10)
        return detail_page
