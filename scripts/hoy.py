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
    nombres = ", ".join(x["nombre"] for x in res["sorteos"][:2]) or "Powerball, Mega Millions"
    desc = ("Números de hoy (%s) para %s: los más repetidos y mejor puntuados en sorteos reales. "
            "Gratis, sin tarjeta. +18." % (res["fecha_es"], nombres))
    desc_en = ("Today's numbers (%s) for %s: the most repeated and best-scored in real past draws. "
               "Free, no card. 18+." % (res["fecha_en"], nombres))
    cta = {"es": ("¿Los quieres cada día sin entrar a buscarlos?", "Recibe gratis los números del día, sin tarjeta.",
                  "Crear cuenta gratis", "Ver Premium: todas las combinaciones"),
           "en": ("Want these every day without looking them up?", "Get the daily numbers free, no card needed.",
                  "Create a free account", "See Premium: every combination")}

    def caja(lang):
        c = cta[lang]
        return ('<div class="cta"><h2>%s</h2><p>%s</p><a class="btn" href="/cuenta.html">%s</a> '
                '<a class="btn o" href="/premium.html">%s</a></div>' % c)
    ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": "%s %s" % (tit["en"], res["fecha_en"]),
                     "url": SITE + "/hoy.html", "inLanguage": ["es", "en"], "description": desc_en,
                     "isPartOf": {"@type": "WebSite", "name": "LotoPulse", "url": SITE + "/"},
                     "publisher": {"@type": "Organization", "name": "LotoPulse", "url": SITE + "/", "logo": SITE + "/logo.svg"}},
                    ensure_ascii=False).replace("%", "%%")
    return """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t_es)s %(f_es)s | LotoPulse</title><meta name="description" content="%(desc)s">
<link rel="canonical" href="%(site)s/hoy.html"><link rel="alternate" hreflang="es" href="%(site)s/hoy.html?lang=es"><link rel="alternate" hreflang="en" href="%(site)s/hoy.html?lang=en"><link rel="alternate" hreflang="x-default" href="%(site)s/hoy.html"><script>/* Idioma: ?lang=en|es manda y se recuerda en todas las paginas */(function(){try{var S=Storage.prototype,o=S.setItem;S.setItem=function(k,v){o.call(this,k,v);if(k==="lp_lang")o.call(this,"lotolab_lang",v);else if(k==="lotolab_lang")o.call(this,"lp_lang",v)};var q=(location.search.match(/[?&]lang=(es|en)(&|$)/)||[])[1];if(q){localStorage.setItem("lp_lang",q);document.documentElement.lang=q;var c=document.querySelector('link[rel="canonical"]');if(c)c.href=c.href.split("?")[0]+"?lang="+q}else{var a=localStorage.getItem("lp_lang"),b=localStorage.getItem("lotolab_lang");if(a&&!b)o.call(localStorage,"lotolab_lang",a);else if(b&&!a)o.call(localStorage,"lp_lang",b)}}catch(e){}})()</script><link rel="icon" href="/logo.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="LotoPulse"><meta property="og:url" content="%(site)s/hoy.html">
<meta property="og:title" content="%(t_es)s %(f_es)s | LotoPulse"><meta property="og:description" content="%(desc)s">
<meta property="og:locale" content="es_ES"><meta property="og:locale:alternate" content="en_US"><meta property="og:image" content="%(site)s/img/og-lotopulse.png">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%(t_en)s | LotoPulse"><meta name="twitter:description" content="%(desc_en)s"><meta name="twitter:image" content="%(site)s/img/og-lotopulse.png">
<script type="application/ld+json">%(ld)s</script>
<style>*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#f6f8f7;color:#1c2b24}
header{background:#177a43;color:#fff;padding:18px 24px;display:flex;align-items:center;gap:12px;justify-content:space-between}
header a{color:#fff;text-decoration:none;font-weight:bold;font-size:22px;display:flex;align-items:center;gap:10px}header img{width:36px;height:36px}
.l button{background:#fff;color:#177a43;border:0;padding:6px 12px;border-radius:6px;font-weight:bold;cursor:pointer;margin-left:6px}
main{width:100%%;padding:28px 24px}h1,h2.h1{color:#177a43;margin:0 0 6px;font-size:2em}.sub{margin:0 0 22px;color:#44554d}
.g2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px}
.card{background:#fff;border-left:6px solid #c99a1b;border-radius:8px;padding:18px 20px;box-shadow:0 1px 4px rgba(0,0,0,.08)}
.card h2{margin:0 0 12px;color:#177a43;font-size:20px}.n{margin:0 0 8px}
.b{display:inline-block;width:42px;height:42px;line-height:42px;border-radius:21px;background:#177a43;color:#fff;font-weight:bold;text-align:center;margin:0 6px 6px 0}.b.g{background:#c99a1b}
.s{margin:0;font-size:13px;color:#5a6b63}.btn{display:inline-block;margin-top:24px;background:#177a43;color:#fff;padding:14px 24px;border-radius:8px;text-decoration:none;font-weight:bold}
.cta{margin-top:26px;background:#fff;border:2px solid #c99a1b;border-radius:10px;padding:20px 22px}.cta h2{margin:0 0 6px;color:#177a43;font-size:21px}.cta p{margin:0 0 4px;color:#44554d}.cta .btn{margin:12px 8px 0 0}.btn.o{background:#c99a1b}
.av{margin-top:28px;font-size:13px;color:#5a6b63;border-top:1px solid #dde4e0;padding-top:14px}</style></head><body>
<header><a href="/"><img src="/logo.svg" alt="LotoPulse">LotoPulse</a><div class="l"><button onclick="L('es')">ES</button><button onclick="L('en')">EN</button></div></header>
<main><div lang="es" id="es"><h1>%(t_es)s</h1><p class="sub">%(f_es)s · %(s_es)s</p><div class="g2">%(c_es)s</div>%(cta_es)s<a class="btn" href="/">%(i_es)s</a>
<p class="av">%(a_es)s</p></div>
<div lang="en" id="en" style="display:none"><h2 class="h1">%(t_en)s</h2><p class="sub">%(f_en)s · %(s_en)s</p><div class="g2">%(c_en)s</div>%(cta_en)s<a class="btn" href="/">%(i_en)s</a>
<p class="av">%(a_en)s</p></div>
<p class="lp-legal" style="margin:18px 0 0;font-size:12.5px;line-height:1.6;color:#51605a"><a href="/privacidad.html" style="color:inherit">Privacidad / Privacy</a> · <a href="/terminos.html" style="color:inherit">Términos / Terms</a> · +18 · ¿El juego es un problema? / Gambling problem? EE. UU./US: <a href="tel:18006973738" style="color:inherit">1-800-MY-RESET</a> · España/Spain: <a href="tel:900200225" style="color:inherit">900 200 225</a></p></main>
<script>function L(l){document.getElementById('es').style.display=l=='es'?'':'none';document.getElementById('en').style.display=l=='en'?'':'none';document.documentElement.lang=l;try{localStorage.setItem('lp_lang',l)}catch(e){}}
var _s=null;try{_s=localStorage.getItem('lp_lang')}catch(e){}if(_s=='en'||_s=='es'){L(_s)}else if((navigator.language||'').slice(0,2)!='es'){L('en')}</script></body></html>""" % {
        "t_es": tit["es"], "t_en": tit["en"], "f_es": res["fecha_es"], "f_en": res["fecha_en"],
        "s_es": sub["es"], "s_en": sub["en"], "c_es": tarjetas("es"), "c_en": tarjetas("en"),
        "i_es": ir["es"], "i_en": ir["en"], "a_es": AVISO["es"], "a_en": AVISO["en"],
        "desc": desc, "desc_en": desc_en, "site": SITE, "ld": ld, "cta_es": caja("es"), "cta_en": caja("en")}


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
