"""Page Object for the dashboard."""

from playwright.sync_api import Page, expect


class DashboardPage:
    def __init__(self, page: Page) -> None:
        self.page = page

    def expect_loaded(self) -> None:
        expect(self.page.locator("#welcome")).to_have_text("Dashboard")

    def order_count_text(self) -> str:
        return self.page.locator("#order-count").inner_text()

    def order_items(self) -> list[str]:
        return self.page.locator(".order").all_inner_texts()
