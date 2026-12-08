"""Motores de estudio y prediccion de LotoPulse: probabilidades exactas, validaciones y chequeos de datos.

Todo es DESCRIPTIVO. Cada sorteo es independiente: ningun motor predice ni aumenta
la probabilidad de ganar. 'ok' significa que el calculo se hizo con datos validos.
"""
import datetime
import math
from collections import Counter

PREMIO_MENOR_MIN = 3  # criterio propio del estudio: premio menor = 3 o mas aciertos principales
BOLETOS_DOS_PREMIOS = 10
DIAS = ["lun", "mar", "mie", "jue", "vie", "sab", "dom"]


def _res(ok, valor, unidad, detalle):
    return {"ok": bool(ok), "valor": valor, "unidad": unidad, "detalle": str(detalle)[:240]}


def _falta(msg="sin datos suficientes"):
    return _res(False, 0, "", msg)


def _corto(partes):
    return "; ".join(partes)[:230]


def _nombre(nom):
    return nom.split("_", 1)[1] if "_" in nom else nom


def _fecha(t):
    return datetime.date.fromisoformat(str(t)[:10])


def _kn(r):
    """(numeros por sorteo, universo) segun las reglas de la loteria."""
    return int(r["main_count"]), int(r["main_max"])


def _bonus(r):
    return int(r.get("bonus_max") or 1)


def _precio(r):
    for clave in ("price_usd", "price_eur", "price"):
        v = r.get(clave)
        if isinstance(v, (int, float)) and v > 0:
            return float(v), clave
    return None, None


def _vigentes(d):
    """(k, n, [(fecha, numeros)]) solo con sorteos de las reglas actuales, o None."""
    try:
        r = d["rules"]
        k, n = _kn(r)
        desde = str(r.get("main_from") or r.get("era_from") or "")
        out = []
        for x in d["draws"]:
            nums = x[1]
            if str(x[0]) >= desde and isinstance(nums, list) and len(nums) == k:
                out.append((str(x[0])[:10], [int(v) for v in nums]))
        return k, n, out
    except Exception:  # noqa: BLE001
        return None


def _conteo(sorteos, n):
    c = Counter(v for _, nums in sorteos for v in nums)
    return [c.get(i, 0) for i in range(1, n + 1)]


def _p_premio_menor(n, k, minimo):
    """Probabilidad exacta (hipergeometrica) de acertar al menos 'minimo' principales con un boleto."""
    tot = math.comb(n, k)
    return sum(math.comb(k, j) * math.comb(n - k, k - j) for j in range(minimo, k + 1)) / tot


def _p_mayor(r):
    """Probabilidad del premio mayor con un boleto (principales y, en EE. UU., bonus)."""
    k, n = _kn(r)
    return 1 / (math.comb(n, k) * _bonus(r))


def _rangos(v):
    orden = sorted(range(len(v)), key=lambda i: v[i])
    rango = [0.0] * len(v)
    i = 0
    while i < len(orden):
        j = i
        while j + 1 < len(orden) and v[orden[j + 1]] == v[orden[i]]:
            j += 1
        media = (i + j) / 2 + 1
        for t in range(i, j + 1):
            rango[orden[t]] = media
        i = j + 1
    return rango


def _pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    va = math.sqrt(sum((x - ma) ** 2 for x in a))
    vb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return cov / (va * vb) if va and vb else 0.0


# ---------- motores ----------

def _ventanas(ctx):
    """Numeros con desviacion mayor de 2 sigma en ventanas de 20, 50 y 200 sorteos."""
    total, p = 0, []
    for nom, d in sorted(ctx["loterias"].items()):
        e = _vigentes(d)
        if not e or len(e[2]) < 50:
            continue
        k, n, s = e
        pr = k / n
        partes = []
        for w in (20, 50, 200):
            if len(s) < w:
                partes.append("W%d sin datos" % w)
                continue
            c = _conteo(s[-w:], n)
            mu = w * pr
            sig = math.sqrt(w * pr * (1 - pr))
            desv = sum(1 for x in c if abs(x - mu) > 2 * sig)
            total += desv
            partes.append("W%d %d (azar ~%.1f)" % (w, desv, 0.0455 * n))
        p.append("%s: %s" % (_nombre(nom), ", ".join(partes)))
    if not p:
        return _falta("hacen falta al menos 50 sorteos por loteria")
    return _res(True, total, "numeros fuera de 2 sigma en 20/50/200 sorteos",
                _corto(p) + " (con 2 sigma, ~4,5% de los numeros salen fuera por azar)")


def _intervalos_bote(ctx):
    """Dias entre dos registros consecutivos de botes.json en los que el bote sube."""
    lot = (ctx.get("botes") or {}).get("lotteries") or {}
    todos, p = [], []
    for nom, d in sorted(lot.items()):
        h = sorted((x for x in d.get("history", [])
                    if isinstance(x.get("jackpot"), (int, float)) and x.get("date")),
                   key=lambda x: str(x["date"]))
        gaps = [(_fecha(b["date"]) - _fecha(a["date"])).days
                for a, b in zip(h, h[1:]) if b["jackpot"] > a["jackpot"]]
        if gaps:
            todos += gaps
            dist = ", ".join("%d d (x%d)" % kv for kv in sorted(Counter(gaps).items())[:5])
            p.append("%s: %d subidas; %s" % (_nombre(nom), len(gaps), dist))
    if not todos:
        return _falta("sin historial de botes con subidas")
    return _res(True, round(sum(todos) / len(todos), 1), "dias medios entre registros con bote en subida",
                _corto(p))


def _prob_uno(ctx):
    """P(acertar al menos un numero) si se juegan j numeros, para j = 1, 2 y k."""
    p, cuenta = [], 0
    for nom, d in sorted(ctx["loterias"].items()):
        try:
            k, n = _kn(d["rules"])
        except Exception:  # noqa: BLE001
            continue
        partes = []
        for j in sorted({1, 2, k}):
            if j <= k:
                prob = 1 - math.comb(n - j, k) / math.comb(n, k)
                partes.append("%d num: %.2f%%" % (j, prob * 100))
        cuenta += 1
        p.append("%s: %s" % (_nombre(nom), ", ".join(partes)))
    if not cuenta:
        return _falta()
    return _res(True, cuenta, "loterias calculadas (probabilidad exacta, ver detalle)", _corto(p))


def _dos_menores(ctx):
    """P(2 o mas premios menores) comprando 10 boletos, con premio = 3 aciertos principales."""
    p, mx = [], 0.0
    for nom, d in sorted(ctx["loterias"].items()):
        try:
            k, n = _kn(d["rules"])
        except Exception:  # noqa: BLE001
            continue
        q = _p_premio_menor(n, k, PREMIO_MENOR_MIN)
        N = BOLETOS_DOS_PREMIOS
        cola = sum(math.comb(N, i) * q ** i * (1 - q) ** (N - i) for i in range(2, N + 1))
        mx = max(mx, cola)
        p.append("%s: 1 boleto %.4f%%, 2+ de %d: %.6f%%" % (_nombre(nom), q * 100, N, cola * 100))
    if not p:
        return _falta()
    return _res(True, mx, "prob. de 2+ premios menores en 10 boletos (la mayor)",
                _corto(p) + " (criterio propio: premio menor = 3 aciertos principales)")


def _coste(ctx):
    """Coste de 1, 10 y 100 boletos y probabilidad de premio mayor (solo informativo)."""
    p, valor = [], None
    for nom, d in sorted(ctx["loterias"].items()):
        try:
            r = d["rules"]
            precio, clave = _precio(r)
            if not precio:
                continue
            pm = _p_mayor(r)
        except Exception:  # noqa: BLE001
            continue
        partes = []
        for t in (1, 10, 100):
            prob = -math.expm1(t * math.log1p(-pm))
            partes.append("%d: %.2f (P mayor %.2e)" % (t, t * precio, prob))
        if valor is None:
            valor = round(100 * precio, 2)
        p.append("%s %s: %s" % (_nombre(nom), clave, "; ".join(partes)))
    if valor is None:
        return _falta("ninguna loteria tiene precio del boleto en sus reglas")
    return _res(True, valor, "coste de 100 boletos (primera loteria con precio, moneda original)",
                _corto(p) + " (solo informativo: no incluye premios menores)")


def _boletos_mitad(ctx):
    """Boletos necesarios para tener 50% de probabilidad de premio mayor (logaritmo)."""
    p, mx = [], 0
    for nom, d in sorted(ctx["loterias"].items()):
        try:
            r = d["rules"]
            pm = _p_mayor(r)
        except Exception:  # noqa: BLE001
            continue
        t = math.ceil(math.log(0.5) / math.log1p(-pm))
        mx = max(mx, t)
        aviso = "" if r.get("bonus_max") else " (solo principales)"
        p.append("%s: %s boletos%s" % (_nombre(nom), format(t, ","), aviso))
    if not p:
        return _falta()
    return _res(True, mx, "boletos para 50% de premio mayor (la loteria con mas)", _corto(p))


def _mitades(ctx):
    """Correlacion de Spearman entre frecuencias de la mitad antigua y de la nueva."""
    p, rhos = [], []
    for nom, d in sorted(ctx["loterias"].items()):
        e = _vigentes(d)
        if not e or len(e[2]) < 40:
            continue
        k, n, s = e
        m = len(s) // 2
        rho = _pearson(_rangos(_conteo(s[:m], n)), _rangos(_conteo(s[m:], n)))
        rhos.append(abs(rho))
        p.append("%s rho %.3f (azar +-%.2f)" % (_nombre(nom), rho, 2 / math.sqrt(n - 1)))
    if not rhos:
        return _falta("hacen falta al menos 40 sorteos por loteria")
    return _res(True, round(max(rhos), 3), "|rho| maximo entre mitades antigua y nueva (cerca de 0 = sin persistencia)",
                _corto(p))


def _premium_formato(ctx):
    """Cada combinacion Premium tiene el tamano, el rango y no repite numeros ni combinacion."""
    pc = ctx["json"]("data/premium_combos.json", {}) or {}
    malas, total, p, sin_reglas = 0, 0, [], []
    for nom, lot in sorted((pc.get("lotteries") or {}).items()):
        r = (ctx["loterias"].get(nom) or {}).get("rules")
        if not r:
            sin_reglas.append(nom)
            continue
        k, n = _kn(r)
        vistas, mal = set(), 0
        combos = lot.get("combos") or []
        for c in combos:
            m = c.get("main") or []
            try:
                m = [int(v) for v in m]
                bad = len(m) != k or len(set(m)) != len(m) or any(v < 1 or v > n for v in m)
                if "bonus" in c and c["bonus"] is not None:
                    b = int(c["bonus"])
                    bad = bad or b < 1 or b > _bonus(r)
                clave = (tuple(sorted(m)), c.get("bonus"))
                bad = bad or clave in vistas
                vistas.add(clave)
            except Exception:  # noqa: BLE001
                bad = True
            mal += 1 if bad else 0
        malas += mal
        total += len(combos)
        p.append("%s %d/%d malas" % (_nombre(nom), mal, len(combos)))
    if not total:
        return _falta("sin combinaciones Premium verificables")
    detalle = _corto(p) + ("" if not sin_reglas else " sin reglas: " + ", ".join(sin_reglas))
    return _res(malas == 0 and not sin_reglas, malas, "combinaciones Premium con fallo (rango, tamano o duplicado)",
                detalle)


def _premium_suma(ctx):
    """Parte de las combinaciones Premium cuya suma cae en el 95% central de una extraccion aleatoria."""
    pc = ctx["json"]("data/premium_combos.json", {}) or {}
    dentro, total, p = 0, 0, []
    for nom, lot in sorted((pc.get("lotteries") or {}).items()):
        r = (ctx["loterias"].get(nom) or {}).get("rules")
        if not r:
            continue
        k, n = _kn(r)
        mu = k * (n + 1) / 2
        sd = math.sqrt(k * (n + 1) * (n - k) / 12)
        sumas = [sum(int(v) for v in c["main"]) for c in (lot.get("combos") or [])
                 if len(c.get("main") or []) == k]
        if not sumas:
            continue
        dentro += sum(1 for s in sumas if abs(s - mu) <= 1.96 * sd)
        total += len(sumas)
        p.append("%s suma %d-%d, azar media %.0f (95%%: %.0f-%.0f)"
                 % (_nombre(nom), min(sumas), max(sumas), mu, mu - 1.96 * sd, mu + 1.96 * sd))
    if not total:
        return _falta("sin combinaciones Premium con reglas")
    return _res(True, round(100 * dentro / total, 1), "% de combinaciones Premium dentro del 95% aleatorio (esperado ~95)",
                _corto(p))


def _dias_sorteo(ctx):
    """Dias de la semana en que sale cada loteria y porcentaje en sus dias oficiales."""
    p, cobs = [], []
    for nom, d in sorted(ctx["loterias"].items()):
        try:
            r = d["rules"]
            dias = r.get("draw_days") or r.get("days") or []
            c = Counter(_fecha(x[0]).weekday() for x in d["draws"])
        except Exception:  # noqa: BLE001
            continue
        usados = ",".join(DIAS[i] for i in sorted(c))
        if dias:
            cob = 100 * sum(v for i, v in c.items() if i in dias) / sum(c.values())
            cobs.append(cob)
            p.append("%s: %s; en dias oficiales %.1f%%" % (_nombre(nom), usados, cob))
        else:
            p.append("%s: %s; sin dias oficiales en reglas" % (_nombre(nom), usados))
    if not p:
        return _falta()
    if not cobs:
        return _res(False, 0, "", _corto(p))
    return _res(True, round(min(cobs), 1), "% de sorteos en sus dias oficiales (la peor loteria)", _corto(p))


def _historico(ctx):
    """Sorteos guardados por loteria y anos desde el primero."""
    hoy = _fecha(ctx["hoy"])
    total, p = 0, []
    for nom, d in sorted(ctx["loterias"].items()):
        ds = d.get("draws") or []
        if not ds:
            continue
        total += len(ds)
        primero = min(str(x[0]) for x in ds)
        anos = (hoy - _fecha(primero)).days / 365.25
        p.append("%s %d sorteos desde %s (%.1f anos)" % (_nombre(nom), len(ds), primero, anos))
    if not p:
        return _falta()
    return _res(True, total, "sorteos guardados (todas las loterias)", _corto(p))


def _serie_sin_bote(ctx):
    """Mayor racha de sorteos seguidos sin ganador de bote, segun botes.json."""
    lot = (ctx.get("botes") or {}).get("lotteries") or {}
    mx_global, p = 0, []
    for nom, d in sorted(lot.items()):
        h = sorted((x for x in d.get("history", []) if isinstance(x.get("winners"), int)),
                   key=lambda x: str(x.get("date")))
        if not h:
            continue
        racha = mx = 0
        for x in h:
            racha = racha + 1 if x["winners"] == 0 else 0
            mx = max(mx, racha)
        mx_global = max(mx_global, mx)
        p.append("%s: serie max %d, actual %d (%d registros)" % (_nombre(nom), mx, racha, len(h)))
    if not p:
        return _falta("sin historial de botes con ganadores")
    return _res(True, mx_global, "sorteos seguidos sin ganador de bote (max)", _corto(p))


def _seguro(fn):
    def envuelto(ctx):
        try:
            return fn(ctx)
        except Exception as e:  # noqa: BLE001
            return _falta("datos no validos: %s" % str(e)[:150])
    envuelto.__name__ = fn.__name__
    return envuelto


def _m(i, nombre, fn, area="investigacion"):
    return {"id": "est_" + i, "area": area, "nombre": nombre, "fn": _seguro(fn)}


MOTORES = [
    _m("ventanas_2sigma", "Numeros fuera de 2 sigma en 20, 50 y 200 sorteos", _ventanas),
    _m("intervalos_bote", "Dias entre registros con bote en subida", _intervalos_bote),
    _m("prob_al_menos_uno", "Probabilidad de acertar al menos un numero (1, 2 y k)", _prob_uno, "prediccion"),
    _m("dos_premios_menores", "Probabilidad de 2 o mas premios menores en 10 boletos", _dos_menores, "prediccion"),
    _m("coste_boletos", "Coste de 1, 10 y 100 boletos con probabilidad de premio mayor", _coste, "prediccion"),
    _m("boletos_para_50", "Boletos para 50% de probabilidad de premio mayor", _boletos_mitad, "prediccion"),
    _m("validacion_mitades", "Persistencia: frecuencias de la mitad antigua frente a la nueva", _mitades),
    _m("premium_formato", "Combinaciones Premium: rango, tamano y sin duplicados", _premium_formato),
    _m("premium_suma", "Combinaciones Premium frente a la suma aleatoria", _premium_suma),
    _m("dias_sorteo", "Dias de la semana de los sorteos y cobertura de dias oficiales", _dias_sorteo),
    _m("historico_loteria", "Tamano del historico y edad de cada loteria", _historico),
    _m("serie_sin_bote", "Mayor serie de sorteos sin ganador de bote", _serie_sin_bote),
]
