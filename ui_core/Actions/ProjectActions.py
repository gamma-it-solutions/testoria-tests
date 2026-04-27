from ui_core.Pages.Projects.ProjectsPage import ProjectsPage, ProjectDetailPage
from utils.test_helpers import wait_until_true


class ProjectActions:

    @staticmethod
    def search_project(page: ProjectsPage, name: str) -> None:
        page.search_input.fill(name)
        wait_until_true(lambda: True, max_wait_time=1)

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
    def submit_create_form(page: ProjectsPage) -> None:
        page.modal_create_btn.click()
        wait_until_true(lambda: not page.modal_create_btn.is_visible, max_wait_time=10)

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
        wait_until_true(lambda: detail_page.add_test_case_btn.is_visible, max_wait_time=10)
        return detail_page
