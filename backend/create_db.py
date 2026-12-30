"""Create the local SQLite database from schema.sql and fill it with sample data.

    python3 create_db.py

Deletes an existing onlypaws.db first, so you always start from the same state.
All sample accounts use the password SEED_PASSWORD.
"""
import os

import db
from run import app
from routes.auth import create_user
from routes.listings import insert_listing

SEED_PASSWORD = "passwort123"

# (role, name, email, city, listing or None)
SEED_USERS = [
    ("owner", "Sam Muster", "sam@example.com", "Wien", {
        "about": "Suche Betreuung für zwei Nachmittage pro Woche.",
        "pet": {"species": "dog", "age": 4, "special_needs": "Verträgt kein Getreide",
                "description": "Bello ist verspielt und kinderlieb."},
    }),
    ("owner", "Lena Huber", "lena@example.com", "Linz", {
        "about": "Bin oft auf Dienstreise und suche jemanden für meine Katze.",
        "pet": {"species": "cat", "age": 7, "special_needs": "",
                "description": "Minka ist ruhig und schläft viel."},
    }),
    ("owner", "Tom Berger", "tom@example.com", "Wien", None),  # Konto ohne Anzeige
    ("sitter", "Max Mustermann", "max@example.com", "Wien", {
        "about": "Ich arbeite von zu Hause und habe viel Zeit für Spaziergänge.",
        "experience": ["dog", "cat"], "other_pets": False,
    }),
    ("sitter", "Erika Beispiel", "erika@example.com", "Graz", {
        "about": "Mit Garten, am liebsten für Wochenenden.",
        "experience": ["cat", "other"], "other_pets": True,
    }),
    ("sitter", "Jonas Gruber", "jonas@example.com", "Wien", {
        "about": "Student, tierlieb, kenne mich mit Kaninchen und Meerschweinchen aus.",
        "experience": ["other"], "other_pets": False,
    }),
]


def create_db(path):
    if os.path.exists(path):
        os.remove(path)
    app.config["DATABASE"] = path
    with app.app_context():
        db.init()
        for role, name, email, city, listing in SEED_USERS:
            user_id = create_user(role, name, email, SEED_PASSWORD, city)
            if listing:
                insert_listing({"id": user_id, "role": role}, listing)


if __name__ == "__main__":
    path = app.config["DATABASE"]
    create_db(path)
    print(f"Datenbank erstellt: {path}")
    print(f"{len(SEED_USERS)} Konten, Passwort für alle: {SEED_PASSWORD}")
    for role, name, email, *_ in SEED_USERS:
        print(f"  {'Besitzer:in ' if role == 'owner' else 'Betreuer:in '} {email:<20} {name}")
