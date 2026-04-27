from ui_core.Pages.BasePage import BasePage


class LoginPage(BasePage):
    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Locators — from live page inspection
        self.username_field = self.init_element('[data-testid="login-username"]')
        self.password_field = self.init_element('input[type="password"]')
        self.sign_in_button = self.init_element('[data-testid="login-submit"]')
        self.error_message = self.init_element('.p-message-error, [class*="error"]')
