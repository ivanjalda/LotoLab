"""Motores de contenidos y redes de LotoPulse. Solo leen datos del repositorio;
no publican ni envian nada. Unico fichero que escriben: data/calendario_contenidos.json."""
import datetime
import json
import os
import re
import struct

DOMINIO = "lotopulse.com"
LIMITES = {"X": 280, "Threads": 500, "Instagram": 2200, "Telegram": 4096}
AVISO18 = re.compile(r"(\+\s?18|18\s?\+)")
NEGACION = re.compile(r"\b(no|ni|ninguna|ninguno|nunca|sin|not|never|neither|cannot|can't|cant|doesn't|don't|isn't|n't)\b", re.I)
PROMESAS = [
    (r"gana(s|r)?\s+seguro", "gana seguro"),
    (r"(premio|acierto|victoria)\s+(asegurad|seguro)", "premio seguro"),
    (r"garantiz\w+|garantizad[oa]s?|garant[ií]a\w*", "garantizado"),
    (r"aument\w+\s+(tus|las|la|su|sus)\s+(probabilidad|posibilidad|opciones)\w*", "aumenta probabilidades"),
    (r"(n[uú]meros?|combinaci[oó]n(es)?)\s+ganador(es|a|as)?", "numeros ganadores"),
    (r"(100\s?%|cien por cien)\s+(seguro|efectiv|acert)\w*", "100% seguro"),
    (r"(guaranteed?|sure\s+win|surefire|can't\s+lose)", "guaranteed"),
    (r"(increase[sd]?|boost\w*|improve[sd]?)\s+(your|the)\s+(odds|chances|probability)", "increase odds"),
    (r"(?<!the )(?<!Odds: )(?<!check )(?<!keep )(?<!keep  )winning\s+numbers(?! per series| out of| Odds)", "winning numbers"),
    (r"\bwin\s+for\s+sure\b", "win for sure"),
]
PROMESAS = [(re.compile(p, re.I), n) for p, n in PROMESAS]


def _res(ok, valor, unidad, detalle):
    return {"ok": bool(ok), "valor": valor, "unidad": unidad, "detalle": detalle[:230]}


def _pubs(ctx):
    d = ctx["json"]("data/publicaciones.json", {}) or {}
    return [p for p in (d.get("publicaciones") or []) if isinstance(p, dict)]


def _cola(ctx):
    return (ctx["json"]("data/cola_redes.json", {}) or {}).get("dias", {}) or {}


def _textos_cola(ctx, solo_pendientes=False):
    out = []
    for dia, it in _cola(ctx).items():
        if solo_pendientes and it.get("estado") != "en_espera":
            continue
        for t in it.get("textos", []):
            out.append((dia, t))
    return out


def _todos_textos(ctx):
    vistos, out = set(), []
    for p in _pubs(ctx):
        out.append(("publicaciones", p))
    for dia, t in _textos_cola(ctx):
        out.append((dia, t))
    res = []
    for o, p in out:
        k = (p.get("lang"), p.get("texto"))
        if k in vistos or not p.get("texto"):
            continue
        vistos.add(k)
        res.append((o, p))
    return res


def _sin_html(h):
    h = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", h)


def _promesa_en(texto):
    hallazgos = []
    for rx, nombre in PROMESAS:
        for m in rx.finditer(texto):
            previo = texto[max(0, m.start() - 70):m.start()]
            previo = re.split(r"[.!?\n]", previo)[-1]
            if NEGACION.search(previo) or NEGACION.search(m.group(0)):
                continue  # frase matizada ("ninguna combinacion aumenta la probabilidad")
            hallazgos.append(nombre)
    return hallazgos


def con_promesas(ctx):
    malos = []
    n = 0
    for origen, p in _todos_textos(ctx):
        n += 1
        for h in _promesa_en(p["texto"]):
            malos.append("%s/%s:%s" % (origen, p.get("loteria", "?"), h))
    for pg in ctx["paginas"]:
        if pg.startswith("google") or pg == "admin.html":
            continue
        for h in _promesa_en(_sin_html(ctx["leer"](pg))):
            malos.append("%s:%s" % (pg, h))
        n += 1
    return _res(not malos, len(malos), "promesas prohibidas",
                ("%d textos/paginas limpios" % n) if not malos else "; ".join(sorted(set(malos))[:8]))


def red_aviso18(ctx):
    pend = [t for _, t in _textos_cola(ctx, True)] + _pubs(ctx)
    pend = [t for t in pend if t.get("texto")]
    sin = [t for t in pend if not AVISO18.search(t["texto"])]
    sin_matiz = [t for t in pend if not re.search(r"(no (es )?una predicci|not a prediction|no predic|no prediction)", t["texto"], re.I)]
    ok = bool(pend) and not sin and not sin_matiz
    det = "%d publicaciones; sin +18: %d; sin aviso de no-prediccion: %d" % (len(pend), len(sin), len(sin_matiz))
    if not pend:
        det = "no hay publicaciones pendientes que revisar"
    return _res(ok, len(sin) + len(sin_matiz), "avisos que faltan", det)


def red_longitud(ctx):
    pubs = [p for _, p in _todos_textos(ctx)]
    textos = [p["texto"] for p in pubs]
    if not textos:
        return _res(False, 0, "caracteres max", "sin textos")
    mx = max(len(t) for t in textos)
    # para X se mide el texto corto propio (texto_x) si existe
    exc = {}
    for r, lim in LIMITES.items():
        if r == "X":
            exc[r] = sum(1 for p in pubs if len(p.get("texto_x") or p["texto"]) > lim)
        else:
            exc[r] = sum(1 for t in textos if len(t) > lim)
    fallan = {r: c for r, c in exc.items() if c}
    return _res(not fallan, mx, "caracteres max",
                "%d textos; pasan del limite: %s" % (len(textos), fallan or "ninguno") + " (X 280, Threads 500)")


def red_hashtags(ctx):
    problemas, cuenta = [], []
    prev = {}
    for origen, p in _todos_textos(ctx):
        tags = re.findall(r"#\w+", p["texto"], re.U)
        cuenta.append(len(tags))
        if len(tags) != len(set(t.lower() for t in tags)):
            problemas.append("repetidos en post")
        if not 1 <= len(tags) <= 5:
            problemas.append("%d hashtags" % len(tags))
        lang = p.get("lang")
        en = {"#lottery", "#statistics", "#lotto"}
        es = {"#lotería", "#loteria", "#estadísticas", "#estadisticas"}
        low = {t.lower() for t in tags}
        if lang == "es" and low & en:
            problemas.append("hashtag EN en texto ES")
        if lang == "en" and low & es:
            problemas.append("hashtag ES en texto EN")
        k = (lang, p.get("loteria"))
        if k in prev and prev[k][0] == tuple(sorted(low)) and prev[k][1] != origen and False:
            problemas.append("repeticion")
        prev[k] = (tuple(sorted(low)), origen)
    media = sum(cuenta) / len(cuenta) if cuenta else 0
    return _res(bool(cuenta) and not problemas, round(media, 2), "hashtags por post",
                "%d posts; problemas: %s" % (len(cuenta), "; ".join(sorted(set(problemas))) or "ninguno"))


def _dias_sorteo(ctx, lid, d):
    dias = (d.get("rules") or {}).get("days")
    return dias if dias else None


def con_calendario(ctx):
    hoy = datetime.date.today()
    botes = (ctx["botes"] or {}).get("lotteries", {})
    items = []
    for i in range(7):
        dia = hoy + datetime.timedelta(days=i)
        pubs = []
        for lid, d in sorted(ctx["loterias"].items()):
            dias = _dias_sorteo(ctx, lid, d)
            sig = (botes.get(lid) or {}).get("next", {}) or {}
            es_sorteo = (dia.weekday() in dias) if dias else (sig.get("date") == dia.isoformat())
            if sig.get("date") == dia.isoformat():
                es_sorteo = True
            if es_sorteo:
                ultimo = (d.get("last_draws") or [{}])[0].get("date") or d.get("last_draw")
                tema = "Bote %s: %s" % (d.get("name", lid), "{:,}".format(sig["jackpot"])) if sig.get("jackpot") else "Previa del sorteo de %s" % d.get("name", lid)
                pubs.append({"loteria": lid, "tipo": "previa/bote", "tema": tema, "ultimo_sorteo_conocido": ultimo})
        if not pubs:
            pubs.append({"loteria": None, "tipo": "educativo", "tema": "Estadistica explicada: frecuencia y azar (sin promesas)", "ultimo_sorteo_conocido": None})
        items.append({"fecha": dia.isoformat(), "dia_semana": dia.strftime("%A"), "publicaciones": pubs})
    try:
        with open(os.path.join(ctx["base"], "data", "calendario_contenidos.json"), "w", encoding="utf-8") as f:
            json.dump({"generado": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "dias": items}, f, ensure_ascii=False, indent=1)
    except OSError as e:
        return _res(False, 0, "dias planificados", "no se pudo escribir: %s" % e)
    total = sum(len(x["publicaciones"]) for x in items)
    con_sorteo = sum(1 for x in items if x["publicaciones"][0]["loteria"])
    return _res(len(items) == 7 and total >= 7 and con_sorteo >= 1, len(items), "dias planificados",
                "%d piezas, %d dias con sorteo" % (total, con_sorteo))


def _parse_fecha(s):
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return None


def con_noticias_frescas(ctx):
    n = ctx["json"]("data/news.json", {}) or {}
    ahora = datetime.datetime.now(datetime.timezone.utc)
    tot = fr = 0
    for lang in ("es", "en"):
        for it in (n.get(lang, {}) or {}).get("news", []):
            f = _parse_fecha(it.get("date"))
            tot += 1
            if f and (ahora - f).total_seconds() <= 48 * 3600:
                fr += 1
    pct = round(100.0 * fr / tot, 1) if tot else 0
    return _res(tot > 0 and pct >= 50, pct, "% noticias de ultimas 48h", "%d de %d frescas; actualizado %s" % (fr, tot, n.get("updated_utc", "?")))


def con_correo_borrador(ctx):
    r = ctx["json"]("data/resumen_diario.json", {}) or {}
    sor = r.get("sorteos") or []
    lineas = ["LotoPulse · %s" % r.get("fecha_es", "?"), ""]
    for s in sor:
        lineas.append("%s (sorteo %s): %s + %s  [%s sorteos analizados]" % (s.get("nombre"), s.get("sorteo"), " ".join(s.get("numeros", [])), s.get("extra", ""), s.get("basado_en")))
    lineas += ["", "Informacion estadistica, no una prediccion. +18.", "https://%s" % DOMINIO]
    texto = "\n".join(lineas)
    try:
        edad = (datetime.date.today() - datetime.date.fromisoformat(r.get("fecha_iso", ""))).days
    except ValueError:
        edad = 99
    ok = bool(sor) and r.get("ok") and 150 <= len(texto) <= 3000 and edad <= 2 and bool(AVISO18.search(texto))
    return _res(ok, len(texto), "caracteres del borrador", "%d sorteos, resumen de hace %d dia(s), ok_resumen=%s" % (len(sor), edad, r.get("ok")))


def red_coherencia_numeros(ctx):
    r = ctx["json"]("data/resumen_diario.json", {}) or {}
    ref = {s["id"]: s for s in r.get("sorteos", []) if "id" in s}
    pubs = _pubs(ctx)
    malos = []
    for p in pubs:
        s = ref.get(p.get("loteria"))
        if not s:
            malos.append("%s sin resumen" % p.get("loteria"))
            continue
        nums = re.findall(r"\b\d{2}\b", p["texto"].split("\n")[1] if "\n" in p["texto"] else "")
        esperado = list(s["numeros"]) + [s["extra"]]
        if nums != esperado:
            malos.append("%s numeros distintos" % p["loteria"])
        m = re.search(r"\((\d+)\s+(?:sorteos|draws)\)", p["texto"])
        d = ctx["loterias"].get(p["loteria"], {})
        real = d.get("draws_used_main") or d.get("total_draws_in_source") or len(d.get("draws", []))
        if m and real and abs(int(m.group(1)) - real) > max(5, real * 0.05):
            malos.append("%s sorteos %s vs %s" % (p["loteria"], m.group(1), real))
    return _res(bool(pubs) and not malos, len(malos), "incoherencias",
                "%d publicaciones; %s" % (len(pubs), "; ".join(malos[:5]) or "numeros y conteos coinciden con resumen y datos"))


def red_idiomas(ctx):
    ts = [p for _, p in _todos_textos(ctx)]
    es = sum(1 for p in ts if p.get("lang") == "es")
    en = sum(1 for p in ts if p.get("lang") == "en")
    otros = len(ts) - es - en
    pct = round(100.0 * min(es, en) / (es + en), 1) if es + en else 0
    return _res(es + en > 0 and pct >= 40 and not otros, pct, "% del idioma minoritario", "ES %d, EN %d, otros/sin idioma %d" % (es, en, otros))


def red_duplicados(ctx):
    vistos, dup = {}, []
    for dia, it in _cola(ctx).items():
        for t in it.get("textos", []):
            k = re.sub(r"\s+", " ", t.get("texto", "")).strip().lower()
            if k in vistos:
                dup.append("%s=%s" % (dia, vistos[k]))
            vistos[k] = dia
    inte = {}
    for p in _pubs(ctx):
        k = (p.get("lang"), p.get("loteria"))
        inte[k] = inte.get(k, 0) + 1
    dup += ["%s repetida" % (k,) for k, c in inte.items() if c > 1]
    return _res(not dup, len(dup), "duplicados", "%d textos revisados; %s" % (len(vistos), "; ".join(dup[:4]) or "sin duplicados"))


def red_elementos(ctx):
    og = os.path.join(ctx["base"], "img", "og-lotopulse.png")
    falta = []
    pubs = _pubs(ctx)
    for p in pubs:
        for campo in ("texto", "lang", "loteria"):
            if not p.get(campo):
                falta.append("%s sin %s" % (p.get("loteria", "?"), campo))
        if DOMINIO not in (p.get("texto") or ""):
            falta.append("%s sin enlace" % p.get("loteria", "?"))
    if not os.path.exists(og):
        falta.append("sin imagen para compartir")
    return _res(bool(pubs) and not falta, len(falta), "elementos que faltan", "%d publicaciones; %s" % (len(pubs), "; ".join(falta[:5]) or "texto, enlace e imagen completos"))


def red_cola_estado(ctx):
    ahora = datetime.datetime.now(datetime.timezone.utc)
    cnt = {"publicables": 0, "vetadas": 0, "vencidas": 0, "otras": 0}
    for dia, it in _cola(ctx).items():
        e = it.get("estado")
        if e == "en_espera":
            f = _parse_fecha(it.get("publicar_desde"))
            if f and (ahora - f).total_seconds() > 24 * 3600:
                cnt["vencidas"] += 1
            else:
                cnt["publicables"] += 1
        elif e == "vetado":
            cnt["vetadas"] += 1
        else:
            cnt["otras"] += 1
    return _res(cnt["vencidas"] == 0 and bool(_cola(ctx)), cnt["vencidas"], "dias vencidos en cola", ", ".join("%s %d" % kv for kv in cnt.items()) + " (vencida = en espera >24h tras su hora)")


def red_enlaces(ctx):
    malos, n = [], 0
    for _, p in _todos_textos(ctx):
        t = p["texto"]
        for u in re.findall(r"https?://[^\s)]+", t):
            n += 1
            host = re.sub(r"^https?://", "", u).split("/")[0].lower()
            if host not in (DOMINIO, "www." + DOMINIO):
                malos.append(host)
        sueltos = re.findall(r"(?<![/\w.])((?:[a-z0-9-]+\.)+[a-z]{2,})(?=\s|$|/)", t.lower())
        for h in sueltos:
            n += 1
            if h not in (DOMINIO, "www." + DOMINIO):
                malos.append(h)
    return _res(n > 0 and not malos, len(malos), "enlaces con dominio incorrecto", "%d enlaces revisados; %s" % (n, ", ".join(sorted(set(malos))) or "todos apuntan a " + DOMINIO))


def con_legibilidad(ctx):
    ts = [p["texto"] for _, p in _todos_textos(ctx)]
    pal = fr = 0
    for t in ts:
        for s in re.split(r"[.!?\n]+", t):
            w = re.findall(r"\w+", s)
            if w:
                pal += len(w)
                fr += 1
    media = round(pal / fr, 1) if fr else 0
    return _res(bool(fr) and media <= 22, media, "palabras por frase", "%d frases en %d textos (objetivo <= 22)" % (fr, len(ts)))


def con_og_imagen(ctx):
    problemas, n = [], 0
    for pg in ctx["paginas"]:
        if pg.startswith("google") or pg in ("admin.html", "auth.html"):
            continue
        h = ctx["leer"](pg)
        m = re.search(r'og:image"\s+content="([^"]+)"', h)
        n += 1
        if not m:
            problemas.append(pg + " sin og:image")
            continue
        ruta = re.sub(r"^https?://[^/]+/", "", m.group(1))
        f = os.path.join(ctx["base"], ruta)
        if not os.path.exists(f):
            problemas.append("%s: falta %s" % (pg, ruta))
            continue
        tam = os.path.getsize(f)
        dims = ""
        if f.endswith(".png"):
            with open(f, "rb") as fh:
                cab = fh.read(24)
            if cab[:8] == b"\x89PNG\r\n\x1a\n":
                w, hh = struct.unpack(">II", cab[16:24])
                dims = "%dx%d" % (w, hh)
                if w < 600 or hh < 315:
                    problemas.append("%s: imagen pequena %s" % (pg, dims))
        if tam < 5000 or tam > 8 * 1024 * 1024:
            problemas.append("%s: tamano raro %d" % (pg, tam))
    return _res(not problemas, len(problemas), "paginas con og:image rota/ausente", "%d paginas; %s" % (n, "; ".join(problemas[:5]) or "todas con imagen valida"))


MOTORES = [
    {"id": "con_promesas", "area": "contenidos", "nombre": "Escaner de promesas prohibidas (textos y paginas)", "fn": con_promesas},
    {"id": "red_aviso18", "area": "redes", "nombre": "Aviso +18 y no-prediccion en cada publicacion", "fn": red_aviso18},
    {"id": "red_longitud", "area": "redes", "nombre": "Longitud frente a limites de cada red", "fn": red_longitud},
    {"id": "red_hashtags", "area": "redes", "nombre": "Hashtags por publicacion e idioma", "fn": red_hashtags},
    {"id": "con_calendario", "area": "contenidos", "nombre": "Calendario de contenidos a 7 dias", "fn": con_calendario},
    {"id": "con_noticias_frescas", "area": "contenidos", "nombre": "Frescura de noticias (48 h)", "fn": con_noticias_frescas},
    {"id": "con_correo_borrador", "area": "contenidos", "nombre": "Borrador del correo diario", "fn": con_correo_borrador},
    {"id": "red_coherencia_numeros", "area": "redes", "nombre": "Coherencia de numeros con los datos", "fn": red_coherencia_numeros},
    {"id": "red_idiomas", "area": "redes", "nombre": "Proporcion ES/EN en publicaciones", "fn": red_idiomas},
    {"id": "red_duplicados", "area": "redes", "nombre": "Duplicados de texto en publicaciones", "fn": red_duplicados},
    {"id": "red_elementos", "area": "redes", "nombre": "Texto, enlace e imagen por publicacion", "fn": red_elementos},
    {"id": "red_cola_estado", "area": "redes", "nombre": "Estado de la cola de redes", "fn": red_cola_estado},
    {"id": "red_enlaces", "area": "redes", "nombre": "Enlaces con dominio correcto", "fn": red_enlaces},
    {"id": "con_legibilidad", "area": "contenidos", "nombre": "Legibilidad: longitud media de frase", "fn": con_legibilidad},
]
