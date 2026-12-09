# -*- coding: utf-8 -*-
"""Motores de la especialidad de cada negocio. Cada repositorio activa solo los suyos (campo «motores» de negocio.json)."""
import datetime
import json
import re
import unicodedata

from base import *


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# ------------------------------------------------------------------ comun: enlaces legales en el pie
@motor("leg_enlaces_legales", "cumplimiento", "Anade enlaces a privacidad y terminos al pie de las paginas que no los tienen (cumplimiento y confianza).", aplica=True)
def leg_enlaces_legales(ctx):
    cfg = ctx.cfg.get("enlaces_legales", {})
    if not cfg:
        return R("sin enlaces legales configurados", 0, 0)
    rx = re.compile(cfg.get("detectar", r"privacid|privacy|terminos|terms|condicion"), re.I)
    ap_rx = re.compile(cfg.get("aplicar_a", r".*"))
    ctx.limite = max(ctx.limite, int(cfg.get("por_dia", 100)))

    def tr(html, p):
        if tiene_marca(html, "legales"):
            return None
        if rx.search(" ".join(p.enlaces)):
            return None
        links = cfg.get(p.lang) or cfg.get("en") or cfg.get("es")
        li = " · ".join('<a href="%s">%s</a>' % (esc(h), esc(t)) for t, h in links)
        b = bloque_marcado("legales", '<nav aria-label="Legal" style="width:100%%;padding:12px clamp(16px,3vw,48px);font-size:.85rem;opacity:.85">%s · %s</nav>' % (li, esc(ctx.cfg.get("titular", "Community16 LLC"))))
        return insertar_antes(html, "</body>", b)
    cand = [p for p in ctx.sitio.paginas() if ap_rx.search(p.ruta) and p.palabras > 100 and not rx.search(" ".join(p.enlaces))]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con enlaces legales anadidos; %d aun sin ellos" % (n, max(0, len(cand) - n)), len(cand), 0)


# ------------------------------------------------------------------ VisaGlobo
@motor("visa_pares_sin_guia", "negocio", "Cruza la matriz de rutas (origen-destino) con las guias publicadas y lista las que faltan.", ventas=True)
def visa_pares_sin_guia(ctx):
    c = leer_json("data/countries.json", {}) or {}
    m = leer_json("data/visa_matrix.json", {}) or {}
    nombres = {x["code"]: x for x in c.get("origins", []) + c.get("destinations", [])}
    arch = ctx.sitio.conjunto()
    faltan = []
    n = 0
    for par, tipo in (m.get("matrix") or {}).items():
        a, b = par.split("-")
        if tipo == "own" or a not in nombres or b not in nombres:
            continue
        n += 1
        f = "guias/es/de-%s-a-%s.html" % (slug(nombres[a]["es"]), slug(nombres[b]["es"]))
        if f not in arch:
            faltan.append(par)
    ctx.estado("visa_pares_sin_guia", {"pares": n, "sin_guia": len(faltan), "ejemplos": faltan[:40]})
    return R("%d de %d rutas sin guia propia" % (len(faltan), n), len(faltan), 1 if faltan else 0, top=("Crear guias para %d rutas sin pagina" % len(faltan)) if faltan else None)


@motor("visa_verificado_vencido", "negocio", "Cola de refresco: guias cuya fecha «Verificado el» tiene mas de 60 dias (hay que volver a comprobar la fuente oficial).")
def visa_verificado_vencido(ctx):
    lim = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    viejas = []
    for p in ctx.sitio.paginas():
        m = re.search(r"(?:Verificado el|Verified on|Verificado:|Verified:)\s*(20\d\d-\d\d-\d\d)", p.texto)
        if m and m.group(1) < lim:
            viejas.append((p.ruta, m.group(1)))
    viejas.sort(key=lambda x: x[1])
    ctx.estado("visa_verificado_vencido", {"limite": lim, "vencidas": len(viejas), "mas_antiguas": viejas[:40]})
    return R("%d guias con verificacion anterior a %s" % (len(viejas), lim), len(viejas), 1 if viejas else 0)


@motor("visa_destinos_nuevos", "negocio", "Compara los destinos de la web con los mas buscados y propone paises nuevos para guias.", ventas=True)
def visa_destinos_nuevos(ctx):
    c = leer_json("data/countries.json", {}) or {}
    tengo = {x["code"] for x in c.get("destinations", [])}
    quiero = ctx.cfg.get("destinos_deseados", [])
    faltan = [x for x in quiero if x not in tengo]
    ctx.estado("visa_destinos_nuevos", {"destinos_actuales": len(tengo), "propuestos": faltan})
    return R("%d destinos populares aun sin guia: %s" % (len(faltan), ", ".join(faltan[:12])), len(faltan), 1 if faltan else 0, top=("Anadir destinos nuevos: " + ", ".join(faltan[:5])) if faltan else None)


# ------------------------------------------------------------------ LotoPulse
@motor("loto_juego_responsable", "negocio", "Cada pagina con numeros de loteria debe llevar aviso de mayores de edad, no-prediccion y ayuda para el juego problematico.")
def loto_juego_responsable(ctx):
    rx_loto = re.compile(r"powerball|mega millions|millionaire|primitiva|bonoloto|euromillones|gordo|eurodreams|lototurf|loter[ií]a|lottery|sorteo|draw", re.I)
    rx_edad = re.compile(r"\b(18|21)\s?\+|mayores? de (18|21)|18 (or|o) older|adults? only|solo adultos", re.I)
    rx_ayuda = re.compile(r"1-800-GAMBLER|jugarbien|juego responsable|responsible gambling|juega con responsabilidad|play responsibly", re.I)
    rx_pred = re.compile(r"no es una predicci[oó]n|not a prediction|no garantiza|does not guarantee|no predice|cannot predict", re.I)
    falta = []
    n = 0
    for p in ctx.sitio.paginas():
        h = leer_texto(p.ruta)
        if not rx_loto.search(p.texto) or p.palabras < 60 or re.search(r"admin|auth|cuenta", p.ruta):
            continue
        n += 1
        f = [k for k, r in (("edad", rx_edad), ("ayuda_juego", rx_ayuda), ("no_prediccion", rx_pred)) if not r.search(h)]
        if f:
            falta.append((p.ruta, f))
    ctx.estado("loto_juego_responsable", {"paginas_con_loteria": n, "con_faltas": len(falta), "ejemplos": falta[:30]})
    return R("%d de %d paginas de loteria sin algun aviso de juego responsable" % (len(falta), n), len(falta), 1 if falta else 0,
             top=("Completar avisos de juego responsable en %d paginas" % len(falta)) if falta else None)


@motor("loto_no_prediccion", "negocio", "Vigila que ningun texto de la web, de las colas de redes ni de los borradores afirme que se predicen o garantizan numeros ganadores.")
def loto_no_prediccion(ctx):
    rx = re.compile(ctx.cfg["prohibido_regex"], re.I)
    hall = []
    import os
    for f in ctx.sitio.archivos():
        if not re.search(r"\.(html|json|md|js)$", f) or f.startswith(("estado/", "motores/", "scripts/")):
            continue
        t = leer_texto(f)
        m = rx.search(t)
        if m:
            hall.append((f, m.group(0)[:60]))
    for f in ("propuestas",):
        d = os.path.join(RAIZ, f)
        if os.path.isdir(d):
            for x in os.listdir(d):
                m = rx.search(leer_texto("propuestas/" + x))
                if m:
                    hall.append(("propuestas/" + x, m.group(0)[:60]))
    ctx.estado("loto_no_prediccion", {"hallazgos": hall[:40]})
    return R("%d textos con posibles promesas de prediccion o garantia" % len(hall), len(hall), 1 if hall else 0, top=("Retirar promesa de prediccion en %s" % hall[0][0]) if hall else None)


@motor("loto_botes_contenido", "negocio", "Convierte los botes altos de Powerball/Mega Millions en ideas de contenido informativo (probabilidades reales, no predicciones).", ventas=True)
def loto_botes_contenido(ctx):
    d = leer_json("data/botes.json", {}) or {}
    ideas = []
    for lid, v in (d.get("lotteries") or {}).items():
        nxt = v.get("next") or {}
        last = v.get("last") or {}
        j = nxt.get("jackpot") or last.get("jackpot") or 0
        if j >= 100_000_000:
            nombre = lid.replace("us_", "").replace("es_", "").replace("_", " ").title()
            ideas.append({"loteria": nombre, "bote_millones": round(j / 1e6), "fecha": nxt.get("date"),
                          "idea_es": "%s: bote de %d millones. Que probabilidad real hay y por que cada sorteo es independiente." % (nombre, round(j / 1e6)),
                          "idea_en": "%s: a %d million jackpot. What the real odds are and why every draw is independent." % (nombre, round(j / 1e6))})
    ctx.estado("loto_botes_contenido", {"ideas": ideas})
    if ideas:
        ctx.propuesta("loto_botes_contenido", "Contenido por botes altos (informativo, no predictivo)", "\n".join("- %s\n  - ES: %s\n  - EN: %s" % (i["loteria"], i["idea_es"], i["idea_en"]) for i in ideas) + "\n\nIncluir siempre aviso +18/+21 y ayuda para el juego problematico.")
    return R("%d botes de mas de 100 millones con idea de contenido" % len(ideas), 0, len(ideas), top=("Publicar contenido sobre el bote de %s" % ideas[0]["loteria"]) if ideas else None)


@motor("loto_loterias_sin_pagina", "negocio", "Detecta loterias que ya tienen datos propios pero aun no tienen pagina de estadisticas en la web (huecos de SEO).", ventas=True)
def loto_loterias_sin_pagina(ctx):
    sin = []
    tot = 0
    for idx in ("data/index.json", "data/es_index.json"):
        for l in (leer_json(idx, {}) or {}).get("lotteries", []):
            tot += 1
            clave = l["id"].split("_", 1)[1].replace("_", "")
            tiene = any(clave in re.sub(r"[-_]", "", f.lower()) for f in ctx.sitio.archivos() if f.endswith(".html"))
            if not tiene:
                sin.append(l["id"])
    ctx.estado("loto_loterias_sin_pagina", {"loterias_con_datos": tot, "sin_pagina": sin})
    if sin:
        ctx.propuesta("loto_loterias_sin_pagina", "Loterias con datos y sin pagina de estadisticas", "Paginas por crear (ES/EN) con los datos que ya existen:\n" + "\n".join("- `%s` → /estadisticas-%s.html y /%s-statistics.html" % (s, s.split("_", 1)[1], s.split("_", 1)[1]) for s in sin) + "\n\nIncluir aviso de juego responsable y «informacion estadistica, no una prediccion».")
    return R("%d loterias con datos y sin pagina propia: %s" % (len(sin), ", ".join(sin)), len(sin), 1 if sin else 0, top=("Crear paginas de estadisticas para: " + ", ".join(sin[:4])) if sin else None)


# ------------------------------------------------------------------ SingVoz
@motor("voz_cobertura_generos", "negocio", "Compara los generos de las canciones creadas con las paginas de genero publicadas y propone las que faltan.", ventas=True)
def voz_cobertura_generos(ctx):
    d = leer_json("data/generated_songs.json", {}) or {}
    gen = {}
    for s in d.get("songs", []):
        gen.setdefault(s.get("genre"), (s.get("genre_name") or {}).get("es", s.get("genre")))
    tienen = {f.split("/")[1].replace(".html", "") for f in ctx.sitio.archivos() if f.startswith("canciones-genero/") and f.endswith(".html")}
    faltan = [g for g in gen if g and g not in tienen and g != "index"]
    ctx.estado("voz_cobertura_generos", {"generos_en_canciones": len(gen), "paginas_de_genero": len(tienen), "sin_pagina": faltan})
    return R("%d generos con canciones y sin pagina propia" % len(faltan), len(faltan), 1 if faltan else 0, top=("Crear pagina del genero %s" % faltan[0]) if faltan else None)


@motor("voz_licencia_aviso", "negocio", "Comprueba que cada pagina de cancion deja clara la propiedad y la licencia de uso (cumplimiento de la promesa «sin copyright»).")
def voz_licencia_aviso(ctx):
    rx = re.compile(r"propiedad de Community16|owned by Community16|licencia|license|libre de derechos|royalty[- ]free", re.I)
    falta = [p.ruta for p in ctx.sitio.paginas() if p.ruta.startswith(("canciones/", "songs/")) and not rx.search(p.texto)]
    ctx.estado("voz_licencia_aviso", {"canciones_sin_aviso_de_licencia": len(falta), "ejemplos": falta[:30]})
    return R("%d paginas de cancion sin aviso de licencia" % len(falta), len(falta), 1 if falta else 0)


@motor("voz_canciones_para_redes", "negocio", "Selecciona las canciones nuevas con mejor encaje para TikTok/Reels (genero, bpm) y prepara el texto de apoyo.", ventas=True)
def voz_canciones_para_redes(ctx):
    d = leer_json("data/generated_songs.json", {}) or {}
    songs = d.get("songs", [])[:12]
    filas = []
    for s in songs:
        t = (s.get("title") or {})
        filas.append({"cancion": t.get("es"), "en": t.get("en"), "genero": (s.get("genre_name") or {}).get("es"), "bpm": s.get("bpm"),
                      "texto_es": "«%s»: cancion original de %s a %s BPM para cantar y subir a TikTok sin problemas de copyright." % (t.get("es"), (s.get("genre_name") or {}).get("es", ""), s.get("bpm")),
                      "texto_en": "\"%s\": an original %s track at %s BPM to sing over and post without copyright worries." % (t.get("en"), (s.get("genre_name") or {}).get("en", ""), s.get("bpm"))})
    ctx.estado("voz_canciones_para_redes", {"canciones": filas})
    if filas:
        ctx.propuesta("voz_canciones_para_redes", "Canciones nuevas para redes (borrador)", "\n".join("- **%(cancion)s** (%(genero)s, %(bpm)s BPM)\n  - ES: %(texto_es)s\n  - EN: %(texto_en)s" % f for f in filas) + "\n\nImagen: foto de aspecto real o captura real de la app con el logo de SingVoz; nada de renders planos.")
    return R("%d canciones preparadas para redes" % len(filas), 0, len(filas))


# ------------------------------------------------------------------ RealTribu
@motor("tribu_ciudades_huecos", "negocio", "Compara las ciudades con pagina propia con la lista de las mayores ciudades y propone las que faltan (SEO local).", ventas=True)
def tribu_ciudades_huecos(ctx):
    tienen = {f.split("/")[-1].replace(".html", "") for f in ctx.sitio.archivos() if f.startswith("ciudades/") and f.count("/") == 1 and f.endswith(".html")}
    quiero = ctx.cfg.get("ciudades_deseadas", [])
    faltan = [c for c in quiero if slug(c) not in tienen]
    ctx.estado("tribu_ciudades_huecos", {"con_pagina": len(tienen), "deseadas": len(quiero), "faltan": faltan})
    return R("%d ciudades con pagina; %d populares sin ella: %s" % (len(tienen), len(faltan), ", ".join(faltan[:8])), len(faltan), 1 if faltan else 0,
             top=("Crear paginas de ciudad: " + ", ".join(faltan[:5])) if faltan else None)


@motor("tribu_ciudad_actividad", "negocio", "Matriz ciudad x actividad: propone las 40 paginas de SEO local con mas potencial («quedar para correr en Madrid»).", ventas=True)
def tribu_ciudad_actividad(ctx):
    ciudades = sorted(f.split("/")[-1].replace(".html", "") for f in ctx.sitio.archivos() if f.startswith("ciudades/") and f.count("/") == 1 and f.endswith(".html") and "index" not in f)
    acts = [t for t in T_acts(ctx)]
    existentes = {slug(p.titulo) for p in ctx.sitio.paginas() if p.lang == "es"}
    prop = []
    for i, c in enumerate(ciudades[:20]):
        for a in acts[:6]:
            combo = "%s-%s" % (a["slug"], c)
            if not any(combo in e for e in existentes):
                prop.append({"ciudad": c, "actividad": a["nombre"], "pagina": "/planes/%s-en-%s.html" % (a["slug"], c), "busqueda": "%s en %s" % (a["nombre"], c.replace("-", " "))})
    prop = prop[:40]
    ctx.estado("tribu_ciudad_actividad", {"propuestas": prop})
    if prop:
        ctx.propuesta("tribu_ciudad_actividad", "Paginas ciudad x actividad por crear", "\n".join("- %(busqueda)s → `%(pagina)s`" % x for x in prop))
    return R("%d paginas ciudad x actividad propuestas" % len(prop), 0, len(prop), top=("Crear pagina «%s»" % prop[0]["busqueda"]) if prop else None)


def T_acts(ctx):
    out = []
    for f in ctx.sitio.archivos():
        if f.startswith("planes/") and f.count("/") == 1 and f.endswith(".html") and "index" not in f:
            n = f.split("/")[-1].replace(".html", "")
            if not re.search(ctx.cfg.get("evitar_en_redes", r"^$"), n):
                out.append({"slug": n, "nombre": n.replace("-", " ")})
    return out


@motor("tribu_seguridad_categorias", "negocio", "Comprueba que las categorias para adultos llevan aviso de +18 y que nunca entran en el calendario de redes ni en los borradores.")
def tribu_seguridad_categorias(ctx):
    rx = re.compile(ctx.cfg.get("evitar_en_redes", r"^$"), re.I)
    rx18 = re.compile(r"\+?18|mayores? de edad|adults? only|solo adultos|over 18", re.I)
    adultas = [p for p in ctx.sitio.paginas() if rx.search(p.ruta)]
    sin_aviso = [p.ruta for p in adultas if not rx18.search(leer_texto(p.ruta))]
    # ninguna pieza del calendario puede usar estas paginas
    import os
    fuga = []
    for f in os.listdir(os.path.join(RAIZ, "propuestas")) if os.path.isdir(os.path.join(RAIZ, "propuestas")) else []:
        t = leer_texto("propuestas/" + f)
        if f.startswith("soc_") and rx.search(" ".join(re.findall(r"https?://\S+", t))):
            fuga.append(f)
    ctx.estado("tribu_seguridad_categorias", {"paginas_adultas": len(adultas), "sin_aviso_18": sin_aviso[:30], "borradores_con_enlaces_adultos": fuga})
    return R("%d paginas adultas, %d sin aviso +18, %d borradores de redes que las enlazan" % (len(adultas), len(sin_aviso), len(fuga)), len(sin_aviso) + len(fuga), 1 if (sin_aviso or fuga) else 0)
