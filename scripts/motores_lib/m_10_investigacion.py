"""Motores de investigacion: analisis estadistico DESCRIPTIVO de los sorteos.

Ninguno predice ni aumenta la probabilidad de ganar: cada sorteo es independiente.
'ok' significa que se calculo con datos validos, no que haya 'senal'.
"""
import datetime
import math
from collections import Counter
from itertools import combinations


def _era(d):
    """(sorteos con reglas actuales, k, N) o None si la estructura no sirve."""
    try:
        r = d["rules"]
        k, n = int(r["main_count"]), int(r["main_max"])
        desde = r.get("main_from") or r.get("era_from") or ""
        out = []
        for x in d["draws"]:
            nums = x[1]
            if str(x[0]) >= desde and isinstance(nums, list) and len(nums) == k:
                out.append((str(x[0]), [int(v) for v in nums]))
        return out, k, n
    except Exception:  # noqa: BLE001
        return None


def _todas(ctx, minimo=30):
    res = {}
    for nom, d in ctx["loterias"].items():
        e = _era(d)
        if e and len(e[0]) >= minimo:
            res[nom] = e
    return res


def _falta(msg="sin loterias con datos suficientes"):
    return {"ok": False, "valor": 0, "unidad": "", "detalle": msg}


def _corto(partes):
    return "; ".join(partes)[:230]


def _frec(sorteos, n):
    c = Counter()
    for _, nums in sorteos:
        c.update(nums)
    return [c.get(i, 0) for i in range(1, n + 1)]


def _chi2(ctx):
    tot, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        f = _frec(s, n)
        esp = len(s) * k / n
        x2 = sum((o - esp) ** 2 / esp for o in f)
        df = n - 1
        umbral = df + 3 * math.sqrt(2 * df)  # ~ percentil 99.9 aprox.
        tot.append(x2 / df)
        p.append("%s %.2f/gl (umbral %.2f)" % (nom[3:], x2 / df, umbral / df))
    if not tot:
        return _falta()
    return {"ok": True, "valor": round(max(tot), 3), "unidad": "chi2/gl maximo", "detalle": _corto(p)}


def _deriva(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx, 150).items():
        rec, ant = s[-100:], s[:-100]
        fr, fa = _frec(rec, n), _frec(ant, n)
        pr = [x / (len(rec) * k) for x in fr]
        pa = [x / (len(ant) * k) for x in fa]
        base = 1.0 / n
        se = math.sqrt(base * (1 - base) / (len(rec) * k))
        z = max(abs(a - b) / se for a, b in zip(pr, pa))
        res.append(z)
        p.append("%s zmax %.1f" % (nom[3:], z))
    if not res:
        return _falta("hacen falta mas de 150 sorteos")
    return {"ok": True, "valor": round(max(res), 2), "unidad": "z max (100 ultimos vs previos)", "detalle": _corto(p)}


def _ausencia(ctx):
    mejor, p = 0, []
    for nom, (s, k, n) in _todas(ctx).items():
        racha = {i: 0 for i in range(1, n + 1)}
        mx = 0
        for _, nums in s:
            ss = set(nums)
            for i in racha:
                racha[i] = 0 if i in ss else racha[i] + 1
                mx = max(mx, racha[i])
        mejor = max(mejor, mx)
        p.append("%s %d (esperado medio %.1f)" % (nom[3:], mx, n / k))
    if not p:
        return _falta()
    return {"ok": True, "valor": mejor, "unidad": "sorteos sin salir (max)", "detalle": _corto(p)}


def _repetidos(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        obs = [len(set(a[1]) & set(b[1])) for a, b in zip(s, s[1:])]
        m = sum(obs) / len(obs)
        esp = k * k / n
        res.append(m)
        p.append("%s %.2f vs %.2f esp." % (nom[3:], m, esp))
    if not res:
        return _falta()
    return {"ok": True, "valor": round(sum(res) / len(res), 3), "unidad": "repetidos medios por sorteo", "detalle": _corto(p)}


def _parimpar(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        impares_n = (n + 1) // 2
        bajos_n = n // 2
        z = []
        for etiqueta, cuenta in (("impar", lambda v: v % 2 == 1), ("bajo", lambda v: v <= n // 2)):
            tam = impares_n if etiqueta == "impar" else bajos_n
            esp = k * tam / n
            var = k * (tam / n) * (1 - tam / n) * (n - k) / (n - 1)
            m = sum(sum(1 for v in nums if cuenta(v)) for _, nums in s) / len(s)
            z.append((m - esp) / math.sqrt(var / len(s)))
        res.append(max(abs(a) for a in z))
        p.append("%s z impar %.1f, bajo %.1f" % (nom[3:], z[0], z[1]))
    if not res:
        return _falta()
    return {"ok": True, "valor": round(max(res), 2), "unidad": "|z| max pares/impares y bajos/altos", "detalle": _corto(p)}


def _suma(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        esp = k * (n + 1) / 2
        var = k * (n + 1) * (n - k) / 12
        m = sum(sum(x) for _, x in s) / len(s)
        z = (m - esp) / math.sqrt(var / len(s))
        res.append(abs(z))
        p.append("%s media %.1f vs %.1f (z %.1f)" % (nom[3:], m, esp, z))
    if not res:
        return _falta()
    return {"ok": True, "valor": round(max(res), 2), "unidad": "|z| max de la suma", "detalle": _corto(p)}


def _consecutivos(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        sin = math.comb(n - k + 1, k) / math.comb(n, k)
        esp = 1 - sin
        obs = sum(1 for _, x in s if any(b - a == 1 for a, b in zip(sorted(x), sorted(x)[1:]))) / len(s)
        res.append(obs)
        p.append("%s %.0f%% vs %.0f%% esp." % (nom[3:], obs * 100, esp * 100))
    if not res:
        return _falta()
    return {"ok": True, "valor": round(100 * sum(res) / len(res), 1), "unidad": "% sorteos con consecutivos", "detalle": _corto(p)}


def _terminaciones(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        cnt = Counter(i % 10 for i in range(1, n + 1))
        obs = Counter(v % 10 for _, x in s for v in x)
        tot = len(s) * k
        x2 = sum((obs.get(d, 0) - tot * cnt[d] / n) ** 2 / (tot * cnt[d] / n) for d in cnt)
        res.append(x2 / 9)
        p.append("%s chi2/gl %.2f" % (nom[3:], x2 / 9))
    if not res:
        return _falta()
    return {"ok": True, "valor": round(max(res), 3), "unidad": "chi2/gl max terminaciones", "detalle": _corto(p)}


def _parejas(ctx):
    res, p = [], []
    for nom, (s, k, n) in _todas(ctx).items():
        c = Counter()
        for _, x in s:
            c.update(combinations(sorted(x), 2))
        q = k * (k - 1) / (n * (n - 1))
        esp = len(s) * q
        sd = math.sqrt(len(s) * q * (1 - q))
        par, o = max(c.items(), key=lambda kv: kv[1])
        z = (o - esp) / sd
        res.append(z)
        p.append("%s %d-%d x%d (esp %.1f, z %.1f)" % (nom[3:], par[0], par[1], o, esp, z))
    if not res:
        return _falta()
    return {"ok": True, "valor": round(max(res), 2), "unidad": "z de la pareja mas frecuente", "detalle": _corto(p) + " (hay muchas parejas: algun z alto es normal)"}


def _bote(ctx):
    try:
        res = []
        for nom, d in (ctx.get("botes") or {}).get("lotteries", {}).items():
            h = [x for x in d.get("history", []) if isinstance(x.get("jackpot"), (int, float))]
            if len(h) >= 2:
                j = [x["jackpot"] for x in h]
                res.append("%s %d pts, %.0f->%.0f M, max %.0f M" % (nom[3:], len(j), j[0] / 1e6, j[-1] / 1e6, max(j) / 1e6))
                var = (j[-1] / j[0] - 1) * 100 if j[0] else 0
        if not res:
            return _falta("sin historial de botes")
        return {"ok": True, "valor": round(var, 1), "unidad": "% variacion bote (ultima serie)", "detalle": _corto(res)}
    except Exception as e:  # noqa: BLE001
        return _falta("botes ilegibles: %s" % str(e)[:80])


def _fecha(t):
    return datetime.date.fromisoformat(str(t)[:10])


def _edad(ctx):
    try:
        hoy = _fecha(ctx["hoy"])
        ed = {nom[3:]: (hoy - _fecha(d["draws"][-1][0])).days for nom, d in ctx["loterias"].items() if d.get("draws")}
        if not ed:
            return _falta()
        return {"ok": True, "valor": max(ed.values()), "unidad": "dias desde el ultimo sorteo (max)",
                "detalle": _corto("%s %dd" % kv for kv in sorted(ed.items()))}
    except Exception as e:  # noqa: BLE001
        return _falta("fechas invalidas: %s" % str(e)[:80])


def _cobertura(ctx):
    try:
        p, mx = [], 0
        for nom, d in ctx["loterias"].items():
            fs = sorted(set(_fecha(x[0]) for x in d["draws"] if str(x[0]) >= str((d.get("rules") or {}).get("main_from") or (d.get("rules") or {}).get("era_from") or "")))
            if len(fs) < 3:
                continue
            gaps = [(b - a).days for a, b in zip(fs, fs[1:])]
            g = max(gaps)
            mx = max(mx, g)
            p.append("%s max %dd, >10d: %d" % (nom[3:], g, sum(1 for x in gaps if x > 10)))
        if not p:
            return _falta()
        return {"ok": True, "valor": mx, "unidad": "dias del mayor hueco entre sorteos", "detalle": _corto(p)}
    except Exception as e:  # noqa: BLE001
        return _falta("fechas invalidas: %s" % str(e)[:80])


def _probs(ctx):
    esperado = {"us_powerball": 292201338, "us_megamillions": 290472336}
    p, bien = [], 0
    for nom, d in ctx["loterias"].items():
        try:
            r = d["rules"]
            tot = math.comb(int(r["main_max"]), int(r["main_count"])) * int(r.get("bonus_max") or 1)
        except Exception:  # noqa: BLE001
            continue
        if nom in esperado:
            bien += 1 if tot == esperado[nom] else 0
            p.append("%s %s" % (nom[3:], "ok" if tot == esperado[nom] else "DIFIERE %d" % tot))
        else:
            p.append("%s 1 en %d" % (nom[3:], tot))
    ok = bien == len([n for n in esperado if n in ctx["loterias"]]) and bool(p)
    return {"ok": ok, "valor": bien, "unidad": "cifras oficiales verificadas", "detalle": _corto(p)}


def _calidad(ctx):
    malos, total, p = 0, 0, []
    for nom, d in ctx["loterias"].items():
        e = _era(d)
        if not e:
            continue
        s, k, n = e
        m = sum(1 for _, x in s if len(set(x)) != k or any(v < 1 or v > n for v in x))
        malos += m
        total += len(s)
        p.append("%s %d/%d" % (nom[3:], m, len(s)))
    if not total:
        return _falta()
    return {"ok": True, "valor": malos, "unidad": "sorteos con numeros fuera de rango o repetidos", "detalle": _corto(p)}


def _m(i, nombre, fn, area="investigacion"):
    return {"id": "inv_" + i, "area": area, "nombre": nombre, "fn": fn}


MOTORES = [
    _m("chi2_uniformidad", "Chi-cuadrado de uniformidad por loteria", _chi2),
    _m("deriva_frecuencias", "Deriva de frecuencias: 100 ultimos vs previos", _deriva),
    _m("ausencia_maxima", "Racha maxima de ausencia por numero", _ausencia),
    _m("repetidos_previo", "Numeros repetidos del sorteo anterior", _repetidos),
    _m("paridad_altura", "Pares/impares y bajos/altos frente a lo esperado", _parimpar),
    _m("suma_combinacion", "Suma de la combinacion frente a la normal esperada", _suma),
    _m("consecutivos", "Sorteos con numeros consecutivos frente a lo esperado", _consecutivos),
    _m("terminaciones", "Concentracion por terminaciones", _terminaciones),
    _m("parejas_desviacion", "Pareja con mayor desviacion sobre lo esperado", _parejas),
    _m("evolucion_bote", "Evolucion del bote", _bote),
    _m("edad_datos", "Edad de los datos", _edad),
    _m("cobertura_fechas", "Cobertura de sorteos: huecos de fechas", _cobertura),
    _m("probabilidades_exactas", "Autocomprobacion de probabilidades exactas", _probs, "prediccion"),
    _m("calidad_datos", "Calidad de datos: rangos y duplicados", _calidad),
]
