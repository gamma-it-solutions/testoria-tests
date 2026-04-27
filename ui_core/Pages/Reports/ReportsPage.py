from ui_core.Pages.BasePage import BasePage


class ReportsPage(BasePage):
    """
    URL: /reports
    """

    def __init__(self, browser) -> None:
        super().__new__(type(self), browser)
        self.browser = browser

        # Sidebar
        self.nav_reports = self.init_element('.nav-item:has-text("Reports")')

        # Export controls
        self.export_pdf_btn = self.init_element('button:has-text("Export PDF")')
        self.export_excel_btn = self.init_element('button:has-text("Export Excel")')

        # Date range picker (PrimeVue calendar)
        self.date_range_input = self.init_element('input[placeholder="Select date range"]')

        # Report table / chart container
        self.report_container = self.init_element('[class*="report"], [class*="chart"]')
