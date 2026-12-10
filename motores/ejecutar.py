#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ejecutor unico de los motores de la web (una sola vuelta diaria, en paralelo).

Orden: 1) motores que aplican cambios aditivos (uno tras otro) -> 2) puerta de calidad (revierte lo que falle)
-> 3) resto de motores en paralelo -> 4) aprendizaje, evolucion e informe al director.
Uso: python motores/ejecutar.py [--solo id1,id2] [--forzar] [--sin-red] [--sin-ia] [--lista] [--docs]"""
import argparse
import concurrent.futures as cf
import hashlib
import importlib
import json
import os
import re
import sys
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import nucleo  # noqa: E402
from nucleo import FUNCIONES, REGISTRO, Ctx, escribir_texto, guardar_json, hoy, leer_json, leer_texto  # noqa: E402

MODULOS = ["m_seo", "m_ventas", "m_datos", "m_cumplimiento", "m_negocio", "m_ola_seo", "m_ola_cro", "m_ola_leg", "m_loto150", "m_aprende"]
FINALES = ["aprendizaje", "evolucion", "informe_director"]
PRESUPUESTO_S = 600


def cargar_modulos():
    for m in MODULOS:
        if os.path.exists(os.path.join(AQUI, m + ".py")):
            importlib.import_module(m)


def config():
    cfg = leer_json("motores/negocio.json", {}) or {}
    cfg.setdefault("marca", "Negocio")
    return cfg


def toca_hoy(mid, meta, forzar):
    if forzar or meta["freq"] == "diario":
        return True
    if not os.path.exists(os.path.join(nucleo.RAIZ, "estado", "historial", mid + ".jsonl")):
        return True  # primera vez: se ejecutan todos para sembrar datos
    dia = int(hashlib.md5(mid.encode()).hexdigest(), 16) % 7
    return dia == nucleo.ahora().weekday()


def correr(ctx, mid):
    t0 = time.time()
    ctx.motor_actual = mid
    res = {"id": mid, "ok": True}
    try:
        r = FUNCIONES[mid](ctx) or {}
        res.update(r)
    except Exception as ex:  # noqa: BLE001
        res.update({"ok": False, "resumen": "fallo: %s: %s" % (type(ex).__name__, str(ex)[:160]),
                    "hallazgos": 0, "acciones": 0, "datos": {"traza": traceback.format_exc()[-600:]}})
    res["seg"] = round(time.time() - t0, 2)
    res["aplicados"] = ctx.aplicados_por.get(mid, 0)
    res["x"] = nucleo.hash_obj([res.get("resumen"), res.get("hallazgos"), res.get("acciones"), res.get("aplicados"), res.get("datos")])
    return res


def historial(mid, res):
    ruta = os.path.join(nucleo.RAIZ, "estado", "historial", mid + ".jsonl")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    lineas = []
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            lineas = [x for x in f.read().splitlines() if x.strip()]
    lineas.append(json.dumps({"f": hoy(), "ok": res["ok"], "s": res["seg"], "h": res.get("hallazgos", 0), "a": res.get("acciones", 0),
                              "ap": res.get("aplicados", 0), "x": res["x"]}, ensure_ascii=False))
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lineas[-60:]) + "\n")


def equilibrio(h):
    h = re.sub(r"(?is)<(script|style).*?</\1>", "", h)
    return {t: (len(re.findall(r"<%s\b" % t, h, re.I)), len(re.findall(r"</%s>" % t, h, re.I)))
            for t in ("div", "section", "ul", "table", "main", "nav", "a", "p", "li")}


def puerta_calidad(ctx):
    """Revierte cualquier cambio automatico que rompa la pagina. Devuelve lista de rechazos."""
    rechazos = []
    for ruta, (orig, nuevo, mid) in list(ctx.cambios.items()):
        motivo = None
        if ruta.endswith(".html"):
            if orig and ("</html" in orig.lower()) and "</html" not in nuevo.lower():
                motivo = "falta </html>"
            elif orig and re.search(r"(?i)<title", orig) and not re.search(r"(?i)<title", nuevo):
                motivo = "se perdio el titulo"
            elif len(re.findall(r"(?i)<h1\b", orig)) != len(re.findall(r"(?i)<h1\b", nuevo)):
                motivo = "cambio el numero de H1"
            elif len(nuevo) > len(orig) * 1.25 + 4000:
                motivo = "crecimiento excesivo"
            else:
                a, b = equilibrio(orig), equilibrio(nuevo)
                for t in a:
                    if (b[t][0] - b[t][1]) != (a[t][0] - a[t][1]):
                        motivo = "etiquetas %s desequilibradas" % t
                        break
        elif ruta == "robots.txt":
            if "user-agent" not in nuevo.lower():
                motivo = "robots.txt sin User-agent"
        elif ruta.endswith(".xml"):
            try:
                import xml.dom.minidom as md
                md.parseString(nuevo.encode("utf-8"))
            except Exception:
                motivo = "XML mal formado"
        if motivo:
            rechazos.append({"archivo": ruta, "motor": mid, "motivo": motivo})
            p = os.path.join(nucleo.RAIZ, ruta)
            if orig:
                escribir_texto(ruta, orig)
            elif os.path.exists(p):
                os.remove(p)
            del ctx.cambios[ruta]
            ctx.aplicados_por[mid] = max(0, ctx.aplicados_por.get(mid, 0) - 1)
    return rechazos


def avisar_telegram(cfg, texto):
    env = cfg.get("telegram_env", {})
    tok = next((os.environ.get(n) for n in env.get("token", []) if os.environ.get(n)), "")
    chat = next((os.environ.get(n) for n in env.get("chat", []) if os.environ.get(n)), "")
    if not tok or not chat:
        print("[Telegram en seco] " + texto[:200])
        return
    try:
        import urllib.parse
        import urllib.request
        urllib.request.urlopen(urllib.request.Request("https://api.telegram.org/bot%s/sendMessage" % tok,
                               data=urllib.parse.urlencode({"chat_id": chat, "text": texto[:3500], "disable_web_page_preview": "true"}).encode()), timeout=20)
    except Exception as ex:  # noqa: BLE001
        print("Telegram no disponible:", type(ex).__name__)


def activos(cfg):
    lista = cfg.get("motores")
    if lista:
        return [m for m in lista if m in FUNCIONES]
    return [m for m in FUNCIONES if m not in cfg.get("omitir", [])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", default="")
    ap.add_argument("--forzar", action="store_true")
    ap.add_argument("--sin-red", action="store_true")
    ap.add_argument("--sin-ia", action="store_true")
    ap.add_argument("--lista", action="store_true")
    ap.add_argument("--docs", action="store_true")
    a = ap.parse_args()
    cargar_modulos()
    cfg = config()
    ids = activos(cfg)
    if a.lista:
        for i in ids:
            m = REGISTRO[i]
            print("%-28s %-12s %s%s%s" % (i, m["rol"], "V" if m["ventas"] else "-", "I" if m["ia"] else "-", "A" if m["aplica"] else "-"))
        print(len(ids), "motores activos")
        return 0
    ctx = Ctx(cfg, sin_red=a.sin_red or os.environ.get("MOTORES_SIN_RED") == "1", sin_ia=a.sin_ia)
    ctx.activos = list(ids)
    if a.docs:
        import m_aprende
        m_aprende.escribir_motores_md(ctx, ids)
        return 0
    if a.solo:
        ids = [i for i in a.solo.split(",") if i in FUNCIONES]
    t0 = time.time()
    forzar = a.forzar or os.environ.get("FORZAR") == "1" or bool(a.solo)
    hoy_ids = [i for i in ids if i not in FINALES and toca_hoy(i, REGISTRO[i], forzar)]
    resultados = {}
    # 1) aplicadores, en serie
    for mid in [i for i in hoy_ids if REGISTRO[i]["aplica"]]:
        resultados[mid] = correr(ctx, mid)
    rechazos = puerta_calidad(ctx)
    for r in rechazos:
        resultados[r["motor"]]["aplicados"] = ctx.aplicados_por.get(r["motor"], 0)
    guardar_json("estado/puerta_calidad.json", {"fecha": hoy(), "cambios_aceptados": len(ctx.cambios), "rechazados": rechazos,
                                                "archivos": sorted(ctx.cambios)[:200]})
    # 2) resto en paralelo
    resto = [i for i in hoy_ids if not REGISTRO[i]["aplica"]]
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futs = {}
        for mid in resto:
            if time.time() - t0 > PRESUPUESTO_S:
                resultados[mid] = {"id": mid, "ok": True, "resumen": "omitido: presupuesto de tiempo agotado", "hallazgos": 0, "acciones": 0,
                                   "aplicados": 0, "seg": 0, "x": "omitido", "omitido": True}
                continue
            futs[pool.submit(correr, ctx, mid)] = mid
        for f in cf.as_completed(futs):
            resultados[futs[f]] = f.result()
    for mid, r in resultados.items():
        if not r.get("omitido"):
            historial(mid, r)
    # 3) cierre: aprendizaje, evolucion, informe
    ctx.resultados = resultados
    ctx.t_inicio = t0
    for mid in FINALES:
        if mid in ids and (not a.solo or mid in a.solo):
            resultados[mid] = correr(ctx, mid)
            historial(mid, resultados[mid])
    fallos = [m for m, r in resultados.items() if not r["ok"]]
    resumen = {"fecha": hoy(), "segundos": round(time.time() - t0, 1), "motores_ejecutados": len(resultados), "fallos": fallos,
               "aplicados_total": sum(r.get("aplicados", 0) for r in resultados.values()), "ia_usada": ctx.ia_usada,
               "motores": {m: {"ok": r["ok"], "resumen": r.get("resumen", ""), "h": r.get("hallazgos", 0), "a": r.get("acciones", 0),
                               "ap": r.get("aplicados", 0), "s": r.get("seg", 0)} for m, r in sorted(resultados.items())}}
    guardar_json("estado/resumen.json", resumen)
    try:
        import m_aprende
        m_aprende.escribir_motores_md(ctx, ids)
    except Exception as ex:  # noqa: BLE001
        print("MOTORES.md no se pudo escribir:", ex)
    print("Motores: %d ejecutados, %d fallos, %d cambios aplicados, %.1f s" % (len(resultados), len(fallos), resumen["aplicados_total"], resumen["segundos"]))
    for m in fallos:
        print("  FALLO", m, resultados[m]["resumen"])
    if len(fallos) >= 5:
        avisar_telegram(cfg, "— %s, equipo %s: %d motores fallaron hoy en %s: %s" % (cfg.get("equipo", ""), cfg.get("equipo", ""), len(fallos), cfg.get("marca"), ", ".join(fallos[:8])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
