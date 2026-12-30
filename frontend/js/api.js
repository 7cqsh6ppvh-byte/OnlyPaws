// Einzige Datei, die weiß, woher die Daten kommen.
// Jetzt: Testdaten + Speicher des Browsers. Später: fetch() ans Backend.

const TESTDATEN = [
  {
    id: 1, role: "sitter", name: "Max Mustermann", email: "max@example.com", city: "Wien",
    about: "Ich arbeite von zu Hause und habe viel Zeit für Spaziergänge.",
    experience: ["dog", "cat"], other_pets: false, photo_url: null
  },
  {
    id: 2, role: "sitter", name: "Erika Beispiel", email: "erika@example.com", city: "Graz",
    about: "Mit Garten, am liebsten für Wochenenden.",
    experience: ["cat", "other"], other_pets: true, photo_url: null
  },
  {
    id: 3, role: "owner", name: "Sam Muster", email: "sam@example.com", city: "Wien",
    about: "Suche Betreuung für zwei Nachmittage pro Woche.",
    pet: { species: "dog", age: 4, special_needs: "Verträgt kein Getreide", description: "Bello ist verspielt und kinderlieb." },
    photo_url: null
  }
];

const SPEICHER = "onlypaws-anzeigen";

function gespeicherteAnzeigen() {
  try {
    return JSON.parse(localStorage.getItem(SPEICHER)) || [];
  } catch {
    return [];
  }
}

// Später: GET /listings?role=...&city=...
async function getListings(filter = {}) {
  const alle = [...gespeicherteAnzeigen(), ...TESTDATEN];

  return alle.filter((a) => {
    const tierarten = a.role === "owner" ? [a.pet.species] : a.experience;
    if (filter.role && a.role !== filter.role) return false;
    if (filter.city && !a.city.toLowerCase().includes(filter.city.toLowerCase())) return false;
    if (filter.species && !tierarten.includes(filter.species)) return false;
    if (filter.other_pets && String(a.other_pets) !== filter.other_pets) return false;
    return true;
  });
}

// Später: POST /listings
async function createListing(anzeige) {
  const neu = { ...anzeige, id: Date.now() };
  try {
    localStorage.setItem(SPEICHER, JSON.stringify([neu, ...gespeicherteAnzeigen()]));
  } catch {
    throw new Error("Die Anzeige konnte nicht gespeichert werden. Versuche es ohne Foto.");
  }
  return neu;
}
