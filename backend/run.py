from app import app
import db
# importing the route modules registers their endpoints
from routes import hello, users  # noqa: F401

if __name__ == "__main__":
    with app.app_context():
        db.init()
    app.run(host="127.0.0.1", port=8000, debug=True)
