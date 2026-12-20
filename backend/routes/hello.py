from flask import jsonify, request, send_file

from app import app
from db import query


@app.route("/hello")
def hello():
    name = request.args.get("name", "OnlyPaws")
    row = query("SELECT sqlite_version() AS version", one=True)
    return jsonify({"message": f"Hello, {name}!", "sqlite_version": row["version"]})


@app.route("/openapi.yaml")
def openapi_spec():
    return send_file("openapi.yaml")  # relative to the app folder (backend/)
