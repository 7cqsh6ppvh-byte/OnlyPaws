OWNER = {
    "role": "owner", "name": "Sam Muster", "email": "sam@example.com", "city": "Wien",
    "about": "Suche Betreuung.", "photo_url": None,
    "pet": {"species": "dog", "age": 4, "special_needs": "", "description": "Bello"},
}
SITTER = {
    "role": "sitter", "name": "Erika Beispiel", "email": "erika@example.com", "city": "Graz",
    "about": "", "photo_url": None, "experience": ["cat", "other"], "other_pets": True,
}


def test_list_listings_empty(client):
    response = client.get("/listings")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_owner_listing(client):
    response = client.post("/listings", json=OWNER)
    assert response.status_code == 201
    created = response.get_json()
    assert created["id"] == 1
    assert created["pet"] == OWNER["pet"]
    assert "experience" not in created
    assert client.get("/listings").get_json() == [created]


def test_create_sitter_listing(client):
    created = client.post("/listings", json=SITTER).get_json()
    assert created["experience"] == ["cat", "other"]
    assert created["other_pets"] is True
    assert "pet" not in created


def test_newest_listing_comes_first(client):
    client.post("/listings", json=OWNER)
    client.post("/listings", json=SITTER)
    names = [a["name"] for a in client.get("/listings").get_json()]
    assert names == ["Erika Beispiel", "Sam Muster"]


def test_filter_by_role_city_species_other_pets(client):
    client.post("/listings", json=OWNER)
    client.post("/listings", json=SITTER)

    def names(query):
        return [a["name"] for a in client.get("/listings" + query).get_json()]

    assert names("?role=owner") == ["Sam Muster"]
    assert names("?city=gr") == ["Erika Beispiel"]
    assert names("?species=dog") == ["Sam Muster"]
    assert names("?species=cat") == ["Erika Beispiel"]
    assert names("?role=sitter&other_pets=false") == []
    assert names("?role=sitter&other_pets=true") == ["Erika Beispiel"]
    assert names("?role=&city=&species=") == ["Erika Beispiel", "Sam Muster"]


def test_create_listing_with_missing_field_returns_400(client):
    response = client.post("/listings", json={**OWNER, "name": "  "})
    assert response.status_code == 400
    assert response.get_json() == {"message": "name is required"}


def test_create_listing_with_invalid_role_returns_400(client):
    response = client.post("/listings", json={**OWNER, "role": "cat"})
    assert response.status_code == 400
    assert response.get_json() == {"message": "role must be 'owner' or 'sitter'"}


def test_create_owner_listing_with_invalid_species_returns_400(client):
    response = client.post("/listings", json={**OWNER, "pet": {"species": "fish"}})
    assert response.status_code == 400


def test_create_listing_without_json_returns_400(client):
    response = client.post("/listings", data="kein json")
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
