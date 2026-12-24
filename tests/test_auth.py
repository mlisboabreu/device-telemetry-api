from tests.conftest import register_and_login


def test_register_creates_user_without_exposing_password(client):
    r = client.post("/auth/register", json={"email": "Ana@Example.com", "password": "s3cretpass"})
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "ana@example.com"
    assert "password" not in body and "password_hash" not in body


def test_register_duplicate_email_returns_409(client):
    payload = {"email": "ana@example.com", "password": "s3cretpass"}
    client.post("/auth/register", json=payload)
    assert client.post("/auth/register", json=payload).status_code == 409


def test_register_rejects_short_password_and_bad_email(client):
    assert client.post("/auth/register", json={"email": "ana@example.com", "password": "123"}).status_code == 422
    assert client.post("/auth/register", json={"email": "not-an-email", "password": "s3cretpass"}).status_code == 422


def test_login_returns_token(client):
    client.post("/auth/register", json={"email": "ana@example.com", "password": "s3cretpass"})
    r = client.post("/auth/login", data={"username": "ana@example.com", "password": "s3cretpass"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"
    assert r.json()["access_token"]


def test_login_wrong_password_returns_401(client):
    client.post("/auth/register", json={"email": "ana@example.com", "password": "s3cretpass"})
    r = client.post("/auth/login", data={"username": "ana@example.com", "password": "wrongpass1"})
    assert r.status_code == 401


def test_protected_route_requires_valid_token(client):
    assert client.get("/devices").status_code == 401
    assert client.get("/devices", headers={"Authorization": "Bearer garbage"}).status_code == 401
    assert client.get("/devices", headers=register_and_login(client)).status_code == 200
