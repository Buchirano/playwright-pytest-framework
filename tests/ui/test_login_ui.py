import pytest

from framework.pages.dashboard_page import DashboardPage
from framework.pages.login_page import LoginPage


@pytest.mark.ui
def test_login_success_lands_on_dashboard(browser_page, base_url):
    login = LoginPage(browser_page, base_url)
    login.open()
    login.login("ada", "correct horse")
    DashboardPage(browser_page).expect_loaded()


@pytest.mark.ui
def test_login_failure_shows_error(browser_page, base_url):
    login = LoginPage(browser_page, base_url)
    login.open()
    login.login("ada", "wrong password")
    login.expect_error()
