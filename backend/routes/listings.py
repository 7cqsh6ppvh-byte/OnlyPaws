"""Listings ("Anzeigen") for the bulletin board in the frontend (dummy, no login yet).

pet (owners) and experience (sitters) are stored as JSON text, which is enough for now.
Once the data model (database/schema.sql) is merged, this moves to real tables.
"""
import json

from flask import abort, jsonify, request

from app import app
from db import execute, query

ROLES = ("owner", "sitter")
SPECIES = ("dog", "cat", "other")


def to_dict(row):
    """DB row -> JSON shape the frontend expects (pet only for owners, experience only for sitters)."""
    listing = {key: row[key] for key in ("id", "role", "name", "email", "city", "about", "photo_url")}
    if row["role"] == "owner":
        listing["pet"] = json.loads(row["pet"])
    else:
        listing["experience"] = json.loads(row["experience"])
        listing["other_pets"] = bool(row["other_pets"])
    return listing


def matches(listing, args):
    """Filter like the old frontend dummy did; empty parameters are ignored."""
    role = args.get("role", "")
    city = args.get("city", "").strip().lower()
    species = args.get("species", "")
    other_pets = args.get("other_pets", "")

    if role and listing["role"] != role:
        return False
    if city and city not in listing["city"].lower():
        return False
    if species:
        kinds = [listing["pet"]["species"]] if listing["role"] == "owner" else listing["experience"]
        if species not in kinds:
            return False
    if other_pets and (listing["role"] != "sitter" or str(listing["other_pets"]).lower() != other_pets):
        return False
    return True


@app.route("/listings")
def list_listings():
    rows = query("SELECT * FROM listings ORDER BY id DESC")
    return jsonify([listing for listing in map(to_dict, rows) if matches(listing, request.args)])


def text(data, key, required=False):
    value = data.get(key) or ""
    if not isinstance(value, str):
        abort(400, description=f"{key} must be a string")
    value = value.strip()
    if required and not value:
        abort(400, description=f"{key} is required")
    return value


@app.route("/listings", methods=["POST"])
def create_listing():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="request body must be a JSON object")

    role = data.get("role")
    if role not in ROLES:
        abort(400, description="role must be 'owner' or 'sitter'")

    values = {
        "role": role,
        "name": text(data, "name", required=True),
        "email": text(data, "email", required=True),
        "city": text(data, "city", required=True),
        "about": text(data, "about"),
        "photo_url": data.get("photo_url") or None,  # data URL from the frontend, max. ~1 MB
        "pet": None,
        "experience": None,
        "other_pets": None,
    }

    if role == "owner":
        pet = data.get("pet")
        if not isinstance(pet, dict) or pet.get("species") not in SPECIES:
            abort(400, description="pet.species must be one of: " + ", ".join(SPECIES))
        age = pet.get("age")
        if age is not None and (not isinstance(age, int) or age < 0):
            abort(400, description="pet.age must be a non-negative integer")
        values["pet"] = json.dumps({
            "species": pet["species"],
            "age": age,
            "special_needs": text(pet, "special_needs"),
            "description": text(pet, "description"),
        })
    else:
        experience = data.get("experience") or []
        if not isinstance(experience, list) or any(kind not in SPECIES for kind in experience):
            abort(400, description="experience must be a list of: " + ", ".join(SPECIES))
        values["experience"] = json.dumps(experience)
        values["other_pets"] = 1 if data.get("other_pets") is True else 0

    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    new_id = execute(f"INSERT INTO listings ({columns}) VALUES ({placeholders})", tuple(values.values()))
    return jsonify(to_dict(query("SELECT * FROM listings WHERE id = ?", (new_id,), one=True))), 201


# Sample data, inserted by run.py when the table is empty (not in the tests)
SAMPLE_LISTINGS = [
    {"role": "owner", "name": "Sam Muster", "email": "sam@example.com", "city": "Wien",
     "about": "Suche Betreuung für zwei Nachmittage pro Woche.",
     "pet": {"species": "dog", "age": 4, "special_needs": "Verträgt kein Getreide",
             "description": "Bello ist verspielt und kinderlieb."}},
    {"role": "sitter", "name": "Erika Beispiel", "email": "erika@example.com", "city": "Graz",
     "about": "Mit Garten, am liebsten für Wochenenden.",
     "experience": ["cat", "other"], "other_pets": True},
    {"role": "sitter", "name": "Max Mustermann", "email": "max@example.com", "city": "Wien",
     "about": "Ich arbeite von zu Hause und habe viel Zeit für Spaziergänge.",
     "experience": ["dog", "cat"], "other_pets": False},
]


def seed():
    """Insert the sample listings via the POST endpoint, so they are validated like real ones."""
    if query("SELECT COUNT(*) AS n FROM listings", one=True)["n"] > 0:
        return
    with app.test_client() as client:
        for listing in SAMPLE_LISTINGS:
            client.post("/listings", json=listing)
