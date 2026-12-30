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


SWAGGER_UI_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>OnlyPaws API – Swagger UI</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    SwaggerUIBundle({ url: "/openapi.yaml", dom_id: "#swagger-ui" });
  </script>
</body>
</html>
"""


@app.route("/docs")
def swagger_ui():
    """Swagger UI for openapi.yaml (loaded from a CDN, needs internet access)."""
    return SWAGGER_UI_HTML
