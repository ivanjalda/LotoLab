#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LotoPulse - motor de mejora diaria. Solo libreria estandar de Python.

Uso:  python scripts/mejora.py

Cada dia, con datos reales y sin tocar nada a mano:
  1. data/resumen_diario.json  -> los numeros del dia (ES y EN) listos para el correo, Telegram y redes.
  2. data/publicaciones.json   -> textos del dia para redes sociales (ES y EN), con aviso de honestidad.
  3. data/crecimiento.json     -> historial diario de salud y contenido de la web (para el panel privado).
  4. sitemap.xml               -> fecha de ultima actualizacion al dia.
Nunca afirma que una combinacion aumente la probabilidad de ganar.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loteria_engine import DATA_DIR, BASE_DIR, save_json_if_changed  # noqa: E402

MESES = {"es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
                "octubre", "noviembre", "diciembre"],
         "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
                "October", "November", "December"]}
DIAS = {"es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"],
        "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
AVISO = {"es": "Información estadística, no una predicción. Ninguna combinación aumenta la probabilidad de ganar. +18.",
         "en": "Statistical information, not a prediction. No combination increases the probability of winning. 18+."}
HISTORIAL_MAX = 365


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return default


def fecha_texto(d, lang):
    if lang == "es":
        return "%s, %d de %s de %d" % (DIAS["es"][d.weekday()], d.day, MESES["es"][d.month - 1], d.year)
    return "%s, %s %d, %d" % (DIAS["en"][d.weekday()], MESES["en"][d.month - 1], d.day, d.year)


def dos(n):
    return "%02d" % int(n)


def sorteos_del_dia(sug, hoy):
    """Una tarjeta por loteria con la primera combinacion (la mejor puntuada). Solo datos reales."""
    out = []
    for lid, cfg in sorted((sug.get("lotteries") or {}).items()):
        combos = cfg.get("combos") or []
        if not combos or not combos[0].get("main"):
            continue
        c = combos[0]
        extra = c.get("bonus")
        if extra is None:
            extra = c.get("stars") or c.get("extra")
            if isinstance(extra, list):
                extra = extra[0] if extra else None
        out.append({"id": lid, "nombre": cfg.get("name", lid),
                    "sorteo": cfg.get("for_draw", ""),
                    "numeros": [dos(n) for n in c["main"]],
                    "extra": dos(extra) if extra is not None else "",
                    "basado_en": cfg.get("based_on_draws", 0)})
    return out


def resumen(sug, hoy):
    sorteos = sorteos_del_dia(sug, hoy)
    res = {"fecha_iso": hoy.strftime("%Y-%m-%d"), "sorteos": sorteos, "ok": bool(sorteos)}
    for lang in ("es", "en"):
        res["fecha_" + lang] = fecha_texto(hoy, lang)
    return res


def publicaciones(res):
    pubs = []
    for lang in ("es", "en"):
        for s in res["sorteos"]:
            nums = " ".join(s["numeros"]) + ((" + " + s["extra"]) if s["extra"] else "")
            if lang == "es":
                texto = ("%s · %s\nLos números más repetidos y mejor puntuados en nuestro análisis histórico "
                         "(%d sorteos): %s\n%s\nlotopulse.com #lotería #estadísticas") % (
                    s["nombre"], res["fecha_es"], s["basado_en"], nums, AVISO["es"])
            else:
                texto = ("%s · %s\nMost repeated and best-scored numbers in our historical analysis "
                         "(%d draws): %s\n%s\nlotopulse.com #lottery #statistics") % (
                    s["nombre"], res["fecha_en"], s["basado_en"], nums, AVISO["en"])
            if lang == "es":
                x = "%s · %s\nMás repetidos en %d sorteos: %s\nEstadística, no predicción. +18.\nlotopulse.com #lotería" % (
                    s["nombre"], res["fecha_es"], s["basado_en"], nums)
            else:
                x = "%s · %s\nMost repeated over %d draws: %s\nStatistics, not a prediction. 18+.\nlotopulse.com #lottery" % (
                    s["nombre"], res["fecha_en"], s["basado_en"], nums)
            pubs.append({"lang": lang, "loteria": s["id"], "texto": texto, "texto_x": x[:280]})
    return pubs


def contar_noticias():
    n = read_json(os.path.join(DATA_DIR, "news.json"), {})
    total = 0
    for lang in ("es", "en"):
        for k in (n.get(lang) or {}).values():
            total += len(k)
    return total


def crecimiento(res, hoy):
    ruta = os.path.join(DATA_DIR, "crecimiento.json")
    hist = read_json(ruta, {"dias": []})
    rev = read_json(os.path.join(DATA_DIR, "revision.json"), {})
    fila = {"fecha": res["fecha_iso"], "loterias_con_numeros": len(res["sorteos"]),
            "noticias": contar_noticias(), "revision_ok": bool(rev.get("ok")),
            "errores": len(rev.get("errors") or []), "avisos": len(rev.get("warnings") or []),
            "autocorregido": bool(rev.get("auto_fixed"))}
    dias = [d for d in hist.get("dias", []) if d.get("fecha") != fila["fecha"]]
    dias.append(fila)
    hist["dias"] = dias[-HISTORIAL_MAX:]
    save_json_if_changed(ruta, hist)


def sitemap(hoy):
    ruta = os.path.join(BASE_DIR, "sitemap.xml")
    try:
        with open(ruta, encoding="utf-8") as f:
            xml = f.read()
    except Exception:  # noqa: BLE001
        return
    nuevo = re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % hoy.strftime("%Y-%m-%d"), xml)
    if nuevo != xml:
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(nuevo)


def main():
    hoy = datetime.now(timezone.utc)
    os.makedirs(DATA_DIR, exist_ok=True)
    sug = read_json(os.path.join(DATA_DIR, "sugerencias.json"), {})
    res = resumen(sug, hoy)
    if not res["ok"]:
        print("AVISO: no hay combinaciones reales hoy; no se publica resumen.", file=sys.stderr)
    save_json_if_changed(os.path.join(DATA_DIR, "resumen_diario.json"), res)
    save_json_if_changed(os.path.join(DATA_DIR, "publicaciones.json"),
                         {"fecha": res["fecha_iso"], "publicaciones": publicaciones(res)})
    crecimiento(res, hoy)
    sitemap(hoy)
    print("Mejora diaria lista: %d sorteos en el resumen." % len(res["sorteos"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
