#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LotoPulse - pagina "Numeros de hoy" + aviso a buscadores. Solo libreria estandar de Python.

Uso:  python scripts/hoy.py   (se ejecuta justo despues de scripts/mejora.py)

  - hoy.html   -> pagina publica con los numeros del dia (contenido nuevo cada dia para Google y Bing).
  - sitemap.xml -> incluye hoy.html.
  - IndexNow   -> avisa a Bing y otros buscadores de que hay contenido nuevo (gratis).
Solo datos reales. Nunca dice que una combinacion aumente la probabilidad de ganar.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loteria_engine import DATA_DIR, BASE_DIR  # noqa: E402

SITE = "https://lotopulse.com"
INDEXNOW_KEY = "0d7e907381486bf174dead38ece66acf"
AVISO = {"es": "Información estadística, no una predicción. Ninguna combinación aumenta la probabilidad de ganar. +18.",
         "en": "Statistical information, not a prediction. No combination increases the probability of winning. 18+."}


def pagina_hoy(res):
    """Pagina publica con los numeros del dia. Solo datos reales; con aviso de honestidad."""
    def tarjetas(lang):
        t = []
        for s in res["sorteos"]:
            bolas = "".join('<span class="b">%s</span>' % n for n in s["numeros"])
            if s["extra"]:
                bolas += '<span class="b g">%s</span>' % s["extra"]
            pie = ("Sorteo %s · basado en %d sorteos" if lang == "es" else "Draw %s · based on %d draws") % (
                s["sorteo"], s["basado_en"])
            t.append('<div class="card"><h2>%s</h2><p class="n">%s</p><p class="s">%s</p></div>' % (
                s["nombre"], bolas, pie))
        return "".join(t) or "<p>-</p>"
    tit = {"es": "Números de hoy", "en": "Today's numbers"}
    sub = {"es": "Los más repetidos y mejor puntuados en nuestro análisis histórico",
           "en": "The most repeated and best-scored in our historical analysis"}
    ir = {"es": "Ver todas las estadísticas", "en": "See all statistics"}
    desc = "%s - LotoPulse. %s." % (res["fecha_es"], sub["es"])
    return """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t_es)s %(f_es)s | LotoPulse</title><meta name="description" content="%(desc)s">
<link rel="canonical" href="%(site)s/hoy.html"><link rel="icon" href="/logo.svg" type="image/svg+xml">
<style>*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#f6f8f7;color:#1c2b24}
header{background:#177a43;color:#fff;padding:18px 24px;display:flex;align-items:center;gap:12px;justify-content:space-between}
header a{color:#fff;text-decoration:none;font-weight:bold;font-size:22px;display:flex;align-items:center;gap:10px}header img{width:36px;height:36px}
.l button{background:#fff;color:#177a43;border:0;padding:6px 12px;border-radius:6px;font-weight:bold;cursor:pointer;margin-left:6px}
main{width:100%%;padding:28px 24px}h1{color:#177a43;margin:0 0 6px}.sub{margin:0 0 22px;color:#44554d}
.g2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px}
.card{background:#fff;border-left:6px solid #c99a1b;border-radius:8px;padding:18px 20px;box-shadow:0 1px 4px rgba(0,0,0,.08)}
.card h2{margin:0 0 12px;color:#177a43;font-size:20px}.n{margin:0 0 8px}
.b{display:inline-block;width:42px;height:42px;line-height:42px;border-radius:21px;background:#177a43;color:#fff;font-weight:bold;text-align:center;margin:0 6px 6px 0}.b.g{background:#c99a1b}
.s{margin:0;font-size:13px;color:#5a6b63}.btn{display:inline-block;margin-top:24px;background:#177a43;color:#fff;padding:14px 24px;border-radius:8px;text-decoration:none;font-weight:bold}
.av{margin-top:28px;font-size:13px;color:#5a6b63;border-top:1px solid #dde4e0;padding-top:14px}</style></head><body>
<header><a href="/"><img src="/logo.svg" alt="LotoPulse">LotoPulse</a><div class="l"><button onclick="L('es')">ES</button><button onclick="L('en')">EN</button></div></header>
<main><div lang="es" id="es"><h1>%(t_es)s</h1><p class="sub">%(f_es)s · %(s_es)s</p><div class="g2">%(c_es)s</div><a class="btn" href="/">%(i_es)s</a>
<p class="av">%(a_es)s</p></div>
<div lang="en" id="en" style="display:none"><h1>%(t_en)s</h1><p class="sub">%(f_en)s · %(s_en)s</p><div class="g2">%(c_en)s</div><a class="btn" href="/">%(i_en)s</a>
<p class="av">%(a_en)s</p></div></main>
<script>function L(l){document.getElementById('es').style.display=l=='es'?'':'none';document.getElementById('en').style.display=l=='en'?'':'none';document.documentElement.lang=l}
if((navigator.language||'').slice(0,2)!='es'){L('en')}</script></body></html>""" % {
        "t_es": tit["es"], "t_en": tit["en"], "f_es": res["fecha_es"], "f_en": res["fecha_en"],
        "s_es": sub["es"], "s_en": sub["en"], "c_es": tarjetas("es"), "c_en": tarjetas("en"),
        "i_es": ir["es"], "i_en": ir["en"], "a_es": AVISO["es"], "a_en": AVISO["en"],
        "desc": desc, "site": SITE}


def escribir_hoy(res):
    if not res["ok"]:
        return False
    html = pagina_hoy(res)
    ruta = os.path.join(BASE_DIR, "hoy.html")
    try:
        with open(ruta, encoding="utf-8") as f:
            if f.read() == html:
                return True
    except Exception:  # noqa: BLE001
        pass
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(html)
    return True


def asegurar_sitemap_hoy():
    ruta = os.path.join(BASE_DIR, "sitemap.xml")
    try:
        with open(ruta, encoding="utf-8") as f:
            xml = f.read()
    except Exception:  # noqa: BLE001
        return
    if SITE + "/hoy.html" not in xml and "</urlset>" in xml:
        xml = xml.replace("</urlset>", "  <url><loc>%s/hoy.html</loc><lastmod>%s</lastmod></url>\n</urlset>" % (SITE, datetime.now(timezone.utc).strftime("%Y-%m-%d")))
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(xml)


def indexnow():
    """Avisa a Bing y otros buscadores (IndexNow, gratis) de que hay contenido nuevo."""
    clave = INDEXNOW_KEY
    if not os.path.exists(os.path.join(BASE_DIR, clave + ".txt")):
        print("IndexNow: falta el archivo de clave; no se avisa.")
        return
    cuerpo = json.dumps({"host": "lotopulse.com", "key": clave, "keyLocation": "%s/%s.txt" % (SITE, clave),
                         "urlList": [SITE + "/", SITE + "/hoy.html"]}).encode("utf-8")
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=cuerpo, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        with urllib.request.urlopen(req, timeout=20) as r:
            print("IndexNow avisado (codigo %s)." % r.status)
    except Exception as e:  # noqa: BLE001
        print("IndexNow no disponible hoy:", e, file=sys.stderr)


def main():
    try:
        with open(os.path.join(DATA_DIR, "resumen_diario.json"), encoding="utf-8") as f:
            res = json.load(f)
    except Exception as e:  # noqa: BLE001
        print("Sin resumen diario:", e, file=sys.stderr)
        return 0
    if not escribir_hoy(res):
        print("AVISO: no hay numeros reales hoy; no se actualiza hoy.html.", file=sys.stderr)
        return 0
    asegurar_sitemap_hoy()
    indexnow()
    print("Pagina de hoy lista.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
