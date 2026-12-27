import json
from pathlib import Path

import pytest

DATA = json.loads((Path(__file__).parent.parent / "data" / "users.json").read_text())


@pytest.mark.api
def test_users_list_shape(admin_api):
    response = admin_api.get("/api/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 3
    for user in users:
        assert set(user) == {"id", "username", "role"}  # no password leaks


@pytest.mark.api
@pytest.mark.parametrize("user_id,username", [(u["id"], u["username"]) for u in DATA])
def test_get_user_by_id(admin_api, user_id, username):
    response = admin_api.get(f"/api/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["username"] == username


@pytest.mark.api
def test_get_missing_user_is_404(admin_api):
    assert admin_api.get("/api/users/999").status_code == 404


@pytest.mark.api
def test_response_time_within_budget(admin_api):
    admin_api.get("/api/users")
    assert admin_api.last_elapsed_ms < 1000, f"took {admin_api.last_elapsed_ms:.0f} ms"
