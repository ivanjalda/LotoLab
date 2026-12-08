#!/usr/bin/env python3
"""Ejecutor de motores de LotoPulse.

Cada motor es una funcion pequena con una tarea real y una medida. Solo lee
los datos del repositorio (sin red, sin publicar, sin tocar pagos) y escribe
un resumen en data/motores.json. Si un motor falla, los demas siguen.
Los modulos estan en scripts/motores_lib/*.py y exponen la lista MOTORES:
    MOTORES = [{"id": "inv_deriva", "area": "investigacion",
                "nombre": "...", "fn": funcion}]
La funcion recibe ctx (ver contexto()) y devuelve
    {"ok": bool, "valor": numero, "unidad": "texto", "detalle": "texto corto"}
"""
import datetime
import glob
import importlib
import json
import os
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "scripts"))
sys.path.insert(0, os.path.join(BASE, "scripts", "motores_lib"))


def cargar_json(ruta, defecto=None):
    try:
        with open(os.path.join(BASE, ruta), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return defecto


def leer(ruta):
    try:
        with open(os.path.join(BASE, ruta), "r", encoding="utf-8") as f:
            return f.read()
    except Exception:  # noqa: BLE001
        return ""


def contexto():
    loterias = {}
    for ruta in sorted(glob.glob(os.path.join(BASE, "data", "us_*.json")) + glob.glob(os.path.join(BASE, "data", "es_*.json"))):
        nombre = os.path.basename(ruta)[:-5]
        if nombre.endswith("_index"):
            continue
        d = cargar_json("data/" + nombre + ".json")
        if isinstance(d, dict) and d.get("draws"):
            loterias[nombre] = d
    paginas = sorted(os.path.basename(p) for p in glob.glob(os.path.join(BASE, "*.html")))
    return {
        "base": BASE,
        "hoy": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"),
        "loterias": loterias,
        "paginas": paginas,
        "botes": cargar_json("data/botes.json", {}),
        "leer": leer,
        "json": cargar_json,
    }


def descubrir():
    motores = []
    for ruta in sorted(glob.glob(os.path.join(BASE, "scripts", "motores_lib", "m_*.py"))):
        nombre = os.path.basename(ruta)[:-3]
        try:
            mod = importlib.import_module(nombre)
            motores.extend(getattr(mod, "MOTORES", []))
        except Exception as e:  # noqa: BLE001
            motores.append({"id": nombre, "area": "error", "nombre": "No carga " + nombre,
                            "fn": (lambda ctx, e=e: {"ok": False, "valor": 0, "unidad": "", "detalle": str(e)[:200]})})
    return motores


def main():
    ctx = contexto()
    resultados, ids = [], set()
    for m in descubrir():
        if m["id"] in ids:  # sin duplicados
            continue
        ids.add(m["id"])
        t0 = time.time()
        try:
            r = m["fn"](ctx) or {}
        except Exception as e:  # noqa: BLE001
            r = {"ok": False, "valor": 0, "unidad": "", "detalle": "fallo: %s" % str(e)[:160]}
        resultados.append({"id": m["id"], "area": m["area"], "nombre": m["nombre"],
                           "ok": bool(r.get("ok")), "valor": r.get("valor"), "unidad": r.get("unidad", ""),
                           "detalle": str(r.get("detalle", ""))[:240], "ms": int((time.time() - t0) * 1000)})
    areas = {}
    for r in resultados:
        a = areas.setdefault(r["area"], {"motores": 0, "ok": 0})
        a["motores"] += 1
        a["ok"] += 1 if r["ok"] else 0
    salida = {"fecha": ctx["hoy"], "total": len(resultados), "ok": sum(1 for r in resultados if r["ok"]),
              "areas": areas, "motores": resultados}
    with open(os.path.join(BASE, "data", "motores.json"), "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
    print("Motores: %d, correctos: %d" % (salida["total"], salida["ok"]))
    for r in resultados:
        if not r["ok"]:
            print("  FALLA", r["id"], r["detalle"])


if __name__ == "__main__":
    main()
