from typing import Optional


class Element:
    def __init__(self, locator: str, page) -> None:
        self.locator = locator
        self.page = page

    def wait_for_visible(self, timeout_ms: int = 30000) -> None:
        self.page.wait_for_selector(self.locator, state="visible", timeout=timeout_ms)

    def click(self, force: bool = False) -> None:
        self.wait_for_visible()
        self.page.click(self.locator, force=force)

    def fill(self, text: str) -> None:
        self.wait_for_visible()
        self.page.fill(self.locator, text)

    def type_text(self, text: str, delay: int = 50) -> None:
        self.wait_for_visible()
        self.page.type(self.locator, text, delay=delay)

    def get_text(self) -> str:
        el = self.page.query_selector(self.locator)
        return el.inner_text() if el else ""

    def get_value(self) -> str:
        el = self.page.query_selector(self.locator)
        return el.get_attribute("value") or "" if el else ""

    def is_checked(self) -> bool:
        el = self.page.query_selector(self.locator)
        return el.is_checked() if el else False

    def select_option(self, value: str) -> None:
        self.page.select_option(self.locator, value)

    def set_input_files(self, file_path: str) -> None:
        self.page.set_input_files(self.locator, file_path)

    @property
    def is_visible(self) -> bool:
        try:
            return self.page.is_visible(self.locator)
        except Exception:
            return False

    @property
    def is_not_hidden(self) -> bool:
        return self.is_visible

    @property
    def is_enabled(self) -> bool:
        try:
            el = self.page.query_selector(self.locator)
            return el is not None and el.is_enabled()
        except Exception:
            return False

    def count(self) -> int:
        return self.page.locator(self.locator).count()

    def nth(self, index: int) -> "Element":
        locator = f"{self.locator} >> nth={index}"
        return Element(locator, self.page)
