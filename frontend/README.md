# OnlyPaws – Frontend

Reines HTML/CSS/JavaScript, kein Build-Schritt und keine Abhängigkeiten.

| Datei | Inhalt |
|---|---|
| `index.html` + `js/bulletinBoard.js` | Pfoten Brett: Anzeigen filtern und als Karten anzeigen |
| `login.html`, `registrieren.html` + `js/konto.js` | Anmelden und Registrieren, jeweils als Besitzer:in oder Betreuer:in |
| `anzeige.html` + `js/anzeige.js` | Formular „Anzeige erstellen“ (nur angemeldet; Felder passend zur Rolle des Kontos) |
| `js/kopf.js` | Kopfzeile: Anmelden/Registrieren bzw. Name, Anzeige erstellen, Abmelden |
| `js/api.js` | Einzige Stelle, die mit dem Backend spricht; speichert die Anmeldung (API-Key) im Browser |

## Starten

Das Backend liefert das Frontend mit aus:

```bash
cd backend
source .venv/bin/activate
python3 create_db.py   # einmalig: DB mit Beispielkonten und -anzeigen
python3 run.py
```

Dann http://127.0.0.1:8000/ öffnen. Beispiel-Login: `max@example.com`
(Betreuer:in) oder `sam@example.com` (Besitzer:in), Passwort `passwort123`.

Alternativ geht auch ein eigener Server (z. B. VS Code Live Server):
`api.js` ruft dann `http://127.0.0.1:8000` auf, CORS ist im Backend erlaubt.
Das Backend muss trotzdem laufen.

## API

Endpunkte siehe `backend/openapi.yaml` bzw. http://127.0.0.1:8000/docs.
Anzeigen erstellen geht nur angemeldet: Login bzw. Registrierung liefern einen
API-Key, den `api.js` als Header `X-API-Key` mitschickt.
