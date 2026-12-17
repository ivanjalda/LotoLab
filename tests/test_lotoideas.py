"""Lotoideas.com: el formato real de sus hojas (filas copiadas tal cual del motor «Probar fuentes» del 17/12/2026)
se lee con el orden correcto de números y extras de cada lotería, y va antes de La Web de la Primitiva."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import espana  # noqa: E402

CFG = {c["id"]: c for c in espana.ES}
MUESTRAS = {
    "es_bonoloto": "FECHA,COMB. GANADORA,,,,,,COMP.,R.\n16/12/2026,01,02,04,21,30,34,47,9\n15/12/2026,13,19,25,36,37,47,43,2\n12/12/2026,02,06,25,36,39,44,05,2\n",
    "es_elgordo": "FECHA,COMB. GANADORA,,,,,CLAVE / R\n13/12/2026,04,23,40,41,46,5\n6/12/2026,02,07,15,34,42,5\n",
    "es_eurodreams": "FECHA,COMB. GANADORA,,,,,,SUEÑO\n14/12/2026,06,12,16,20,30,37,1\n10/12/2026,10,15,21,22,36,39,4\n",
    "es_lototurf": "FECHA,COMB. GANADORA,,,,,,CABALLO,R.\n13/12/2026,04,08,22,25,26,29,05,6\n8/12/2026,02,05,09,13,19,24,03,3\n1/01/2006,02,08,10,15,28,29,04,\n",
}
# mismos sorteos que ya teniamos de La Web de la Primitiva (data/es_*.json): las dos copias coinciden
YA_TENIAMOS = {
    "es_bonoloto": ("2026-12-12", [2, 6, 25, 36, 39, 44], [5, 2]),
    "es_elgordo": ("2026-12-06", [2, 7, 15, 34, 42], [5]),
    "es_eurodreams": ("2026-12-10", [10, 15, 21, 22, 36, 39], [4]),
    "es_lototurf": ("2026-12-08", [2, 5, 9, 13, 19, 24], [3, 3]),
}


def test_formato_y_orden(monkeypatch):
    monkeypatch.setattr(espana, "LOTOIDEAS_HIST", {})
    for lid, txt in MUESTRAS.items():
        monkeypatch.setattr(espana, "fetch", lambda url, **kw: txt)
        draws, src = espana.src_lotoideas(CFG[lid], None)
        por_fecha = {d["date"]: d for d in draws}
        f, main, ex = YA_TENIAMOS[lid]
        assert por_fecha[f]["main"] == main and por_fecha[f]["extras"] == ex, lid
        assert draws == sorted(draws, key=lambda d: d["date"])
        assert "lotoideas.com" in src["page"] and src["official"] is False
    # Bonoloto 15/12: 13 19 25 36 37 47, complementario 43, reintegro 2 (igual que eduardolosilla.es)
    monkeypatch.setattr(espana, "fetch", lambda url, **kw: MUESTRAS["es_bonoloto"])
    d = {x["date"]: x for x in espana.src_lotoideas(CFG["es_bonoloto"], None)[0]}["2026-12-15"]
    assert d["main"] == [13, 19, 25, 36, 37, 47] and d["extras"] == [43, 2]


def test_fila_incompleta_se_descarta(monkeypatch):
    monkeypatch.setattr(espana, "LOTOIDEAS_HIST", {})
    monkeypatch.setattr(espana, "fetch", lambda url, **kw: MUESTRAS["es_lototurf"])
    fechas = [d["date"] for d in espana.src_lotoideas(CFG["es_lototurf"], None)[0]]
    assert "2006-01-01" not in fechas  # sin reintegro: no se inventa


def test_va_antes_que_la_web_de_la_primitiva():
    for lid in LOTOIDEAS_IDS:
        fs = espana.SOURCES[lid]
        assert fs.index(espana.src_lotoideas) < next(i for i, f in enumerate(fs) if f.__name__.startswith("src_lwp_"))


LOTOIDEAS_IDS = ["es_bonoloto", "es_elgordo", "es_eurodreams", "es_lototurf"]


def test_historial_antiguo_se_completa_sin_pisar(monkeypatch):
    monkeypatch.setattr(espana, "fetch", lambda url, **kw: MUESTRAS["es_lototurf"])
    viejo = [{"date": "2013-05-05", "main": [1, 2, 3, 4, 5, 6], "extras": [1, 1]},
             {"date": "2026-12-08", "main": [9, 9, 9, 9, 9, 9], "extras": [9, 9]}]
    monkeypatch.setattr(espana, "LOTOIDEAS_HIST", {"es_lototurf": lambda cfg, today: (viejo, {})})
    d = {x["date"]: x for x in espana.src_lotoideas(CFG["es_lototurf"], None)[0]}
    assert "2013-05-05" in d  # se añade lo que Lotoideas no trae
    assert d["2026-12-08"]["main"] == [2, 5, 9, 13, 19, 24]  # en fechas comunes manda Lotoideas


def test_si_falla_el_historial_sigue_con_lotoideas(monkeypatch):
    monkeypatch.setattr(espana, "fetch", lambda url, **kw: MUESTRAS["es_bonoloto"])

    def caida(cfg, today):
        raise RuntimeError("HTTP Error 403")
    monkeypatch.setattr(espana, "LOTOIDEAS_HIST", {"es_bonoloto": caida})
    assert espana.src_lotoideas(CFG["es_bonoloto"], None)[0][-1]["date"] == "2026-12-16"
