"""Registration and login for owners (Besitzer:innen) and sitters (Betreuer:innen).

Simple on purpose: passwords are stored as hashes (werkzeug), and every user has a
random API key that login returns. The frontend sends it as header X-API-Key.
"""
import secrets

from flask import abort, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from app import app
from db import execute, query

ROLES = ("owner", "sitter")
MIN_PASSWORD_LENGTH = 8


def public_user(user_id):
    """The user as the API returns it (never password_hash or apikey)."""
    return query("SELECT id, role, name, email, city FROM users WHERE id = ?", (user_id,), one=True)


def create_user(role, name, email, password, city):
    """Insert a user and return its id. Also used by create_db.py for the seed data."""
    return execute(
        "INSERT INTO users (role, name, email, password_hash, city, apikey) VALUES (?, ?, ?, ?, ?, ?)",
        (role, name, email.lower(), generate_password_hash(password), city, secrets.token_hex(16)),
    )


def read_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="request body must be a JSON object")
    return data


def field(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        abort(400, description=f"{key} is required")
    return value.strip()


def check_role(data):
    role = data.get("role")
    if role not in ROLES:
        abort(400, description="role must be 'owner' or 'sitter'")
    return role


@app.route("/auth/register", methods=["POST"])
def register():
    data = read_json()
    role = check_role(data)
    name = field(data, "name")
    email = field(data, "email").lower()
    city = field(data, "city")
    password = data.get("password")

    if "@" not in email:
        abort(400, description="email is invalid")
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        abort(400, description=f"password must have at least {MIN_PASSWORD_LENGTH} characters")
    if query("SELECT id FROM users WHERE email = ?", (email,), one=True):
        abort(409, description="email is already registered")

    user_id = create_user(role, name, email, password, city)
    apikey = query("SELECT apikey FROM users WHERE id = ?", (user_id,), one=True)["apikey"]
    return jsonify({"apikey": apikey, "user": public_user(user_id)}), 201


@app.route("/auth/login", methods=["POST"])
def login():
    """Login as owner or sitter: the role must match the account."""
    data = read_json()
    role = check_role(data)
    email = field(data, "email").lower()
    password = data.get("password") or ""

    user = query("SELECT id, role, password_hash, apikey FROM users WHERE email = ?", (email,), one=True)
    if user is None or not check_password_hash(user["password_hash"], password):
        abort(401, description="wrong email or password")
    if user["role"] != role:
        abort(403, description=f"this account is not registered as {role}")
    return jsonify({"apikey": user["apikey"], "user": public_user(user["id"])})
