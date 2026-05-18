import pytest
from app import create_app
from app.services import user_services


@pytest.fixture
def client():
    app = create_app()
    user_services.users.clear()
    user_services.current_id = 1
    return app.test_client()


def test_api_create_user_success(client):
    response = client.post("/users", json={"name": "Alice"})
    assert response.status_code == 201
    assert response.get_json()["name"] == "Alice"


def test_api_create_user_duplicate_name_returns_400(client):
    client.post("/users", json={"name": "Bob"})
    response = client.post("/users", json={"name": "Bob"})
    assert response.status_code == 400


def test_api_default_role_is_user(client):
    response = client.post("/users", json={"name": "Charlie"})
    assert response.status_code == 201
    assert response.get_json()["role"] == "user"
    assert response.get_json()["status"] == "active"
    assert response.get_json()["points"] == 0
    assert response.get_json()["level"] == "Bronze"


def test_api_promote_user(client):
    resp = client.post("/users", json={"name": "David"})
    user_id = resp.get_json()["id"]
    promote = client.post(f"/users/{user_id}/promote")
    assert promote.status_code == 200
    assert promote.get_json()["role"] == "admin"


def test_api_promote_nonexistent_returns_404(client):
    resp = client.post("/users/999/promote")
    assert resp.status_code == 404


def test_api_deactivate_user(client):
    resp = client.post("/users", json={"name": "Ester"})
    user_id = resp.get_json()["id"]
    deactivate = client.post(f"/users/{user_id}/deactivate")
    assert deactivate.status_code == 200
    assert deactivate.get_json()["status"] == "inactive"


def test_api_reactivate_user(client):
    resp = client.post("/users", json={"name": "Fabio", "status": "inactive"})
    user_id = resp.get_json()["id"]
    reactivate = client.post(f"/users/{user_id}/reactivate")
    assert reactivate.status_code == 200
    assert reactivate.get_json()["status"] == "active"


def test_api_deactivate_nonexistent_returns_404(client):
    resp = client.post("/users/999/deactivate")
    assert resp.status_code == 404


def test_api_award_points(client):
    resp = client.post("/users", json={"name": "Gabi", "points": 45})
    user_id = resp.get_json()["id"]
    points = client.post(f"/users/{user_id}/points", json={"amount": 10})
    assert points.status_code == 200
    assert points.get_json()["points"] == 55
    assert points.get_json()["level"] == "Prata"


def test_api_award_default_points(client):
    resp = client.post("/users", json={"name": "Heitor"})
    user_id = resp.get_json()["id"]
    points = client.post(f"/users/{user_id}/points", json={})
    assert points.status_code == 200
    assert points.get_json()["points"] == 10


def test_api_award_negative_points_returns_400(client):
    resp = client.post("/users", json={"name": "Igor"})
    user_id = resp.get_json()["id"]
    points = client.post(f"/users/{user_id}/points", json={"amount": -10})
    assert points.status_code == 400
