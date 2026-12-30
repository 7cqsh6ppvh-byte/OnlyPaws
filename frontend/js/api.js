// Einzige Datei, die weiß, woher die Daten kommen: die REST-API des Backends.
// Endpunkte siehe backend/openapi.yaml bzw. http://127.0.0.1:8000/docs

// Wird die Seite vom Backend selbst ausgeliefert (Port 8000), reichen relative Pfade.
// Sonst (z. B. VS Code Live Server) direkt ans lokale Backend; CORS ist dort erlaubt.
const API_BASE = location.port === "8000" ? "" : "http://127.0.0.1:8000";

async function anfrage(pfad, optionen = {}) {
  let antwort;
  try {
    antwort = await fetch(API_BASE + pfad, optionen);
  } catch {
    throw new Error("Backend nicht erreichbar. Läuft `python3 run.py`?");
  }

  const daten = await antwort.json().catch(() => null);
  if (!antwort.ok) {
    throw new Error(daten?.message || "Fehler " + antwort.status);
  }
  return daten;
}

// GET /listings?role=...&city=...&species=...&other_pets=...
async function getListings(filter = {}) {
  const parameter = new URLSearchParams();
  for (const [name, wert] of Object.entries(filter)) {
    if (wert) parameter.set(name, wert);
  }
  const query = parameter.toString();
  return anfrage("/listings" + (query ? "?" + query : ""));
}

// POST /listings
async function createListing(anzeige) {
  return anfrage("/listings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(anzeige)
  });
}
