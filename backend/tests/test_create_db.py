import sqlite3

import create_db
from run import app


def test_create_db_builds_schema_and_seed(tmp_path):
    original_db = app.config["DATABASE"]
    path = str(tmp_path / "seed.db")
    try:
        create_db.create_db(path)
        create_db.create_db(path)  # running it twice starts fresh again

        con = sqlite3.connect(path)
        assert con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == len(create_db.SEED_USERS)
        assert con.execute("SELECT COUNT(*) FROM listings").fetchone()[0] == 5
        assert con.execute("SELECT COUNT(*) FROM users WHERE role = 'sitter'").fetchone()[0] == 3
        con.close()

        client = app.test_client()
        login = client.post("/auth/login", json={"role": "sitter", "email": "max@example.com",
                                                 "password": create_db.SEED_PASSWORD})
        assert login.status_code == 200
        assert len(client.get("/listings").get_json()) == 5
    finally:
        app.config["DATABASE"] = original_db
