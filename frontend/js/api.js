// Einzige Datei, die weiß, woher die Daten kommen: die REST-API des Backends.
// Endpunkte siehe backend/openapi.yaml bzw. http://127.0.0.1:8000/docs

// Wird die Seite vom Backend selbst ausgeliefert (Port 8000), reichen relative Pfade.
// Sonst (z. B. VS Code Live Server) direkt ans lokale Backend; CORS ist dort erlaubt.
const API_BASE = location.port === "8000" ? "" : "http://127.0.0.1:8000";

const ROLLEN = { owner: "Besitzer:in", sitter: "Betreuer:in" };

async function anfrage(pfad, optionen = {}) {
  let antwort;
  try {
    antwort = await fetch(API_BASE + pfad, optionen);
  } catch {
    throw new Error("Backend nicht erreichbar. Läuft `python3 run.py`?");
  }

  const daten = await antwort.json().catch(() => null);
  if (!antwort.ok) {
    const fehler = new Error(daten?.message || "Fehler " + antwort.status);
    fehler.status = antwort.status;
    throw fehler;
  }
  return daten;
}

function postJson(pfad, daten, extraHeader = {}) {
  return anfrage(pfad, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...extraHeader },
    body: JSON.stringify(daten)
  });
}

// ---------- Anmeldung ----------
// Die Sitzung ({ apikey, user }) liegt im Speicher des Browsers.
const SITZUNG = "onlypaws-sitzung";

function aktuelleSitzung() {
  try {
    return JSON.parse(localStorage.getItem(SITZUNG));
  } catch {
    return null;
  }
}

function abmelden() {
  localStorage.removeItem(SITZUNG);
}

// POST /auth/register  { role, name, email, password, city }
async function registrieren(daten) {
  const sitzung = await postJson("/auth/register", daten);
  localStorage.setItem(SITZUNG, JSON.stringify(sitzung));
  return sitzung;
}

// POST /auth/login  { role, email, password }
async function anmelden(daten) {
  const sitzung = await postJson("/auth/login", daten);
  localStorage.setItem(SITZUNG, JSON.stringify(sitzung));
  return sitzung;
}

// ---------- Anzeigen ----------

// GET /listings?role=...&city=...&species=...&other_pets=...
async function getListings(filter = {}) {
  const parameter = new URLSearchParams();
  for (const [name, wert] of Object.entries(filter)) {
    if (wert) parameter.set(name, wert);
  }
  const query = parameter.toString();
  return anfrage("/listings" + (query ? "?" + query : ""));
}

// POST /listings (nur angemeldet; Name, E-Mail, Ort und Rolle kommen vom Konto)
async function createListing(anzeige) {
  const sitzung = aktuelleSitzung();
  return postJson("/listings", anzeige, { "X-API-Key": sitzung?.apikey || "" });
}
