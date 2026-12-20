import os

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

app = Flask(__name__)
# absolute path, so the same DB is used no matter where run.py is started from
app.config["DATABASE"] = os.path.join(app.root_path, "onlypaws.db")


# CORS will be needed for the web frontend later (see example project: after_request hook)


@app.errorhandler(HTTPException)
def handle_http_error(err):
    """Return every HTTP error (400, 401, 404, 405, 500, ...) as JSON: {"message": ...}.

    Set your own message with abort(404, description="user not found").
    """
    return jsonify({"message": err.description}), err.code
