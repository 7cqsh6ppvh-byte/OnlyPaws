from testdb import TEST_API_KEY, TEST_USER

AUTH = {"X-API-Key": TEST_API_KEY}
OWNER_LISTING = {
    "about": "Suche Betreuung.", "photo_url": None,
    "pet": {"species": "dog", "age": 4, "special_needs": "", "description": "Bello"},
}
SITTER_LISTING = {"about": "", "experience": ["cat", "other"], "other_pets": True}


def register_sitter(client):
    """Registers Erika (sitter, Graz) and returns her auth header."""
    body = client.post("/auth/register", json={
        "role": "sitter", "name": "Erika", "email": "erika@example.com",
        "password": "katzen1234", "city": "Graz"}).get_json()
    return {"X-API-Key": body["apikey"]}


def test_list_listings_empty(client):
    response = client.get("/listings")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_listing_without_login_returns_401(client):
    assert client.post("/listings", json=OWNER_LISTING).status_code == 401


def test_create_owner_listing_uses_account_data(client):
    response = client.post("/listings", json=OWNER_LISTING, headers=AUTH)
    assert response.status_code == 201
    created = response.get_json()
    assert created["user_id"] == TEST_USER["id"]
    assert created["role"] == "owner"
    assert (created["name"], created["email"], created["city"]) == ("Testuser", "test@example.com", "Wien")
    assert created["pet"] == OWNER_LISTING["pet"]
    assert "experience" not in created
    assert client.get("/listings").get_json() == [created]


def test_create_sitter_listing(client):
    created = client.post("/listings", json=SITTER_LISTING, headers=register_sitter(client)).get_json()
    assert created["role"] == "sitter"
    assert created["experience"] == ["cat", "other"]
    assert created["other_pets"] is True
    assert "pet" not in created


def test_newest_listing_comes_first(client):
    client.post("/listings", json=OWNER_LISTING, headers=AUTH)
    client.post("/listings", json=SITTER_LISTING, headers=register_sitter(client))
    names = [a["name"] for a in client.get("/listings").get_json()]
    assert names == ["Erika", "Testuser"]


def test_filter_by_role_city_species_other_pets(client):
    client.post("/listings", json=OWNER_LISTING, headers=AUTH)
    client.post("/listings", json=SITTER_LISTING, headers=register_sitter(client))

    def names(query):
        return [a["name"] for a in client.get("/listings" + query).get_json()]

    assert names("?role=owner") == ["Testuser"]
    assert names("?city=gr") == ["Erika"]
    assert names("?species=dog") == ["Testuser"]
    assert names("?species=cat") == ["Erika"]
    assert names("?role=sitter&other_pets=false") == []
    assert names("?role=sitter&other_pets=true") == ["Erika"]
    assert names("?role=&city=&species=") == ["Erika", "Testuser"]


def test_owner_listing_with_invalid_species_returns_400(client):
    response = client.post("/listings", json={"pet": {"species": "fish"}}, headers=AUTH)
    assert response.status_code == 400


def test_owner_listing_without_pet_returns_400(client):
    assert client.post("/listings", json={"about": "x"}, headers=AUTH).status_code == 400


def test_create_listing_without_json_returns_400(client):
    response = client.post("/listings", data="kein json", headers=AUTH)
    assert response.status_code == 400
    assert "message" in response.get_json()


def test_cors_headers_are_set(client):
    response = client.get("/listings", headers={"Origin": "http://localhost:5500"})
    assert response.headers["Access-Control-Allow-Origin"] == "*"


def test_frontend_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Pfoten Brett" in response.data
    assert client.get("/js/api.js").status_code == 200
