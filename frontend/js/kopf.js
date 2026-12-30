// Kopfzeile: zeigt je nach Anmeldung "Anmelden/Registrieren" oder "Anzeige erstellen/Abmelden"

function link(text, href) {
  const a = document.createElement("a");
  a.textContent = text;
  a.href = href;
  return a;
}

function zeigeKopf() {
  const nav = document.querySelector("#konto-nav");
  const sitzung = aktuelleSitzung();

  if (!sitzung) {
    nav.replaceChildren(link("Anmelden", "login.html"), link("Registrieren", "registrieren.html"));
    return;
  }

  const hallo = document.createElement("span");
  hallo.className = "hallo";
  hallo.textContent = sitzung.user.name + " (" + ROLLEN[sitzung.user.role] + ")";

  const abmeldeLink = link("Abmelden", "index.html");
  abmeldeLink.addEventListener("click", abmelden);

  nav.replaceChildren(hallo, link("Anzeige erstellen", "anzeige.html"), abmeldeLink);
}

zeigeKopf();
