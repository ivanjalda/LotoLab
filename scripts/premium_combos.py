#!/usr/bin/env python3
"""LotoPulse - todas las combinaciones de cada sorteo (funcion Premium).

Solo usa la libreria estandar. Reutiliza las reglas de sugerencias.py: numeros elegidos
al azar dentro de filtros historicos (equilibrio impares/pares, bajos/altos, suma habitual,
sin numeros seguidos ni todo fechas). Las 5 primeras son las mismas que ve todo el mundo
en sugerencias.json; aqui se guardan hasta 25.

IMPORTANTE: ninguna combinacion aumenta la probabilidad de ganar. Es informacion estadistica.
"""
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loteria_engine import DATA_DIR, LOTTERIES, save_json_if_changed  # noqa: E402
from sugerencias import profile, suggest, read_json  # noqa: E402

N_PREMIUM = 25


def run(now_utc=None):
    now_utc = now_utc or datetime.now(timezone.utc)
    sug = read_json(os.path.join(DATA_DIR, "sugerencias.json"), {"lotteries": {}})
    out = {
        "generated_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "per_draw": N_PREMIUM,
        "lotteries": {},
    }
    for cfg in LOTTERIES:
        s = sug.get("lotteries", {}).get(cfg["id"])
        if not s:
            continue
        j = read_json(os.path.join(DATA_DIR, cfg["id"] + ".json"), None)
        if not j or not j.get("draws"):
            continue
        prof = profile(j["draws"], cfg)
        if not prof:
            continue
        target = s["for_draw"]
        combos = suggest(prof, cfg, target, n=N_PREMIUM)
        if len(combos) < len(s["combos"]):
            continue
        out["lotteries"][cfg["id"]] = {
            "name": cfg["name"],
            "for_draw": target,
            "combos": combos,
            "based_on_draws": prof["draws"],
        }
    save_json_if_changed(os.path.join(DATA_DIR, "premium_combos.json"), out)
    return out


def main():
    out = run()
    for k, v in out["lotteries"].items():
        print("OK %s: %d combinaciones para %s" % (k, len(v["combos"]), v["for_draw"]))


if __name__ == "__main__":
    main()
