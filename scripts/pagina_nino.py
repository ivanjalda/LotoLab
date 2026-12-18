#!/usr/bin/env python3
"""Genera las guias de la Loteria del Nino (6/1/2027) en espanol y en ingles.

  loteria-del-nino.html          (ES)
  spanish-el-nino-lottery.html   (EN, publico de EE. UU.)

Importes: programa oficial de premios del primer trimestre 2027 de Loterias y
Apuestas del Estado (Sorteo Extraordinario de "El Nino", 6 de enero de 2027),
comprobado el 18/12/2026. 55 series de 100.000 billetes, decimo 20 EUR,
37.922 premios por serie. El diseno se copia de loteria-de-navidad.html.

Uso:  python3 scripts/pagina_nino.py
"""
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = ("https://www.loteriasyapuestas.es/f/loterias/documentos/Loter%C3%ADa%20Nacional/"
          "programas%20de%20premios/PROGRAMAS_PREMIOS_PRIMER_TRIMESTRE_2027_SABADOS.pdf")
COMPROBADO = "2026-12-18"
EXENTO, RETENCION = 40000, 0.20

# (clave, importe por decimo, numeros premiados de cada 100.000)
PREMIOS = [
    ("p1", 200000, 1), ("p2", 75000, 1), ("p3", 25000, 1),
    ("c4", 350, 20), ("c3", 100, 1400), ("c2", 40, 5000),
    ("a1", 1000, 2), ("a2", 500, 2), ("a3", 310, 2),
    ("cen", 100, 297), ("t3", 100, 198), ("t2", 100, 999),
    ("rei", 20, 29999),
]
assert sum(n for _, _, n in PREMIOS) == 37922


def neto(x):
    return x if x <= EXENTO else round(x - (x - EXENTO) * RETENCION)


def euros(x, lang):
    s = f"{x:,}"
    return (s.replace(",", ".") + " €") if lang == "es" else ("€" + s)


def prob(n, lang):
    if n == 29999:
        return "≈ 3 entre 10" if lang == "es" else "≈ 3 in 10"
    r = round(100000 / n)
    if lang == "es":
        return f"1 entre {r:,}".replace(",", ".")
    return f"1 in {r:,}"


def cnt(n, lang):
    s = f"{n:,}"
    return s.replace(",", ".") if lang == "es" else s


T = {
    "es": {
        "file": "loteria-del-nino.html", "other": "spanish-el-nino-lottery.html", "other_lang": "en",
        "other_label": "English", "lang_switch_hreflang": "en",
        "title": "Lotería del Niño 2027: premios y cuánto queda | LotoPulse",
        "desc": "Guía de la Lotería del Niño 2027 (6 de enero): premios oficiales por décimo, probabilidades y cuánto te queda tras Hacienda.",
        "h1": "Lotería del Niño 2027: premios, probabilidades y cuánto te queda",
        "lead": "El sorteo es el miércoles 6 de enero de 2027. Aquí tienes lo que paga cada décimo de 20 €, la probabilidad real de cada premio y lo que te queda después de Hacienda. Sin trucos: todos los números del 00000 al 99999 tienen la misma probabilidad.",
        "nav_today": "Números de hoy", "home": "/?lang=es", "q": "?lang=es",
        "cards": [("Fecha del sorteo", "6 ene 2027"), ("Precio del décimo", "20 €"),
                  ("Primer premio por décimo", "200.000 €"), ("Premios por cada 100.000 números", "37.922")],
        "cta_h": "Recibe los números de hoy gratis en tu correo",
        "cta_p": "Gratis: números del día de Primitiva, Euromillones, Bonoloto, Powerball y más, y correo diario. Premium (3 $ al mes, lista de espera abierta): hasta 25 combinaciones por sorteo, favoritos y descarga en CSV. Ahora no se paga nada.",
        "cta_a": "Crear cuenta gratis", "cta_b": "Ver Premium",
        "h_tab": "Premios por décimo y probabilidad de cada uno",
        "th": ["Premio", "Por décimo (20 €)", "Lo que te queda", "Números premiados", "Probabilidad con 1 décimo"],
        "names": {
            "p1": "Primer premio", "p2": "Segundo premio", "p3": "Tercer premio",
            "c4": "Extracciones de 4 cifras (terminación)", "c3": "Extracciones de 3 cifras (terminación)",
            "c2": "Extracciones de 2 cifras (terminación)",
            "a1": "Aproximaciones al primero (número anterior y posterior)", "a2": "Aproximaciones al segundo",
            "a3": "Aproximaciones al tercero", "cen": "Centenas del primero, segundo y tercero",
            "t3": "Tres últimas cifras del primero y del segundo", "t2": "Dos últimas cifras del primero",
            "rei": "Reintegros (última cifra del primero y de 2 extracciones especiales)",
        },
        "src": "Importes por décimo: programa oficial de premios del primer trimestre de 2027 (<a href=\"{f}\" rel=\"nofollow noopener\" target=\"_blank\" style=\"color:inherit\">Loterías y Apuestas del Estado</a>, comprobado el 18/12/2026): 55 series de 100.000 billetes y 37.922 premios por serie. «Lo que te queda» lo calcula LotoPulse: los primeros 40.000 € de cada décimo no pagan impuesto y del resto se retiene el 20 %. Probabilidades: números premiados entre los 100.000 posibles.",
        "h_net": "¿Cuánto me queda si me toca?",
        "net": "<p class=\"lead2\">Loterías te retiene el impuesto al pagarte: 20 % de lo que pase de 40.000 € por décimo. Si te toca el primer premio con un décimo, cobras 200.000 € y te quedan 168.000 €; con el segundo, 75.000 € y te quedan 68.000 €. El tercer premio (25.000 €) y todos los demás se cobran enteros.</p><p class=\"lead2\">Si compartes un décimo, cobrad todos juntos y con vuestros DNI: si lo cobra una sola persona y luego reparte, puede aparecer el impuesto de donaciones de tu comunidad. País Vasco y Navarra tienen su propia Hacienda: consúltala antes de cobrar.</p>",
        "h_cmp": "El Niño frente a la Navidad",
        "cmp_th": ["", "El Niño (6 ene 2027)", "Navidad (22 dic 2026)"],
        "cmp": [("Precio del décimo", "20 €", "20 €"), ("Primer premio por décimo", "200.000 €", "400.000 €"),
                ("Lo que te queda del primer premio", "168.000 €", "328.000 €"),
                ("Reintegros", "3 cifras", "1 cifra"),
                ("Premios por cada 100.000 números", "37.922", "≈ 15.000")],
        "cmp_note": "En El Niño toca algo a más números, pero los premios son más pequeños. Ninguno de los dos sorteos se puede predecir.",
        "nav_link": "<a href=\"/loteria-de-navidad.html\">Guía de la Lotería de Navidad 2026 →</a>",
        "h_check": "Cómo comprobar tu décimo el 6 de enero",
        "check": ["Loterías y Apuestas del Estado publica la lista oficial de premios en su web y en su app durante el sorteo.",
                  "Guarda bien el décimo: es al portador, quien lo tiene lo cobra. Hazle una foto por las dos caras.",
                  "Los premios pequeños se cobran en administraciones de lotería; los grandes, en los bancos que indica Loterías.",
                  "Desconfía de mensajes que te piden datos o dinero para «cobrar un premio»: Loterías nunca lo hace."],
        "official": "Comprobar en la web oficial →",
        "h_faq": "Preguntas frecuentes",
        "faq": [
            ("¿Cuándo es la Lotería del Niño 2027?", "El miércoles 6 de enero de 2027, día de Reyes, como cada año."),
            ("¿Cuánto cuesta un décimo del Niño?", "Un décimo cuesta 20 €. Un billete entero son 10 décimos, 200 €. Este año hay 55 series de 100.000 billetes."),
            ("¿Cuánto me queda si me toca el primer premio?", "Con un décimo cobras 200.000 € y Loterías retiene el 20 % de lo que pasa de 40.000 €: te quedan 168.000 €."),
            ("¿Por qué se dice que en El Niño toca más?", "Porque reparte 37.922 premios por cada 100.000 números (en Navidad, unos 15.000) y tiene 3 reintegros en vez de 1. A cambio, los premios son más pequeños: el primero es la mitad que el Gordo de Navidad."),
            ("¿Hay números con más suerte o terminaciones que salen más?", "No. Cada número tiene exactamente la misma probabilidad cada año, salga lo que salga en años anteriores. Ninguna estadística ni combinación puede predecir este sorteo."),
            ("¿LotoPulse vende décimos?", "No. LotoPulse no vende lotería ni cobra premios: solo da información. Los décimos se compran en administraciones oficiales o en la web de Loterías y Apuestas del Estado."),
        ],
        "oth": "Otras páginas: <a href=\"/?lang=es\">Inicio</a> · <a href=\"/hoy.html?lang=es\">Números de hoy</a> · <a href=\"/loteria-de-navidad.html\">Lotería de Navidad</a> · <a href=\"/comprobar-loteria-navidad.html\">Comprobar décimos de Navidad</a> · <a href=\"/estadisticas-el-gordo.html\">El Gordo de la Primitiva</a>",
        "note": "LotoPulse es información, no una predicción. La lotería es un juego de azar: ningún número ni método aumenta la probabilidad de ganar. Solo mayores de 18 años. Juega con responsabilidad y solo lo que te puedas permitir perder. Importes del programa oficial de premios de Loterías y Apuestas del Estado; para cobrar vale solo su lista oficial.",
        "legal": "<a href=\"/privacidad.html?lang=es\" style=\"color:inherit\">Privacidad</a> · <a href=\"/terminos.html?lang=es\" style=\"color:inherit\">Términos</a> · +18 · ¿El juego es un problema? En EE. UU.: <a href=\"tel:18006973738\" style=\"color:inherit\">1-800-MY-RESET</a> (1-800-697-3738); en España: <a href=\"tel:900200225\" style=\"color:inherit\">900 200 225</a> (FEJAR). Gratis y confidencial.",
        "cd": {"cd_pre": "Faltan", "cd_days": "días", "cd_one": "Falta 1 día", "cd_today": "¡Es hoy! Sorteo del Niño, 6 de enero.",
               "cd_past": "El sorteo del Niño 2027 ya se celebró: comprueba tu décimo en la web oficial."},
        "crumb": "Lotería del Niño",
    },
    "en": {
        "file": "spanish-el-nino-lottery.html", "other": "loteria-del-nino.html", "other_lang": "es",
        "other_label": "Español", "lang_switch_hreflang": "es",
        "title": "Spanish El Niño Lottery 2027: prizes and odds | LotoPulse",
        "desc": "Guide to Spain's El Niño Lottery on January 6, 2027: official prizes per €20 tenth, real odds and what you keep after tax.",
        "h1": "Spanish El Niño Lottery 2027: prizes, odds and what you keep",
        "lead": "The draw is on Wednesday, January 6, 2027. Here is what each €20 tenth pays, the real odds of every prize and what you keep after Spanish tax. No tricks: every number from 00000 to 99999 has exactly the same chance.",
        "nav_today": "Today&#x27;s numbers", "home": "/?lang=en", "q": "?lang=en",
        "cards": [("Draw date", "Jan 6, 2027"), ("Price of a tenth", "€20"),
                  ("First prize per tenth", "€200,000"), ("Prizes per 100,000 numbers", "37,922")],
        "cta_h": "Get today&#x27;s numbers free in your inbox",
        "cta_p": "Free: numbers of the day for Powerball, Mega Millions, Euromillions and more, plus a daily email. Premium ($3 a month, waitlist open): up to 25 combinations per draw, favorites and CSV download. Nothing is charged now.",
        "cta_a": "Create a free account", "cta_b": "See Premium",
        "h_tab": "Prizes per tenth and the odds of each",
        "th": ["Prize", "Per tenth (€20)", "What you keep", "Winning numbers", "Odds with 1 tenth"],
        "names": {
            "p1": "First prize", "p2": "Second prize", "p3": "Third prize",
            "c4": "4-digit draws (matching ending)", "c3": "3-digit draws (matching ending)",
            "c2": "2-digit draws (matching ending)",
            "a1": "Next to the first (number before and after)", "a2": "Next to the second",
            "a3": "Next to the third", "cen": "Same hundred as the first, second and third",
            "t3": "Same last three digits as the first and second", "t2": "Same last two digits as the first",
            "rei": "Refunds (last digit of the first prize and of 2 special draws)",
        },
        "src": "Amounts per tenth: official prize programme for the first quarter of 2027 (<a href=\"{f}\" rel=\"nofollow noopener\" target=\"_blank\" style=\"color:inherit\">Loterías y Apuestas del Estado</a>, checked on 12/18/2026): 55 series of 100,000 tickets and 37,922 prizes per series. “What you keep” is calculated by LotoPulse: the first €40,000 of each tenth is tax-free and 20% of the rest is withheld. Odds: winning numbers out of the 100,000 possible.",
        "h_net": "How much do I keep if I win?",
        "net": "<p class=\"lead2\">The Spanish lottery withholds the tax when it pays you: 20% of the part above €40,000 per tenth. If the first prize lands on your tenth, it pays €200,000 and you keep €168,000; the second pays €75,000 and you keep €68,000. The third prize (€25,000) and every other prize are paid in full.</p><p class=\"lead2\">If you live outside Spain, your own country may also tax the prize: ask a tax adviser before you collect. Sharing a ticket? Collect it together with everyone’s ID.</p>",
        "h_cmp": "El Niño vs. the Christmas Lottery",
        "cmp_th": ["", "El Niño (Jan 6, 2027)", "Christmas (Dec 22, 2026)"],
        "cmp": [("Price of a tenth", "€20", "€20"), ("First prize per tenth", "€200,000", "€400,000"),
                ("You keep from the first prize", "€168,000", "€328,000"),
                ("Refunds", "3 digits", "1 digit"),
                ("Prizes per 100,000 numbers", "37,922", "≈ 15,000")],
        "cmp_note": "More numbers win something in El Niño, but the prizes are smaller. Neither draw can be predicted.",
        "nav_link": "<a href=\"/spanish-christmas-lottery.html\">Spanish Christmas Lottery 2026 guide →</a>",
        "h_check": "How to check your ticket on January 6",
        "check": ["Loterías y Apuestas del Estado, the official Spanish operator, publishes the official list of prizes on its website and app during the draw.",
                  "Keep the ticket safe: it is a bearer document, whoever holds it can collect it. Take a photo of both sides.",
                  "Small prizes are paid at lottery outlets in Spain; large ones at the banks named by the official operator.",
                  "Be wary of messages asking for your details or money to “release a prize”: the official lottery never does that."],
        "official": "Check on the official website →",
        "h_faq": "Frequently asked questions",
        "faq": [
            ("When is the El Niño Lottery 2027?", "On Wednesday, January 6, 2027 (Epiphany, Three Kings' Day), as every year."),
            ("How much is an El Niño tenth?", "A tenth (décimo) costs €20. A whole ticket is 10 tenths, €200. This year there are 55 series of 100,000 tickets."),
            ("How much do I keep if I win the first prize?", "With one tenth you win €200,000 and 20% of the part above €40,000 is withheld: you keep €168,000."),
            ("Why do people say El Niño wins more often?", "It pays 37,922 prizes per 100,000 numbers (about 15,000 at Christmas) and has 3 refund digits instead of 1. In exchange, prizes are smaller: the first prize is half of the Christmas El Gordo."),
            ("Are some numbers or endings luckier?", "No. Every number has exactly the same chance every year, whatever came out before. No statistic or combination can predict this draw."),
            ("Does LotoPulse sell tickets?", "No. LotoPulse does not sell lottery tickets or pay prizes: it only provides information. Tickets are sold at official outlets in Spain or on the Loterías y Apuestas del Estado website."),
        ],
        "oth": "More pages: <a href=\"/?lang=en\">Home</a> · <a href=\"/hoy.html?lang=en\">Today&#x27;s numbers</a> · <a href=\"/spanish-christmas-lottery.html\">Spanish Christmas Lottery</a> · <a href=\"/check-spanish-christmas-lottery-numbers.html\">Check Christmas tickets</a> · <a href=\"/powerball-statistics.html\">Powerball</a>",
        "note": "LotoPulse is information, not a prediction. Lottery is a game of chance: no number or method increases the probability of winning. 18+ only. Play responsibly and only what you can afford to lose. Amounts from the official prize programme of Loterías y Apuestas del Estado; only its official list is valid to claim a prize.",
        "legal": "<a href=\"/privacidad.html?lang=en\" style=\"color:inherit\">Privacy</a> · <a href=\"/terminos.html?lang=en\" style=\"color:inherit\">Terms</a> · 18+ · Gambling problem? In the US: <a href=\"tel:18006973738\" style=\"color:inherit\">1-800-MY-RESET</a> (1-800-697-3738); in Spain: <a href=\"tel:900200225\" style=\"color:inherit\">900 200 225</a> (FEJAR). Free and confidential.",
        "cd": {"cd_pre": "", "cd_days": "days to go", "cd_one": "1 day to go", "cd_today": "It is today! El Niño draw, January 6.",
               "cd_past": "The 2027 El Niño draw has been held: check your ticket on the official website."},
        "crumb": "El Niño Lottery",
    },
}


def estilo():
    s = open(os.path.join(RAIZ, "loteria-de-navidad.html"), encoding="utf-8").read()
    return re.search(r"<style>.*?</style>", s, re.S).group(0)


def pagina(lang, css):
    t = T[lang]
    url = "https://lotopulse.com/" + t["file"]
    es_url, en_url = ("https://lotopulse.com/loteria-del-nino.html", "https://lotopulse.com/spanish-el-nino-lottery.html")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
        {"@type": "Article", "headline": t["h1"], "description": t["desc"], "inLanguage": lang, "url": url,
         "dateModified": COMPROBADO, "image": "https://lotopulse.com/img/og-lotopulse.png",
         "publisher": {"@type": "Organization", "name": "LotoPulse", "url": "https://lotopulse.com/",
                       "parentOrganization": {"@type": "Organization", "name": "Community16 LLC"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "LotoPulse", "item": "https://lotopulse.com/"},
            {"@type": "ListItem", "position": 2, "name": t["crumb"], "item": url}]}]}
    rows = "".join(
        f"<tr><td>{t['names'][k]}</td><td class=\"r\"><b>{euros(v, lang)}</b></td><td class=\"r\">{euros(neto(v), lang)}</td>"
        f"<td class=\"r\">{cnt(n, lang)}</td><td class=\"r\">{prob(n, lang)}</td></tr>" for k, v, n in PREMIOS)
    cards = "".join(f"<div class=\"card\"><small>{a}</small><b>{b}</b></div>" for a, b in t["cards"])
    cmp_rows = "".join(f"<tr><td>{a}</td><td class=\"r\"><b>{b}</b></td><td class=\"r\">{c}</td></tr>" for a, b, c in t["cmp"])
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in t["faq"])
    cta = (f"<section class=\"cta\"{{st}}><h2>{t['cta_h']}</h2><p>{t['cta_p']}</p>"
           f"<a href=\"/cuenta.html{t['q']}\">{t['cta_a']}</a><a class=\"g\" href=\"/premium.html{t['q']}\">{t['cta_b']}</a></section>")
    check = "".join(f"<li>{x}</li>" for x in t["check"])
    og_t = t["h1"]
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t['title']}</title>
<meta name="description" content="{t['desc']}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="es" href="{es_url}"><link rel="alternate" hreflang="en" href="{en_url}"><link rel="alternate" hreflang="x-default" href="{en_url}">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<meta property="og:type" content="article"><meta property="og:site_name" content="LotoPulse"><meta property="og:title" content="{og_t}"><meta property="og:description" content="{t['desc']}"><meta property="og:url" content="{url}">
<meta property="og:image" content="https://lotopulse.com/img/og-lotopulse.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://lotopulse.com/img/og-lotopulse.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script>/* Idioma: esta pagina es solo en {lang}; se recuerda para la cuenta, Premium y el asistente */try{{localStorage.setItem("lp_lang","{lang}");localStorage.setItem("lotolab_lang","{lang}")}}catch(e){{}}</script>
{css}
</head><body>
<header><a class="lg" href="{t['home']}"><img src="/logo.svg" alt="LotoPulse" width="34" height="34"><span>LotoPulse</span></a><a class="nv" href="/hoy.html{t['q']}">{t['nav_today']}</a><a class="nv" href="/premium.html{t['q']}">Premium</a><span class="sp"></span><a class="nv" href="/{t['other']}" hreflang="{t['other_lang']}">{t['other_label']}</a></header>
<section class="hero"><h1>{t['h1']}</h1><p>{t['lead']}</p><p class="cd" id="cd"></p></section>
<main>
<div class="cards">{cards}</div>
{cta.replace('{st}', ' style="margin-top:0"')}
<h2>{t['h_tab']}</h2>
<div class="tw"><table><thead><tr>{''.join(f'<th>{h}</th>' for h in t['th'])}</tr></thead><tbody>{rows}</tbody></table></div>
<p class="note" style="margin-top:10px;border:0;padding-top:0">{t['src'].format(f=FUENTE)}</p>
<h2>{t['h_net']}</h2>{t['net']}
<h2>{t['h_cmp']}</h2>
<div class="tw"><table><thead><tr>{''.join(f'<th>{h}</th>' for h in t['cmp_th'])}</tr></thead><tbody>{cmp_rows}</tbody></table></div>
<p class="lead2">{t['cmp_note']} {t['nav_link']}</p>
<h2>{t['h_check']}</h2><ul class="p">{check}</ul>
<p><a href="https://www.loteriasyapuestas.es/" target="_blank" rel="noopener" style="color:var(--green);font-weight:700">{t['official']}</a></p>
<h2>{t['h_faq']}</h2>{faq}
{cta.replace('{st}', '')}
<p class="oth">{t['oth']}</p>
<p class="note">{t['note']}</p>
<p class="lp-legal" style="margin:18px 0 0;font-size:12.5px;line-height:1.6;color:#51605a">{t['legal']}</p>
</main>
<script>(function(){{var t={json.dumps(t['cd'], ensure_ascii=False)},el=document.getElementById("cd");if(!el)return;try{{var m=new Intl.DateTimeFormat("en-CA",{{timeZone:"Europe/Madrid",year:"numeric",month:"2-digit",day:"2-digit"}}).format(new Date()).split("-");var today=Date.UTC(+m[0],+m[1]-1,+m[2]),d=Math.round((Date.UTC(2027,0,6)-today)/864e5);el.textContent=d>1?(t.cd_pre?t.cd_pre+" "+d+" "+t.cd_days:d+" "+t.cd_days):d===1?t.cd_one:d===0?t.cd_today:t.cd_past;}}catch(e){{}}}})();</script>
<script src="/chat.js" defer></script>
</body></html>
"""


def main():
    css = estilo()
    for lang in ("es", "en"):
        ruta = os.path.join(RAIZ, T[lang]["file"])
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(pagina(lang, css))
        print("escrita", T[lang]["file"])


if __name__ == "__main__":
    main()
