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
        self.export_csv_btn = self.init_element('button:has-text("Export CSV")')
        self.export_excel_btn = self.init_element('button:has-text("Export Excel")')
        self.bulk_create_btn = self.init_element('button:has-text("Bulk Create")')
        self.create_user_btn = self.init_element('button:has-text("Create User")')
        self.search_input = self.init_element('input[placeholder="Search users..."]')

        # Users table rows
        self.user_rows = self.init_element('tbody tr')

        # Create User modal
        self.modal_username = self.init_element('#user-username')
        self.modal_email = self.init_element('#user-email')
        self.modal_full_name = self.init_element('#user-fullname')
        self.modal_password = self.init_element('#user-password')
        self.modal_role_select = self.init_element('[class*="role"], select[name*="role"]')
        self.modal_active_toggle = self.init_element('[class*="active"], input[type="checkbox"]')
        self.modal_cancel_btn = self.init_element('button:has-text("Cancel")')
        self.modal_create_btn = self.init_element('button[aria-label="Create"]')
