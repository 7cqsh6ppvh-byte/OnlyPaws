# OnlyPaws – Backend

Flask + SQLite (`sqlite3` aus der Standardbibliothek), aufgebaut wie das
FH Wien Example Project aus der Lehrveranstaltung.

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Datenbank mit Beispieldaten erstellen

```bash
python3 create_db.py
```

Löscht eine vorhandene `onlypaws.db`, legt die Tabellen aus `schema.sql` an und
füllt sie mit Beispielkonten und -anzeigen. Passwort für alle Konten: `passwort123`

| Rolle | E-Mail |
|---|---|
| Besitzer:in | `sam@example.com`, `lena@example.com`, `tom@example.com` (ohne Anzeige) |
| Betreuer:in | `max@example.com`, `erika@example.com`, `jonas@example.com` |

## Starten

```bash
python3 run.py
```

Legt fehlende Tabellen in `onlypaws.db` an (ohne Beispieldaten) und startet den
Server auf http://127.0.0.1:8000

- Hello World: http://127.0.0.1:8000/hello?name=Bello
- Frontend (Pfoten Brett, Login, Registrierung): http://127.0.0.1:8000/ (Dateien aus `../frontend`)
- Swagger UI: http://127.0.0.1:8000/docs (lädt Swagger UI vom CDN, braucht Internet)
- API-Spezifikation: http://127.0.0.1:8000/openapi.yaml

## Tests

```bash
python -m pytest -v tests
```

## Struktur

| Datei | Inhalt |
|---|---|
| `app.py` | Flask-App, Konfiguration, CORS-Header, Auslieferung des Frontends unter `/`, ein Fehler-Handler: jeder HTTP-Fehler kommt als JSON (`{"message": ...}`) zurück |
| `db.py` | SQLite-Verbindung pro Request (mit `PRAGMA foreign_keys = ON`), `init()` führt `schema.sql` aus, Helfer `query()` (lesen) und `execute()` (schreiben) |
| `schema.sql` | Tabellen `users` (Konto: Rolle `owner`/`sitter`, Passwort-Hash, API-Key) und `listings` (Anzeigen, gehören einem Konto) |
| `create_db.py` | Erstellt die DB neu und legt die Beispieldaten an |
| `routes/auth.py` | `POST /auth/register`, `POST /auth/login`: Registrierung und Login als Besitzer:in oder Betreuer:in, liefern den API-Key |
| `routes/listings.py` | `GET /listings` (mit Filtern), `POST /listings` (nur angemeldet; Name, E-Mail, Ort, Rolle kommen vom Konto) |
| `routes/hello.py` | `GET /hello`, `GET /openapi.yaml`, `GET /docs` (Swagger UI) |
| `routes/users.py` | `GET /users`, `GET /users/<id>`, `GET /users/me`; `get_current_user()` prüft den Header `X-API-Key` (401 bei fehlendem/falschem Key) |
| `run.py` | Importiert alle Routen-Module, legt fehlende Tabellen an, startet den Server |
| `openapi.yaml` | API-Beschreibung (von Hand gepflegt) |
| `tests/` | pytest; die Fixture `client` in `tests/conftest.py` legt für jeden Test eine frische Test-DB mit einem Testkonto (Besitzer:in) an (`TEST_USER`, `TEST_API_KEY` in `tests/testdb.py`) |

## Neuen Endpunkt anlegen

1. Neue Datei in `routes/` anlegen, z. B. `routes/pets.py`:

   ```python
   from flask import abort, jsonify

   from app import app
   from db import execute, query


   @app.route("/pets/<int:pet_id>")
   def get_pet(pet_id):
       pet = query("SELECT id, name FROM pets WHERE id = ?", (pet_id,), one=True)
       if pet is None:
           abort(404, description="pet not found")
       return jsonify(pet)
   ```

2. In `run.py` das Modul ergänzen: `from routes import auth, hello, listings, pets, users`.
3. Neue Tabelle? `CREATE TABLE IF NOT EXISTS ...` in `schema.sql` ergänzen, bei Bedarf Beispieldaten in `create_db.py`.
4. Endpunkt in `openapi.yaml` beschreiben und einen Test in `tests/` schreiben
   (Testfunktion mit Parameter `client`, siehe `tests/test_users.py`).

Wichtig:

- **SQL immer mit `?`-Platzhaltern**, nie Nutzereingaben direkt in den SQL-Text einbauen.
- `query()` liefert Zeilen als Dictionaries (`{"id": 1, "name": "Bello"}`), die direkt an `jsonify()` gehen können.
- Fehler mit `abort(<code>, description="...")` auslösen. Die Antwort ist automatisch `{"message": "..."}`.
