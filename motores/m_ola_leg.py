# -*- coding: utf-8 -*-
"""Ola 150 · cumplimiento, datos y mercado. Fuentes oficiales y avisos legales primero; nada de esto cambia precios, pagos ni correos a clientes."""
import json
import re
import zlib

from h150 import *  # noqa: F401,F403
from m_ola_cro import AFILIADO_RX, _lb  # noqa: F401


# ================================================================= CUMPLIMIENTO
def _huella(texto, k=64):
    pal = re.findall(r"[a-z\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1\u00fc0-9$\u20ac%.,]+", texto.lower())
    sh = {zlib.crc32(" ".join(pal[i:i + 4]).encode()) for i in range(0, max(0, len(pal) - 3))}
    return sorted(sh)[:k], len(pal)


def _urls_oficiales(ctx):
    """URLs oficiales citadas por la web, ordenadas por cuantas paginas las enlazan."""
    oficial = re.compile(ctx.cfg.get("dominios_fuente") or r"$^", re.I)
    cuenta, donde = Counter(), defaultdict(set)
    for p in ctx.sitio.paginas():
        for h in p.enlaces:
            if h.startswith("http") and oficial.search(h):
                u = h.split("#")[0]
                cuenta[u] += 1
                if len(donde[u]) < 12:
                    donde[u].add(p.ruta)
    return cuenta, donde


@motor("cumplimiento_cambios_normativa", "cumplimiento", "Vigila cada dia 12 paginas oficiales citadas por la web (rotando): guarda una huella del texto y avisa si cambia de forma notable o si el enlace deja de existir; lista las guias afectadas.", ventas=True, fuente="paginas oficiales")
def cumplimiento_cambios_normativa(ctx):
    cuenta, donde = _urls_oficiales(ctx)
    fijas = ctx.cfg.get("fuentes_normativas", [])
    urls = list(dict.fromkeys(fijas + [u for u, _ in cuenta.most_common(60)]))
    prev = ((leer_json("estado/cumplimiento_cambios_normativa.json", {}) or {}).get("resultado") or {}).get("huellas", {})
    huellas = dict(prev)
    if ctx.sin_red or not urls:
        return R("sin red o sin fuentes oficiales: %d huellas guardadas" % len(huellas), 0, 0)
    hoy_u = rot(ctx, urls, 12)
    cambios, rotos, nuevos = [], [], 0
    for u in hoy_u:
        st, txt = get(ctx, u, timeout=10, max_bytes=500_000)
        a = huellas.get(u, {})
        if st in (404, 410) or (st is not None and st >= 500 and not txt):
            fallos = a.get("fallos", 0) + 1
            a["fallos"] = fallos
            a["estado"] = st
            if fallos >= 2:
                rotos.append((u, st, fallos))
            huellas[u] = a
            continue
        if not txt:
            continue
        k, n = _huella(limpia(txt))
        if n < 80:
            continue
        if a.get("k"):
            A, B = set(a["k"]), set(k)
            sim = len(A & B) / max(1, len(A | B))
            if sim < 0.80:
                cambios.append((u, round(sim, 2), a.get("f"), sorted(donde.get(u, []))[:5]))
        else:
            nuevos += 1
        huellas[u] = {"k": k, "n": n, "f": hoy(), "fallos": 0}
    ctx.estado("cumplimiento_cambios_normativa", {"huellas": huellas, "vigiladas": len(huellas), "hoy": len(hoy_u), "cambios": [list(c[:3]) for c in cambios], "rotos": [list(r) for r in rotos]})
    if cambios or rotos:
        cuerpo = ""
        if cambios:
            cuerpo += "## Paginas oficiales que han cambiado de forma notable\n\nAbrir la fuente, comprobar si cambian requisitos, tasas o plazos y renovar las guias afectadas (cambiando la fecha solo tras comprobarlo).\n\n" + tabla(["Fuente", "Parecido con la copia anterior", "Comprobada antes", "Guias que la citan"], cambios, 20)
        if rotos:
            cuerpo += "\n\n## Enlaces oficiales que ya no responden (2 dias seguidos)\n\n" + tabla(["Enlace", "Codigo", "Fallos seguidos"], rotos, 20)
        prop(ctx, "cumplimiento_cambios_normativa", "Cambios en fuentes oficiales", cuerpo)
    return R("%d fuentes oficiales vigiladas (%d hoy, %d nuevas); %d con cambios y %d rotas" % (len(huellas), len(hoy_u), nuevos, len(cambios), len(rotos)), len(cambios) + len(rotos), 1 if (cambios or rotos) else 0,
             top=("Comprobar cambio en la fuente oficial %s" % cambios[0][0]) if cambios else (("Corregir enlace oficial roto %s" % rotos[0][0]) if rotos else None))


NEGACION = ("no ", "nunca", "ni ", "not ", "never", "n't", "ningun", "no hay", "there is no", "evita", "avoid", "cuidado", "mito", "myth", "falso", "false", "sin garant", "without guarantee", "cannot", "desconf", "beware", "sospech", "promete", "promises", "aviso", "warning", "ojo")


@motor("leg_afirmaciones_absolutas", "cumplimiento", "Busca afirmaciones absolutas o de resultado («100 % seguro», «sin riesgo», «el mejor», «siempre») en la web y las colas de redes, descartando las que van negadas; son las que mas problemas dan.", ventas=True)
def leg_afirmaciones_absolutas(ctx):
    base = r"100\s?%\s?(seguro|fiable|efectiv|garantiz|safe|reliable|effective)|sin\s+riesgo|risk[- ]free|siempre\s+(funciona|gana|aprueba)|always\s+(works|wins|approved)|nunca\s+falla|never\s+fails|resultados?\s+asegurad|el\s+mejor\s+del\s+mundo|the\s+best\s+in\s+the\s+world|el\s+[uú]nico\s+que|the\s+only\s+one\s+that|garantizad[oa]|guaranteed"
    rx = re.compile(base + (("|" + ctx.cfg["afirmaciones_extra"]) if ctx.cfg.get("afirmaciones_extra") else ""), re.I)
    hall = []
    fuentes = [(p.ruta, p.texto) for p in ctx.sitio.paginas()]
    for f in ctx.cfg.get("colas_redes", []):
        fuentes.append((f, leer_texto(f)[:200000]))
    for ruta, txt in fuentes:
        t = txt.lower()
        for m in rx.finditer(t):
            ant = t[max(0, m.start() - 70):m.start()]
            post = t[m.end():m.end() + 40]
            if any(n in ant for n in NEGACION) or any(n in post for n in ("no es", "not a", "no garant", "no existe")):
                continue
            hall.append((ruta, m.group(0), t[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")))
    ctx.estado("leg_afirmaciones_absolutas", {"hallazgos": len(hall), "lista": hall[:40]})
    if hall:
        prop(ctx, "leg_afirmaciones_absolutas", "Afirmaciones absolutas por revisar", "Sustituir por lenguaje comprobable («segun la fuente oficial a [fecha]…») o quitar.\n\n" + tabla(["Archivo", "Frase", "Contexto"], hall, 30))
    return R("%d afirmaciones absolutas sin negar" % len(hall), len(hall), 1 if hall else 0, top=("Revisar %d afirmaciones absolutas (%s)" % (len(hall), hall[0][0])) if hall else None)


@motor("leg_formularios_privacidad", "cumplimiento", "Comprueba que cada pagina que recoge un correo o datos (formulario o campo email) enlaza la politica de privacidad y, si hay casilla de consentimiento, que esta sin marcar de antemano.")
def leg_formularios_privacidad(ctx):
    sin, previo, total = [], [], 0
    for p in ctx.sitio.paginas():
        h = crudo(ctx, p)
        if re.search(r"(?i)<form\b|type=[\"']email[\"']", h):
            total += 1
            if not re.search(r"(?i)privacid|privacy", " ".join(p.enlaces) + " " + h[-3000:]):
                sin.append(p.ruta)
        if re.search(r'(?is)<input\b[^>]*type=["\']checkbox["\'][^>]*\bchecked\b[^>]*(consent|acepto|agree|privacy|privacid)', h):
            previo.append(p.ruta)
    ctx.estado("leg_formularios_privacidad", {"paginas_con_formulario": total, "sin_enlace_privacidad": sin[:30], "casilla_premarcada": previo[:30]})
    if sin or previo:
        prop(ctx, "leg_formularios_privacidad", "Formularios y privacidad",
             "Sin enlace a privacidad junto al formulario: %s\n\nCasilla de consentimiento premarcada (no valida): %s" % (", ".join(sin[:20]) or "ninguna", ", ".join(previo[:20]) or "ninguna"))
    return R("%d paginas con formulario; %d sin privacidad y %d con casilla premarcada" % (total, len(sin), len(previo)), len(sin) + len(previo), 1 if (sin or previo) else 0)


def _marcar_afiliado(tag):
    if re.search(r'(?i)\brel\s*=\s*["\'][^"\']*sponsored', tag):
        return tag
    m = re.search(r'(?i)\brel\s*=\s*"([^"]*)"', tag)
    if m:
        partes = m.group(1).split()
        for x in ("sponsored", "nofollow"):
            if x not in partes:
                partes.insert(0, x)
        return tag[:m.start()] + 'rel="%s"' % " ".join(partes) + tag[m.end():]
    return tag[:-1].rstrip("/ ") + ' rel="sponsored nofollow noopener">' if tag.endswith(">") else tag


@motor("leg_afiliados_rel", "cumplimiento", "Marca en vivo con rel=\"sponsored nofollow\" los enlaces de afiliado detectados que no lo llevan (exigencia de Google y de la FTC) y avisa si la pagina no explica que hay comision.", aplica=True)
def leg_afiliados_rel(ctx):
    rx = re.compile(AFILIADO_RX, re.I)
    sin_aviso = []

    def tr(html, p):
        nuevo = html

        def f(m):
            t = m.group(0)
            h = re.search(r'(?i)href\s*=\s*"([^"]+)"', t)
            if h and h.group(1).startswith("http") and rx.search(h.group(1)):
                return _marcar_afiliado(t)
            return t
        nuevo = re.sub(r"(?is)<a\b[^>]*>", f, html)
        return nuevo if nuevo != html else None
    cand = [p for p in ctx.sitio.paginas() if any(h.startswith("http") and rx.search(h) for h in p.enlaces)]
    for p in cand:
        if not re.search(r"(?i)afiliad|affiliate|comisi[oó]n|commission|patrocin|sponsored", p.texto):
            sin_aviso.append(p.ruta)
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    ctx.estado("leg_afiliados_rel", {"paginas_con_afiliados": len(cand), "marcadas_hoy": n, "sin_aviso_de_comision": sin_aviso[:30]})
    if sin_aviso:
        prop(ctx, "leg_afiliados_rel", "Paginas con afiliados sin aviso", "Anadir junto al enlace: «Este enlace es de afiliado: puede darnos una comision sin coste para ti.»\n\n" + ", ".join(sin_aviso[:30]))
    return R("%d paginas con enlaces de afiliado (%d marcadas hoy, %d sin aviso)" % (len(cand), n, len(sin_aviso)), len(sin_aviso), 1 if sin_aviso else 0, {"aplicados": n})


def _lista(ctx, mid, titulo, patron_pagina, items, que):
    """Comprueba una lista de elementos esperados en las paginas legales que coincidan con patron_pagina."""
    pags = [p for p in ctx.sitio.paginas() if re.search(patron_pagina, p.ruta, re.I)]
    if not pags:
        ctx.estado(mid, {"paginas": [], "falta": "no hay " + que})
        return R("no se encuentra la pagina de %s" % que, 1, 1, top="Crear la pagina de %s" % que)
    texto = " ".join(limpia(crudo(ctx, p)).lower() for p in pags)
    filas = [(n, "si" if re.search(rx, texto) else "FALTA") for n, rx in items]
    faltan = [n for n, e in filas if e == "FALTA"]
    ctx.estado(mid, {"paginas": [p.ruta for p in pags], "comprobaciones": filas, "faltan": faltan})
    prop(ctx, mid, titulo, "Paginas revisadas: %s\n\n" % ", ".join(p.ruta for p in pags) + tabla(["Punto", "Estado"], filas, 30) + "\n\nEsto es una lista de comprobacion de texto, no una revision juridica: el dueno decide con su asesor.")
    return R("%d de %d puntos presentes en %s" % (len(items) - len(faltan), len(items), que), len(faltan), 1 if faltan else 0, top=("Completar %s: falta %s" % (que, faltan[0])) if faltan else None)


@motor("leg_privacidad_contenido", "cumplimiento", "Revisa que la politica de privacidad cubra los puntos habituales (quien responde, para que, derechos, conservacion, terceros, cookies, contacto, menores) y lista lo que falta.")
def leg_privacidad_contenido(ctx):
    items = [("Quien es el responsable", r"responsable|controller|titular|community16"), ("Finalidad del tratamiento", r"finalidad|purpose|para qu[eé]|we use|usamos"),
             ("Derechos de acceso y supresion", r"acceso|access|supresi[oó]n|eliminar|delete|erasure|rectific"), ("Plazo de conservacion", r"conserv|retenci[oó]n|retention|retain|keep"),
             ("Terceros o proveedores", r"tercer|proveedor|processor|third part|service provider"), ("Cookies o analitica", r"cookie|anal[ií]tica|analytics"),
             ("Contacto para ejercer derechos", r"@|contacto|contact"), ("Menores de edad", r"menor|18 a[nñ]os|children|minor|under 1[368]"),
             ("Transferencias internacionales", r"internacional|international|estados unidos|united states|transfer")]
    return _lista(ctx, "leg_privacidad_contenido", "Politica de privacidad: puntos habituales", r"privacidad|privacy", items, "la politica de privacidad")


@motor("leg_terminos_cancelacion", "cumplimiento", "Revisa que los terminos digan lo que el cliente necesita antes de pagar (como cancelar, reembolsos, renovacion, cambios de precio, edad minima, ley aplicable) y lista lo que falta; da confianza y evita disputas.", ventas=True)
def leg_terminos_cancelacion(ctx):
    items = [("Como cancelar", r"cancel"), ("Reembolsos o devoluciones", r"reembols|devoluci|refund"), ("Renovacion automatica o no", r"renov|renew|auto"), ("Cambios de precio con aviso", r"precio|price|tarifa"),
             ("Edad minima", r"edad|\b18\b|\b16\b|age"), ("Ley aplicable o jurisdiccion", r"ley aplicable|jurisdicci|governing law|new mexico|nuevo m[eé]xico"), ("Limitacion de responsabilidad", r"responsabilidad|liability"),
             ("Servicio informativo, no asesoria", r"asesor|advice|informativ|informational")]
    return _lista(ctx, "leg_terminos_cancelacion", "Terminos: lo que el cliente necesita saber antes de pagar", r"terminos|terms|condicion", items, "los terminos de uso")


# ================================================================= DATOS
@motor("datos_embudo_real", "datos", "Calcula el embudo visita, clic en conversion, alta y plan de pago con la analitica propia (consentida) en cuanto tenga datos; mientras tanto indica exactamente que falta conectar.", ventas=True)
def datos_embudo_real(ctx):
    ana = leer_json("data/analitica_resumen.json", {}) or {}
    dias = ana.get("dias") or {}
    sus = leer_json("data/suscriptores.json", {}) or {}
    if not dias:
        ctx.estado("datos_embudo_real", {"modo": "en seco", "falta": ana.get("estado") or "sin analitica propia con datos"})
        return R("sin datos de analitica: %s" % (ana.get("estado") or "no conectada"), 0, 0, top=None)
    def suma(pat):
        t = 0
        for d in list(dias.values())[-7:]:
            if isinstance(d, dict):
                for k, v in d.items():
                    if re.search(pat, k, re.I) and isinstance(v, (int, float)):
                        t += v
        return t
    visitas, clics, altas = suma(r"visit|pagevie|vistas"), suma(r"clic|click|cta"), suma(r"alta|signup|registr")
    emb = {"visitas_7d": visitas, "clics_conversion_7d": clics, "altas_7d": altas,
           "clic_sobre_visita_pct": round(100 * clics / visitas, 2) if visitas else None, "alta_sobre_clic_pct": round(100 * altas / clics, 2) if clics else None}
    ctx.estado("datos_embudo_real", emb)
    prop(ctx, "datos_embudo_real", "Embudo de los ultimos 7 dias", tabla(["Etapa", "Valor"], list(emb.items())))
    return R("embudo 7 dias: %s visitas, %s clics, %s altas" % (visitas, clics, altas), 1, 1)


@motor("datos_competencia_precios", "datos", "Lee cada semana las paginas publicas de planes de los competidores (respetando robots.txt) y apunta sus precios y nombres de plan para compararlos con los propios; solo informacion.", ventas=True, freq="semanal", fuente="webs publicas")
def datos_competencia_precios(ctx):
    import urllib.robotparser
    comp = (leer_json("data/competencia.json", {}) or {})
    fuentes = comp.get("fuentes") or comp.get("competidores") or []
    sitios = []
    for f in fuentes:
        if isinstance(f, dict) and f.get("url"):
            sitios.append((f.get("nombre") or f["url"], f["url"]))
    if ctx.sin_red or not sitios:
        return R("sin red o sin competidores en data/competencia.json", 0, 0)
    px = re.compile(r"(?:[$\u20ac\u00a3]\s?\d{1,4}(?:[.,]\d{1,2})?|\d{1,4}(?:[.,]\d{1,2})?\s?(?:USD|EUR|\u20ac|\$))(?:\s?/\s?(?:mes|month|mo|a\u00f1o|year|yr))?", re.I)
    res = []
    for nombre, url in sitios[:4]:
        b = urllib.parse.urlparse(url)
        raiz = "%s://%s" % (b.scheme, b.netloc)
        rp = urllib.robotparser.RobotFileParser()
        try:
            st, rt = get(ctx, raiz + "/robots.txt", timeout=10, max_bytes=100_000)
            rp.parse(rt.splitlines() if st == 200 else [])
        except Exception:
            rp.parse([])
        precios = []
        for ruta in ("", "/pricing", "/precios"):
            u = raiz + ruta if ruta else url
            if not rp.can_fetch("c16-motores", u):
                continue
            st, txt = get(ctx, u, timeout=10, max_bytes=300_000)
            if st == 200 and txt:
                precios += px.findall(limpia(txt))[:6]
            if len(precios) >= 6:
                break
        res.append({"competidor": nombre, "url": url, "precios_vistos": list(dict.fromkeys(precios))[:8]})
    ctx.estado("datos_competencia_precios", {"competidores": res})
    con = [r for r in res if r["precios_vistos"]]
    prop(ctx, "datos_competencia_precios", "Precios visibles de la competencia", "Datos de paginas publicas, sin copiar contenido. Los precios propios los decide el dueno.\n\n" + tabla(["Competidor", "Precios vistos"], [(r["competidor"], ", ".join(r["precios_vistos"]) or "ninguno visible") for r in res]))
    return R("%d competidores leidos; %d con precios visibles" % (len(res), len(con)), len(con), 1)
