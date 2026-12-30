import sqlite3

from flask import g

from app import app

# CREATE TABLE statements, executed by init()
tables_inits = [
    """CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        apikey TEXT NOT NULL UNIQUE
    )""",
    # dummy table for the frontend bulletin board (routes/listings.py)
    """CREATE TABLE IF NOT EXISTS listings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT NOT NULL CHECK (role IN ('owner', 'sitter')),
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        city TEXT NOT NULL,
        about TEXT NOT NULL DEFAULT '',
        photo_url TEXT,
        pet TEXT,
        experience TEXT,
        other_pets INTEGER,
        created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
    )""",
]


def get_db():
    """Return the database connection for the current request (opened on first use)."""
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row  # rows can be read by column name: row["name"]
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    """Run a SELECT and return the rows as a list of dicts.

    With one=True only the first row is returned (or None if there is none).

        query("SELECT id, name FROM users")
        query("SELECT id, name FROM users WHERE id = ?", (5,), one=True)
    """
    rows = [dict(row) for row in get_db().execute(sql, args).fetchall()]
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, args=()):
    """Run an INSERT/UPDATE/DELETE, save it, and return the id of the new row.

        execute("INSERT INTO users (name, apikey) VALUES (?, ?)", ("Bello", "key"))
    """
    db = get_db()
    cursor = db.execute(sql, args)
    db.commit()
    return cursor.lastrowid


def init():
    db = get_db()
    for statement in tables_inits:
        db.execute(statement)
    db.commit()
