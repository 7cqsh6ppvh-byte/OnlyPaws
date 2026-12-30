from testdb import TEST_API_KEY, TEST_PASSWORD, TEST_USER

SITTER = {"role": "sitter", "name": "Erika", "email": "Erika@Example.com",
          "password": "katzen1234", "city": "Graz"}


def test_register_sitter(client):
    response = client.post("/auth/register", json=SITTER)
    assert response.status_code == 201
    body = response.get_json()
    assert body["user"] == {"id": 2, "role": "sitter", "name": "Erika",
                            "email": "erika@example.com", "city": "Graz"}
    # the returned key works right away
    me = client.get("/users/me", headers={"X-API-Key": body["apikey"]})
    assert me.get_json()["role"] == "sitter"


def test_register_owner_and_login(client):
    client.post("/auth/register", json={**SITTER, "role": "owner", "email": "o@example.com"})
    response = client.post("/auth/login", json={"role": "owner", "email": "o@example.com",
                                                "password": "katzen1234"})
    assert response.status_code == 200
    assert response.get_json()["user"]["role"] == "owner"


def test_register_with_existing_email_returns_409(client):
    response = client.post("/auth/register", json={**SITTER, "email": TEST_USER["email"]})
    assert response.status_code == 409


def test_register_with_short_password_returns_400(client):
    response = client.post("/auth/register", json={**SITTER, "password": "kurz"})
    assert response.status_code == 400
    assert response.get_json() == {"message": "password must have at least 8 characters"}


def test_register_with_missing_field_returns_400(client):
    response = client.post("/auth/register", json={**SITTER, "city": ""})
    assert response.status_code == 400
    assert response.get_json() == {"message": "city is required"}


def test_register_with_invalid_role_returns_400(client):
    assert client.post("/auth/register", json={**SITTER, "role": "admin"}).status_code == 400


def test_login_returns_apikey(client):
    response = client.post("/auth/login", json={"role": "owner", "email": "TEST@example.com",
                                                "password": TEST_PASSWORD})
    assert response.status_code == 200
    assert response.get_json() == {"apikey": TEST_API_KEY, "user": TEST_USER}


def test_login_with_wrong_password_returns_401(client):
    response = client.post("/auth/login", json={"role": "owner", "email": TEST_USER["email"],
                                                "password": "falsch123"})
    assert response.status_code == 401


def test_login_with_unknown_email_returns_401(client):
    response = client.post("/auth/login", json={"role": "owner", "email": "nobody@example.com",
                                                "password": TEST_PASSWORD})
    assert response.status_code == 401


def test_login_with_wrong_role_returns_403(client):
    response = client.post("/auth/login", json={"role": "sitter", "email": TEST_USER["email"],
                                                "password": TEST_PASSWORD})
    assert response.status_code == 403
    assert response.get_json() == {"message": "this account is not registered as sitter"}
