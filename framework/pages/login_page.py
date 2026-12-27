"""Page Object for the sign-in page. Tests speak in user actions;
selectors live here and nowhere else."""

from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self.page = page
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(self.base_url + "/")

    def login(self, username: str, password: str) -> None:
        self.page.fill("#username", username)
        self.page.fill("#password", password)
        self.page.click("#login-button")

    def error_is_visible(self) -> bool:
        return self.page.locator("#error").is_visible()

    def expect_error(self) -> None:
        expect(self.page.locator("#error")).to_be_visible()
