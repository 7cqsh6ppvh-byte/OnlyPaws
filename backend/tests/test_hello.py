def test_hello_default(client):
    response = client.get("/hello")
    assert response.status_code == 200
    assert response.get_json()["message"] == "Hello, OnlyPaws!"
    assert response.get_json()["sqlite_version"]


def test_hello_with_name(client):
    response = client.get("/hello?name=Bello")
    assert response.get_json()["message"] == "Hello, Bello!"


def test_unknown_route_returns_json_404(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
    assert "message" in response.get_json()


def test_wrong_method_returns_json_405(client):
    response = client.post("/hello")
    assert response.status_code == 405
    assert "message" in response.get_json()


def test_openapi_spec_is_served(client):
    response = client.get("/openapi.yaml")
    assert response.status_code == 200
    assert b"/hello:" in response.data


def test_swagger_ui_is_served(client):
    response = client.get("/docs")
    assert response.status_code == 200
    assert b"swagger-ui" in response.data
    assert b"/openapi.yaml" in response.data
