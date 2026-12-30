# OnlyPaws – Frontend

Reines HTML/CSS/JavaScript, kein Build-Schritt und keine Abhängigkeiten.

| Datei | Inhalt |
|---|---|
| `index.html` + `js/bulletinBoard.js` | Pfoten Brett: Anzeigen filtern und als Karten anzeigen |
| `anzeige.html` + `js/anzeige.js` | Formular „Anzeige erstellen“ |
| `js/api.js` | Einzige Stelle, die mit dem Backend spricht (`GET`/`POST /listings`) |

## Starten

Das Backend liefert das Frontend mit aus:

```bash
cd backend
source .venv/bin/activate
python3 run.py
```

Dann http://127.0.0.1:8000/ öffnen. Beim ersten Start legt das Backend
drei Beispiel-Anzeigen an.

Alternativ geht auch ein eigener Server (z. B. VS Code Live Server):
`api.js` ruft dann `http://127.0.0.1:8000` auf, CORS ist im Backend erlaubt.
Das Backend muss trotzdem laufen.

## API

Endpunkte siehe `backend/openapi.yaml` bzw. http://127.0.0.1:8000/docs.
`/listings` ist vorerst ein Dummy ohne Login. Sobald das Datenmodell
(`database/schema.sql`) eingebunden ist, wird es darauf umgestellt.
