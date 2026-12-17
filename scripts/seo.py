#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LotoPulse - paginas de busqueda (SEO) en ingles y espanol para loterias de EE. UU. y de Espana
(Euromillones, La Primitiva, Bonoloto, El Gordo, EuroDreams y Lototurf desde data/es_*.json).
Solo libreria estandar de Python. Se ejecuta cada dia despues de scripts/mejora.py.

Genera, a partir de data/us_*.json y data/botes.json (datos reales):
  powerball-statistics.html / estadisticas-powerball.html
  mega-millions-statistics.html / estadisticas-mega-millions.html
  millionaire-for-life-statistics.html / estadisticas-millionaire-for-life.html
Cada pagina: numeros mas frecuentes, mas atrasados, probabilidad real calculada, ultimos sorteos,
preguntas frecuentes (con datos para Google), hreflang, canonical y enlace a Premium.
Nunca dice que ninguna combinacion aumente la probabilidad de ganar. Aviso +18 siempre.
Tambien actualiza sitemap.xml y avisa a Bing con IndexNow (gratis).
"""
import json
import os
import sys
import urllib.request
from math import comb
from datetime import datetime, timedelta, timezone
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loteria_engine import DATA_DIR, BASE_DIR, LOTTERIES  # noqa: E402

# Dias de sorteo (0 = lunes). EE. UU.: los de loteria_engine.py. Espana: calendario oficial de SELAE.
DIAS_SORTEO = {c["id"]: c["draw_days"] for c in LOTTERIES if c.get("draw_days")}
DIAS_SORTEO.update({"es_euromillones": [1, 4], "es_primitiva": [0, 3, 5], "es_eurodreams": [0, 3], "es_elgordo": [6]})


def proximo_sorteo(lot_id, hoy=None):
    """Fecha (AAAA-MM-DD) del proximo sorteo segun su calendario semanal; hoy cuenta (los sorteos son por la noche)."""
    dias = DIAS_SORTEO.get(lot_id)
    if not dias:
        return None
    hoy = hoy or datetime.now(timezone.utc).date()
    for i in range(8):
        f = hoy + timedelta(days=i)
        if f.weekday() in dias:
            return f.isoformat()
    return None


def es_fecha_pasada(v, hoy=None):
    hoy = (hoy or datetime.now(timezone.utc).date()).isoformat()
    return bool(v) and len(str(v)) == 10 and str(v)[4] == "-" and str(v) < hoy

SITE = "https://lotopulse.com"
KEY = "0d7e907381486bf174dead38ece66acf"

LOT = [
    {"id": "us_powerball", "en": "powerball-statistics.html", "es": "estadisticas-powerball.html", "name": "Powerball"},
    {"id": "us_megamillions", "en": "mega-millions-statistics.html", "es": "estadisticas-mega-millions.html", "name": "Mega Millions"},
    {"id": "us_millionaire", "en": "millionaire-for-life-statistics.html", "es": "estadisticas-millionaire-for-life.html", "name": "Millionaire for Life"},
]

# Loterias de Espana (data/es_*.json). "g" = indice del grupo que elige el jugador para la 1a categoria
# (None si la 1a categoria es solo acertar los numeros principales). Probabilidades calculadas con combinatoria.
LOT_ES = [
    {"id": "es_euromillones", "en": "euromillions-statistics.html", "es": "estadisticas-euromillones.html", "name": "Euromillones", "name_en": "EuroMillions", "g": 0},
    {"id": "es_primitiva", "en": "la-primitiva-statistics.html", "es": "estadisticas-primitiva.html", "name": "La Primitiva", "name_en": "La Primitiva", "g": None,
     "nota": {"es": " Acertar además el reintegro (categoría especial): 1 entre 139.838.160.", "en": " Also matching the refund number (special category): 1 in 139,838,160."}},
    {"id": "es_bonoloto", "en": "bonoloto-statistics.html", "es": "estadisticas-bonoloto.html", "name": "Bonoloto", "name_en": "Bonoloto", "g": None,
     "cuando": {"es": "De lunes a sábado", "en": "Monday to Saturday"}},
    {"id": "es_elgordo", "en": "el-gordo-statistics.html", "es": "estadisticas-el-gordo.html", "name": "El Gordo de la Primitiva", "name_en": "El Gordo de la Primitiva", "g": 0},
    {"id": "es_eurodreams", "en": "eurodreams-statistics.html", "es": "estadisticas-eurodreams.html", "name": "EuroDreams", "name_en": "EuroDreams", "g": 0},
    {"id": "es_lototurf", "en": "lototurf-statistics.html", "es": "estadisticas-lototurf.html", "name": "Lototurf", "name_en": "Lototurf", "g": 0},
]

ODDS_ES = {
    "en": "To win first prize you must match %(mc)s main numbers (from 1 to %(mm)s)%(extra)s. That is 1 in %(o)s. Every combination has exactly the same chance.",
    "es": "Para ganar la primera categoría hay que acertar %(mc)s números principales (del 1 al %(mm)s)%(extra)s. Es 1 entre %(o)s. Todas las combinaciones tienen exactamente la misma probabilidad.",
}
SRC_ES = {
    "en": "%s (unofficial copy of the results of Loterías y Apuestas del Estado; always check them on the official website)",
    "es": "%s (copia no oficial de los resultados de Loterías y Apuestas del Estado; compruébalos siempre en la web oficial)",
}


def normalizar_es(lot, d, lang):
    """Convierte data/es_*.json al formato de las loterias de EE. UU. que usa pagina()."""
    r = d["rules"]
    gi = lot["g"] if lot["g"] is not None else 0
    g = d["groups"][gi]
    picks = g.get("picks") or len(g.get("idx") or [0])
    tam = g["hi"] - g["lo"] + 1
    odds = comb(r["main_max"], r["main_count"]) * (comb(tam, picks) if lot["g"] is not None else 1)
    if lot["g"] is None:
        extra = ""
    elif lang == "es":
        extra = " y %s %s (del %s al %s)" % ("las " + str(picks) if picks > 1 else "el", g["es"].lower() if picks > 1 else g["es"], g["lo"], g["hi"])
    else:
        extra = " and %s %s (from %s to %s)" % ("the " + str(picks) if picks > 1 else "the", g["en"].lower() if picks > 1 else g["en"], g["lo"], g["hi"])
    idx = (r.get("groups") or [{}] * (gi + 1))[gi].get("idx") or [0]
    n = dict(d)
    n["rules"] = dict(r, bonus_max=tam, bonus_name=g[lang], main_from=r.get("era_from"))
    n["bonus"] = g["stats"]
    n["draws_used_main"] = d.get("draws_used") or d.get("total_draws")
    n["last_draws"] = [{"date": x["date"], "main": x["main"], "bonus": [x["extras"][i] for i in idx if i < len(x["extras"])]} for x in d["last_draws"]]
    n["source"] = {"name": SRC_ES[lang] % d["source"]["name"]}
    n["proximo"] = d.get("next_draw") or lot.get("cuando", {}).get(lang) or "—"
    texto = ODDS_ES[lang] % {"mc": r["main_count"], "mm": r["main_max"], "extra": extra, "o": "%(o)s"}
    texto += lot.get("nota", {}).get(lang, "")
    return n, odds, texto

TX = {
    "en": {
        "title": "%(n)s Statistics: Hot and Overdue Numbers",
        "desc": "%(n)s statistics from %(k)s real draws: frequent and overdue numbers, exact odds (1 in %(o)s). Updated %(d)s.",
        "h1": "%(n)s statistics: most common and overdue numbers",
        "lead": "Real data from %(k)s official draws (%(a)s to %(b)s). Updated %(d)s. These numbers describe the past: every draw is independent.",
        "c1": "Draws analyzed", "c2": "Odds of the jackpot", "c3": "Last draw", "c4": "Next jackpot (estimate)",
        "h_hot": "Most frequent main numbers", "h_over": "Most overdue main numbers", "h_bonus": "Most frequent %(bn)s numbers",
        "th_n": "Number", "th_c": "Times drawn", "th_p": "% of draws", "th_e": "Expected %", "th_d": "Draws since last seen", "th_m": "Longest gap",
        "h_last": "Latest results", "h_pat": "Patterns in past draws",
        "h_pairs": "Most common pairs of main numbers", "th_pair": "Pair", "th_times": "Times together", "h_recent": "Last 20 draws: hot and cold numbers", "recent_hot": "Appeared most", "recent_cold": "Did not appear in the last 20 draws",
        "pat1": "Most common odd/even split of the main numbers: %(oe)s odd (%(oep)s%% of draws).",
        "pat2": "Most common low/high split: %(lh)s low (%(lhp)s%% of draws).",
        "pat3": "The sum of the main numbers fell between %(p10)s and %(p90)s in 80%% of draws (average %(mean)s).",
        "h_odds": "What are the odds of winning %(n)s?",
        "odds_p": "To win the jackpot you must match %(mc)s main numbers (from 1 to %(mm)s) and the %(bn)s (from 1 to %(bm)s). That is %(mc)s-from-%(mm)s combinations times %(bm)s = 1 in %(o)s. Every combination has exactly the same chance.",
        "h_faq": "Frequently asked questions",
        "q1": "What are the most common %(n)s numbers?", "a1": "In %(k)s analyzed draws, the most frequent main numbers are %(top)s. A number being drawn more often in the past does not make it more likely in the next draw.",
        "q2": "What does an overdue number mean?", "a2": "It is a number that has not appeared for many draws. Overdue numbers are not “due”: each draw is independent and every number keeps the same chance.",
        "q3": "Can statistics help me win %(n)s?", "a3": "No. Lottery is pure chance and no combination increases the probability of winning. Statistics only describe what happened, and can help you avoid very common choices if you want to share a prize less often.",
        "q4": "What are the odds of winning the %(n)s jackpot?", "a4": "1 in %(o)s, calculated from the game rules.",
        "cta_t": "Get the daily numbers and every combination",
        "cta_p": "Free: numbers of the day and a daily email. Premium ($3/month, waitlist open): up to 25 combinations per draw, favorites and CSV download. No payment now.",
        "cta1": "Create a free account", "cta2": "See Premium",
        "other": "Other lotteries", "lang": "Español", "home": "Home",
        "disc": "LotoPulse is statistical information, not a prediction. Lottery is a game of chance: no combination increases the probability of winning. 18+ only. Play responsibly. Source: %(src)s.",
    },
    "es": {
        "title": "Estadísticas de %(n)s: atrasados",
        "desc": "Estadísticas de %(n)s con %(k)s sorteos reales: números frecuentes y atrasados, probabilidad exacta (1 entre %(o)s). Actualizado %(d)s.",
        "h1": "Estadísticas de %(n)s: números más repetidos y más atrasados",
        "lead": "Datos reales de %(k)s sorteos oficiales (de %(a)s a %(b)s). Actualizado %(d)s. Estas cifras describen el pasado: cada sorteo es independiente.",
        "c1": "Sorteos analizados", "c2": "Probabilidad del bote", "c3": "Último sorteo", "c4": "Próximo bote (estimado)",
        "h_hot": "Números principales más repetidos", "h_over": "Números principales más atrasados", "h_bonus": "Números de %(bn)s más repetidos",
        "th_n": "Número", "th_c": "Veces", "th_p": "% de sorteos", "th_e": "% esperado", "th_d": "Sorteos sin salir", "th_m": "Mayor racha sin salir",
        "h_last": "Últimos resultados", "h_pat": "Patrones en los sorteos pasados",
        "h_pairs": "Parejas de números principales más repetidas", "th_pair": "Pareja", "th_times": "Veces juntos", "h_recent": "Últimos 20 sorteos: números calientes y fríos", "recent_hot": "Los que más salieron", "recent_cold": "No salieron en los últimos 20 sorteos",
        "pat1": "Reparto par/impar más habitual de los números principales: %(oe)s impares (%(oep)s %% de los sorteos).",
        "pat2": "Reparto bajos/altos más habitual: %(lh)s bajos (%(lhp)s %% de los sorteos).",
        "pat3": "La suma de los números principales estuvo entre %(p10)s y %(p90)s en el 80 %% de los sorteos (media %(mean)s).",
        "h_odds": "¿Qué probabilidad hay de ganar %(n)s?",
        "odds_p": "Para ganar el bote hay que acertar %(mc)s números principales (del 1 al %(mm)s) y el %(bn)s (del 1 al %(bm)s). Son las combinaciones de %(mc)s entre %(mm)s por %(bm)s = 1 entre %(o)s. Todas las combinaciones tienen exactamente la misma probabilidad.",
        "h_faq": "Preguntas frecuentes",
        "q1": "¿Cuáles son los números más repetidos de %(n)s?", "a1": "En %(k)s sorteos analizados, los números principales más frecuentes son %(top)s. Que un número haya salido más en el pasado no lo hace más probable en el próximo sorteo.",
        "q2": "¿Qué es un número atrasado?", "a2": "Es un número que lleva muchos sorteos sin salir. No «le toca»: cada sorteo es independiente y todos los números mantienen la misma probabilidad.",
        "q3": "¿Ayuda la estadística a ganar %(n)s?", "a3": "No. La lotería es azar puro y ninguna combinación aumenta la probabilidad de ganar. La estadística solo describe lo que pasó.",
        "q4": "¿Qué probabilidad hay de ganar el bote de %(n)s?", "a4": "1 entre %(o)s, calculada con las reglas del juego.",
        "cta_t": "Recibe los números diarios y todas las combinaciones",
        "cta_p": "Gratis: números del día y correo diario. Premium (3 $ al mes, lista de espera abierta): hasta 25 combinaciones por sorteo, favoritos y descarga en CSV. Ahora no se paga nada.",
        "cta1": "Crear cuenta gratis", "cta2": "Ver Premium",
        "other": "Otras loterías", "lang": "English", "home": "Inicio",
        "disc": "LotoPulse es información estadística, no una predicción. La lotería es un juego de azar: ninguna combinación aumenta la probabilidad de ganar. Solo mayores de 18 años. Juega con responsabilidad. Fuente: %(src)s.",
    },
}


LEGAL = {"en": '<p class="lp-legal" style="margin:18px 0 0;font-size:12.5px;line-height:1.6;color:#51605a"><a href="/privacidad.html?lang=en" style="color:inherit">Privacy</a> · <a href="/terminos.html?lang=en" style="color:inherit">Terms</a> · 18+ · Gambling problem? Call or text <a href="tel:18006973738" style="color:inherit">1-800-MY-RESET</a> (1-800-697-3738), free and confidential, 24/7.</p>', "es": '<p class="lp-legal" style="margin:18px 0 0;font-size:12.5px;line-height:1.6;color:#51605a"><a href="/privacidad.html?lang=es" style="color:inherit">Privacidad</a> · <a href="/terminos.html?lang=es" style="color:inherit">Términos</a> · +18 · ¿El juego es un problema? En EE. UU.: <a href="tel:18006973738" style="color:inherit">1-800-MY-RESET</a> (1-800-697-3738); en España: <a href="tel:900200225" style="color:inherit">900 200 225</a> (FEJAR). Gratis y confidencial.</p>'}

LANG = "en"


def fmt(n):
    x = "{:,}".format(int(n))
    return x.replace(",", ".") if LANG == "es" else x


def cargar(fn):
    with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
        return json.load(f)


CHK_ES = {"es_primitiva": "primitiva", "es_bonoloto": "bonoloto", "es_euromillones": "euromillones",
          "es_elgordo": "elgordo", "es_eurodreams": "eurodreams", "es_lototurf": "lototurf"}


def comprobador(lid, lang):
    """Enlace al comprobador de boletos de cada loteria: EE. UU. y las 6 de Espana (Primitiva, Bonoloto, Euromillones, El Gordo, EuroDreams, Lototurf)."""
    if lid in CHK_ES:
        return '<a href="/comprobar-primitiva-bonoloto-euromillones.html?g=%s&amp;lang=%s">%s</a>' % (
            CHK_ES[lid], lang, "Check your ticket" if lang == "en" else "Comprobar mi boleto")
    if lid.startswith("us_"):
        return '<a href="/lottery-number-checker.html?lang=%s">%s</a>' % (lang, "Check your ticket" if lang == "en" else "Comprobar mi boleto")
    return ""


def pagina(lot, d, botes, lang, grupo=None, odds=None, odds_p=None):
    global LANG
    LANG = lang
    t = TX[lang]
    grupo = grupo or LOT
    r = d["rules"]
    mc, mm, bm = r["main_count"], r["main_max"], r["bonus_max"]
    odds = odds or comb(mm, mc) * bm
    nombre = lot.get("name_en", lot["name"]) if lang == "en" else lot["name"]
    nums = d["main"]["numbers"]
    exp = d["main"]["expected_pct_draws"]
    hot = sorted(nums, key=lambda x: (-x["count"], x["n"]))[:10]
    over = sorted(nums, key=lambda x: (-x["delay"], x["n"]))[:10]
    bhot = sorted(d["bonus"]["numbers"], key=lambda x: (-x["count"], x["n"]))[:5]
    oe = max(d["odd_even"], key=lambda x: x["draws"])
    lh = max(d["low_high"], key=lambda x: x["draws"])
    s = d["sum"]
    k = d["draws_used_main"]
    fecha = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    v = {
        "n": nombre, "d": fecha, "k": fmt(k), "o": fmt(odds), "a": d["first_draw"], "b": d["last_draw"],
        "mc": mc, "mm": mm, "bm": bm, "bn": r["bonus_name"], "oe": oe["odd"], "oep": oe["pct"], "lh": lh["low"],
        "lhp": lh["pct"], "p10": s["p10"], "p90": s["p90"], "mean": s["mean"],
        "top": ", ".join(str(x["n"]) for x in hot[:5]), "src": d["source"]["name"],
    }
    tt = lambda key: t[key] % v  # noqa: E731

    def tabla(rows, cols):
        h = "".join("<th>%s</th>" % escape(c[0]) for c in cols)
        b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c[1](x) for c in cols) for x in rows)
        return '<div class="tw"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b)

    bola = lambda n, g=False: '<span class="b%s">%s</span>' % (" g" if g else "", n)  # noqa: E731
    bolas = lambda v: "".join(bola(x, True) for x in v) if isinstance(v, list) else bola(v, True)  # noqa: E731
    t_hot = tabla(hot, [(t["th_n"], lambda x: bola(x["n"])), (t["th_c"], lambda x: str(x["count"])),
                        (t["th_p"], lambda x: "%s %%" % x["pct_draws"]), (t["th_e"], lambda x: "%s %%" % exp)])
    t_over = tabla(over, [(t["th_n"], lambda x: bola(x["n"])), (t["th_d"], lambda x: str(x["delay"])),
                          (t["th_m"], lambda x: str(x["max_delay"]))])
    t_bonus = tabla(bhot, [(t["th_n"], lambda x: bola(x["n"], True)), (t["th_c"], lambda x: str(x["count"])),
                           (t["th_p"], lambda x: "%s %%" % x["pct_draws"])])
    desde = r.get("main_from") or "0000-00-00"
    usados = [x for x in d.get("draws", []) if x[0] >= desde]
    pares = {}
    for _f, main, _b in usados:
        m = sorted(main)
        for i in range(len(m)):
            for j in range(i + 1, len(m)):
                pares[(m[i], m[j])] = pares.get((m[i], m[j]), 0) + 1
    top_pares = sorted(pares.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    rec = {}
    for _f, main, _b in usados[-20:]:
        for n in main:
            rec[n] = rec.get(n, 0) + 1
    rec_hot = sorted(rec.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    rec_cold = [n for n in range(1, mm + 1) if n not in rec]
    t_pairs = tabla(top_pares, [(t["th_pair"], lambda x: bola(x[0][0]) + bola(x[0][1])), (t["th_times"], lambda x: str(x[1]))])
    t_recent = tabla(rec_hot, [(t["th_n"], lambda x: bola(x[0])), (t["th_c"], lambda x: str(x[1]))])
    cold_html = "".join(bola(n) for n in rec_cold) or "—"
    ult = d["last_draws"][:10]
    t_last = tabla(ult, [("Date" if lang == "en" else "Fecha", lambda x: x["date"]),
                         ("Numbers" if lang == "en" else "Números", lambda x: "".join(bola(n) for n in x["main"]) + bolas(x["bonus"]))])
    nb = (botes.get("lotteries", {}).get(lot["id"]) or {}).get("next") or {}
    jack = ("$" + fmt(nb["jackpot"]) if lot["id"].startswith("us_") else fmt(nb["jackpot"]) + " €") if nb.get("jackpot") else "—"
    c4_sorteo = False
    if jack != "—" and es_fecha_pasada(nb.get("date")):
        jack = "—"  # bote de un sorteo que ya paso: no se ensena como si fuera el proximo
    if jack == "—" and proximo_sorteo(lot["id"]):
        jack, c4_sorteo = proximo_sorteo(lot["id"]), True
    ult0 = ult[0]
    faq = [(tt("q1"), tt("a1")), (tt("q2"), tt("a2")), (tt("q3"), tt("a3")), (tt("q4"), tt("a4"))]
    c2, c4 = t["c2"], t["c4"]
    if c4_sorteo:
        c4 = "Next draw" if lang == "en" else "Próximo sorteo"
    if d.get("proximo") and not (c4_sorteo and es_fecha_pasada(d["proximo"])):  # Espana: fecha del proximo sorteo
        c4, jack = ("Next draw" if lang == "en" else "Próximo sorteo"), d["proximo"]
    if odds_p:  # Espana: se habla de primera categoria (en La Primitiva el bote va a la categoria especial)
        c2 = "First prize odds" if lang == "en" else "Probabilidad de 1.ª categoría"
        faq[3] = (("What are the odds of winning first prize in %s?" if lang == "en" else "¿Qué probabilidad hay de ganar la primera categoría de %s?") % nombre,
                  escape(odds_p % {"o": fmt(odds)}))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "LotoPulse", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": nombre, "item": "%s/%s" % (SITE, lot[lang])}]},
    ]}
    otros = " · ".join('<a href="/%s">%s</a>' % (o[lang], o.get("name_en", o["name"]) if lang == "en" else o["name"]) for o in grupo if o["id"] != lot["id"])
    other_lang = "es" if lang == "en" else "en"
    url = "%s/%s" % (SITE, lot[lang])
    return """<!DOCTYPE html>
<html lang="%(lang)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s | LotoPulse</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="%(url)s">
<link rel="alternate" hreflang="en" href="%(site)s/%(pen)s"><link rel="alternate" hreflang="es" href="%(site)s/%(pes)s"><link rel="alternate" hreflang="x-default" href="%(site)s/%(pen)s">
<link rel="icon" href="/logo.svg" type="image/svg+xml">
<meta property="og:type" content="article"><meta property="og:site_name" content="LotoPulse"><meta property="og:title" content="%(title)s"><meta property="og:description" content="%(desc)s"><meta property="og:url" content="%(url)s">
<meta property="og:image" content="%(site)s/img/og-lotopulse.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="%(site)s/img/og-lotopulse.png">
<script type="application/ld+json">%(ld)s</script>
<script>/* Idioma: esta pagina es solo en %(lang)s; se recuerda para la cuenta, Premium y el asistente */try{localStorage.setItem("lp_lang","%(lang)s");localStorage.setItem("lotolab_lang","%(lang)s")}catch(e){}</script>
<style>:root{--green:#177a43;--gold:#c99a1b;--bg:#f5f7f6;--ink:#17231c;--mut:#5c6b62}*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{display:flex;align-items:center;gap:14px;padding:14px 24px;background:#fff;border-bottom:1px solid #e3e9e5;flex-wrap:wrap}
header a.lg{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--ink);font-weight:700;font-size:20px}header img{width:34px;height:34px;border-radius:9px}
header .sp{flex:1}header a.nv{color:var(--green);font-weight:700;text-decoration:none}
.hero{background:var(--green);color:#fff;padding:40px 24px}.hero h1{margin:0 0 10px;font-size:32px}.hero p{margin:0;max-width:900px;font-size:17px;line-height:1.5;opacity:.95}
main{width:100%%;padding:26px 24px 48px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-bottom:24px}
.card{background:#fff;border:1px solid #e3e9e5;border-radius:14px;padding:18px}.card small{color:var(--mut);display:block;margin-bottom:6px}.card b{font-size:22px;color:var(--green)}
h2{margin:28px 0 12px;font-size:23px}.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:22px}
.tw{overflow-x:auto;background:#fff;border:1px solid #e3e9e5;border-radius:12px}table{border-collapse:collapse;width:100%%}th,td{padding:9px 12px;text-align:left;border-bottom:1px solid #eef2ef;font-size:14px}th{background:#f0f4f1;color:var(--mut)}
.b{display:inline-block;min-width:30px;height:30px;line-height:30px;border-radius:15px;background:var(--green);color:#fff;font-weight:700;text-align:center;margin:1px 2px;font-size:13px;padding:0 4px}.b.g{background:var(--gold)}
ul.p{padding-left:20px;line-height:1.7}
.cta{margin-top:30px;background:#fff;border:2px solid var(--gold);border-radius:14px;padding:24px}.cta h2{margin-top:0}.cta a{display:inline-block;margin:8px 10px 0 0;padding:12px 20px;border-radius:10px;background:var(--green);color:#fff;font-weight:700;text-decoration:none}.cta a.g{background:var(--gold)}
details{background:#fff;border:1px solid #e3e9e5;border-radius:10px;padding:12px 16px;margin-bottom:8px}summary{cursor:pointer;font-weight:700}details p{margin:8px 0 0;color:var(--mut);line-height:1.5}
.oth{margin-top:22px;font-size:15px}.oth a{color:var(--green);font-weight:700}.note{margin-top:24px;font-size:13px;color:var(--mut);line-height:1.5;border-top:1px solid #dde4e0;padding-top:14px}</style>
</head><body>
<header><a class="lg" href="/?lang=%(lang)s"><img src="/logo.svg" alt="LotoPulse" width="34" height="34"><span>LotoPulse</span></a><a class="nv" href="/hoy.html?lang=%(lang)s">%(hoy)s</a><a class="nv" href="/premium.html?lang=%(lang)s">Premium</a><span class="sp"></span><a class="nv" href="/%(pother)s" hreflang="%(ol)s">%(langname)s</a></header>
<section class="hero"><h1>%(h1)s</h1><p>%(lead)s</p></section>
<main>
<div class="cards"><div class="card"><small>%(c1)s</small><b>%(k)s</b></div><div class="card"><small>%(c2)s</small><b>1 / %(o)s</b></div><div class="card"><small>%(c3)s</small><b>%(lastd)s</b> %(lastn)s</div><div class="card"><small>%(c4)s</small><b>%(jack)s</b></div></div>
<div class="cols"><section><h2>%(h_hot)s</h2>%(t_hot)s</section><section><h2>%(h_over)s</h2>%(t_over)s</section></div>
<div class="cols"><section><h2>%(h_bonus)s</h2>%(t_bonus)s</section><section><h2>%(h_last)s</h2>%(t_last)s</section></div>
<div class="cols"><section><h2>%(h_pairs)s</h2>%(t_pairs)s</section><section><h2>%(h_recent)s</h2><p><b>%(recent_hot)s</b></p>%(t_recent)s<p><b>%(recent_cold)s</b></p><p>%(cold_html)s</p></section></div>
<h2>%(h_pat)s</h2><ul class="p"><li>%(pat1)s</li><li>%(pat2)s</li><li>%(pat3)s</li></ul>
<h2>%(h_odds)s</h2><p>%(odds_p)s</p>
<h2>%(h_faq)s</h2>%(faq)s
<section class="cta"><h2>%(cta_t)s</h2><p>%(cta_p)s</p><a href="/cuenta.html?lang=%(lang)s">%(cta1)s</a><a class="g" href="/premium.html?lang=%(lang)s">%(cta2)s</a>%(chk)s</section>
<p class="oth">%(other)s: %(otros)s</p>
<p class="note">%(disc)s</p>
%(legal)s
</main>
<script src="/chat.js" defer></script>
</body></html>
""" % {
        "lang": lang, "title": escape(tt("title")), "desc": escape(tt("desc")), "url": url, "site": SITE,
        "pen": lot["en"], "pes": lot["es"], "pother": lot[other_lang], "ol": other_lang, "langname": t["lang"],
        "ld": json.dumps(ld, ensure_ascii=False), "hoy": "Today's numbers" if lang == "en" else "Números de hoy",
        "h1": escape(tt("h1")), "lead": escape(tt("lead")), "c1": t["c1"], "c2": c2, "c3": t["c3"], "c4": c4,
        "k": fmt(k), "o": fmt(odds), "lastd": ult0["date"], "lastn": "".join(bola(n) for n in ult0["main"]) + bolas(ult0["bonus"]),
        "jack": jack, "h_hot": tt("h_hot"), "h_over": tt("h_over"), "h_bonus": tt("h_bonus"), "h_last": t["h_last"],
        "t_pairs": t_pairs, "t_recent": t_recent, "cold_html": cold_html, "h_pairs": t["h_pairs"], "h_recent": t["h_recent"], "recent_hot": t["recent_hot"], "recent_cold": t["recent_cold"], "t_hot": t_hot, "t_over": t_over, "t_bonus": t_bonus, "t_last": t_last, "h_pat": t["h_pat"],
        "pat1": tt("pat1"), "pat2": tt("pat2"), "pat3": tt("pat3"), "h_odds": tt("h_odds"), "odds_p": escape((odds_p % {"o": fmt(odds)}) if odds_p else tt("odds_p")),
        "h_faq": t["h_faq"], "faq": "".join("<details><summary>%s</summary><p>%s</p></details>" % (escape(q), escape(a)) for q, a in faq),
        "chk": comprobador(lot["id"], lang),
        "cta_t": t["cta_t"], "cta_p": t["cta_p"], "cta1": t["cta1"], "cta2": t["cta2"], "other": t["other"],
        "otros": otros, "disc": escape(tt("disc")), "legal": LEGAL[lang],
    }, [lot[lang]]


def sitemap(rutas):
    ruta = os.path.join(BASE_DIR, "sitemap.xml")
    with open(ruta, encoding="utf-8") as f:
        s = f.read()
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for r in rutas:
        loc = "<loc>%s/%s</loc>" % (SITE, r)
        if loc in s:
            i = s.index(loc)
            j = s.index("</url>", i)
            seg = s[i:j]
            import re
            nuevo = re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % hoy, seg)
            s = s[:i] + nuevo + s[j:]
        else:
            s = s.replace("</urlset>", " <url>%s<lastmod>%s</lastmod></url>\n</urlset>" % (loc, hoy))
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(s)


def indexnow(rutas):
    try:
        body = json.dumps({"host": "lotopulse.com", "key": KEY, "keyLocation": "%s/%s.txt" % (SITE, KEY),
                           "urlList": ["%s/%s" % (SITE, r) for r in rutas]}).encode()
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            print("IndexNow:", resp.status)
    except Exception as e:  # nunca rompe el flujo diario
        print("IndexNow no disponible:", e)


def main():
    botes = cargar("botes.json")
    rutas = []
    for lot in LOT:
        try:
            d = cargar(lot["id"] + ".json")
        except Exception as e:
            print("Sin datos para", lot["id"], e)
            continue
        for lang in ("en", "es"):
            html, r = pagina(lot, d, botes, lang)
            with open(os.path.join(BASE_DIR, lot[lang]), "w", encoding="utf-8") as f:
                f.write(html)
            rutas += r
    for lot in LOT_ES:
        try:
            d = cargar(lot["id"] + ".json")
        except Exception as e:
            print("Sin datos para", lot["id"], e)
            continue
        for lang in ("en", "es"):
            try:
                n, odds, odds_p = normalizar_es(lot, d, lang)
                html, r = pagina(lot, n, botes, lang, LOT_ES, odds, odds_p)
            except Exception as e:  # una loteria con datos raros no rompe las demas
                print("No se pudo generar", lot["id"], lang, e)
                continue
            with open(os.path.join(BASE_DIR, lot[lang]), "w", encoding="utf-8") as f:
                f.write(html)
            rutas += r
    if rutas:
        sitemap(rutas)
        indexnow(rutas)
    print("Paginas SEO:", len(rutas))


if __name__ == "__main__":
    main()
