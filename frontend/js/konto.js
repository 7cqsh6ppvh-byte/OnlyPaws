// Anmelden und Registrieren (login.html, registrieren.html).
// Texte und Weiterleitung ändern sich je nach gewählter Rolle: Besitzer:in oder Betreuer:in.

const istLogin = document.body.dataset.seite === "login";
const form = document.querySelector("#konto");
const titel = document.querySelector("#titel");
const untertitel = document.querySelector("#untertitel");
const wechselLink = document.querySelector("#wechsel-link");
const meldung = document.querySelector("#meldung");

const TEXTE = {
  owner: {
    login: "Als Besitzer:in anmelden",
    registrieren: "Als Besitzer:in registrieren",
    untertitel: "Finde eine vertraute Betreuung für dein Tier."
  },
  sitter: {
    login: "Als Betreuer:in anmelden",
    registrieren: "Als Betreuer:in registrieren",
    untertitel: "Biete Tierbetreuung in deiner Nähe an."
  }
};

// Rolle kann per Link vorgewählt werden: login.html?role=sitter
const parameter = new URLSearchParams(location.search);
if (parameter.get("role") === "sitter") form.elements.role.value = "sitter";

function zeigeRolle() {
  const rolle = form.elements.role.value;
  titel.textContent = TEXTE[rolle][istLogin ? "login" : "registrieren"];
  if (untertitel) untertitel.textContent = TEXTE[rolle].untertitel;
  // der Link zur anderen Seite behält die Rolle bei
  wechselLink.href = (istLogin ? "registrieren.html" : "login.html") + "?role=" + rolle;
}

function fehlerText(fehler) {
  if (istLogin && fehler.status === 401) return "E-Mail oder Passwort ist falsch.";
  if (istLogin && fehler.status === 403) {
    const andere = form.elements.role.value === "owner" ? "Betreuer:in" : "Besitzer:in";
    return "Dieses Konto ist als " + andere + " registriert. Bitte oben die Rolle wechseln.";
  }
  if (fehler.status === 409) return "Diese E-Mail ist bereits registriert. Bitte melde dich an.";
  return fehler.message;
}

for (const radio of form.elements.role) {
  radio.addEventListener("change", zeigeRolle);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  meldung.textContent = "";
  const daten = Object.fromEntries(new FormData(form));

  try {
    if (istLogin) {
      await anmelden(daten);
      // zurück zur Seite, die den Login verlangt hat (z. B. anzeige.html)
      location.href = parameter.get("next") === "anzeige.html" ? "anzeige.html" : "index.html";
    } else {
      await registrieren(daten);
      location.href = "anzeige.html"; // gleich die erste Anzeige erstellen
    }
  } catch (fehler) {
    meldung.textContent = fehlerText(fehler);
  }
});

zeigeRolle();
