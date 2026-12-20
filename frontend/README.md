# OnlyPaws – Frontend

Hier entsteht das Web-Frontend (JavaScript). Noch ist kein Code vorhanden.

## Plan

- Das Frontend spricht nur über die REST-API mit dem Backend:
  http://127.0.0.1:8000 (Endpunkte siehe `backend/openapi.yaml`).
- Geschützte Endpunkte (z. B. `GET /users/me`) brauchen den Header `X-API-Key`.
- Bevor der Browser das Backend aufrufen darf, muss im Backend CORS
  aktiviert werden (Hinweis in `backend/app.py`).

## Starten

Folgt, sobald das Projekt angelegt ist (z. B. mit `npm create vite@latest`).
Abhängigkeiten (`node_modules/`) und Build-Ordner werden über die
`.gitignore` im Repo-Root bereits ignoriert.
