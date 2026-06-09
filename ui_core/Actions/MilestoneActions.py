from playwright.sync_api import Browser
from ui_core.Pages.Milestones.MilestonesPage import MilestonesPage
from utils.test_helpers import wait_until_true


class MilestoneActions:

    @staticmethod
    def navigate_to_project_milestones(browser: Browser, link: str, project_id: int) -> MilestonesPage:
        ms_page = MilestonesPage(browser)
        ms_page.navigate_to_url(f"{link}/projects/{project_id}/milestones")
        wait_until_true(lambda: ms_page.create_milestone_btn.is_visible, max_wait_time=10)
        return ms_page

    @staticmethod
    def create_milestone(ms_page: MilestonesPage, name: str,
                         description: str = "", due_date: str = "") -> None:
        ms_page.create_milestone_btn.click()
        wait_until_true(lambda: ms_page.form_name_input.is_visible, max_wait_time=10)
        ms_page.form_name_input.fill(name)
        if description:
            ms_page.form_description_input.fill(description)
        if due_date:
            ms_page.form_due_date_input.fill(due_date)
        ms_page.form_save_btn.click()
        wait_until_true(lambda: ms_page.success_notification.is_visible, max_wait_time=10)

    @staticmethod
    def edit_milestone(ms_page: MilestonesPage, new_name: str, new_due_date: str = "") -> None:
        ms_page.edit_btn.click()
        wait_until_true(lambda: ms_page.form_name_input.is_visible, max_wait_time=10)
        ms_page.form_name_input.fill(new_name)
        if new_due_date:
            ms_page.form_due_date_input.fill(new_due_date)
        ms_page.form_save_btn.click()
        wait_until_true(lambda: ms_page.success_notification.is_visible, max_wait_time=10)

    @staticmethod
    def delete_milestone(ms_page: MilestonesPage) -> None:
        ms_page.delete_btn.click()
        wait_until_true(lambda: ms_page.confirm_delete_btn.is_visible, max_wait_time=10)
        ms_page.confirm_delete_btn.click()
        wait_until_true(lambda: ms_page.success_notification.is_visible, max_wait_time=10)
