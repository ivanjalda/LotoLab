"""Si data.ny.gov deja de servir la descarga antigua (410 Gone), el motor usa la API de datos del mismo conjunto."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import loteria_engine as eng  # noqa: E402

PB = eng.LOTTERIES[0]
MM = eng.LOTTERIES[1]


def soda2_csv(n, mega=False):
    cab = '"draw_date","winning_numbers","mega_ball","multiplier"' if mega else '"draw_date","winning_numbers","multiplier"'
    filas = []
    for i in range(n):
        d = "2026-%02d-%02dT00:00:00.000" % (1 + i // 28 % 12, 1 + i % 28)
        nums = "%d %d %d %d %d" % (1 + i % 10, 11 + i % 10, 21, 31, 41)
        filas.append('"%s","%s","%d","2"' % (d, nums, 1 + i % 20) if mega else '"%s","%s %d","2"' % (d, nums, 1 + i % 26))
    return "\n".join([cab] + filas)


def test_direcciones_alternativas():
    u = eng.urls_de(PB)
    assert u[0] == PB["url"]
    assert "https://data.ny.gov/resource/d6yy-54nr.csv" in u[1]
    assert u[2] == "https://data.ny.gov/api/v3/views/d6yy-54nr/export.csv"


def test_formato_soda2_powerball_y_mega_millions():
    d, bad = eng.parse_rows(soda2_csv(150), PB)
    assert bad == 0 and len(d) == 150 and len(d[0]["main"]) == 5
    d, bad = eng.parse_rows(soda2_csv(150, mega=True), MM)
    assert bad == 0 and all(1 <= x["bonus"] <= 20 for x in d)


def test_si_la_antigua_da_410_usa_la_siguiente(monkeypatch):
    llamadas = []

    def falsa(url):
        llamadas.append(url)
        if "/api/views/" in url and "/v3/" not in url:
            raise RuntimeError("No se pudo descargar la fuente: HTTP Error 410: Gone")
        return soda2_csv(150)
    monkeypatch.setattr(eng, "download", falsa)
    draws, bad = eng.descargar_fuente(PB)
    assert len(draws) == 150 and len(llamadas) == 2


def test_si_todas_fallan_no_se_toca_nada(monkeypatch):
    def falsa(url):
        raise RuntimeError("HTTP Error 410: Gone")
    monkeypatch.setattr(eng, "download", falsa)
    try:
        eng.descargar_fuente(PB)
        assert False
    except RuntimeError as e:
        assert "410" in str(e)


def test_proximo_sorteo_por_calendario():
    import datetime as dt
    import seo
    mie = dt.date(2026, 12, 16)  # miercoles
    assert seo.proximo_sorteo("us_powerball", mie) == "2026-12-16"      # lun, mie, sab
    assert seo.proximo_sorteo("us_megamillions", mie) == "2026-12-18"   # mar, vie
    assert seo.proximo_sorteo("es_euromillones", mie) == "2026-12-18"
    assert seo.proximo_sorteo("es_bonoloto", mie) is None               # sin calendario: se deja el texto
    assert seo.es_fecha_pasada("2026-12-15", mie) and not seo.es_fecha_pasada("2026-12-16", mie)
    assert not seo.es_fecha_pasada("De lunes a sábado", mie)
