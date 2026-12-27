import pytest


@pytest.mark.api
def test_login_success_returns_token(api):
    response = api.login("ada", "correct horse")
    assert response.status_code == 200
    body = response.json()
    assert body["token"]
    assert body["user_id"] == 1


@pytest.mark.api
@pytest.mark.parametrize("username,password", [
    ("ada", "wrong password"),
    ("nobody", "correct horse"),
    ("", ""),
])
def test_login_rejects_bad_credentials(api, username, password):
    response = api.login(username, password)
    assert response.status_code == 401
    assert response.json()["error"] == "invalid credentials"


@pytest.mark.api
def test_protected_endpoint_requires_auth(api):
    assert api.get("/api/users").status_code == 401
    assert api.get("/api/orders").status_code == 401
