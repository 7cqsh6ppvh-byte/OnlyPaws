"""pytest fixtures: every test gets its own fresh SQLite DB with one test user."""
import pytest

import db
from run import app
from testdb import TEST_API_KEY


@pytest.fixture
def client(tmp_path):
    original_db = app.config["DATABASE"]
    app.config["DATABASE"] = str(tmp_path / "test.db")
    with app.app_context():
        db.init()
        db.execute(
            "INSERT INTO users (name, apikey) VALUES (?, ?)", ("Testuser", TEST_API_KEY)
        )
    yield app.test_client()
    app.config["DATABASE"] = original_db
