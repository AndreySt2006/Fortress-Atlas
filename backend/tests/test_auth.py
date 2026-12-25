def test_register_returns_user_and_token(client):
    r = client.post("/api/auth/register", json={"username": "andrey", "email": "a@test.com", "password": "secret"})
    assert r.status_code == 201
    body = r.json()
    assert body["user"]["email"] == "a@test.com"
    assert body["accessToken"]


def test_register_duplicate_email(client, token):
    r = client.post("/api/auth/register", json={"username": "other", "email": "a@test.com", "password": "x"})
    assert r.status_code == 409


def test_login(client, token):
    r = client.post("/api/auth/login", json={"email": "a@test.com", "password": "secret"})
    assert r.status_code == 200
    assert r.json()["user"]["username"] == "andrey"


def test_login_wrong_password(client, token):
    r = client.post("/api/auth/login", json={"email": "a@test.com", "password": "wrong"})
    assert r.status_code == 401


def test_me(client, token):
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "a@test.com"


def test_me_without_token(client):
    assert client.get("/api/auth/me").status_code == 401
