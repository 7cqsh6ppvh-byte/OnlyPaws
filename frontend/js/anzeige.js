// Formular: Felder je nach Rolle des Kontos zeigen und Anzeige speichern

// Nur angemeldet: sonst zum Login und danach wieder hierher
const sitzung = aktuelleSitzung();
if (!sitzung) location.replace("login.html?next=anzeige.html");
const rolle = sitzung?.user.role;

const form = document.querySelector("#anzeige");
const felderOwner = document.querySelector("#felder-owner");
const felderSitter = document.querySelector("#felder-sitter");
const fotoFeld = document.querySelector("#photo");
const vorschau = document.querySelector("#vorschau");
const meldung = document.querySelector("#meldung");

let foto = null;

function zeigePlatzhalter() {
  const bild = document.createElement("img");
  bild.className = "platzhalter";
  bild.src = "img/logo.svg";
  bild.alt = "";
  vorschau.replaceChildren(bild);
}

function zeigeFelder() {
  const istOwner = rolle === "owner";
  // disabled sorgt dafür, dass ausgeblendete Felder nicht mitgeschickt werden
  felderOwner.hidden = felderOwner.disabled = !istOwner;
  felderSitter.hidden = felderSitter.disabled = istOwner;
}

function zeigeKontoInfo() {
  const user = sitzung.user;
  document.querySelector("#konto-info").textContent =
    "Du erstellst die Anzeige als " + ROLLEN[user.role] + ": " + user.name + ", " + user.city +
    " (Kontakt: " + user.email + ")";
}

fotoFeld.addEventListener("change", () => {
  const datei = fotoFeld.files[0];
  foto = null;
  meldung.textContent = "";
  zeigePlatzhalter();
  if (!datei) return;

  if (!datei.type.startsWith("image/") || datei.size > 1024 * 1024) {
    meldung.textContent = "Bitte ein Bild mit höchstens 1 MB auswählen.";
    fotoFeld.value = "";
    return;
  }

  const leser = new FileReader();
  leser.onload = () => {
    foto = leser.result;
    const bild = document.createElement("img");
    bild.src = foto;
    bild.alt = "Vorschau";
    vorschau.replaceChildren(bild);
  };
  leser.readAsDataURL(datei);
});

// Macht aus dem Formular das Objekt, das später ans Backend geht
function leseFormular() {
  const daten = new FormData(form);
  const anzeige = {
    about: daten.get("about").trim(),
    photo_url: foto
  };

  if (rolle === "owner") {
    anzeige.pet = {
      species: daten.get("species"),
      age: daten.get("age") === "" ? null : Number(daten.get("age")),
      special_needs: daten.get("special_needs").trim(),
      description: daten.get("description").trim()
    };
  } else {
    anzeige.experience = daten.getAll("experience");
    anzeige.other_pets = daten.get("other_pets") === "true";
  }
  return anzeige;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  meldung.textContent = "";
  try {
    await createListing(leseFormular());
    window.location.href = "index.html";
  } catch (fehler) {
    if (fehler.status === 401) {
      // Schlüssel ungültig (z. B. DB neu erstellt): neu anmelden
      abmelden();
      location.href = "login.html?next=anzeige.html";
      return;
    }
    meldung.textContent = fehler.message;
  }
});

if (sitzung) {
  form.reset();
  zeigeFelder();
  zeigeKontoInfo();
}
