from app import app
import db
# importing the route modules registers their endpoints
from routes import auth, hello, listings, users  # noqa: F401

if __name__ == "__main__":
    with app.app_context():
        db.init()  # creates missing tables; for sample data run: python3 create_db.py
    app.run(host="127.0.0.1", port=8000, debug=True)
