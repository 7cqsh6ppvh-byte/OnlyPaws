// Wand: Anzeigen laden, filtern und als Karten anzeigen

const TIERARTEN = { dog: "Hund", cat: "Katze", other: "Anderes Tier" };
const ERFAHRUNG = { dog: "Hunden", cat: "Katzen", other: "anderen Tieren" };

const filterForm = document.querySelector("#filter");
const liste = document.querySelector("#liste");
const anzahl = document.querySelector("#anzahl");
const vorlage = document.querySelector("#karten-vorlage");

// Welche Stichpunkte stehen auf der Karte?
function detailTexte(anzeige) {
  const texte = [];
  if (anzeige.role === "sitter") {
    if (anzeige.experience.length > 0) {
      texte.push("Erfahrung mit " + anzeige.experience.map((t) => ERFAHRUNG[t]).join(", "));
    }
    texte.push("Andere Tiere im Haushalt: " + (anzeige.other_pets ? "Ja" : "Nein"));
  } else {
    const pet = anzeige.pet;
    texte.push("Tierart: " + TIERARTEN[pet.species]);
    if (pet.age !== null) texte.push("Alter: " + pet.age + (pet.age === 1 ? " Jahr" : " Jahre"));
    if (pet.special_needs) texte.push("Besondere Bedürfnisse: " + pet.special_needs);
    if (pet.description) texte.push(pet.description);
  }
  if (anzeige.about) texte.push(anzeige.about);
  return texte;
}

function baueKarte(anzeige) {
  const karte = vorlage.content.cloneNode(true);
  const rolle = anzeige.role === "sitter" ? "Betreuungspartner:in" : "Besitzer:in";

  // textContent statt innerHTML: so kann niemand über eine Anzeige HTML einschleusen
  karte.querySelector(".name").textContent = anzeige.name;
  karte.querySelector(".rolle").textContent = rolle + " | " + anzeige.city;
  karte.querySelector(".kontakt").href = "mailto:" + encodeURIComponent(anzeige.email);

  for (const text of detailTexte(anzeige)) {
    const punkt = document.createElement("li");
    punkt.textContent = text;
    karte.querySelector(".details").append(punkt);
  }

  if (anzeige.photo_url) {
    const bild = document.createElement("img");
    bild.src = anzeige.photo_url;
    bild.alt = "Foto zur Anzeige von " + anzeige.name;
    karte.querySelector(".foto").replaceChildren(bild);
  }
  return karte;
}

async function zeigeWand() {
  const filter = Object.fromEntries(new FormData(filterForm));
  filter.city = filter.city.trim();
  if (filter.role !== "sitter") filter.other_pets = "";

  try {
    const anzeigen = await getListings(filter);
    anzahl.textContent = "Ergebnisse: " + anzeigen.length;
    liste.replaceChildren(...anzeigen.map(baueKarte));
  } catch (fehler) {
    anzahl.textContent = "Fehler beim Laden: " + fehler.message;
  }
}

filterForm.addEventListener("change", () => {
  document.querySelector("#filter-other-pets").hidden = filterForm.elements.role.value !== "sitter";
});

filterForm.addEventListener("submit", (event) => {
  event.preventDefault(); // Seite nicht neu laden
  zeigeWand();
});

filterForm.reset();
zeigeWand();
