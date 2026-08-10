from playwright.sync_api import Browser, Page, BrowserContext
from ui_core.Pages.Element import Element, DEFAULT_WAIT_TIMEOUT_MS


class BasePage:
    _instance = None

    def __new__(cls, browser: Browser):
        if not browser.contexts:
            instance = super().__new__(cls)
            instance.browser = browser
            instance.context: BrowserContext = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                accept_downloads=True,
                ignore_https_errors=True,
            )
            instance.page: Page = instance.context.new_page()
            # goto(wait_until="networkidle") carries Playwright's own 30s navigation
            # budget, which a cold container can blow through on the first SPA load.
            # Same knob as Element's visibility wait — see UI_WAIT_TIMEOUT_MS there.
            instance.page.set_default_navigation_timeout(DEFAULT_WAIT_TIMEOUT_MS)
            instance.page.add_init_script(
                "Object.defineProperty(navigator, 'webdriver', { get: () => undefined });"
            )
            cls._instance = instance
        else:
            instance = super().__new__(cls)
            instance.browser = browser
            instance.context = browser.contexts[0]
            instance.page = instance.context.pages[0]
            cls._instance = instance
        return instance

    def get_current_page(self) -> Page:
        return self.browser.contexts[0].pages[0]

    def navigate_to_url(self, url: str) -> None:
        self.page.goto(url, wait_until="networkidle")

    def init_element(self, locator: str) -> Element:
        return Element(locator, self.page)

    def wait_for_url(self, pattern: str, timeout_ms: int = 10000) -> None:
        self.page.wait_for_url(f"**{pattern}**", timeout=timeout_ms)
