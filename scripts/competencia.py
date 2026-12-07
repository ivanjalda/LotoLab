#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LotoPulse - motor de competencia (motor 5: mejora diaria con estudio de la competencia).
Solo libreria estandar. Cada dia:
  1) Lee 3 paginas reales de la competencia en EE. UU. (solo paginas publicas, una peticion cada una).
  2) Mide lo que se puede comprobar en su HTML: si muestra parejas, numeros atrasados, calientes/frios,
     probabilidad, preguntas frecuentes, datos para Google, idioma espanol, oferta de pago, aviso de azar.
  3) Mide lo mismo en nuestra pagina powerball-statistics.html (generada por scripts/seo.py).
  4) Guarda data/competencia.json con las diferencias ("huecos") y la mejora del dia en orden de prioridad.
Nunca copia texto ni disenos: solo compara funciones. Si una pagina no responde, lo anota y sigue.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loteria_engine import DATA_DIR, BASE_DIR  # noqa: E402

COMPETIDORES = [
    {"nombre": "Powerball.net", "url": "https://www.powerball.net/statistics"},
    {"nombre": "Lottery.co.uk (Powerball)", "url": "https://www.lottery.co.uk/powerball/statistics"},
    {"nombre": "LotteryUSA", "url": "https://www.lotteryusa.com/powerball/"},
]

FUNCIONES = {
    "parejas": r"(common pairs|most common pair|parejas|pares m)",
    "atrasados": r"(overdue|atrasad)",
    "calientes_frios": r"(hot (and|&) cold|hot numbers|cold numbers|n[uú]meros calientes)",
    "probabilidad_exacta": r"(1 in 292|odds of (winning|hitting)|probabilidad)",
    "preguntas_frecuentes": r"(faq|frequently asked|preguntas frecuentes)",
    "datos_google_faq": r"\"@type\"\s*:\s*\"FAQPage\"",
    "datos_google": r"application/ld\+json",
    "version_espanol": r"(hreflang=.es|/es/)",
    "oferta_de_pago": r"(premium|subscribe|subscription|pricing|suscri)",
    "aviso_de_azar": r"(chance|random|azar|no guarantee|gambl)",
    "ultimos_20": r"(last 20|ultimos 20|últimos 20)",
}

HUECO_TEXTO = {
    "parejas": "Mostrar las parejas de numeros mas repetidas",
    "atrasados": "Mostrar los numeros mas atrasados",
    "calientes_frios": "Mostrar numeros calientes y frios",
    "probabilidad_exacta": "Explicar la probabilidad exacta del bote",
    "preguntas_frecuentes": "Anadir preguntas frecuentes",
    "datos_google_faq": "Anadir datos estructurados de preguntas (FAQPage)",
    "datos_google": "Anadir datos estructurados para Google",
    "version_espanol": "Ofrecer version en espanol enlazada (hreflang)",
    "oferta_de_pago": "Ofrecer un plan de pago claro",
    "aviso_de_azar": "Incluir aviso de azar",
    "ultimos_20": "Mostrar los ultimos 20 sorteos",
}
# Funciones que nos importan mas (orden de prioridad para la mejora del dia)
PRIORIDAD = ["parejas", "ultimos_20", "calientes_frios", "atrasados", "preguntas_frecuentes", "datos_google_faq",
             "probabilidad_exacta", "version_espanol", "oferta_de_pago", "datos_google"]


def medir(html):
    low = html.lower()
    return {k: bool(re.search(rx, low, re.I)) for k, rx in FUNCIONES.items()}


def leer(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; LotoPulseBot/1.0; +https://lotopulse.com)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.status, r.read(600000).decode("utf-8", "replace")


def main():
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with open(os.path.join(BASE_DIR, "powerball-statistics.html"), encoding="utf-8") as f:
        nuestro = medir(f.read())
    comp = []
    for c in COMPETIDORES:
        try:
            st, html = leer(c["url"])
            comp.append({"nombre": c["nombre"], "url": c["url"], "estado": st, "funciones": medir(html)})
        except Exception as e:
            comp.append({"nombre": c["nombre"], "url": c["url"], "estado": "no accesible: %s" % str(e)[:80], "funciones": {}})
    ok = [c for c in comp if c["funciones"]]
    huecos = []
    for k in PRIORIDAD:
        quien = [c["nombre"] for c in ok if c["funciones"].get(k)]
        if quien and not nuestro.get(k):
            huecos.append({"funcion": k, "accion": HUECO_TEXTO[k], "la_tienen": quien})
    ventajas = [k for k in FUNCIONES if nuestro.get(k) and ok and not any(c["funciones"].get(k) for c in ok)]
    res = {"fecha": hoy, "competidores_leidos": len(ok), "nuestro": nuestro, "competidores": comp,
           "huecos": huecos, "ventajas_nuestras": ventajas,
           "mejora_del_dia": huecos[0] if huecos else None,
           "nota": "Compara funciones medibles en el HTML publico; no copia textos ni disenos. Tarda en reflejarse lo que cambia en seo.py."}
    ruta = os.path.join(DATA_DIR, "competencia.json")
    hist = []
    try:
        with open(ruta, encoding="utf-8") as f:
            hist = json.load(f).get("historial", [])
    except Exception:
        pass
    hist.append({"fecha": hoy, "leidos": len(ok), "huecos": [h["funcion"] for h in huecos]})
    res["historial"] = hist[-60:]
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print("Competencia: %d leidos, %d huecos" % (len(ok), len(huecos)))


if __name__ == "__main__":
    main()
