from testdb import TEST_API_KEY, TEST_USER

PUBLIC = {key: TEST_USER[key] for key in ("id", "role", "name", "city")}


def test_list_users(client):
    response = client.get("/users")
    assert response.status_code == 200
    assert response.get_json() == [PUBLIC]


def test_get_user_by_id(client):
    assert client.get("/users/1").get_json() == PUBLIC


def test_get_unknown_user_returns_404(client):
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.get_json() == {"message": "user not found"}


def test_me_without_api_key_returns_401(client):
    response = client.get("/users/me")
    assert response.status_code == 401
    assert response.get_json() == {"message": "missing API key"}


def test_me_with_invalid_api_key_returns_401(client):
    response = client.get("/users/me", headers={"X-API-Key": "wrong"})
    assert response.status_code == 401
    assert response.get_json() == {"message": "invalid API key"}


def test_me_with_valid_api_key(client):
    response = client.get("/users/me", headers={"X-API-Key": TEST_API_KEY})
    assert response.status_code == 200
    assert response.get_json() == TEST_USER


def test_users_never_contain_password_or_apikey(client):
    for user in client.get("/users").get_json():
        assert "password_hash" not in user and "apikey" not in user
