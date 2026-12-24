from tests.conftest import register_and_login


def test_device_crud(client, auth_headers):
    r = client.post("/devices", json={"name": "sensor-01", "location": "Lab"}, headers=auth_headers)
    assert r.status_code == 201
    device_id = r.json()["id"]

    assert client.get(f"/devices/{device_id}", headers=auth_headers).json()["name"] == "sensor-01"
    assert len(client.get("/devices", headers=auth_headers).json()) == 1

    assert client.delete(f"/devices/{device_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/devices/{device_id}", headers=auth_headers).status_code == 404


def test_device_name_is_required(client, auth_headers):
    assert client.post("/devices", json={"name": ""}, headers=auth_headers).status_code == 422


def test_user_cannot_access_another_users_device(client, auth_headers):
    device_id = client.post("/devices", json={"name": "private"}, headers=auth_headers).json()["id"]
    other = register_and_login(client, email="bia@example.com")

    assert client.get(f"/devices/{device_id}", headers=other).status_code == 404
    assert client.delete(f"/devices/{device_id}", headers=other).status_code == 404
    assert client.get("/devices", headers=other).json() == []
