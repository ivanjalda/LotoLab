"""Si una copia de resultados de España va con días de retraso, el motor prueba las demás fuentes
y completa con la que tenga el último sorteo ya celebrado (sin perder el historial)."""
import json
import os
import random
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import espana  # noqa: E402


def sorteos(cfg, hasta, n=400):
    rnd = random.Random(7)
    out, d = [], hasta
    while len(out) < n:
        if cfg["days"] is None or d.weekday() in cfg["days"]:
            main = sorted(rnd.sample(range(1, cfg["n"] + 1), cfg["k"]))
            ex = []
            for g in cfg["groups"]:
                for _ in g["idx"]:
                    ex.append(rnd.randint(g["lo"], g["hi"]))
            if cfg["id"] == "es_euromillones":
                ex = sorted(rnd.sample(range(1, 13), 2))
            out.append({"date": d.isoformat(), "main": main, "extras": ex})
        d -= timedelta(days=1)
    return sorted(out, key=lambda x: x["date"])


def test_ultimo_esperado():
    em = next(c for c in espana.ES if c["id"] == "es_euromillones")
    # miercoles 16/12/2026 -> el ultimo celebrado es el martes 15/12
    assert espana.expected_last(em, date(2026, 12, 16)) == date(2026, 12, 15)
    gordo = next(c for c in espana.ES if c["id"] == "es_elgordo")
    assert espana.expected_last(gordo, date(2026, 12, 16)) == date(2026, 12, 13)


def test_copia_atrasada_se_completa_con_la_siguiente(tmp_path, monkeypatch):
    monkeypatch.setattr(espana, "DATA_DIR", str(tmp_path))
    hoy = date(2026, 12, 16)
    llamadas = []

    def caida(cfg, today):
        llamadas.append("oficial")
        raise RuntimeError("HTTP Error 403: Forbidden")

    def atrasada(cfg, today):
        llamadas.append("atrasada")
        return sorteos(cfg, hoy - timedelta(days=5)), {"name": "Copia atrasada", "page": "x", "official": False}

    def al_dia(cfg, today):
        llamadas.append("al_dia")
        return sorteos(cfg, espana.expected_last(cfg, today) or hoy, n=3), {"name": "Copia al dia", "page": "y", "official": True}

    fuentes = {c["id"]: [caida, atrasada, al_dia] for c in espana.ES}
    espana.main(today=hoy, sources=fuentes)
    em = json.load(open(tmp_path / "es_euromillones.json"))
    assert em["last_draw"] == "2026-12-15"
    assert em["total_draws"] >= 400  # no se pierde el historial de la primera copia
    st = json.load(open(tmp_path / "es_index.json"))["status"]["es_euromillones"]
    assert st["al_dia"] is True and st["esperado"] == "2026-12-15"
    assert "Copia atrasada + Copia al dia" in st["source"]


def test_si_la_primera_esta_al_dia_no_se_descarga_mas(tmp_path, monkeypatch):
    monkeypatch.setattr(espana, "DATA_DIR", str(tmp_path))
    hoy = date(2026, 12, 16)
    llamadas = []

    def buena(cfg, today):
        llamadas.append(cfg["id"])
        return sorteos(cfg, espana.expected_last(cfg, today) or hoy), {"name": "Buena", "page": "x", "official": True}

    def nunca(cfg, today):
        raise AssertionError("no deberia llamarse")

    espana.main(today=hoy, sources={c["id"]: [buena, nunca] for c in espana.ES})
    assert len(llamadas) == len(espana.ES)
