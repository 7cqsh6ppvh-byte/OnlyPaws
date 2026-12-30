import os

from flask import Flask, jsonify, send_from_directory
from werkzeug.exceptions import HTTPException

app = Flask(__name__, static_folder=None)
# absolute path, so the same DB is used no matter where run.py is started from
app.config["DATABASE"] = os.path.join(app.root_path, "onlypaws.db")
# photos are sent as data URLs (max. 1 MB in the frontend), so allow a bit more
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

FRONTEND_DIR = os.path.join(app.root_path, "..", "frontend")


@app.after_request
def add_cors_headers(response):
    """Allow the frontend to call the API from another origin (e.g. VS Code Live Server)."""
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    return response


@app.route("/")
@app.route("/<path:filename>")
def frontend(filename="index.html"):
    """Serve the frontend (../frontend) at http://127.0.0.1:8000/. API routes take precedence."""
    return send_from_directory(FRONTEND_DIR, filename)


@app.errorhandler(HTTPException)
def handle_http_error(err):
    """Return every HTTP error (400, 401, 404, 405, 500, ...) as JSON: {"message": ...}.

    Set your own message with abort(404, description="user not found").
    """
    return jsonify({"message": err.description}), err.code
