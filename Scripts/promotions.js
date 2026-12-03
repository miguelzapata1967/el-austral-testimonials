/*
  promotions.js - El Austral Consultant promotions
  ------------------------------------------------
  ONE list of promotions, used by promotions.html (English) and
  promotions_es.html (Spanish).

  To add a promotion: copy one block in PROMOTIONS, give it a new
  code number, and set the page it opens (link_en / link_es).
  A QR code for a promotion points to:
      https://www.elaustralconsultant.com/promotions.html?code=NUMBER
  and this script sends the visitor straight to that promotion's page.
*/

const PROMOTIONS = [
  {
    code: "1001",
    active: true,
    title_en: "il_Decimus free trial",
    title_es: "Prueba gratis de il_Decimus",
    text_en: "Clean your business files free: 10 sessions, no payment, no card.",
    text_es: "Limpie los archivos de su negocio gratis: 10 sesiones, sin pago y sin tarjeta.",
    until_en: "Valid until February 28, 2027",
    until_es: "Válida hasta el 28 de febrero de 2027",
    link_en: "il_decimus.html",
    link_es: "il_decimus_es.html"
  }
  // Next promotion goes here, for example code "1002".
];

(function () {
  const lang = document.documentElement.lang === "es" ? "es" : "en";
  const T = {
    en: { notFound: "We couldn't find promotion code", open: "See promotion", code: "Code" },
    es: { notFound: "No encontramos el código de promoción", open: "Ver promoción", code: "Código" }
  }[lang];

  // Find an active promotion by its code number
  function findPromo(code) {
    const clean = String(code || "").trim();
    return PROMOTIONS.find(p => p.active && p.code === clean);
  }

  // Send the visitor to the promotion's page
  function goTo(promo) {
    window.location.href = lang === "es" ? promo.link_es : promo.link_en;
  }

  // 1) Coming from a QR code: promotions.html?code=1001 -> straight to the promotion
  const fromQR = new URLSearchParams(window.location.search).get("code");
  if (fromQR) {
    const promo = findPromo(fromQR);
    if (promo) { goTo(promo); return; }
  }

  document.addEventListener("DOMContentLoaded", function () {
    // 2) Show every active promotion as a card
    const list = document.getElementById("promo-list");
    PROMOTIONS.filter(p => p.active).forEach(p => {
      const card = document.createElement("article");
      card.className = "promo-card";
      card.innerHTML =
        '<p class="promo-code">' + T.code + ' <strong>' + p.code + '</strong></p>' +
        '<h2>' + (lang === "es" ? p.title_es : p.title_en) + '</h2>' +
        '<p>' + (lang === "es" ? p.text_es : p.text_en) + '</p>' +
        '<p class="promo-until">' + (lang === "es" ? p.until_es : p.until_en) + '</p>' +
        '<a class="btn" href="' + (lang === "es" ? p.link_es : p.link_en) + '">' + T.open + '</a>';
      list.appendChild(card);
    });

    // 3) The customer types a code number -> goes to that promotion
    const form = document.getElementById("promo-form");
    const input = document.getElementById("promo-input");
    const msg = document.getElementById("promo-msg");
    if (fromQR) { input.value = fromQR; msg.textContent = T.notFound + " " + fromQR + "."; }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      const promo = findPromo(input.value);
      if (promo) goTo(promo);
      else msg.textContent = T.notFound + " " + input.value.trim() + ".";
    });
  });
})();
