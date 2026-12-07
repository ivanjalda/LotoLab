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
      chips: ["Ayúdame a elegir plan", "¿Qué incluye Premium?", "¿Cómo empiezo?", "¿Sube mis probabilidades?"],
      choose: "Ayúdame a elegir plan", start: "¿Cómo empiezo?",
      q: "¿Cuántas veces a la semana juegas?", opts: ["Alguna vez", "1 a 3 veces", "Casi todos los días"],
      rec: ["Con el plan GRATIS tienes lo esencial: estadísticas, números del día y comprobador. Empieza por ahí.", "El plan gratis te sirve, y Premium (3 $/mes, lista de espera) te da hasta 25 combinaciones por sorteo y favoritos si quieres comparar más opciones.", "Premium te encaja: hasta 25 combinaciones por sorteo, favoritos y CSV, y pronto Telegram personal. Apúntate a la lista de espera en Premium."],
      startA: "1) Mira las estadísticas de tu lotería (Powerball, Mega Millions…). 2) Crea tu cuenta gratis en «Mi cuenta» para el correo diario. 3) Si juegas a menudo, apúntate a la lista de espera de Premium. Recuerda: es azar, +18.",
      human: "Hablar con una persona", mailSub: "Consulta desde LotoPulse",
      faq: [
        { k: ["comprobar", "boleto", "mi billete", "ticket", "he ganado", "check"], a: "En la portada tienes el comprobador: eliges la lotería, pones tus números y ves al instante cuántos aciertos tendrías en el último sorteo. Es gratis." },
        { k: ["bote", "jackpot", "premio mayor", "cuanto hay"], a: "Los botes estimados se ven en la portada, en la sección de botes de cada lotería, con la fuente oficial. Se actualizan varias veces al día." },
        { k: ["fuente", "oficial", "de donde", "de dónde", "real", "fiable", "confianza"], a: "Los resultados vienen de fuentes oficiales y abiertas (por ejemplo datos públicos de loterías estatales) y cada página indica su fuente. No inventamos números ni opiniones de clientes." },
        { k: ["actualiza", "cada dia", "cada día", "frecuencia"], a: "Las estadísticas y los números del día se recalculan cada día de forma automática, y los resultados nuevos entran después de cada sorteo." },
        { k: ["caliente", "frio", "frío", "atrasad", "pareja"], a: "Caliente = salió mucho en los últimos 20 sorteos; frío = no salió; atrasado = lleva muchos sorteos sin salir. Son datos del pasado: no cambian la probabilidad del próximo sorteo. Los tienes en las páginas «Estadísticas de Powerball» y de las otras loterías." },
        { k: ["contraseña", "password", "no puedo entrar", "acceder", "login", "cuenta"], a: "Entra en «Mi cuenta» y usa «Ya tengo cuenta: entrar». Si olvidaste la contraseña, escríbenos a " + MAIL + " desde el correo de tu cuenta." },
        { k: ["borrar", "eliminar", "mis datos", "darme de baja de la cuenta"], a: "Puedes pedir que borremos tu cuenta y tus datos escribiendo a " + MAIL + " desde el correo de tu cuenta." },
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
      chips: ["Help me choose a plan", "What does Premium include?", "How do I start?", "Does it raise my odds?"],
      choose: "Help me choose a plan", start: "How do I start?",
      q: "How many times a week do you play?", opts: ["Once in a while", "1 to 3 times", "Almost every day"],
      rec: ["The FREE plan covers the essentials: statistics, numbers of the day and the checker. Start there.", "The free plan works for you, and Premium ($3/month, waitlist) adds up to 25 combinations per draw and favorites if you want to compare more options.", "Premium fits you: up to 25 combinations per draw, favorites and CSV, and personal Telegram soon. Join the Premium waitlist."],
      startA: "1) Check the statistics for your lottery (Powerball, Mega Millions…). 2) Create your free account in “My account” for the daily email. 3) If you play often, join the Premium waitlist. Remember: it is chance, 18+.",
      human: "Talk to a person", mailSub: "Question from LotoPulse",
      faq: [
        { k: ["check", "ticket", "did i win", "my numbers"], a: "On the home page you will find the checker: pick the lottery, enter your numbers and see instantly how many matches you would have had in the latest draw. It is free." },
        { k: ["jackpot", "how much", "prize pool"], a: "Estimated jackpots are on the home page, in each lottery's jackpot section, with the official source. They are refreshed several times a day." },
        { k: ["source", "official", "where", "real", "trust", "reliable"], a: "Results come from official and open sources (for example public state lottery data) and each page names its source. We never invent numbers or customer reviews." },
        { k: ["update", "daily", "often", "refresh"], a: "Statistics and the numbers of the day are recalculated automatically every day, and new results arrive after each draw." },
        { k: ["hot", "cold", "overdue", "pair"], a: "Hot = drawn often in the last 20 draws; cold = not drawn; overdue = many draws without appearing. They describe the past: they do not change the probability of the next draw. See the “Powerball statistics” page and the other lotteries’ pages." },
        { k: ["password", "login", "log in", "sign in", "account"], a: "Go to “My account” and use “I already have an account: sign in”. If you forgot your password, email " + MAIL + " from your account email." },
        { k: ["delete", "remove my", "my data"], a: "You can ask us to delete your account and data by emailing " + MAIL + " from your account email." },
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
  function buttons(opts, fn) {
    var m = document.getElementById("lpc-m"), w = document.createElement("div"); w.style.cssText = "display:flex;flex-wrap:wrap;gap:6px";
    opts.forEach(function (t, i) { var x = document.createElement("button"); x.type = "button"; x.textContent = t; x.style.cssText = "border:1px solid #c99a1b;color:#8a6a0f;background:#fff;border-radius:16px;padding:5px 10px;font-size:13px;cursor:pointer"; x.onclick = function () { w.remove(); add("lpc-u", t); fn(i); }; w.appendChild(x); });
    m.appendChild(w); m.scrollTop = m.scrollHeight;
  }
  function human() { var L = D[lang()], m = document.getElementById("lpc-m"), a = document.createElement("a"); a.className = "lpc-a"; a.href = "mailto:" + MAIL + "?subject=" + encodeURIComponent(L.mailSub); a.textContent = "✉ " + L.human + ": " + MAIL; a.style.cssText = "align-self:flex-start;color:#177a43;font-weight:700"; m.appendChild(a); m.scrollTop = m.scrollHeight; }
  function ask(q) {
    if (!q.trim()) return; var L = D[lang()]; add("lpc-u", q);
    if (q === L.choose) { add("lpc-a", L.q); buttons(L.opts, function (i) { add("lpc-a", L.rec[i]); }); return; }
    if (q === L.start) { add("lpc-a", L.startA); return; }
    var r = answer(q); add("lpc-a", r); if (r === L.none) human();
  }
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
