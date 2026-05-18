import pytest
from app import create_app
from app.services import user_services


@pytest.fixture
def client():
    app = create_app()
    user_services.users.clear()
    user_services.current_id = 1
    return app.test_client()


def test_user_full_flow(client):
    # Create
    response = client.post("/users", json={"name": "Full Flow"})
    assert response.status_code == 201
    user_id = response.get_json()["id"]

    # Get
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200

    # Update
    response = client.put(f"/users/{user_id}", json={"name": "Full Flow Updated"})
    assert response.status_code == 200
    assert response.get_json()["name"] == "Full Flow Updated"

    # Promote
    resp_promote = client.post(f"/users/{user_id}/promote")
    assert resp_promote.status_code == 200
    assert resp_promote.get_json()["role"] == "admin"

    # Deactivate
    resp_deactivate = client.post(f"/users/{user_id}/deactivate")
    assert resp_deactivate.status_code == 200
    assert resp_deactivate.get_json()["status"] == "inactive"

    # Reactivate
    resp_reactivate = client.post(f"/users/{user_id}/reactivate")
    assert resp_reactivate.status_code == 200
    assert resp_reactivate.get_json()["status"] == "active"

    # Award points
    resp_points = client.post(f"/users/{user_id}/points", json={"amount": 100})
    assert resp_points.status_code == 200
    assert resp_points.get_json()["level"] == "Ouro"

    # Delete
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204

    # Verify not found
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 404


def test_list_users(client):
    client.post("/users", json={"name": "User 1"})
    client.post("/users", json={"name": "User 2"})
    response = client.get("/users")
    assert response.status_code == 200
    assert len(response.get_json()) == 2


def test_functional_promote_and_list(client):
    resp = client.post("/users", json={"name": "FuncUser"})
    uid = resp.get_json()["id"]
    client.post(f"/users/{uid}/promote")
    users = client.get("/users").get_json()
    assert any(u["role"] == "admin" for u in users)


def test_functional_deactivate_and_list(client):
    resp = client.post("/users", json={"name": "InactiveUser"})
    uid = resp.get_json()["id"]
    client.post(f"/users/{uid}/deactivate")
    users = client.get("/users").get_json()
    assert any(u["name"] == "InactiveUser" and u["status"] == "inactive" for u in users)


def test_functional_points_ranking_on_list(client):
    first = client.post("/users", json={"name": "BronzeUser"}).get_json()
    second = client.post("/users", json={"name": "GoldUser"}).get_json()
    client.post(f"/users/{first['id']}/points", json={"amount": 10})
    client.post(f"/users/{second['id']}/points", json={"amount": 110})

    users = client.get("/users").get_json()
    assert any(u["name"] == "BronzeUser" and u["level"] == "Bronze" for u in users)
    assert any(u["name"] == "GoldUser" and u["level"] == "Ouro" for u in users)
