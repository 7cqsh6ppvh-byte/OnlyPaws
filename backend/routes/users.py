"""User endpoints (dummy) incl. simple authentication via API key."""
from flask import abort, jsonify, request

from app import app
from db import query


def get_current_user():
    """Return the user for the X-API-Key header as a dict, or abort with 401."""
    api_key = request.headers.get("X-API-Key")
    if not api_key:
        abort(401, description="missing API key")
    user = query("SELECT id, role, name, email, city FROM users WHERE apikey = ?", (api_key,), one=True)
    if user is None:
        abort(401, description="invalid API key")
    return user


@app.route("/users")
def list_users():
    return jsonify(query("SELECT id, role, name, city FROM users"))


@app.route("/users/me")
def current_user():
    return jsonify(get_current_user())


@app.route("/users/<int:user_id>")
def get_user(user_id):
    user = query("SELECT id, role, name, city FROM users WHERE id = ?", (user_id,), one=True)
    if user is None:
        abort(404, description="user not found")
    return jsonify(user)
