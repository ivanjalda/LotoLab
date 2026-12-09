# -*- coding: utf-8 -*-
"""Motores de ventas y captacion de clientes (gratuitos). Todo lo publico o con dinero va como propuesta/borrador:
nunca se publica, se envia ni se cobra desde aqui. Cada motor se queda dentro de su negocio."""
import datetime
import json
import re
from collections import Counter

from base import *

GANCHOS = {
    "es": ["{T}: lo esencial en 30 segundos", "Guarda esto: {T}", "Lo que casi nadie te explica: {T}", "{T} (paso a paso, sin rodeos)",
           "Antes de decidir, mira esto: {T}", "{T}: errores comunes y como evitarlos", "Si te pasa esto, lee: {T}", "{T}: la version corta y clara"],
    "en": ["{T}: the 30-second version", "Save this: {T}", "What most people never explain: {T}", "{T} (step by step, no fluff)",
           "Before you decide, check this: {T}", "{T}: common mistakes and how to avoid them", "If this is you, read: {T}", "{T}: short and clear"],
}
FORMATOS = {
    "pinterest": "pin vertical 1000x1500, foto de aspecto real (nada de render plano ni recorte con borde feo) y logo de la marca; titulo hasta 100 caracteres",
    "tiktok": "video vertical 9:16 de 15-30 s: gancho en los 2 primeros segundos, subtitulos, imagenes reales y logo en una esquina",
    "instagram": "carrusel de 5-7 laminas 1080x1350 o reel de 20 s, fotos de aspecto real y logo de la marca en todas",
    "facebook": "publicacion con imagen real, logo y enlace con UTM",
    "youtube_shorts": "short vertical de menos de 45 s con titulo claro y logo",
    "telegram": "mensaje corto con enlace; el canal es del propio negocio",
    "x": "texto de hasta 270 caracteres con enlace",
}
CTA_DEF = {"es": "Descubre mas en", "en": "Learn more at"}


def idiomas_activos(ctx):
    return [i for i in ctx.cfg.get("idiomas", ["es", "en"]) if i in ("es", "en")] or ["es"]


def T(ctx, n=10, lang=None, redes=False):
    return temas(ctx, n, lang, para_redes=redes)


def datos_prompt(ctx, n=8, redes=False):
    rows = []
    for l in idiomas_activos(ctx):
        rows += [{"idioma": l, "titulo": t["titulo"], "url": t["url"], "resumen": corto(t["desc"], 160)} for t in T(ctx, n, l, redes)]
    return json.dumps(rows, ensure_ascii=False)


def frase_titulo(t):
    t = re.split(r"\s*[:|–—]\s", t)[0].strip()
    return t[:1].upper() + t[1:] if t else t


def cabecera_ia(ctx, tarea):
    c = ctx.cfg
    return ("%s\nNegocio: %s. Web: %s. Idiomas: %s. Propuesta de valor: %s\nPaginas reales de la web (usa SOLO estas como material, no inventes datos):\n%s\n"
            % (tarea, ctx.marca, c.get("web", ""), "/".join(idiomas_activos(ctx)), (c.get("propuesta") or {}).get("es", ""), datos_prompt(ctx)))


# ------------------------------------------------------------------ SEO que vende
@motor("kw_huecos", "seo", "Cruza las palabras clave semilla del negocio con la web y lista las paginas nuevas que faltan (huecos de busqueda).", ventas=True)
def kw_huecos(ctx):
    semillas = ctx.cfg.get("semillas", {})
    huecos = []
    cubiertas = 0
    for lang, lista in semillas.items():
        paginas = [p for p in ctx.sitio.paginas() if p.lang == lang]
        for s in lista:
            toks = [w for w in re.findall(r"[a-záéíóúñü0-9]{3,}", s.lower()) if w not in STOP]
            cuenta = 0
            for p in paginas:
                cab = (p.titulo + " " + " ".join(p.h1) + " " + " ".join(p.h2[:10])).lower()
                if toks and all(t in cab for t in toks):
                    cuenta += 1
            if cuenta == 0:
                huecos.append({"idioma": lang, "busqueda": s, "slug": re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]})
            else:
                cubiertas += 1
    ctx.estado("kw_huecos", {"cubiertas": cubiertas, "huecos": len(huecos), "lista": huecos[:60]})
    if huecos:
        cuerpo = "Busquedas que la web todavia no responde con una pagina propia (ordenadas por prioridad del negocio):\n\n" + \
                 "\n".join("- [%s] **%s** → pagina nueva `/%s`" % (h["idioma"], h["busqueda"], h["slug"]) for h in huecos[:40])
        ctx.propuesta("kw_huecos", "Paginas nuevas por crear (huecos de busqueda)", cuerpo)
    return R("%d busquedas sin pagina propia, %d ya cubiertas" % (len(huecos), cubiertas), len(huecos), min(len(huecos), 10),
             top=("Crear pagina para «%s»" % huecos[0]["busqueda"]) if huecos else None)


STOP = {"para", "como", "que", "con", "the", "and", "for", "del", "los", "las", "una", "uno", "por", "how", "what", "can", "you", "your"}


@motor("kw_briefs", "contenido", "Redacta briefs completos (esquema, preguntas, enlaces internos) para las 5 paginas nuevas mas prometedoras.", ventas=True, ia=True, freq="semanal")
def kw_briefs(ctx):
    est = leer_json("estado/kw_huecos.json", {}) or {}
    huecos = ((est.get("resultado") or {}).get("lista")) or []
    if not huecos:
        return R("sin huecos pendientes: el motor kw_huecos no ha encontrado ninguno", 0, 0)
    sel = huecos[:5]
    pr = cabecera_ia(ctx, "Escribe 5 briefs de pagina nueva (esquema H1/H2, 5 preguntas frecuentes reales, enlaces internos a las paginas reales dadas, llamada a la accion) para estas busquedas: %s" % json.dumps(sel, ensure_ascii=False))

    def plantilla():
        out = []
        for h in sel:
            rel = [t for t in T(ctx, 40, h["idioma"]) if set(palabras_clave(h["busqueda"], 5, 4)) & set(palabras_clave(t["titulo"], 8, 4))][:3]
            out.append("## %s (%s)\n- URL propuesta: `/%s`\n- H1: %s\n- H2: que es y para quien · pasos · errores comunes · preguntas frecuentes · siguientes pasos\n- Enlaces internos: %s\n- Llamada a la accion: %s\n"
                       % (h["busqueda"], h["idioma"], h["slug"], frase_titulo(h["busqueda"]),
                          ", ".join(r["url"] for r in rel) or "(anadir al crear)", (ctx.cfg.get("cta") or {}).get(h["idioma"], "")))
        return "\n".join(out)
    o, _ = borrador(ctx, "kw_briefs", "Briefs de paginas nuevas", pr, plantilla)
    return R("briefs de %d paginas nuevas (%s)" % (len(sel), o.split(" ")[0]), 0, len(sel), top="Revisar y aprobar los briefs de paginas nuevas")


@motor("kw_preguntas", "seo", "Genera preguntas largas de busqueda (tipo «como», «cuanto», «que pasa si») por cada tema fuerte de la web.", ventas=True)
def kw_preguntas(ctx):
    pat = {"es": ["¿Como funciona {t}?", "¿Que errores evitar con {t}?", "¿Cuanto tarda y que necesito para {t}?", "¿Es gratis? Todo sobre {t}"],
           "en": ["How does {t} work?", "What mistakes should you avoid with {t}?", "How long does it take and what do you need for {t}?", "Is it free? Everything about {t}"]}
    salida = []
    for l in idiomas_activos(ctx):
        existentes = " ".join(h.lower() for p in ctx.sitio.paginas() if p.lang == l for h in p.h2)
        for t in T(ctx, 12, l):
            fr = frase_titulo(t["titulo"]).lower()
            for q in pat.get(l, pat["en"])[:2]:
                qq = q.replace("{t}", fr)
                if qq.lower()[:30] not in existentes:
                    salida.append({"idioma": l, "pregunta": qq, "pagina": t["url"]})
    ctx.estado("kw_preguntas", {"preguntas": salida[:80]})
    ctx.propuesta("kw_preguntas", "Preguntas largas para responder en la web", "\n".join("- [%s] %s → anadir a %s" % (s["idioma"], s["pregunta"], s["pagina"]) for s in salida[:50]))
    return R("%d preguntas nuevas para anadir como FAQ" % len(salida), len(salida), min(len(salida), 20))


# ------------------------------------------------------------------ conversion
def cta_regex(ctx):
    return ctx.cfg.get("cta_destinos", r"premium|cuenta|account|suscri|subscribe|registro|signup|alta")


@motor("cro_cta_paginas", "conversion", "Lista las paginas mas visibles que no llevan a la suscripcion o al alta.", ventas=True)
def cro_cta_paginas(ctx):
    rx = re.compile(cta_regex(ctx), re.I)
    inl = inlinks(ctx)
    sin = []
    for p in ctx.sitio.paginas():
        if p.palabras < 120:
            continue
        if not any(rx.search(h) for h in p.enlaces):
            sin.append((p.ruta, inl.get(p.ruta, 0)))
    sin.sort(key=lambda x: -x[1])
    ctx.estado("cro_cta_paginas", {"sin_cta": len(sin), "mas_visibles": sin[:30]})
    return R("%d paginas sin llamada a la accion hacia el alta/suscripcion" % len(sin), len(sin), 1 if sin else 0,
             top=("Anadir llamada a la accion en %s" % sin[0][0]) if sin else None)


@motor("cro_embudo_pasos", "conversion", "Mide cuantos clics hay desde la portada hasta el alta/suscripcion (grafo real de enlaces).", ventas=True)
def cro_embudo_pasos(ctx):
    rx = re.compile(cta_regex(ctx), re.I)
    g = ctx.sitio.grafo()
    pm = ctx.sitio.por_ruta()
    con_cta = {r for r, p in pm.items() if any(rx.search(h) for h in p.enlaces)}
    dist = {"index.html": 0}
    cola = ["index.html"]
    while cola:
        a = cola.pop(0)
        for b in g.get(a, ()):
            if b not in dist:
                dist[b] = dist[a] + 1
                cola.append(b)
    d_dest = min([dist[d] + 1 for d in con_cta if d in dist], default=None)
    lejos = sorted([(r, d) for r, d in dist.items() if d >= 4], key=lambda x: -x[1])[:20]
    ctx.estado("cro_embudo_pasos", {"paginas_con_llamada_al_alta": len(con_cta), "clics_desde_portada_al_alta": d_dest, "paginas_alcanzables": len(dist),
                                     "inalcanzables_desde_portada": len(g) - len(dist), "paginas_a_4_o_mas_clics": lejos})
    return R("alta a %s clic(s) de la portada; %d paginas a 4+ clics; %d inalcanzables desde la portada" % (d_dest, len(lejos), len(g) - len(dist)),
             len(g) - len(dist), 1 if (d_dest is None or d_dest > 1) else 0)


@motor("cro_autoridad_enlaces", "conversion", "Calcula que paginas tienen mas autoridad interna (PageRank) y cuales no empujan al alta.", ventas=True)
def cro_autoridad_enlaces(ctx):
    g = ctx.sitio.grafo()
    n = len(g) or 1
    pr = {k: 1.0 / n for k in g}
    for _ in range(15):
        nuevo = {k: 0.15 / n for k in g}
        for a, ds in g.items():
            if ds:
                c = 0.85 * pr[a] / len(ds)
                for d in ds:
                    nuevo[d] = nuevo.get(d, 0) + c
        pr = nuevo
    rx = re.compile(cta_regex(ctx), re.I)
    pm = ctx.sitio.por_ruta()
    top = sorted(pr.items(), key=lambda x: -x[1])[:25]
    sin_cta = [(r, round(v * n, 2)) for r, v in top if r in pm and not any(rx.search(h) for h in pm[r].enlaces)]
    ctx.estado("cro_autoridad_enlaces", {"top": [(r, round(v * n, 2)) for r, v in top], "con_autoridad_sin_cta": sin_cta})
    return R("%d de las 25 paginas con mas autoridad no llevan al alta" % len(sin_cta), len(sin_cta), 1 if sin_cta else 0,
             top=("Poner la llamada a la accion en %s (mucha autoridad)" % sin_cta[0][0]) if sin_cta else None)


@motor("cro_precios_coherencia", "conversion", "Solo lectura: compara los precios que aparecen en la web con los de yarvis/negocio.json y avisa de incoherencias. No cambia precios.", ventas=True)
def cro_precios_coherencia(ctx):
    neg = leer_json("yarvis/negocio.json", {}) or {}
    oficiales = {float(p.get("precio")) for p in neg.get("productos", []) if isinstance(p.get("precio"), (int, float)) and p.get("precio")}
    visto = Counter()
    donde = {}
    for p in ctx.sitio.paginas():
        for m in re.finditer(r"(?:€|\$|USD|EUR)\s?(\d{1,3}(?:[.,]\d{1,2})?)|(\d{1,3}(?:[.,]\d{1,2})?)\s?(?:€|\$|USD|EUR)\b", p.texto):
            v = (m.group(1) or m.group(2)).replace(",", ".")
            try:
                f = float(v)
            except ValueError:
                continue
            if 0 < f < 1000:
                visto[f] += 1
                donde.setdefault(f, p.ruta)
    raros = {str(k): {"veces": v, "ejemplo": donde[k]} for k, v in visto.items() if oficiales and k not in oficiales and k > 0}
    ctx.estado("cro_precios_coherencia", {"precios_oficiales": sorted(oficiales), "precios_en_web": {str(k): v for k, v in visto.most_common(15)}, "no_coinciden": raros})
    return R("oficiales %s; %d importes distintos en la web no coinciden (revisar, no se cambia nada)" % (sorted(oficiales), len(raros)), len(raros), 1 if raros else 0)


@motor("cro_prueba_social", "conversion", "Reune cifras reales de la propia web (paginas, secciones, idiomas) para usar como prueba de confianza sin inventar nada.", ventas=True)
def cro_prueba_social(ctx):
    por_dir = Counter()
    for p in ctx.sitio.paginas():
        d = p.ruta.split("/")[0] if "/" in p.ruta else "(raiz)"
        por_dir[d] += 1
    langs = Counter(p.lang for p in ctx.sitio.paginas())
    cifras = ["%d paginas publicadas en %d idiomas" % (len(ctx.sitio.paginas()), len(langs))] + \
             ["%d paginas en la seccion /%s" % (n, d) for d, n in por_dir.most_common(5) if d != "(raiz)" and n > 4]
    ctx.estado("cro_prueba_social", {"cifras_reales": cifras, "por_idioma": dict(langs)})
    ctx.propuesta("cro_prueba_social", "Cifras reales para generar confianza", "Frases verificables (se calculan cada dia de la propia web):\n\n" + "\n".join("- " + c for c in cifras) +
                  "\n\nNo se inventan testimonios ni cifras de usuarios. Cuando existan resenas reales, anadirlas aqui con su fuente.")
    return R("%d cifras reales disponibles para la web y las redes" % len(cifras), 0, 1)


@motor("cro_titulares", "conversion", "Propone 3 variantes de titular y de boton para las 8 paginas mas importantes (pruebas A/B).", ventas=True, ia=True, freq="semanal")
def cro_titulares(ctx):
    pr = cabecera_ia(ctx, "Para cada pagina propone 3 titulares H1 alternativos (beneficio, pregunta, cifra real) y 2 textos de boton. Maximo 70 caracteres cada uno.")

    def plantilla():
        out = []
        for l in idiomas_activos(ctx):
            for t in T(ctx, 8, l):
                f = frase_titulo(t["h1"])
                v = ["%s: lo que necesitas saber" % f, "¿%s? Empieza aqui" % f if l == "es" else "%s? Start here" % f, "%s, paso a paso" % f if l == "es" else "%s, step by step" % f]
                b = (["Empieza gratis", "Ver la guia"] if l == "es" else ["Start free", "See the guide"])
                out.append("- [%s] %s\n  - H1: %s\n  - Botones: %s" % (l, t["url"], " | ".join(v), " | ".join(b)))
        return "\n".join(out)
    o, _ = borrador(ctx, "cro_titulares", "Variantes de titulares y botones para pruebas A/B", pr, plantilla)
    return R("variantes A/B para las paginas clave (%s)" % o.split(" ")[0], 0, 8)


@motor("cro_faq_objeciones", "conversion", "Redacta las objeciones tipicas de compra o registro y sus respuestas honestas, para la FAQ.", ventas=True, ia=True, freq="semanal")
def cro_faq_objeciones(ctx):
    obj = ctx.cfg.get("objeciones", ["¿Es gratis?", "¿Puedo cancelar cuando quiera?", "¿Mis datos estan seguros?", "¿Que obtengo con Premium?"])
    pr = cabecera_ia(ctx, "Responde de forma honesta y breve (sin prometer resultados ni inventar precios) a estas objeciones, en cada idioma: %s" % json.dumps(obj, ensure_ascii=False))
    o, _ = borrador(ctx, "cro_faq_objeciones", "FAQ de objeciones", pr, lambda: "\n".join("### %s\nRespuesta pendiente de revision del dueno (dato real necesario): completar con el funcionamiento actual de %s.\n" % (q, ctx.marca) for q in obj))
    return R("%d objeciones preparadas (%s)" % (len(obj), o.split(" ")[0]), 0, len(obj))


@motor("cro_imanes", "conversion", "Propone 5 imanes de captacion gratuitos (guias, listas, plantillas) a partir de los temas reales de la web.", ventas=True, ia=True, freq="semanal")
def cro_imanes(ctx):
    pr = cabecera_ia(ctx, "Propone 5 imanes de captacion gratuitos (PDF, checklist, plantilla) para conseguir correos de forma legitima, con titulo, indice y llamada a la accion.")

    def plantilla():
        out = []
        for i, t in enumerate(T(ctx, 5, lang_base(ctx)), 1):
            f = frase_titulo(t["titulo"])
            out.append("%d. **Checklist: %s** — PDF de 1 pagina con los pasos y enlaces oficiales/utiles de %s. CTA: «Recibelo gratis por correo». Origen: %s" % (i, f, t["url"], t["url"]))
        return "\n".join(out)
    o, _ = borrador(ctx, "cro_imanes", "Imanes de captacion", pr, plantilla)
    return R("5 imanes de captacion propuestos (%s)" % o.split(" ")[0], 0, 5)


@motor("cro_estacional", "conversion", "Calendario de los proximos 90 dias con fechas y temporadas que mueven la demanda del negocio.", ventas=True)
def cro_estacional(ctx):
    hoy_d = datetime.date.today()
    ev = ctx.cfg.get("estacional", [])
    prox = []
    for e in ev:
        try:
            f = datetime.date(hoy_d.year, int(e["mes"]), int(e.get("dia", 1)))
        except Exception:
            continue
        if f < hoy_d:
            f = f.replace(year=f.year + 1)
        if (f - hoy_d).days <= 90:
            prox.append((f.isoformat(), e))
    prox.sort(key=lambda x: x[0])
    ctx.estado("cro_estacional", {"proximos_90_dias": [{"fecha": f, **e} for f, e in prox]})
    if prox:
        ctx.propuesta("cro_estacional", "Oportunidades de los proximos 90 dias",
                      "\n".join("- **%s** — %s (idea: contenido 10 dias antes; cualquier oferta o descuento solo como propuesta al dueno)" % (f, e.get("es", "")) for f, e in prox))
    return R("%d fechas con demanda en los proximos 90 dias" % len(prox), 0, len(prox), top=("Preparar contenido para %s (%s)" % (prox[0][1].get("es", ""), prox[0][0])) if prox else None)


@motor("cro_paquetes", "conversion", "Propone estructura de planes y paquetes (gratis, premium, anual) como propuesta. No toca precios ni pagos.", ventas=True, ia=True, freq="semanal")
def cro_paquetes(ctx):
    neg = leer_json("yarvis/negocio.json", {}) or {}
    prod = [(p.get("nombre"), p.get("precio"), p.get("periodo")) for p in neg.get("productos", [])]
    pr = cabecera_ia(ctx, "Propone mejoras de estructura de planes (que es gratis, que es de pago, gancho de mejora) sin cambiar los precios actuales %s; los precios los decide el dueno. Evita transmitir desesperacion con precios demasiado bajos." % json.dumps(prod))

    def plantilla():
        return ("Planes actuales (solo lectura): %s\n\nPropuestas para decidir (no se aplican solas):\n- Dejar claro en una tabla que incluye cada plan.\n"
                "- Anadir un plan anual con ventaja de ahorro **solo si el dueno lo aprueba** (precio y enlace de pago los crea el dueno).\n"
                "- Subir el valor percibido antes de tocar el precio: ejemplos reales, garantia clara de cancelacion, comparativa con la alternativa gratuita.\n"
                "- Un precio demasiado bajo puede transmitir desconfianza: valorar subir cuando haya 20+ suscriptores reales.") % prod
    o, _ = borrador(ctx, "cro_paquetes", "Estructura de planes (solo propuesta; sin tocar precios)", pr, plantilla)
    return R("propuesta de estructura de planes (%s)" % o.split(" ")[0], 0, 1, top="Decidir estructura de planes (propuesta cro_paquetes)")


# ------------------------------------------------------------------ redes y captacion
def calendario(ctx, dias=30):
    canales = ctx.cfg.get("canales", ["pinterest", "tiktok", "instagram", "facebook"])
    res = []
    langs = idiomas_activos(ctx)
    pools = {l: T(ctx, 40, l, redes=True) for l in langs}
    d0 = datetime.date.today() + datetime.timedelta(days=1)
    cont = {l: 0 for l in langs}
    for i in range(dias):
        f = d0 + datetime.timedelta(days=i)
        l = langs[i % len(langs)]
        pool = pools.get(l)
        if not pool:
            continue
        k = cont[l]
        cont[l] += 1
        t = pool[(k * 5 + i) % len(pool)]
        canal = canales[i % len(canales)]
        ganchos = GANCHOS.get(l, GANCHOS["en"])
        g = ganchos[(k + i // 2) % len(ganchos)].replace("{T}", frase_titulo(t["titulo"]))
        res.append({"fecha": f.isoformat(), "canal": canal, "idioma": l, "tema": t["titulo"], "gancho": g,
                    "formato": FORMATOS.get(canal, ""), "enlace": utm(t["url"], canal, "cal_" + f.strftime("%Y%m")),
                    "visual": "foto de aspecto real con el logo de %s; sin renders planos ni recortes con borde" % ctx.marca, "estado": "borrador"})
    return res


@motor("soc_calendario", "social", "Calendario de publicaciones de 30 dias (canal, idioma, gancho, formato, enlace con UTM) con las paginas reales mas fuertes.", ventas=True)
def soc_calendario(ctx):
    cal = calendario(ctx)
    ctx.estado("soc_calendario", {"entradas": len(cal), "calendario": cal})
    cuerpo = ("Estas piezas son **borradores**. Se publican solo por el flujo existente (revision de calidad + aviso a Telegram con «No publicar»).\n\n"
              "| Fecha | Canal | Idioma | Gancho | Enlace |\n|---|---|---|---|---|\n" +
              "\n".join("| %s | %s | %s | %s | %s |" % (c["fecha"], c["canal"], c["idioma"], c["gancho"], c["enlace"]) for c in cal))
    ctx.propuesta("soc_calendario", "Calendario de redes a 30 dias", cuerpo)
    return R("%d publicaciones planificadas a 30 dias" % len(cal), 0, len(cal), top="Revisar el calendario de redes de 30 dias")


@motor("soc_calidad_filtro", "calidad", "Filtro de calidad de redes (redes_calidad.json): rechaza piezas con renders planos, recortes feos o sin logo.", ventas=True)
def soc_calidad_filtro(ctx):
    reglas = leer_json("motores/redes_calidad.json", {}) or {}
    mal = []
    cal = calendario(ctx)
    for c in cal:
        txt = (c.get("visual", "") + " " + c.get("formato", "")).lower()
        if any(b in txt for b in reglas.get("prohibido", [])) and not re.search(r"nada de|sin renders|sin recortes", txt):
            mal.append((c["fecha"], c["canal"], "visual prohibido"))
        if reglas.get("exigir_logo") and "logo" not in txt:
            mal.append((c["fecha"], c["canal"], "falta logo"))
        if reglas.get("exigir_foto_real") and "foto" not in txt and "imagenes reales" not in txt:
            mal.append((c["fecha"], c["canal"], "falta foto de aspecto real"))
    ctx.estado("soc_calidad_filtro", {"revisadas": len(cal), "rechazadas": mal[:30], "reglas": reglas})
    return R("%d piezas revisadas, %d rechazadas por calidad" % (len(cal), len(mal)), len(mal), 0)


def _social(ctx, mid, titulo, canal, instruccion, formato_fn, n=8):
    pr = cabecera_ia(ctx, instruccion + " Cada pieza lleva foto de aspecto real y logo de la marca (nunca render plano ni recorte con borde feo).")

    def plantilla():
        out = []
        for l in idiomas_activos(ctx):
            for t in T(ctx, n, l, redes=True):
                out.append(formato_fn(l, t))
        return "\n".join(out)
    o, _ = borrador(ctx, mid, titulo, pr, plantilla)
    return R("%d ideas para %s (%s)" % (n * len(idiomas_activos(ctx)), canal, o.split(" ")[0]), 0, n)


@motor("soc_pinterest", "social", "Pines listos para revisar: titulo, descripcion con palabras clave, tablero y enlace con UTM por cada tema fuerte.", ventas=True, ia=True, freq="semanal")
def soc_pinterest(ctx):
    def f(l, t):
        kw = ", ".join(palabras_clave(t["titulo"] + " " + t["desc"], 5, 4))
        return "- [%s] **Titulo:** %s\n  **Descripcion:** %s %s\n  **Palabras clave:** %s\n  **Enlace:** %s\n  **Imagen:** %s" % (
            l, corto(frase_titulo(t["titulo"]), 100), corto(t["desc"], 300), (ctx.cfg.get("cta") or {}).get(l, ""), kw, utm(t["url"], "pinterest", "pines"), FORMATOS["pinterest"])
    return _social(ctx, "soc_pinterest", "Pines de Pinterest (borradores)", "Pinterest", "Escribe 8 pines (titulo, descripcion con palabras clave, tablero sugerido).", f)


@motor("soc_tiktok", "social", "Guiones de TikTok de 15-30 segundos con gancho, 3 beats y cierre, sobre los temas reales de la web.", ventas=True, ia=True, freq="semanal")
def soc_tiktok(ctx):
    def f(l, t):
        g = GANCHOS[l][len(t["titulo"]) % len(GANCHOS[l])].replace("{T}", frase_titulo(t["titulo"]))
        return "- [%s] **Gancho (0-2 s):** %s\n  **Desarrollo:** 3 ideas clave de %s, una por plano.\n  **Cierre:** %s\n  **Enlace en bio/comentario:** %s" % (l, g, t["url"], (ctx.cfg.get("cta") or {}).get(l, ""), utm(t["url"], "tiktok", "guiones"))
    return _social(ctx, "soc_tiktok", "Guiones de TikTok (borradores)", "TikTok", "Escribe 8 guiones cortos de TikTok (gancho 2 s, 3 ideas, cierre).", f)


@motor("soc_instagram", "social", "Carruseles e ideas de reel para Instagram y Facebook con portada, laminas y texto de apoyo.", ventas=True, ia=True, freq="semanal")
def soc_instagram(ctx):
    def f(l, t):
        return "- [%s] **Portada:** %s\n  **Laminas:** 1 problema · 2-4 pasos · 5 resumen · 6 llamada a la accion\n  **Texto:** %s\n  **Enlace:** %s" % (l, frase_titulo(t["titulo"]), corto(t["desc"], 200), utm(t["url"], "instagram", "carruseles"))
    return _social(ctx, "soc_instagram", "Carruseles de Instagram y Facebook (borradores)", "Instagram/Facebook", "Escribe 8 carruseles (portada, 5 laminas, pie).", f)


@motor("soc_shorts", "social", "Ideas de YouTube Shorts con titulo SEO y descripcion para cada tema fuerte.", ventas=True, ia=True, freq="semanal")
def soc_shorts(ctx):
    def f(l, t):
        return "- [%s] **Titulo:** %s | %s\n  **Descripcion:** %s %s\n  **Formato:** %s" % (l, corto(frase_titulo(t["titulo"]), 70), ctx.marca, corto(t["desc"], 150), utm(t["url"], "youtube", "shorts"), FORMATOS["youtube_shorts"])
    return _social(ctx, "soc_shorts", "Ideas de YouTube Shorts (borradores)", "YouTube Shorts", "Escribe 8 ideas de Shorts con titulo SEO y descripcion.", f)


@motor("soc_ganchos", "social", "Banco de 40 ganchos de apertura probados (preguntas, cifras, errores, promesas honestas) con los temas reales.", ventas=True, ia=True, freq="semanal")
def soc_ganchos(ctx):
    def plantilla():
        out = []
        for l in idiomas_activos(ctx):
            for i, t in enumerate(T(ctx, 10, l, redes=True)):
                for j in range(2):
                    out.append("- [%s] %s" % (l, GANCHOS[l][(i + j * 3) % len(GANCHOS[l])].replace("{T}", frase_titulo(t["titulo"]))))
        return "\n".join(out)
    o, _ = borrador(ctx, "soc_ganchos", "Banco de ganchos", cabecera_ia(ctx, "Escribe 40 ganchos de apertura honestos (sin clickbait falso) para redes."), plantilla)
    return R("banco de ganchos listo (%s)" % o.split(" ")[0], 0, 1)


@motor("soc_hashtags", "social", "Hashtags y palabras clave por tema, sacados de los textos reales de la web (sin hashtags prohibidos de la marca).", ventas=True)
def soc_hashtags(ctx):
    out = {}
    for l in idiomas_activos(ctx):
        txt = " ".join(t["titulo"] + " " + t["desc"] for t in T(ctx, 30, l, redes=True))
        out[l] = ["#" + w for w in palabras_clave(txt, 15, 5)]
    ctx.estado("soc_hashtags", {"hashtags": out})
    return R("hashtags actualizados: %s" % ", ".join("%s=%d" % (k, len(v)) for k, v in out.items()), 0, 1)


@motor("soc_utm", "datos", "Hoja de enlaces con UTM para cada canal y tema, para medir de donde llegan las visitas.", ventas=True)
def soc_utm(ctx):
    filas = []
    for t in T(ctx, 15, None, redes=True):
        for c in ctx.cfg.get("canales", ["pinterest", "tiktok", "instagram", "facebook"]):
            filas.append({"tema": t["titulo"], "canal": c, "url": utm(t["url"], c, "organico")})
    ctx.estado("soc_utm", {"enlaces": len(filas), "hoja": filas[:200]})
    return R("%d enlaces con UTM listos" % len(filas), 0, 1)


@motor("soc_telegram_posts", "social", "Mensajes para el canal de Telegram del negocio: novedades reales de la semana con enlace.", ventas=True, ia=True, freq="semanal")
def soc_telegram_posts(ctx):
    def f(l, t):
        return "- [%s] %s\n  %s\n  %s" % (l, frase_titulo(t["titulo"]), corto(t["desc"], 180), utm(t["url"], "telegram", "canal"))
    return _social(ctx, "soc_telegram_posts", "Mensajes para el canal de Telegram (borradores)", "Telegram", "Escribe 6 mensajes cortos para un canal de Telegram.", f, 6)


@motor("soc_foros", "social", "Borradores de respuestas utiles (con aviso de que eres de la marca) para foros, Reddit y Quora; sin spam.", ventas=True, ia=True, freq="semanal")
def soc_foros(ctx):
    foros = ctx.cfg.get("foros", [])
    pr = cabecera_ia(ctx, "Redacta 6 respuestas muy utiles a preguntas tipicas en estas comunidades: %s. Cada una debe resolver la duda por si sola, avisar 'Trabajo en %s' y enlazar con naturalidad solo si aporta. Sin spam, respetando las normas de cada comunidad." % (foros, ctx.marca))

    def plantilla():
        out = ["Comunidades objetivo: " + (", ".join(foros) or "(definir en negocio.json)"), "", "Plantilla de respuesta (revisar las normas de cada comunidad antes de publicar):"]
        for t in T(ctx, 5, lang_base(ctx)):
            out.append("- **Pregunta tipo:** «%s»\n  **Respuesta:** resumen util en 5 lineas con la informacion de %s. Cierre: «Soy de %s; si te sirve, tienes la guia completa aqui: %s»" % (frase_titulo(t["titulo"]), t["url"], ctx.marca, utm(t["url"], "foros", "respuestas")))
        return "\n".join(out)
    o, _ = borrador(ctx, "soc_foros", "Respuestas para foros, Reddit y Quora", pr, plantilla)
    return R("borradores para %d comunidades (%s)" % (len(foros), o.split(" ")[0]), 0, 6)


@motor("soc_backlinks", "captacion", "Lista de objetivos de enlaces (directorios, blogs, universidades, medios) y borrador de mensaje de contacto.", ventas=True, ia=True, freq="semanal")
def soc_backlinks(ctx):
    obj = ctx.cfg.get("backlinks", [])
    pr = cabecera_ia(ctx, "Redacta un mensaje corto de contacto para conseguir un enlace legitimo desde estos tipos de sitios: %s. Debe aportar valor real al destinatario." % obj)

    def plantilla():
        return ("Tipos de sitio a contactar: %s\n\nMensaje base (adaptar a cada destino, enviar a mano):\n\nHola, soy del equipo de %s. Vi vuestra seccion sobre [tema] y creemos que "
                "nuestra pagina [URL] puede ser util para vuestros lectores porque [motivo concreto]. Si os encaja, estaremos encantados de que la enlacéis. Gracias.") % ("; ".join(obj) or "(definir)", ctx.marca)
    o, _ = borrador(ctx, "soc_backlinks", "Objetivos de enlaces y mensaje de contacto", pr, plantilla)
    return R("%d tipos de objetivo de enlaces (%s)" % (len(obj), o.split(" ")[0]), 0, 1)


@motor("soc_afiliados", "captacion", "Propone programas de afiliacion y alianzas gratuitas adecuados al negocio, con el mensaje de propuesta.", ventas=True, ia=True, freq="semanal")
def soc_afiliados(ctx):
    al = ctx.cfg.get("alianzas", [])
    pr = cabecera_ia(ctx, "Propone 6 alianzas o programas de afiliacion realistas y gratuitos para este negocio entre: %s. Para cada una: a quien, que se ofrece, como se mide, riesgos." % al)
    o, _ = borrador(ctx, "soc_afiliados", "Alianzas y afiliacion", pr, lambda: "Alianzas candidatas:\n" + "\n".join("- %s: proponer intercambio de contenido y enlace con UTM; medir con las altas desde ese UTM." % a for a in al))
    return R("%d alianzas candidatas (%s)" % (len(al), o.split(" ")[0]), 0, len(al))


@motor("soc_prensa", "captacion", "Angulos de prensa con datos reales de la web y borrador de nota para medios y bloggers.", ventas=True, ia=True, freq="semanal")
def soc_prensa(ctx):
    ang = ctx.cfg.get("prensa", [])
    pr = cabecera_ia(ctx, "Escribe un borrador de nota de prensa y 3 titulares usando solo datos verificables de la web. Angulos posibles: %s" % ang)
    o, _ = borrador(ctx, "soc_prensa", "Angulos y nota de prensa", pr, lambda: "Angulos: " + "; ".join(ang or ["(definir)"]) + "\n\nDatos reales hoy: %s paginas publicadas en %s." % (len(ctx.sitio.paginas()), "/".join(idiomas_activos(ctx))))
    return R("angulos de prensa (%s)" % o.split(" ")[0], 0, 1)


@motor("soc_mercados", "captacion", "Borradores de fichas para plataformas de venta de productos digitales (Gumroad, Hotmart, KDP, Udemy, Etsy) cuando encajan.", ventas=True, ia=True, freq="semanal")
def soc_mercados(ctx):
    m = ctx.cfg.get("mercados", [])
    if not m:
        return R("este negocio no vende productos digitales sueltos: no aplica", 0, 0)
    pr = cabecera_ia(ctx, "Redacta fichas de producto (titulo, descripcion, 5 etiquetas, publico, contenido) para estas plataformas: %s. No pongas precios; los decide el dueno." % m)
    o, _ = borrador(ctx, "soc_mercados", "Fichas para plataformas de venta (sin precios)", pr, lambda: "Plataformas: %s.\nProductos candidatos: %s\nPrecio: lo decide el dueno." % (", ".join(m), "; ".join(frase_titulo(t["titulo"]) for t in T(ctx, 5, lang_base(ctx)))))
    return R("fichas para %d plataformas (%s)" % (len(m), o.split(" ")[0]), 0, len(m))


# ------------------------------------------------------------------ correo (solo borradores; nada se envia)
def _correo(ctx, mid, titulo, instr, plantilla):
    o, _ = borrador(ctx, mid, titulo, cabecera_ia(ctx, instr + " Usa variables de Brevo como {{ contact.FIRSTNAME }}. No incluyas precios: usa [precio vigente]. Todo queda como borrador; el envio lo aprueba el dueno."), plantilla)
    return o


@motor("mail_bienvenida", "email", "Secuencia de bienvenida de 5 correos (borradores para Brevo) con la ayuda mas util de la web.", ventas=True, ia=True, freq="semanal")
def mail_bienvenida(ctx):
    def pl():
        ts = T(ctx, 4, lang_base(ctx))
        c = ["1. Dia 0 — Bienvenida: que es %s y el primer paso. Enlace: %s" % (ctx.marca, ctx.sitio.web)]
        for i, t in enumerate(ts, 2):
            c.append("%d. Dia %d — Ayuda concreta: %s (%s)" % (i, (i - 1) * 2, frase_titulo(t["titulo"]), t["url"]))
        c.append("5. Dia 10 — Invitacion a Premium: que incluye, [precio vigente], como cancelar. Sin presion.")
        return "\n".join(c)
    o = _correo(ctx, "mail_bienvenida", "Secuencia de bienvenida", "Escribe una secuencia de bienvenida de 5 correos con asunto, pre-texto y cuerpo.", pl)
    return R("secuencia de 5 correos (%s)" % o.split(" ")[0], 0, 5)


@motor("mail_reactivacion", "email", "Correos para recuperar a suscriptores inactivos (win-back), 3 pasos, borradores para Brevo.", ventas=True, ia=True, freq="semanal")
def mail_reactivacion(ctx):
    o = _correo(ctx, "mail_reactivacion", "Recuperacion de inactivos", "Escribe 3 correos de reactivacion para suscriptores que no abren desde hace 60 dias (recordatorio util, novedad, despedida amable).",
                lambda: "1. «Te hemos echado de menos»: 3 novedades reales de la web.\n2. «Lo que te perdiste»: la pagina mas leida.\n3. «¿Seguimos?»: enlace para quedarse o darse de baja.")
    return R("3 correos de reactivacion (%s)" % o.split(" ")[0], 0, 3)


@motor("mail_alta_abandonada", "email", "Correos para quien empezo el alta o miro Premium y no termino (recuperacion), borradores para Brevo.", ventas=True, ia=True, freq="semanal")
def mail_alta_abandonada(ctx):
    o = _correo(ctx, "mail_alta_abandonada", "Alta o compra sin terminar", "Escribe 2 correos para quien dejo el alta o la suscripcion Premium sin terminar: ayuda con dudas y enlace para continuar.",
                lambda: "1. A las 2 h: «¿Te ayudamos a terminar?» con enlace directo.\n2. A las 48 h: respuestas a las dudas mas comunes y enlace de contacto de la marca.")
    return R("2 correos de recuperacion (%s)" % o.split(" ")[0], 0, 2)


@motor("mail_asuntos", "email", "Banco de asuntos de correo (30) por tema real, con longitud adecuada y sin trucos engañosos.", ventas=True)
def mail_asuntos(ctx):
    pat = {"es": ["{t}: lo que debes saber", "Tu guia rapida: {t}", "Esta semana en {m}: {t}"], "en": ["{t}: what you need to know", "Your quick guide: {t}", "This week at {m}: {t}"]}
    out = []
    for l in idiomas_activos(ctx):
        for t in T(ctx, 10, l):
            for p in pat[l][:1]:
                out.append({"idioma": l, "asunto": corto(p.replace("{t}", frase_titulo(t["titulo"])).replace("{m}", ctx.marca), 60)})
    ctx.estado("mail_asuntos", {"asuntos": out})
    return R("%d asuntos listos" % len(out), 0, 1)


@motor("mail_boletin_semanal", "email", "Borrador del boletin semanal con las paginas nuevas o mas fuertes de la semana.", ventas=True, ia=True, freq="semanal")
def mail_boletin_semanal(ctx):
    ind = leer_json("estado/indice_paginas.json", {}) or {}
    nuevas = ind.get("nuevas_7d", [])
    base = [t for t in T(ctx, 6, lang_base(ctx))]
    o = _correo(ctx, "mail_boletin_semanal", "Boletin semanal", "Escribe el boletin semanal (asunto, 3 bloques, llamada a la accion) usando paginas nuevas: %s" % nuevas[:8],
                lambda: "Asunto: Esta semana en %s\n\n%s\n\nCierre: enlace a %s" % (ctx.marca, "\n".join("- %s — %s" % (frase_titulo(t["titulo"]), t["url"]) for t in base[:3]), ctx.sitio.web))
    return R("boletin semanal (%s); %d paginas nuevas esta semana" % (o.split(" ")[0], len(nuevas)), 0, 1)


# ------------------------------------------------------------------ clientes y comunidad
@motor("com_resenas", "comunidad", "Mensajes para pedir resenas reales a usuarios satisfechos (borrador; nunca se compran ni se inventan).", ventas=True, ia=True, freq="semanal")
def com_resenas(ctx):
    o = _correo(ctx, "com_resenas", "Peticion de resenas reales", "Escribe 2 mensajes para pedir una resena sincera a quien ya uso el servicio, sin incentivos que violen normas.",
                lambda: "Mensaje: «Hola {{ contact.FIRSTNAME }}, si %s te ha servido, ¿nos cuentas tu experiencia en 1 minuto? Tu opinion ayuda a otras personas. Gracias.»" % ctx.marca)
    return R("peticiones de resena (%s)" % o.split(" ")[0], 0, 2)


@motor("com_nps", "comunidad", "Encuesta NPS de 3 preguntas para medir satisfaccion y detectar a quienes recomendarian la marca.", ventas=True, ia=True, freq="semanal")
def com_nps(ctx):
    o = _correo(ctx, "com_nps", "Encuesta NPS", "Escribe una encuesta NPS de 3 preguntas (0-10, motivo, que mejorar).",
                lambda: "1. De 0 a 10, ¿recomendarias %s a un amigo?\n2. ¿Cual es el motivo principal?\n3. ¿Que mejorarias primero?" % ctx.marca)
    return R("encuesta NPS (%s)" % o.split(" ")[0], 0, 1)


@motor("com_asistente_cobertura", "comunidad", "Compara los temas fuertes de la web con la base de conocimiento del asistente virtual y lista lo que le falta.", ventas=True)
def com_asistente_cobertura(ctx):
    kb = leer_json("asistente/kb.json", None)
    if kb is None:
        return R("este negocio aun no tiene base de conocimiento del asistente", 0, 0)
    txt = json.dumps(kb, ensure_ascii=False).lower()
    faltan = []
    for l in idiomas_activos(ctx):
        for t in T(ctx, 25, l):
            ks = palabras_clave(frase_titulo(t["titulo"]), 3, 5)
            if ks and not all(k in txt for k in ks[:2]):
                faltan.append({"idioma": l, "tema": t["titulo"], "url": t["url"]})
    ctx.estado("com_asistente_cobertura", {"sin_cobertura": len(faltan), "temas": faltan[:30]})
    return R("%d temas fuertes que el asistente aun no conoce" % len(faltan), len(faltan), 1 if faltan else 0)


@motor("com_macros", "comunidad", "Respuestas tipo para soporte (precio, cancelacion, datos, errores) con el tono de la marca, para revisar.", ia=True, freq="semanal")
def com_macros(ctx):
    o = _correo(ctx, "com_macros", "Respuestas tipo de soporte", "Escribe 8 respuestas tipo de soporte (alta, cuenta, pago pendiente, cancelar, privacidad, error, sugerencia, queja) amables y claras.",
                lambda: "Respuestas base: " + "; ".join(["alta", "cuenta", "pago", "cancelacion", "privacidad", "error", "sugerencia", "queja"]) + ". Contacto: la marca; sin prometer plazos que no existan.")
    return R("macros de soporte (%s)" % o.split(" ")[0], 0, 8)
