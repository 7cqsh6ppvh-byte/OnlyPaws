"""pytest fixtures: every test gets its own fresh SQLite DB with one test user (owner)."""
import pytest

import db
from routes.auth import create_user
from run import app
from testdb import TEST_API_KEY, TEST_PASSWORD, TEST_USER


@pytest.fixture
def client(tmp_path):
    original_db = app.config["DATABASE"]
    app.config["DATABASE"] = str(tmp_path / "test.db")
    with app.app_context():
        db.init()
        user_id = create_user(TEST_USER["role"], TEST_USER["name"], TEST_USER["email"],
                              TEST_PASSWORD, TEST_USER["city"])
        db.execute("UPDATE users SET apikey = ? WHERE id = ?", (TEST_API_KEY, user_id))
    yield app.test_client()
    app.config["DATABASE"] = original_db
