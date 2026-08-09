from ui_core.Pages.BasePage import BasePage


class UsersPage(BasePage):
    """
    URL: /users
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar
        self.nav_users = self.init_element('.nav-item:has-text("Users")')

        # Page controls
        self.export_csv_btn = self.init_element('button[aria-label="Export CSV"]')
        self.export_excel_btn = self.init_element('button[aria-label="Export Excel"]')
        self.bulk_create_btn = self.init_element('button[aria-label="Bulk Create"]')
        self.create_user_btn = self.init_element('button[aria-label="Create User"]')
        self.search_input = self.init_element('input[placeholder="Search users..."]')

        # Users table rows
        self.user_rows = self.init_element('.p-datatable-tbody > tr')

        # Create User modal — fields are Username*, Email*, Full Name, Role, Active.
        # There is no password input: the backend assigns the credential.
        self.modal_username = self.init_element('#user-username')
        self.modal_email = self.init_element('#user-email')
        self.modal_full_name = self.init_element('#user-fullname')
        self.modal_role_select = self.init_element('#user-role')
        self.modal_active_toggle = self.init_element('#user-active')
        self.modal_cancel_btn = self.init_element('button[aria-label="Cancel"]')
        self.modal_create_btn = self.init_element('button[aria-label="Create"]')

    def user_row_by_username(self, username: str):
        """Row for a specific user, for presence assertions after a search."""
        return self.init_element(f'.p-datatable-tbody > tr:has-text("{username}")')
