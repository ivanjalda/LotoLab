/* Comprobador de la Lotería de Navidad 2026 (LotoPulse). Los números del usuario solo se guardan
   en su navegador (localStorage); no se envían a ningún sitio. Los números premiados salen de
   /data/navidad-2026.json, que se rellena con la lista oficial de Loterías y Apuestas del Estado. */
(function () {
  var L = (document.documentElement.lang || "es").slice(0, 2) === "en" ? "en" : "es";
  var T = {
    es: {
      esperar: "Los números premiados se publican el martes 22 de diciembre por la mañana. Guarda aquí tus números y vuelve ese día: esta página los comprueba sola.",
      nada: "Este número no tiene premio en los números premiados que tenemos.",
      premio: "Premio",
      bruto: "Premio bruto",
      ret: "Retención de Hacienda",
      queda: "Te queda",
      sinPedrea: "Aún no tenemos la lista completa de la pedrea (1.794 números de 100 € al décimo). Comprueba también tu número en la lista oficial de Loterías y Apuestas del Estado.",
      mal: "Escribe un número de 5 cifras (de 00000 a 99999).",
      quitar: "Quitar",
      vacio: "Todavía no has guardado ningún número.",
      act: "Números premiados actualizados: ",
      c: {
        p1: "El Gordo (primer premio)", p2: "Segundo premio", p3: "Tercer premio", p4: "Cuarto premio", p5: "Quinto premio",
        pe: "Pedrea", a1: "Aproximación al Gordo", a2: "Aproximación al segundo", a3: "Aproximación al tercero",
        c1: "Centena del Gordo", c2: "Centena del segundo", c3: "Centena del tercero", c4: "Centena de un cuarto premio",
        t1: "Dos últimas cifras del Gordo", t2: "Dos últimas cifras del segundo", t3: "Dos últimas cifras del tercero",
        re: "Reintegro (última cifra del Gordo)"
      }
    },
    en: {
      esperar: "The winning numbers are published on Tuesday, December 22 (Spain, morning). Save your numbers here and come back that day: this page checks them for you.",
      nada: "This number has no prize in the winning numbers we have.",
      premio: "Prize",
      bruto: "Gross prize",
      ret: "Spanish tax withheld",
      queda: "You keep",
      sinPedrea: "We do not have the full 'pedrea' list yet (1,794 numbers paying €100 per décimo). Also check your number on the official list from Loterías y Apuestas del Estado.",
      mal: "Type a 5-digit number (00000 to 99999).",
      quitar: "Remove",
      vacio: "You have not saved any number yet.",
      act: "Winning numbers updated: ",
      c: {
        p1: "El Gordo (first prize)", p2: "Second prize", p3: "Third prize", p4: "Fourth prize", p5: "Fifth prize",
        pe: "Pedrea (€100 prizes)", a1: "Next to El Gordo (±1)", a2: "Next to the second prize (±1)", a3: "Next to the third prize (±1)",
        c1: "Same hundred as El Gordo", c2: "Same hundred as the second prize", c3: "Same hundred as the third prize", c4: "Same hundred as a fourth prize",
        t1: "Last two digits of El Gordo", t2: "Last two digits of the second prize", t3: "Last two digits of the third prize",
        re: "Refund (last digit of El Gordo)"
      }
    }
  }[L];
  /* Importes por décimo de 20 €: programa oficial de premios 2026 (dossier de Loterías y Apuestas del Estado). */
  var EUR = { p1: 400000, p2: 125000, p3: 50000, p4: 20000, p5: 6000, pe: 100, a1: 2000, a2: 1250, a3: 960,
    c1: 100, c2: 100, c3: 100, c4: 100, t1: 100, t2: 100, t3: 100, re: 20 };
  var KEY = "lp_navidad_2026";
  var D = null;

  function f(n) {
    try { return new Intl.NumberFormat(L === "es" ? "es-ES" : "en-US", { style: "currency", currency: "EUR", maximumFractionDigits: 2 }).format(n); }
    catch (e) { return Math.round(n) + " €"; }
  }
  function norm(v) { v = String(v || "").replace(/\D/g, ""); return v.length >= 1 && v.length <= 5 ? ("00000" + v).slice(-5) : ""; }
  function vecino(n, d) { return ("00000" + ((parseInt(n, 10) + d + 100000) % 100000)).slice(-5); }

  /* Premios que tiene un número (por décimo). Los premios son acumulables, como en el programa oficial:
     el número premiado no cobra su propia centena, terminación ni reintegro (por eso son 99, 999 y 9.999). */
  function premios(n, d) {
    var out = [];
    function add(k) { out.push(k); }
    var p1 = norm(d.primero), p2 = norm(d.segundo), p3 = norm(d.tercero);
    var p4 = (d.cuartos || []).map(norm).filter(Boolean), p5 = (d.quintos || []).map(norm).filter(Boolean);
    var pe = (d.pedrea || []).map(norm).filter(Boolean);
    if (n === p1) add("p1");
    if (n === p2) add("p2");
    if (n === p3) add("p3");
    p4.forEach(function (x) { if (n === x) add("p4"); });
    p5.forEach(function (x) { if (n === x) add("p5"); });
    if (pe.indexOf(n) >= 0) add("pe");
    if (p1 && (n === vecino(p1, -1) || n === vecino(p1, 1))) add("a1");
    if (p2 && (n === vecino(p2, -1) || n === vecino(p2, 1))) add("a2");
    if (p3 && (n === vecino(p3, -1) || n === vecino(p3, 1))) add("a3");
    if (p1 && n !== p1 && n.slice(0, 3) === p1.slice(0, 3)) add("c1");
    if (p2 && n !== p2 && n.slice(0, 3) === p2.slice(0, 3)) add("c2");
    if (p3 && n !== p3 && n.slice(0, 3) === p3.slice(0, 3)) add("c3");
    p4.forEach(function (x) { if (n !== x && n.slice(0, 3) === x.slice(0, 3)) add("c4"); });
    if (p1 && n !== p1 && n.slice(3) === p1.slice(3)) add("t1");
    if (p2 && n !== p2 && n.slice(3) === p2.slice(3)) add("t2");
    if (p3 && n !== p3 && n.slice(3) === p3.slice(3)) add("t3");
    if (p1 && n !== p1 && n.slice(4) === p1.slice(4)) add("re");
    return out;
  }

  function cargar() { try { return JSON.parse(localStorage.getItem(KEY) || "[]") || []; } catch (e) { return []; } }
  function guardar(l) { try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (e) {} }

  function fila(item) {
    var div = document.createElement("div"); div.className = "nv-item";
    var h = document.createElement("div"); h.className = "nv-h";
    var b = document.createElement("b"); b.textContent = item.n; h.appendChild(b);
    var s = document.createElement("span"); s.textContent = " · " + f(item.e); h.appendChild(s);
    var q = document.createElement("button"); q.type = "button"; q.textContent = T.quitar;
    q.addEventListener("click", function () { guardar(cargar().filter(function (x) { return !(x.n === item.n && x.e === item.e); })); pintar(); });
    h.appendChild(q); div.appendChild(h);
    var p = document.createElement("div"); p.className = "nv-r";
    if (!D || !D.publicado) { p.textContent = T.esperar; }
    else {
      var ks = premios(item.n, D), r = item.e / 20, tot = 0;
      ks.forEach(function (k) { tot += EUR[k]; });
      if (!ks.length) { p.textContent = T.nada + (D.pedrea_completa ? "" : " " + T.sinPedrea); }
      else {
        var g = tot * r, t = Math.max(0, g - 40000 * r) * 0.2;
        p.innerHTML = "";
        var ul = document.createElement("ul");
        ks.forEach(function (k) { var li = document.createElement("li"); li.textContent = T.c[k] + ": " + f(EUR[k] * r); ul.appendChild(li); });
        p.appendChild(ul);
        var res = document.createElement("div"); res.className = "res";
        [[T.bruto, g, ""], [T.ret, t, "tx"], [T.queda, g - t, ""]].forEach(function (x) {
          var c = document.createElement("div"); if (x[2]) c.className = x[2];
          var sm = document.createElement("small"); sm.textContent = x[0]; c.appendChild(sm);
          var bb = document.createElement("b"); bb.textContent = f(x[1]); c.appendChild(bb); res.appendChild(c);
        });
        p.appendChild(res);
      }
    }
    div.appendChild(p);
    return div;
  }

  function pintar() {
    var box = document.getElementById("nv-lista"); if (!box) return;
    box.innerHTML = "";
    var l = cargar();
    if (!l.length) { var e = document.createElement("p"); e.className = "hint"; e.textContent = T.vacio; box.appendChild(e); }
    l.forEach(function (it) { box.appendChild(fila(it)); });
    var st = document.getElementById("nv-estado");
    if (st) st.textContent = (D && D.publicado) ? T.act + (D.actualizado || "") : T.esperar;
  }

  function anadir() {
    var inp = document.getElementById("nv-num"), imp = document.getElementById("nv-imp"), err = document.getElementById("nv-err");
    var n = String(inp.value || "").replace(/\D/g, "");
    if (n.length !== 5) { err.textContent = T.mal; return; }
    err.textContent = "";
    var e = parseFloat(String(imp.value).replace(",", ".")); if (!(e > 0)) e = 20;
    var l = cargar(); if (!l.some(function (x) { return x.n === n && x.e === e; })) l.push({ n: n, e: e });
    guardar(l.slice(0, 50)); inp.value = ""; pintar();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var bt = document.getElementById("nv-add");
    if (bt) bt.addEventListener("click", anadir);
    var inp = document.getElementById("nv-num");
    if (inp) inp.addEventListener("keydown", function (ev) { if (ev.key === "Enter") { ev.preventDefault(); anadir(); } });
    pintar();
    fetch("/data/navidad-2026.json", { cache: "no-store" }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { D = d; pintar(); }).catch(function () { pintar(); });
  });
  if (typeof module !== "undefined") module.exports = { premios: premios, norm: norm, vecino: vecino, EUR: EUR };
})();
