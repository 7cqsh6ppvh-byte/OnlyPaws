# OnlyPaws

Plattform für Pet-Sharing und Tierbetreuung (Projekt an der FH Wien).

## Aufbau

| Ordner | Inhalt |
|---|---|
| [`backend/`](backend/README.md) | REST-API mit Python (Flask) und SQLite |
| [`frontend/`](frontend/README.md) | Web-Frontend mit JavaScript (noch in Planung) |

## Schnellstart (Backend)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 run.py
```

Danach läuft die API auf http://127.0.0.1:8000. Zum Testen im Browser
http://127.0.0.1:8000/hello?name=Bello öffnen.

Tests ausführen (im Ordner `backend/`):

```bash
python -m pytest -v tests
```

Mehr Details, z. B. wie man einen neuen Endpunkt anlegt, stehen in
[`backend/README.md`](backend/README.md).
