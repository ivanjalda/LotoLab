/* Chat de atención al cliente de LotoPulse (ES/EN). Sin servidor: responde con preguntas frecuentes reales.
   Lo que no sabe resolver lo deriva al correo de contacto. Reembolsos: solo se atienden por correo. */
(function () {
  if (window.__lpChat) return; window.__lpChat = 1;
  var MAIL = "redes@lotopulse.com";
  var D = {
    es: {
      title: "Atención LotoPulse", hi: "¡Hola! Soy el asistente de LotoPulse. Pregúntame por Premium, precios, cancelar, pagos o cómo funciona. Elige un tema o escribe tu duda.",
      ph: "Escribe tu pregunta…", send: "Enviar", open: "Ayuda", close: "Cerrar",
      none: "No tengo esa respuesta con seguridad. Escríbenos a " + MAIL + " y te contestamos.",
      disc: "La lotería es azar: ninguna combinación aumenta la probabilidad de ganar. Solo +18.",
      chips: ["¿Qué incluye Premium?", "¿Cuánto cuesta?", "¿Cómo cancelo?", "¿Sube mis probabilidades?"],
      faq: [
        { k: ["premium", "incluye", "ventaja", "diferencia", "gratis"], a: "Gratis: estadísticas de España y EE. UU., números del día (una combinación por sorteo), comprobador, botes y correo diario. Premium (3 $ al mes): hasta 25 combinaciones por sorteo, favoritos en tu perfil y descarga en CSV. Muy pronto: Telegram personal y nuevas loterías como México." },
        { k: ["precio", "cuesta", "cuanto", "cuánto", "coste", "3 $", "dolar", "dólar"], a: "El precio previsto de Premium es 3 $ al mes. Ahora la lista de espera está abierta y no se cobra nada: te avisamos antes de abrir el pago." },
        { k: ["cancel", "baja", "darme de baja", "permanencia"], a: "Cancelas cuando quieras y no hay permanencia. El correo gratis también tiene enlace de baja en cada mensaje." },
        { k: ["probabilidad", "ganar", "acert", "premio", "seguro", "garant"], a: "No. La lotería es azar puro y ninguna combinación aumenta la probabilidad de ganar. Mostramos los números más repetidos y mejor puntuados en el análisis histórico, y también cuánto ha acertado, incluso cuando falla (página «Aciertos»)." },
        { k: ["pago", "pagar", "tarjeta", "stripe", "factura"], a: "El pago se hará con tarjeta a través de Stripe, que lo gestiona de forma segura; nosotros no vemos los datos de tu tarjeta. Aún no está abierto el cobro: apúntate a la lista de espera en Premium." },
        { k: ["reembolso", "devol", "dinero"], a: "Si ya pagaste y quieres un reembolso, escríbenos a " + MAIL + " con el correo de tu cuenta y lo revisamos nosotros." },
        { k: ["telegram"], a: "Estamos preparando un Telegram personal: cada suscriptor abrirá nuestro bot con su enlace y recibirá avisos privados. Estará incluido en Premium. Aún no está activo." },
        { k: ["csv", "excel", "exportar", "descarg"], a: "En Premium, la página «Combinaciones» tiene un botón «Descargar CSV» con todas las combinaciones, listo para abrir en Excel." },
        { k: ["favorit"], a: "En Premium puedes guardar hasta 20 combinaciones favoritas en tu perfil («Mi cuenta»)." },
        { k: ["dato", "privacidad", "correo", "email", "baja"], a: "Usamos tu correo solo para tu cuenta y el correo diario si lo aceptas. Puedes darte de baja cuando quieras. Más información en la política de privacidad." },
        { k: ["méxico", "mexico", "melate"], a: "Las loterías de México (Melate y otras) están previstas para Premium muy pronto. Aún no están disponibles." },
        { k: ["edad", "menor", "18"], a: "LotoPulse es solo para mayores de 18 años. Juega con responsabilidad." }
      ]
    },
    en: {
      title: "LotoPulse support", hi: "Hi! I am the LotoPulse assistant. Ask me about Premium, pricing, cancelling, payments or how things work. Pick a topic or type your question.",
      ph: "Type your question…", send: "Send", open: "Help", close: "Close",
      none: "I am not sure about that one. Email us at " + MAIL + " and we will reply.",
      disc: "Lottery is chance: no combination increases the probability of winning. 18+ only.",
      chips: ["What does Premium include?", "How much is it?", "How do I cancel?", "Does it raise my odds?"],
      faq: [
        { k: ["premium", "include", "benefit", "difference", "free"], a: "Free: Spain and US statistics, numbers of the day (one combination per draw), checker, jackpots and a daily email. Premium ($3 a month): up to 25 combinations per draw, favorites in your profile and CSV download. Coming soon: personal Telegram and new lotteries such as Mexico." },
        { k: ["price", "cost", "much", "$3", "dollar", "pricing"], a: "The planned price of Premium is $3 a month. The waitlist is open and nothing is charged now: we will tell you before payments open." },
        { k: ["cancel", "unsubscribe", "lock"], a: "You can cancel any time with no lock-in. The free email also has an unsubscribe link in every message." },
        { k: ["odds", "probab", "win", "chance", "guarantee", "sure"], a: "No. Lottery is pure chance and no combination increases the probability of winning. We show the most repeated and best-scored numbers from historical analysis, and also how it performed, even when it misses (“Track record” page)." },
        { k: ["pay", "card", "stripe", "invoice"], a: "Payment will be by card through Stripe, which handles it securely; we never see your card details. Payments are not open yet: join the waitlist on the Premium page." },
        { k: ["refund", "money back", "return"], a: "If you already paid and want a refund, email " + MAIL + " with your account email and we will review it ourselves." },
        { k: ["telegram"], a: "We are preparing a personal Telegram: each subscriber opens our bot with their own link and gets private alerts. It will be included in Premium. It is not active yet." },
        { k: ["csv", "excel", "export", "download"], a: "In Premium, the “Combinations” page has a “Download CSV” button with every combination, ready for Excel." },
        { k: ["favorite", "favourite"], a: "In Premium you can save up to 20 favorite combinations in your profile (“My account”)." },
        { k: ["data", "privacy", "email", "mail"], a: "We use your email only for your account and the daily email if you accept it. You can unsubscribe any time. See the privacy policy for details." },
        { k: ["mexico", "méxico", "melate"], a: "Mexican lotteries (Melate and others) are planned for Premium very soon. They are not available yet." },
        { k: ["age", "minor", "18"], a: "LotoPulse is for people aged 18 or over only. Play responsibly." }
      ]
    }
  };
  function lang() { return (document.documentElement.lang || "es").slice(0, 2) === "en" ? "en" : "es"; }
  var css = document.createElement("style");
  css.textContent = "#lpc-b{position:fixed;right:18px;bottom:18px;z-index:99999;display:flex;align-items:center;gap:8px;background:#177a43;color:#fff;border:0;border-radius:30px;padding:10px 16px 10px 10px;font:700 15px system-ui,sans-serif;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.25)}#lpc-b img{width:28px;height:28px;border-radius:8px;background:#fff}#lpc-p{position:fixed;right:18px;bottom:78px;z-index:99999;width:min(380px,calc(100vw - 36px));max-height:min(540px,calc(100vh - 110px));display:none;flex-direction:column;background:#fff;color:#17231c;border:1px solid #d8e0db;border-radius:16px;box-shadow:0 12px 36px rgba(0,0,0,.28);overflow:hidden;font:14px/1.45 system-ui,sans-serif}#lpc-p.on{display:flex}#lpc-h{display:flex;align-items:center;gap:8px;background:#177a43;color:#fff;padding:10px 12px;font-weight:700}#lpc-h img{width:26px;height:26px;border-radius:7px;background:#fff}#lpc-h span{flex:1}#lpc-h button{background:none;border:0;color:#fff;font-size:20px;cursor:pointer}#lpc-m{flex:1;overflow:auto;padding:12px;display:flex;flex-direction:column;gap:8px}.lpc-a,.lpc-u{max-width:88%;padding:8px 11px;border-radius:12px}.lpc-a{background:#eef3ef;align-self:flex-start}.lpc-u{background:#c99a1b;color:#fff;align-self:flex-end}#lpc-c{display:flex;flex-wrap:wrap;gap:6px;padding:0 12px 8px}#lpc-c button{border:1px solid #177a43;color:#177a43;background:#fff;border-radius:16px;padding:5px 10px;font-size:13px;cursor:pointer}#lpc-f{display:flex;gap:6px;padding:10px;border-top:1px solid #e3e9e5}#lpc-f input{flex:1;border:1px solid #cfd8d2;border-radius:10px;padding:9px;font-size:14px}#lpc-f button{background:#177a43;color:#fff;border:0;border-radius:10px;padding:0 14px;font-weight:700;cursor:pointer}#lpc-d{font-size:11px;color:#5c6b62;padding:0 12px 8px}";
  document.head.appendChild(css);
  var b = document.createElement("button"); b.id = "lpc-b"; b.type = "button";
  var p = document.createElement("div"); p.id = "lpc-p";
  document.body.appendChild(b); document.body.appendChild(p);
  var started = false;
  function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
  function answer(q) {
    var L = D[lang()], t = norm(q), best = null, bs = 0;
    L.faq.forEach(function (f) { var sc = 0; f.k.forEach(function (k) { if (t.indexOf(norm(k)) > -1) sc++; }); if (sc > bs) { bs = sc; best = f; } });
    return best ? best.a : L.none;
  }
  function add(cls, txt) { var m = document.getElementById("lpc-m"), d = document.createElement("div"); d.className = cls; d.textContent = txt; m.appendChild(d); m.scrollTop = m.scrollHeight; }
  function ask(q) { if (!q.trim()) return; add("lpc-u", q); add("lpc-a", answer(q)); }
  function render() {
    var L = D[lang()];
    b.innerHTML = '<img src="/logo.svg" alt="LotoPulse"><span>' + L.open + "</span>";
    p.innerHTML = '<div id="lpc-h"><img src="/logo.svg" alt="LotoPulse"><span>' + L.title + '</span><button type="button" aria-label="' + L.close + '">×</button></div><div id="lpc-m"></div><div id="lpc-c"></div><div id="lpc-d">' + L.disc + '</div><form id="lpc-f"><input type="text" placeholder="' + L.ph + '" autocomplete="off"><button type="submit">' + L.send + "</button></form>";
    var c = p.querySelector("#lpc-c");
    L.chips.forEach(function (t) { var x = document.createElement("button"); x.type = "button"; x.textContent = t; x.onclick = function () { ask(t); }; c.appendChild(x); });
    p.querySelector("#lpc-h button").onclick = function () { p.classList.remove("on"); };
    p.querySelector("#lpc-f").onsubmit = function (e) { e.preventDefault(); var i = e.target.querySelector("input"); ask(i.value); i.value = ""; };
    add("lpc-a", L.hi);
  }
  b.onclick = function () { if (!started) { started = true; render(); } p.classList.toggle("on"); };
  render(); started = true;
  new MutationObserver(function () { var l = lang(); if (l !== render.l) { render.l = l; document.getElementById("lpc-m") && render(); } }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  render.l = lang();
})();
