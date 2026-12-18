"""Genera el comprobador de la Lotería de Navidad 2026 en español e inglés.

- comprobar-loteria-navidad.html (ES) y check-spanish-christmas-lottery-numbers.html (EN)
- data/navidad-2026.json: números premiados. Se crea vacío ("publicado": false) y NO se pisa si ya existe.
  El 22/12 se rellena con la lista oficial de Loterías y Apuestas del Estado (primero, segundo, tercero,
  cuartos, quintos y, si se consigue entera, pedrea con "pedrea_completa": true).
Importes por décimo: programa oficial de premios del dossier de Navidad 2026 de Loterías y Apuestas del Estado.
Uso: python3 scripts/pagina_comprobar_navidad.py
"""
import json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://lotopulse.com/"
ES, EN = "comprobar-loteria-navidad.html", "check-spanish-christmas-lottery-numbers.html"
FUENTE = "https://www.loteriasyapuestas.es/f/loterias/documentos/Loter%C3%ADa%20Nacional/Dossier%20de%20prensa/DOSSIER-NAVIDAD-2026.pdf"

PREMIOS = [  # clave, es, en, por décimo, cuántos números por serie (programa oficial 2026)
    ("El Gordo (primer premio)", "El Gordo (first prize)", 400000, "1"),
    ("Segundo premio", "Second prize", 125000, "1"),
    ("Tercer premio", "Third prize", 50000, "1"),
    ("Cuartos premios", "Fourth prizes", 20000, "2"),
    ("Quintos premios", "Fifth prizes", 6000, "8"),
    ("Aproximaciones al Gordo (anterior y posterior)", "Numbers next to El Gordo (±1)", 2000, "2"),
    ("Aproximaciones al segundo", "Numbers next to the second prize", 1250, "2"),
    ("Aproximaciones al tercero", "Numbers next to the third prize", 960, "2"),
    ("Pedrea (resto de bolas de premio)", "Pedrea (the other prize balls)", 100, "1.794|1,794"),
    ("Centenas del Gordo, segundo, tercero y cuartos (mismas 3 primeras cifras)", "Same hundred (first 3 digits) as 1st, 2nd, 3rd and 4th prizes", 100, "99 + 99 + 99 + 198"),
    ("Dos últimas cifras del Gordo, segundo y tercero", "Same last two digits as 1st, 2nd and 3rd prizes", 100, "999 + 999 + 999"),
    ("Reintegro (misma última cifra que el Gordo)", "Refund (same last digit as El Gordo)", 20, "9.999|9,999"),
]

T = {
    "es": dict(
        lang="es", url=ES, alt=EN, altlang="en", altname="English",
        title="Comprobar Lotería de Navidad 2026: ¿ha tocado mi décimo? | LotoPulse",
        h1="Comprobar la Lotería de Navidad 2026",
        desc="Guarda tus décimos y participaciones de la Lotería de Navidad 2026 y comprueba el 22 de diciembre si tienen premio: Gordo, segundo, tercero, cuartos, quintos, aproximaciones, centenas, terminaciones y reintegro, con lo que te queda tras Hacienda.",
        lead="Escribe tu número y cuánto juegas (20 € un décimo, o lo que diga tu participación). Guárdalo ahora y vuelve el martes 22 de diciembre: esta página te dice si tiene premio y cuánto te queda tras Hacienda. Tus números se guardan solo en tu móvil u ordenador, no se envían a ningún sitio.",
        lnum="Tu número (5 cifras)", limp="Cuánto juegas de ese número (€)",
        hint="Un décimo = 20 €. En una participación, pon lo que dice que juegas («juega 4 €»), no lo que pagaste.",
        add="Guardar y comprobar", mios="Mis números",
        ctah="¿Quieres los resultados y los números de cada día en tu correo?",
        ctap="Gratis: números del día de Primitiva, Euromillones, Bonoloto, Powerball y más, y correo diario. Premium (3 $ al mes, lista de espera abierta): hasta 25 combinaciones por sorteo, favoritos y descarga en CSV. Ahora no se paga nada.",
        cta1="Crear cuenta gratis", cta2="Ver Premium",
        tabh="Qué premios se comprueban (por décimo de 20 €)",
        th=("Premio", "Por décimo", "Números premiados por serie"),
        nota="Importes y número de premios: programa oficial del Sorteo Extraordinario de Navidad 2026 (dossier de Loterías y Apuestas del Estado, comprobado el 18/12/2026). Los premios se suman: por ejemplo, un número de la misma centena que el Gordo que acabe igual que él cobra la centena, las dos últimas cifras y el reintegro. Hacienda retiene el 20 % de lo que pase de 40.000 € por décimo. El resultado de esta página es orientativo: la única lista válida para cobrar es la oficial de Loterías y Apuestas del Estado.",
        comoh="Cómo comprobar tu décimo el 22 de diciembre",
        como=["El sorteo es el martes 22 de diciembre de 2026 por la mañana (la mesa se constituye a las 8:30) y dura unas cuatro horas.",
              "Guarda tus números en esta página antes del sorteo: ese día los comprobamos con la lista de premios.",
              "El décimo es al portador: quien lo tiene lo cobra. Hazle una foto por las dos caras y guárdalo bien.",
              "Los premios pequeños se cobran en administraciones de lotería; los grandes, en los bancos que indica Loterías.",
              "Desconfía de mensajes que te piden datos o dinero para «cobrar un premio»: Loterías nunca lo hace."],
        faq=[("¿Cuándo puedo comprobar mi décimo de Navidad 2026?", "El martes 22 de diciembre de 2026, a medida que salen los premios durante la mañana. Guarda tu número aquí antes y la página lo comprueba en cuanto tengamos los números premiados."),
             ("¿Qué premios comprueba esta página?", "Gordo, segundo, tercero, cuartos y quintos premios, aproximaciones, centenas, dos últimas cifras y reintegro. La pedrea (1.794 números de 100 € al décimo) solo si tenemos la lista completa; si no, te lo avisamos para que mires la lista oficial."),
             ("¿Dónde se guardan mis números?", "Solo en tu navegador, en este dispositivo. LotoPulse no los recibe ni los guarda."),
             ("¿Cuánto me queda si me toca?", "Hacienda retiene el 20 % de lo que pase de 40.000 € por décimo. Con el Gordo en un décimo cobras 400.000 € y te quedan 328.000 €. Los premios de hasta 40.000 € se cobran enteros."),
             ("¿Hay números con más suerte?", "No. Los 100.000 números tienen la misma probabilidad. Esta página solo comprueba; no predice nada.")],
        oth='Otras páginas: <a href="/loteria-de-navidad.html">Guía de la Lotería de Navidad</a> · <a href="/calculadora-loteria-navidad.html">Calculadora de lo que te queda</a> · <a href="/comprobar-primitiva-bonoloto-euromillones.html">¿He ganado? Otras loterías</a> · <a href="/?lang=es">Inicio</a>',
        avis="LotoPulse es información, no una predicción ni asesoramiento fiscal, y no vende lotería. La lotería es un juego de azar: ningún número ni método aumenta la probabilidad de ganar. Solo mayores de 18 años. Juega con responsabilidad.",
        legal='<a href="/privacidad.html?lang=es" style="color:inherit">Privacidad</a> · <a href="/terminos.html?lang=es" style="color:inherit">Términos</a> · +18 · ¿El juego es un problema? En EE. UU.: <a href="tel:18006973738" style="color:inherit">1-800-MY-RESET</a> (1-800-697-3738); en España: <a href="tel:900200225" style="color:inherit">900 200 225</a> (FEJAR). Gratis y confidencial.',
        nav=('/hoy.html?lang=es', 'Números de hoy'), crumb="Comprobar Lotería de Navidad", home="/?lang=es",
        cuenta="/cuenta.html?lang=es", prem="/premium.html?lang=es", sep=".",
    ),
    "en": dict(
        lang="en", url=EN, alt=ES, altlang="es", altname="Español",
        title="Spanish Christmas Lottery 2026 number checker (El Gordo) | LotoPulse",
        h1="Spanish Christmas Lottery 2026 number checker",
        desc="Save your Spanish Christmas Lottery (El Gordo de Navidad) 2026 numbers and check on December 22 if they won: first to fifth prizes, numbers next to the top prizes, same hundred, last two digits and refund, with what you keep after Spanish tax.",
        lead="Type your 5-digit number and how much you play on it (€20 for one décimo, or what your share says). Save it now and come back on Tuesday, December 22: this page tells you if it won and what you keep after Spanish tax. Your numbers stay on your phone or computer only; they are not sent anywhere.",
        lnum="Your number (5 digits)", limp="How much you play on that number (€)",
        hint="One décimo (tenth ticket) = €20. For a shared ticket, type the amount it says you play, not what you paid.",
        add="Save and check", mios="My numbers",
        ctah="Want results and daily numbers in your inbox?",
        ctap="Free: daily numbers for Powerball, Mega Millions, EuroMillions, La Primitiva and more, plus a daily email. Premium ($3 a month, waitlist open): up to 25 combinations per draw, favorites and CSV download. Nothing to pay now.",
        cta1="Create free account", cta2="See Premium",
        tabh="Prizes this page checks (per €20 décimo)",
        th=("Prize", "Per décimo", "Winning numbers per series"),
        nota="Amounts and number of prizes: official prize programme of the 2026 Christmas draw (Loterías y Apuestas del Estado press dossier, checked on 12/18/2026). Prizes add up: for example, a number in the same hundred as El Gordo that ends like it gets the hundred, the last-two-digits prize and the refund. Spain withholds 20% of anything above €40,000 per décimo. This page is a guide: the only list valid to claim a prize is the official one from Loterías y Apuestas del Estado.",
        comoh="How to check your ticket on December 22",
        como=["The draw is on Tuesday, December 22, 2026, in the morning in Spain (the draw board meets at 8:30 a.m. Madrid time, 2:30 a.m. New York time) and lasts about four hours.",
              "Save your numbers on this page before the draw: on the day we check them against the prize list.",
              "A décimo is a bearer ticket: whoever holds it can claim it. Take a photo of both sides and keep it safe.",
              "Small prizes are paid at lottery outlets in Spain; large ones at the banks named by Loterías.",
              "Be wary of messages asking for data or money to 'release a prize': Loterías never does that."],
        faq=[("When can I check my 2026 Spanish Christmas Lottery ticket?", "On Tuesday, December 22, 2026, as the prizes are drawn during the morning in Spain. Save your number here beforehand and the page checks it as soon as we have the winning numbers."),
             ("Which prizes does this page check?", "First, second, third, fourth and fifth prizes, the numbers next to the top three, same hundred, last two digits and the refund. The 'pedrea' (1,794 numbers paying €100 per décimo) only if we have the full list; if not, we tell you to check the official list."),
             ("Where are my numbers stored?", "Only in your browser, on this device. LotoPulse does not receive or keep them."),
             ("How much do I keep if I win?", "Spain withholds 20% of anything above €40,000 per décimo. El Gordo on one décimo pays €400,000 and you keep €328,000. Prizes up to €40,000 are paid in full."),
             ("Are some numbers luckier?", "No. All 100,000 numbers have the same probability. This page only checks; it predicts nothing.")],
        oth='More pages: <a href="/spanish-christmas-lottery.html">Spanish Christmas Lottery guide</a> · <a href="/spanish-christmas-lottery-prize-calculator.html">Prize calculator</a> · <a href="/lottery-number-checker.html">Lottery number checker</a> · <a href="/?lang=en">Home</a>',
        avis="LotoPulse is information, not a prediction or tax advice, and does not sell lottery tickets. The lottery is a game of chance: no number or method improves your odds. 18+ only. Play responsibly.",
        legal='<a href="/privacidad.html?lang=en" style="color:inherit">Privacy</a> · <a href="/terminos.html?lang=en" style="color:inherit">Terms</a> · 18+ · Gambling problem? In the US: <a href="tel:18006973738" style="color:inherit">1-800-MY-RESET</a> (1-800-697-3738); in Spain: <a href="tel:900200225" style="color:inherit">900 200 225</a> (FEJAR). Free and confidential.',
        nav=('/hoy.html?lang=en', "Today's numbers"), crumb="Spanish Christmas Lottery checker", home="/?lang=en",
        cuenta="/cuenta.html?lang=en", prem="/premium.html?lang=en", sep=",",
    ),
}


def euros(n, t):
    s = f"{n:,}".replace(",", t["sep"])
    return f"{s} €" if t["lang"] == "es" else f"€{s}"


def estilo():
    s = open(os.path.join(RAIZ, "calculadora-loteria-navidad.html"), encoding="utf-8").read()
    css = re.search(r"<style>(.*?)</style>", s, re.S).group(1)
    return css + (".nv-item{background:var(--bg);border-radius:12px;padding:12px 14px;margin-top:12px}"
                  ".nv-h{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.nv-h b{font-size:22px;letter-spacing:2px;color:var(--green)}"
                  ".nv-h button{margin-left:auto;background:none;border:1px solid #cfd9d3;border-radius:8px;padding:6px 10px;cursor:pointer;color:var(--mut);font-size:14px}"
                  ".nv-r{margin:8px 0 0;line-height:1.5}.nv-r ul{margin:4px 0;padding-left:20px}"
                  "#nv-add{margin-top:14px;padding:12px 20px;border:0;border-radius:10px;background:var(--green);color:#fff;font-weight:700;font-size:16px;cursor:pointer}"
                  ".err{color:#9a2b2b;font-weight:700;margin:8px 0 0}.estado{font-weight:700;margin:14px 0 0}")


def pagina(t):
    faq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}
    app = {"@type": "WebApplication", "name": t["h1"], "url": BASE + t["url"], "applicationCategory": "UtilitiesApplication",
           "operatingSystem": "Any", "inLanguage": t["lang"], "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "publisher": {"@type": "Organization", "name": "LotoPulse (Community16 LLC)", "url": BASE}}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "LotoPulse", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": t["crumb"], "item": BASE + t["url"]}]}
    ld = json.dumps({"@context": "https://schema.org", "@graph": [app, faq, crumbs]}, ensure_ascii=False)
    i = 1 if t["lang"] == "es" else 2
    filas = "".join(
        f'<tr><td>{p[0] if i == 1 else p[1]}</td><td class="r"><b>{euros(p[2], t)}</b></td><td class="r">{p[3].split("|")[0] if i == 1 or "|" not in p[3] else p[3].split("|")[1]}</td></tr>'
        for p in PREMIOS)
    faqh = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in t["faq"])
    como = "".join(f"<li>{x}</li>" for x in t["como"])
    preg = "Preguntas frecuentes" if i == 1 else "Frequently asked questions"
    fuente = "Fuente" if i == 1 else "Source"
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{BASE}{t['url']}">
<link rel="alternate" hreflang="es" href="{BASE}{ES}"><link rel="alternate" hreflang="en" href="{BASE}{EN}"><link rel="alternate" hreflang="x-default" href="{BASE}{EN}">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="LotoPulse"><meta property="og:title" content="{t['h1']}"><meta property="og:description" content="{t['desc']}"><meta property="og:url" content="{BASE}{t['url']}">
<meta property="og:image" content="{BASE}img/og-lotopulse.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}img/og-lotopulse.png">
<script type="application/ld+json">{ld}</script>
<script>try{{localStorage.setItem("lp_lang","{t['lang']}");localStorage.setItem("lotolab_lang","{t['lang']}")}}catch(e){{}}</script>
<style>{estilo()}</style>
</head><body>
<header><a class="lg" href="{t['home']}"><img src="/logo.svg" alt="LotoPulse" width="34" height="34"><span>LotoPulse</span></a><a class="nv" href="{t['nav'][0]}">{t['nav'][1]}</a><a class="nv" href="{t['prem']}">Premium</a><span class="sp"></span><a class="nv" href="/{t['alt']}" hreflang="{t['altlang']}">{t['altname']}</a></header>
<section class="hero"><h1>{t['h1']}</h1><p>{t['lead']}</p></section>
<main>
<div class="calc"><label for="nv-num">{t['lnum']}</label><input id="nv-num" type="text" inputmode="numeric" maxlength="5" autocomplete="off" placeholder="00000"><label for="nv-imp">{t['limp']}</label><input id="nv-imp" type="number" inputmode="decimal" min="0" step="0.5" value="20"><p class="hint">{t['hint']}</p><button type="button" id="nv-add">{t['add']}</button><p class="err" id="nv-err" aria-live="polite"></p>
<h2 style="margin-top:22px">{t['mios']}</h2><p class="estado" id="nv-estado" aria-live="polite"></p><div id="nv-lista" aria-live="polite"></div></div>
<section class="cta"><h2>{t['ctah']}</h2><p>{t['ctap']}</p><a href="{t['cuenta']}">{t['cta1']}</a><a class="g" href="{t['prem']}">{t['cta2']}</a></section>
<h2>{t['comoh']}</h2><ul class="p">{como}</ul>
<h2>{t['tabh']}</h2><div class="tw"><table><thead><tr><th>{t['th'][0]}</th><th>{t['th'][1]}</th><th>{t['th'][2]}</th></tr></thead><tbody>{filas}</tbody></table></div>
<p class="note" style="margin-top:10px;border:0;padding-top:0">{t['nota']} {fuente}: <a href="{FUENTE}" rel="nofollow noopener" target="_blank" style="color:inherit">Loterías y Apuestas del Estado · Dossier Navidad 2026 (PDF)</a>.</p>
<h2>{preg}</h2>{faqh}
<p class="oth">{t['oth']}</p>
<p class="note">{t['avis']}</p>
<p class="lp-legal" style="margin:18px 0 0;font-size:12.5px;line-height:1.6;color:#51605a">{t['legal']}</p>
</main>
<script src="/assets/comprobar-navidad.js" defer></script>
<script src="/chat.js" defer></script>
</body></html>
"""


def main():
    for t in T.values():
        open(os.path.join(RAIZ, t["url"]), "w", encoding="utf-8").write(pagina(t))
    dato = os.path.join(RAIZ, "data", "navidad-2026.json")
    if not os.path.exists(dato):
        json.dump({"publicado": False, "actualizado": "", "fuente": "Loterías y Apuestas del Estado (lista oficial)",
                   "primero": "", "segundo": "", "tercero": "", "cuartos": [], "quintos": [],
                   "pedrea": [], "pedrea_completa": False}, open(dato, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("OK:", ES, EN)


if __name__ == "__main__":
    main()
