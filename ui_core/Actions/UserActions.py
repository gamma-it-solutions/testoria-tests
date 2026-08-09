from ui_core.Pages.Users.UsersPage import UsersPage
from utils.test_helpers import wait_until_true


class UserActions:

    @staticmethod
    def search_user(page: UsersPage, query: str) -> None:
        page.search_input.fill(query)
        wait_until_true(lambda: True, max_wait_time=1)

    @staticmethod
    def open_create_modal(page: UsersPage) -> None:
        page.create_user_btn.click()
        wait_until_true(lambda: page.modal_username.is_visible, max_wait_time=10)

    @staticmethod
    def fill_create_form(page: UsersPage, username: str, email: str,
                         full_name: str) -> None:
        """The Create User modal has no password field — the backend assigns the credential."""
        page.modal_username.fill(username)
        page.modal_email.fill(email)
        page.modal_full_name.fill(full_name)

    @staticmethod
    def submit_create_form(page: UsersPage) -> None:
        page.modal_create_btn.click()
        wait_until_true(lambda: not page.modal_create_btn.is_visible, max_wait_time=10)

    @staticmethod
    def cancel_create_form(page: UsersPage) -> None:
        page.modal_cancel_btn.click()
        wait_until_true(lambda: not page.modal_cancel_btn.is_visible, max_wait_time=10)

    @staticmethod
    def get_user_row_count(page: UsersPage) -> int:
        return page.user_rows.count()
