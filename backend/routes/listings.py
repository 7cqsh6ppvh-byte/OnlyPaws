"""Listings ("Anzeigen") on the bulletin board.

Every listing belongs to a user: role, name, email and city come from the account.
Creating a listing needs a login (header X-API-Key).
"""
from flask import abort, jsonify, request

from app import app
from db import execute, query
from routes.users import get_current_user

SPECIES = ("dog", "cat", "other")

SELECT_LISTINGS = """
    SELECT l.*, u.role, u.name, u.email, u.city
    FROM listings l JOIN users u ON u.id = l.user_id
"""


def to_dict(row):
    """DB row -> JSON shape the frontend expects (pet only for owners, experience only for sitters)."""
    listing = {key: row[key] for key in ("id", "user_id", "role", "name", "email", "city", "about", "photo_url")}
    if row["role"] == "owner":
        listing["pet"] = {
            "species": row["pet_species"],
            "age": row["pet_age"],
            "special_needs": row["special_needs"] or "",
            "description": row["description"] or "",
        }
    else:
        listing["experience"] = row["experience"].split(",") if row["experience"] else []
        listing["other_pets"] = bool(row["other_pets"])
    return listing


def matches(listing, args):
    """Filters from the bulletin board; empty parameters are ignored."""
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
    rows = query(SELECT_LISTINGS + " ORDER BY l.id DESC")
    return jsonify([listing for listing in map(to_dict, rows) if matches(listing, request.args)])


def text(data, key):
    value = data.get(key) or ""
    if not isinstance(value, str):
        abort(400, description=f"{key} must be a string")
    return value.strip()


def insert_listing(user, data):
    """Validate the role-specific fields and save the listing. Also used by create_db.py."""
    values = {
        "user_id": user["id"],
        "about": text(data, "about"),
        "photo_url": data.get("photo_url") or None,
    }

    if user["role"] == "owner":
        pet = data.get("pet")
        if not isinstance(pet, dict) or pet.get("species") not in SPECIES:
            abort(400, description="pet.species must be one of: " + ", ".join(SPECIES))
        age = pet.get("age")
        if age is not None and (not isinstance(age, int) or age < 0):
            abort(400, description="pet.age must be a non-negative integer")
        values.update({
            "pet_species": pet["species"],
            "pet_age": age,
            "special_needs": text(pet, "special_needs"),
            "description": text(pet, "description"),
        })
    else:
        experience = data.get("experience") or []
        if not isinstance(experience, list) or any(kind not in SPECIES for kind in experience):
            abort(400, description="experience must be a list of: " + ", ".join(SPECIES))
        values.update({
            "experience": ",".join(experience),
            "other_pets": 1 if data.get("other_pets") is True else 0,
        })

    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    return execute(f"INSERT INTO listings ({columns}) VALUES ({placeholders})", tuple(values.values()))


@app.route("/listings", methods=["POST"])
def create_listing():
    user = get_current_user()  # 401 without a valid X-API-Key
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="request body must be a JSON object")

    new_id = insert_listing(user, data)
    return jsonify(to_dict(query(SELECT_LISTINGS + " WHERE l.id = ?", (new_id,), one=True))), 201
