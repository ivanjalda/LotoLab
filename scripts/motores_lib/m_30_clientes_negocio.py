"""Motores de clientes, retencion, precios y recuperacion de LotoPulse.

Solo detectan: no tocan Stripe, precios ni paginas. El unico archivo que
se escribe es data/motores_hashes.json (motor rec_copia).
"""
import datetime
import glob
import hashlib
import json
import os
import re

PAGINAS_NO_CONTENIDO = {"googleca7daaefe3656615.html", "admin.html", "auth.html"}
NUM = r"(\d+(?:[.,]\d+)?)"


def _fecha(txt):
    try:
        return datetime.datetime.strptime(str(txt)[:10], "%Y-%m-%d").date()
    except Exception:  # noqa: BLE001
        return None


def _hoy(ctx):
    return _fecha(ctx["hoy"]) or datetime.date.today()


def _ahora_utc():
    return datetime.datetime.now(datetime.timezone.utc)


def _res(ok, valor, unidad, detalle):
    return {"ok": bool(ok), "valor": valor, "unidad": unidad, "detalle": detalle}


def _contenido(ctx):
    return [p for p in ctx["paginas"] if p not in PAGINAS_NO_CONTENIDO]


def _bloque_idioma(js, lang):
    """Texto del bloque '<lang>: {' de chat.js hasta el siguiente idioma."""
    m = re.search(r"\b" + lang + r"\s*:\s*\{", js)
    if not m:
        return ""
    otros = [x.start() for x in re.finditer(r"\b(?:es|en)\s*:\s*\{", js) if x.start() > m.start()]
    return js[m.start():(otros[0] if otros else len(js))]


def _preguntas(bloque):
    ini = bloque.find("faq:")
    return re.findall(r"\{\s*k\s*:\s*\[", bloque[ini:] if ini >= 0 else "")


# 1
def _precio(ctx):
    esperado = None
    for p in (ctx["json"]("yarvis/negocio.json", {}) or {}).get("productos", []):
        if "premium" in str(p.get("nombre", "")).lower():
            esperado = p.get("precio")
    cifras = {}
    for f in ("premium.html", "cuenta.html", "index.html", "chat.js"):
        for linea in ctx["leer"](f).splitlines():
            bajo = linea.lower()
            if "premium" not in bajo or not re.search(r"/\s*mes|al mes|a month|/month|per month|mensual|monthly", bajo):
                continue
            for m in re.finditer(r"\$\s?" + NUM + r"|" + NUM + r"\s?\$", linea):
                v = float((m.group(1) or m.group(2)).replace(",", "."))
                if 0 < v < 100:
                    cifras.setdefault(f, set()).add(v)
    todas = set().union(*cifras.values()) if cifras else set()
    dif = [v for v in todas if esperado is None or abs(v - float(esperado)) > 0.001]
    ok = bool(cifras) and not dif and len(todas) == 1
    det = "negocio.json=%s; " % esperado + "; ".join("%s=%s" % (f, sorted(v)) for f, v in sorted(cifras.items()))
    return _res(ok, len(todas), "precios distintos", det or "no se encontro ningun precio de Premium")


# 2
def _cta(ctx):
    pags = _contenido(ctx)
    con = [p for p in pags if re.search(r"/(?:cuenta|premium)\.html", ctx["leer"](p))]
    sin = [p for p in pags if p not in con]
    pct = round(100.0 * len(con) / len(pags), 1) if pags else 0
    return _res(pct >= 90, pct, "% paginas con CTA", "sin enlace a cuenta/premium: " + (", ".join(sin) or "ninguna"))


# 3
def _embudo(ctx):
    idx = ctx["leer"]("index.html")
    a_cuenta = len(re.findall(r'href="/cuenta\.html', idx))
    a_prem = len(re.findall(r'href="/premium\.html', idx))
    if a_cuenta:
        clics = 1
    elif a_prem and re.search(r"/cuenta\.html", ctx["leer"]("premium.html")):
        clics = 2
    else:
        clics = 99
    return _res(clics <= 2, clics, "clics hasta el alta",
                "portada: %d enlaces a cuenta, %d a premium" % (a_cuenta, a_prem))


# 4
def _chat_faq(ctx):
    js = ctx["leer"]("chat.js")
    es, en = len(_preguntas(_bloque_idioma(js, "es"))), len(_preguntas(_bloque_idioma(js, "en")))
    return _res(es >= 10 and es == en, es + en, "preguntas FAQ", "ES=%d EN=%d (paridad %s)" % (es, en, "si" if es == en else "NO"))


# 5
OBLIG = {
    "precio": r"price|cost|precio|cuesta|cu[aá]nto",
    "cancelar": r"cancel|baja",
    "probabilidades": r"odds|probab|chance|azar",
    "telegram": r"telegram",
    "privacidad": r"privac|privacy|datos personales|personal data",
    "edad": r"edad|\bage\b|18\+|adult|mayor",
}


def _chat_obligatorias(ctx):
    js = ctx["leer"]("chat.js")
    faltan = []
    for lang in ("es", "en"):
        claves = " ".join(re.findall(r"k\s*:\s*\[([^\]]*)\]", _bloque_idioma(js, lang))).lower()
        for tema, rx in OBLIG.items():
            if not re.search(rx, claves):
                faltan.append("%s/%s" % (lang, tema))
    return _res(not faltan, len(faltan), "temas sin pregunta", "faltan: " + (", ".join(faltan) or "ninguno"))


# 6
def _pago(ctx):
    m = re.search(r"const\s+PAY\s*=\s*([\"'])(.*?)\1", ctx["leer"]("premium.html"))
    pay = m.group(2).strip() if m else ""
    neg = ""
    for p in (ctx["json"]("yarvis/negocio.json", {}) or {}).get("productos", []):
        neg = neg or str(p.get("enlace_pago", "")).strip()
    ok = bool(pay)
    return _res(ok, 1 if ok else 0, "enlace de pago activo",
                "PAY en premium.html: %s; negocio.json: %s" % ("configurado" if pay else "vacio (nadie puede pagar)", "configurado" if neg else "vacio"))


# 7
def _botes(ctx):
    hoy = _hoy(ctx)
    lots = (ctx["botes"] or {}).get("lotteries", {})
    partes, n, sin_fecha = [], 0, []
    for nombre, d in sorted(lots.items()):
        sig = d.get("next") or {}
        bote = sig.get("jackpot") or 0
        umbral = 1000 if bote >= 1e9 else 500 if bote >= 5e8 else 100 if bote >= 1e8 else 0
        f = _fecha(sig.get("date"))
        if not f or f < hoy:
            sin_fecha.append(nombre)
        if umbral:
            n += 1
            partes.append("%s %dM (umbral %dM) sorteo %s" % (nombre, bote // 1000000, umbral, sig.get("date")))
    det = "; ".join(partes) or "ningun bote supera 100M"
    if sin_fecha:
        det += "; proximo sorteo vencido/ausente: " + ", ".join(sin_fecha)
    return _res(bool(lots) and not sin_fecha, n, "candidatos a aviso de bote", det)


# 8
def _antiguedad(ctx):
    hoy = _hoy(ctx)
    viejos, total = [], 0
    for ruta in sorted(glob.glob(os.path.join(ctx["base"], "data", "*.json"))):
        nombre = os.path.basename(ruta)
        d = ctx["json"]("data/" + nombre, None)
        f = None
        if isinstance(d, dict):
            for k in ("generated_utc", "checked_utc", "generado_utc", "actualizado", "fecha", "updated"):
                if d.get(k):
                    f = _fecha(d[k])
                    break
        if f is None:
            f = datetime.date.fromtimestamp(os.path.getmtime(ruta))
        total += 1
        dias = (hoy - f).days
        if dias > 3:
            viejos.append("%s(%dd)" % (nombre, dias))
    return _res(not viejos, len(viejos), "archivos atrasados >3 dias",
                "de %d: " % total + (", ".join(viejos) or "todos al dia"))


# 9
def _ejecuciones(ctx):
    est = ctx["json"]("yarvis/estado.json", {}) or {}
    rev = ctx["json"]("data/revision.json", {}) or {}
    mal = ["%s=%s" % (k, v.get("resultado")) for k, v in (est.get("ejecuciones") or {}).items() if v.get("resultado") != "success"]
    fallos = sum(int(v.get("fallos_recientes") or 0) for v in (est.get("ejecuciones") or {}).values())
    if rev and not rev.get("ok", True):
        mal.append("revision.json con %d errores" % len(rev.get("errors", [])))
    return _res(not mal, len(mal), "ejecuciones con problema",
                "fallos recientes: %d; " % fallos + (", ".join(mal) or "ultimas ejecuciones correctas"))


# 10
def _copia(ctx):
    datos = os.path.join(ctx["base"], "data")
    ahora, total = {}, 0
    for ruta in sorted(glob.glob(os.path.join(datos, "*.json"))):
        n = os.path.basename(ruta)
        if n in ("motores.json", "motores_hashes.json"):
            continue
        with open(ruta, "rb") as f:
            b = f.read()
        total += len(b)
        ahora[n] = hashlib.sha256(b).hexdigest()
    previo = (ctx["json"]("data/motores_hashes.json", {}) or {}).get("hashes", {})
    cambiados = sorted(n for n in ahora if previo and previo.get(n) != ahora[n])
    perdidos = sorted(n for n in previo if n not in ahora)
    resumen = {"fecha": ctx["hoy"], "archivos": len(ahora), "bytes": total,
               "cambiados": len(cambiados), "perdidos": perdidos, "hashes": ahora}
    with open(os.path.join(datos, "motores_hashes.json"), "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=1)
    return _res(not perdidos, len(cambiados), "archivos cambiados",
                "%d archivos, %.1f KB; perdidos: %s; %s" % (len(ahora), total / 1024.0, ", ".join(perdidos) or "ninguno",
                                                             "primera copia" if not previo else "comparado con copia anterior"))


# 11
def _fuentes(ctx):
    d = ctx["json"]("data/pruebas_fuentes.json", {}) or {}
    pruebas = d.get("pruebas", [])
    mal = [p.get("nombre", "?") for p in pruebas if p.get("estado") != 200]
    f = _fecha(d.get("generado_utc"))
    edad = (_hoy(ctx) - f).days if f else None
    viejo = edad is None or edad > 3
    det = "%d fuentes, no 200: %s; prueba de hace %s dias" % (len(pruebas), ", ".join(mal) or "ninguna", edad)
    return _res(bool(pruebas) and not mal and not viejo, len(mal), "fuentes caidas", det)


# 12
def _competencia(ctx):
    d = ctx["json"]("data/competencia.json", {}) or {}
    huecos = d.get("huecos") or []
    f = _fecha(d.get("fecha"))
    edad = (_hoy(ctx) - f).days if f else None
    ok = bool(d) and not huecos and d.get("competidores_leidos", 0) > 0 and edad is not None and edad <= 3
    return _res(ok, len(huecos), "huecos frente a competencia",
                "competidores leidos: %s; huecos: %s; ventajas: %s" % (d.get("competidores_leidos"), ", ".join(map(str, huecos)) or "ninguno", ", ".join(d.get("ventajas_nuestras", [])) or "-"))


# 13
def _cola(ctx):
    dias = (ctx["json"]("data/cola_redes.json", {}) or {}).get("dias", {})
    ahora = _ahora_utc()
    pend, venc = 0, []
    for dia, v in sorted(dias.items()):
        if v.get("estado") != "en_espera":
            continue
        pend += 1
        try:
            t = datetime.datetime.strptime(v["publicar_desde"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
            if t < ahora - datetime.timedelta(hours=6):
                venc.append(dia)
        except Exception:  # noqa: BLE001
            venc.append(dia)
    return _res(not venc, pend, "tandas pendientes",
                "%d dias en cola; vencidas (>6 h sin publicar): %s" % (len(dias), ", ".join(venc) or "ninguna"))


# 14
def _legal(ctx):
    problemas = []
    for f in ("privacidad.html", "terminos.html"):
        if not os.path.exists(os.path.join(ctx["base"], f)):
            problemas.append("falta " + f)
    rotos = set()
    for p in ctx["paginas"]:
        for h in re.findall(r'href="(/(?:privacidad|terminos|privacy|terms)[^"#]*)"', ctx["leer"](p)):
            if not os.path.exists(os.path.join(ctx["base"], h.split("?")[0].lstrip("/"))):
                rotos.add(h)
    if rotos:
        problemas.append("enlaces rotos: " + ", ".join(sorted(rotos)))
    correos = set()
    for f in list(ctx["paginas"]) + ["chat.js"]:
        correos.update(re.findall(r"[\w.-]+@(?:lotopulse\.com|gmail\.com)", ctx["leer"](f)))
    if len(correos - {"community16jalda@gmail.com", "redes@lotopulse.com"}) > 0 or "community16jalda@gmail.com" not in correos:
        problemas.append("correos de contacto distintos: " + ", ".join(sorted(correos)))
    return _res(not problemas, len(problemas), "problemas legales/contacto", "; ".join(problemas) or "privacidad, terminos y contacto coherentes")


MOTORES = [
    {"id": "pre_precio_coherente", "area": "precios", "nombre": "Precio de Premium igual en todas las paginas", "fn": _precio},
    {"id": "cli_cta_paginas", "area": "clientes", "nombre": "Paginas de contenido con enlace a cuenta o Premium", "fn": _cta},
    {"id": "cli_embudo_clics", "area": "clientes", "nombre": "Clics de la portada al alta", "fn": _embudo},
    {"id": "cli_chat_faq", "area": "clientes", "nombre": "Cobertura y paridad ES/EN de las FAQ del chat", "fn": _chat_faq},
    {"id": "cli_chat_obligatorias", "area": "clientes", "nombre": "Preguntas obligatorias presentes en el chat", "fn": _chat_obligatorias},
    {"id": "pre_enlace_pago", "area": "precios", "nombre": "Enlace de pago de Premium configurado", "fn": _pago},
    {"id": "ret_botes_aviso", "area": "retencion", "nombre": "Botes candidatos a aviso por correo", "fn": _botes},
    {"id": "rec_antiguedad_datos", "area": "recuperacion", "nombre": "Archivos de datos atrasados", "fn": _antiguedad},
    {"id": "rec_ejecuciones", "area": "recuperacion", "nombre": "Exito de las ultimas ejecuciones y revision", "fn": _ejecuciones},
    {"id": "rec_copia", "area": "recuperacion", "nombre": "Copia de seguridad por hash de data/*.json", "fn": _copia},
    {"id": "rec_fuentes", "area": "recuperacion", "nombre": "Estado de las fuentes de datos", "fn": _fuentes},
    {"id": "cli_competencia", "area": "clientes", "nombre": "Huecos abiertos frente a la competencia", "fn": _competencia},
    {"id": "ret_cola_redes", "area": "retencion", "nombre": "Salud de la cola de publicaciones en redes", "fn": _cola},
    {"id": "cli_legal_contacto", "area": "clientes", "nombre": "Privacidad, terminos y correo de contacto coherentes", "fn": _legal},
]
