import pytest


@pytest.mark.api
def test_admin_sees_all_orders(admin_api):
    response = admin_api.get("/api/orders")
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.api
def test_analyst_sees_only_own_orders(api):
    api.login("grace", "compiler")
    orders = api.get("/api/orders").json()
    assert len(orders) == 1
    assert orders[0]["user_id"] == 2


@pytest.mark.api
def test_order_shape(admin_api):
    for order in admin_api.get("/api/orders").json():
        assert set(order) == {"id", "user_id", "item", "total_cents", "status"}
        assert order["status"] in {"shipped", "processing"}
        assert order["total_cents"] > 0
