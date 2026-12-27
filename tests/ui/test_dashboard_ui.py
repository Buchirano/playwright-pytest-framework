import pytest

from framework.pages.dashboard_page import DashboardPage
from framework.pages.login_page import LoginPage


@pytest.mark.ui
def test_admin_dashboard_lists_all_orders(browser_page, base_url):
    login = LoginPage(browser_page, base_url)
    login.open()
    login.login("ada", "correct horse")
    dashboard = DashboardPage(browser_page)
    dashboard.expect_loaded()
    assert dashboard.order_count_text() == "3 orders"
    assert len(dashboard.order_items()) == 3


@pytest.mark.ui
def test_analyst_dashboard_lists_own_orders(browser_page, base_url):
    login = LoginPage(browser_page, base_url)
    login.open()
    login.login("grace", "compiler")
    dashboard = DashboardPage(browser_page)
    dashboard.expect_loaded()
    assert dashboard.order_count_text() == "1 orders"
    assert dashboard.order_items() == ["notebook - shipped"]
