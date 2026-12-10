# -*- coding: utf-8 -*-
"""Ola 150 · SEO y contenido. Lo que cambia la web en vivo es solo aditivo y pasa la puerta de calidad; el resto son propuestas y borradores."""
import json
import re

from h150 import *  # noqa: F401,F403


# ================================================================= SEO
@motor("seo_titulos_arreglo", "seo", "Acorta en vivo los titulos de mas de 70 caracteres quitando solo el sufijo repetido de la marca; lista el resto con una version corta propuesta.", ventas=True, aplica=True)
def seo_titulos_arreglo(ctx):
    pat = re.compile(r"\s*[|–—-]\s*" + re.escape(ctx.marca) + r"\s*$", re.I)

    def tr(html, p):
        m = re.search(r"(?is)(<title[^>]*>)(.*?)(</title>)", html)
        if not m:
            return None
        nuevo = pat.sub("", m.group(2))
        if nuevo != m.group(2) and 25 <= len(limpia(nuevo)) <= 65:
            return html[:m.start(2)] + nuevo + html[m.end(2):]
        return None
    n = aplicar_a_paginas(ctx, lambda p: len(p.titulo) > 70, tr)
    largos, cortos = [], []
    for p in indexables(ctx):
        base = re.split(r"\s[|–—-]\s", p.titulo)[0]
        if len(p.titulo) > 70:
            largos.append((p.ruta, len(p.titulo), corto(p.titulo, 80), corto(base, 62)))
        elif 0 < len(p.titulo) < 25:
            cortos.append((p.ruta, len(p.titulo), p.titulo))
    ctx.estado("seo_titulos_arreglo", {"aplicados": n, "largos": len(largos), "cortos": len(cortos)})
    if largos or cortos:
        cuerpo = "Titulos largos (se cortan en Google a unos 60-65 caracteres):\n\n" + tabla(["Pagina", "Largo", "Titulo actual", "Version corta propuesta"], largos, 40)
        cuerpo += "\n\nTitulos muy cortos (pierden palabras clave):\n\n" + tabla(["Pagina", "Largo", "Titulo"], cortos, 20)
        prop(ctx, "seo_titulos_arreglo", "Titulos por acortar o ampliar", cuerpo)
    return R("%d titulos acortados en vivo; %d largos y %d cortos por revisar" % (n, len(largos), len(cortos)), len(largos) + len(cortos), 1 if (largos or cortos) else 0, {"aplicados": n},
             top=("Revisar %d titulos largos (propuestas/seo_titulos_arreglo.md)" % len(largos)) if largos else None)


def _nombre(t):
    """Nombre de miga sin banderas ni simbolos al principio."""
    return re.sub(r"^[^\w\u00c0-\u00ff\u00bf\u00a1]+", "", t).strip()[:70] or t[:70]


@motor("seo_migas_schema", "seo", "Anade en vivo datos estructurados de migas de pan (BreadcrumbList) a las paginas dentro de carpetas, con los nombres reales de sus secciones.", ventas=True, aplica=True)
def seo_migas_schema(ctx):
    por = ctx.sitio.por_ruta()
    inicio = {"es": "Inicio", "en": "Home"}
    sin = []

    def tr(html, p):
        if tiene_marca(html, "migas") or "BreadcrumbList" in html or p.ruta == "index.html":
            return None
        if "/" not in p.ruta and not ctx.cfg.get("migas_planas"):
            return None
        partes = p.ruta.split("/")
        items = [(inicio.get(p.lang, "Home"), ctx.sitio.url_de("index.html"))]
        acum = []
        for d in partes[:-1]:
            acum.append(d)
            pg = por.get("/".join(acum) + "/index.html")
            if pg and pg.h1:
                items.append((_nombre(pg.h1[0]), pg.url))
        if partes[-1] != "index.html":
            items.append((_nombre(p.h1[0] if p.h1 else p.titulo), p.url))
        if len(items) < 2:
            return None
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
              "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(items, 1)]}
        txt = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
        return insertar_antes(html, "</head>", bloque_marcado("migas", '<script type="application/ld+json">%s</script>' % txt))
    cand = [p for p in indexables(ctx) if ("/" in p.ruta or (ctx.cfg.get("migas_planas") and p.ruta != "index.html")) and "BreadcrumbList" not in p.jsonld]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con migas de pan; %d candidatas pendientes" % (n, max(0, len(cand) - n)), len(cand), 0, {"aplicados": n})


@motor("seo_paginas_pais_ciudad", "seo", "Crea borradores de paginas nuevas para los huecos de busqueda (HTML con el estilo de la marca, guias relacionadas y fuentes de la propia web); nunca se publican solos.", ventas=True, freq="semanal")
def seo_paginas_pais_ciudad(ctx):
    sem = ctx.cfg.get("semillas", {})
    huecos = []
    for lang, lista in sem.items():
        ps = [p for p in indexables(ctx) if p.lang == lang]
        for s in lista:
            toks = [w for w in re.findall(r"[a-záéíóúñü0-9]{3,}", s.lower()) if w not in STOP]
            ok = any(all(t in (p.titulo + " " + " ".join(p.h1) + " " + " ".join(p.h2[:10])).lower() for t in toks) for p in ps)
            if toks and not ok:
                huecos.append((lang, s))
    oficial = re.compile(ctx.cfg.get("dominios_fuente") or r"$^", re.I)
    hechas = []
    for lang, s in rot(ctx, huecos, 6):
        tk = set(palabras_clave(s, 8, 4))
        rel = sorted(((len(tk & set(palabras_clave(" ".join([p.titulo] + p.h1 + p.h2[:6]), 30, 4))), p) for p in indexables(ctx) if p.lang == lang), key=lambda x: -x[0])
        rel = [p for sc, p in rel if sc > 0][:5]
        fuentes = []
        for p in rel:
            for h in p.enlaces:
                if h.startswith("http") and oficial.search(h) and h not in fuentes:
                    fuentes.append(h)
        es = lang == "es"
        li_rel = "".join('<li><a href="%s">%s</a></li>' % (esc(p.url), esc(p.h1[0] if p.h1 else p.titulo)) for p in rel) or "<li>(sin guias relacionadas todavia)</li>"
        li_fu = "".join('<li><a href="%s" rel="noopener">%s</a></li>' % (esc(u), esc(urllib.parse.urlparse(u).netloc)) for u in fuentes[:5]) or "<li>[añadir fuente oficial verificada]</li>"
        h = ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             '<title>%s | %s</title><meta name="description" content="[escribir 140-155 caracteres con la busqueda y el beneficio]"><meta name="robots" content="noindex">'
             '<link rel="canonical" href="%s/guias/%s/%s.html"></head><body><main style="width:100%%;max-width:none;padding:24px clamp(16px,3vw,48px)">'
             '<p><strong>%s</strong></p><h1>%s</h1><p>[resumen de 40-60 palabras con la respuesta directa y la fuente oficial]</p>'
             '<h2>%s</h2><ol><li>[paso 1 verificado]</li><li>[paso 2 verificado]</li><li>[paso 3 verificado]</li></ol>'
             '<h2>%s</h2><ul>%s</ul><h2>%s</h2><ul>%s</ul><p><a href="%s">%s</a></p><p>%s</p></main></body></html>\n') % (
            lang, esc(s.capitalize()), esc(ctx.marca), ctx.sitio.web, lang, slug(s),
            "BORRADOR: faltan datos verificados; no publicar sin revisar" if es else "DRAFT: verified data missing; do not publish unreviewed",
            esc(s.capitalize()), "Pasos" if es else "Steps", "Fuentes oficiales" if es else "Official sources", li_fu,
            "Guias relacionadas" if es else "Related guides", li_rel, esc(ctx.sitio.web + "/"), esc((ctx.cfg.get("cta") or {}).get(lang, ctx.sitio.web)),
            esc(aviso_borrador(ctx, lang)))
        escribir_texto("propuestas/landings/%s-%s.html" % (lang, slug(s)), h)
        hechas.append((lang, s, len(rel), len(fuentes)))
    ctx.estado("seo_paginas_pais_ciudad", {"huecos": len(huecos), "borradores": [list(x) for x in hechas]})
    prop(ctx, "seo_paginas_pais_ciudad", "Borradores de paginas nuevas",
         "Cada borrador esta en `propuestas/landings/` con la estructura de la marca y marcado `noindex`. Hay que rellenar los datos entre corchetes con la fuente oficial antes de publicar.\n\n" +
         tabla(["Idioma", "Busqueda", "Guias relacionadas", "Fuentes oficiales halladas"], hechas, 30) + "\n\nHuecos totales: %d" % len(huecos))
    return R("%d borradores de pagina nueva (de %d huecos)" % (len(hechas), len(huecos)), len(huecos), len(hechas), top=("Revisar el borrador de pagina «%s»" % hechas[0][1]) if hechas else None)


@motor("seo_intencion_compra", "seo", "Clasifica la intencion de cada pagina (informarse, comparar, actuar) y lista las de intencion de actuar que no llevan a la conversion.", ventas=True)
def seo_intencion_compra(ctx):
    act = re.compile(ctx.cfg.get("intencion_actuar") or r"solicitar|pedir cita|formulario|abogado|precio|coste|cuanto cuesta|tramitar|apply|application|form\b|cost|fee|price|hire|appointment|ticket|comprobar|check", re.I)
    filas, sin = Counter(), []
    for p in grandes(ctx, 150):
        cab = " ".join([p.titulo] + p.h1 + p.h2[:8])
        if act.search(cab):
            filas["actuar"] += 1
            if not enlaza_conversion(ctx, p):
                sin.append((p.ruta, p.titulo[:70], act.search(cab).group(0)))
        elif re.search(r"\bvs\b|compar|diferencia|mejor|best|versus", cab, re.I):
            filas["comparar"] += 1
        else:
            filas["informarse"] += 1
    ctx.estado("seo_intencion_compra", {"reparto": dict(filas), "sin_conversion": len(sin), "lista": sin[:50]})
    if sin:
        prop(ctx, "seo_intencion_compra", "Paginas de intencion de actuar sin camino a la conversion",
             "Reparto de intenciones: %s\n\nPaginas cuyo titulo o encabezados indican que la persona quiere actuar y que no enlazan a la conversion (%s). Anadir un bloque «siguiente paso» (ver `cro_cross_sell_guias`).\n\n%s" % (dict(filas), ctx.cfg.get("cta_destinos", ""), tabla(["Pagina", "Titulo", "Señal"], sin, 40)))
    return R("%d paginas de intencion de actuar sin conversion; reparto %s" % (len(sin), dict(filas)), len(sin), 1 if sin else 0,
             top=("Dar camino a la conversion a %d paginas de intencion de actuar" % len(sin)) if sin else None)


@motor("seo_fragmentos_destacados", "seo", "Busca preguntas en los encabezados sin respuesta directa de 40-60 palabras justo debajo (el formato que Google muestra como fragmento destacado) y propone el esqueleto.", ventas=True, freq="semanal")
def seo_fragmentos_destacados(ctx):
    fal, ok = [], 0
    rx = re.compile(r"(?is)<h([23])[^>]*>(.*?)</h\1>\s*(<p[^>]*>(.*?)</p>)?")
    for p in rot(ctx, grandes(ctx, 200), 300):
        for m in rx.finditer(crudo(ctx, p)):
            q = limpia(m.group(2))
            if not q.endswith("?"):
                continue
            n = len(limpia(m.group(4)).split()) if m.group(3) else 0
            if 25 <= n <= 70:
                ok += 1
            else:
                fal.append((p.ruta, q[:90], n))
    ctx.estado("seo_fragmentos_destacados", {"con_respuesta_directa": ok, "sin": len(fal), "lista": fal[:60]})
    if fal:
        prop(ctx, "seo_fragmentos_destacados", "Preguntas sin respuesta directa",
             "Para cada pregunta: un parrafo de 40-60 palabras que responda sin rodeos, con la cifra o el plazo y la fuente oficial, justo debajo del encabezado.\n\n" + tabla(["Pagina", "Pregunta", "Palabras en el parrafo siguiente"], fal, 50))
    return R("%d preguntas sin respuesta directa y %d bien resueltas" % (len(fal), ok), len(fal), 1 if fal else 0, top=("Escribir respuesta directa a %d preguntas de encabezados" % len(fal)) if fal else None)


@motor("seo_x_default", "seo", "Anade en vivo hreflang x-default a las paginas con version en dos idiomas que no lo tienen (Google sabe cual mostrar a quien no es de ninguno de los dos).", aplica=True)
def seo_x_default(ctx):
    base = ctx.cfg.get("idioma_base", "es")

    def tr(html, p):
        if "x-default" in html.lower() or len(p.hreflang) < 2:
            return None
        url = p.hreflang.get(base) or p.url
        tags = list(re.finditer(r"(?is)<link\b[^>]*hreflang[^>]*>", html))
        if not tags:
            return None
        e = tags[-1].end()
        return html[:e] + '<link rel="alternate" hreflang="x-default" href="%s">' % esc(url) + html[e:]
    cand = [p for p in indexables(ctx) if len(p.hreflang) >= 2 and "x-default" not in p.hreflang]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con x-default; %d pendientes" % (n, max(0, len(cand) - n)), len(cand), 0, {"aplicados": n})


@motor("seo_twitter_cards", "seo", "Anade en vivo la tarjeta grande de X/Twitter a las paginas que ya tienen imagen Open Graph y no tienen tarjeta (vista previa al compartir el enlace).", ventas=True, aplica=True)
def seo_twitter_cards(ctx):
    def tr(html, p):
        if "twitter:card" in html.lower() or not p.og.get("og:image"):
            return None
        return insertar_antes(html, "</head>", '<meta name="twitter:card" content="summary_large_image">')
    cand = [p for p in indexables(ctx) if p.og.get("og:image")]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con tarjeta de X; %d con imagen social" % (n, len(cand)), 0, 0, {"aplicados": n})


@motor("seo_anclas_genericas", "seo", "Detecta enlaces internos con texto generico («haz clic aqui») y propone el texto descriptivo con el titulo real de la pagina destino.", ventas=True, freq="semanal")
def seo_anclas_genericas(ctx):
    por = ctx.sitio.por_ruta()
    filas = []
    for p in rot(ctx, grandes(ctx, 100), 400):
        for h, t in anclas(crudo(ctx, p)):
            if t.lower().strip(" .:→>»") not in ANCLAS_GENERICAS:
                continue
            r = ctx.sitio.resolver(p.ruta, h)
            n = ctx.sitio.normaliza(r) if r is not None else None
            d = por.get(n) if n else None
            if d and d.h1:
                filas.append((p.ruta, t, d.ruta, d.h1[0][:70]))
    ctx.estado("seo_anclas_genericas", {"total": len(filas), "lista": filas[:80]})
    if filas:
        prop(ctx, "seo_anclas_genericas", "Enlaces con texto generico", tabla(["Pagina", "Texto actual", "Destino", "Texto propuesto"], filas, 60))
    return R("%d enlaces internos con texto generico" % len(filas), len(filas), 1 if filas else 0)


@motor("seo_profundidad_clics", "seo", "Mide a cuantos clics de la portada esta cada pagina; las que quedan a mas de 3 clics o sin camino se ven peor en buscadores. Propone portales intermedios.", freq="semanal")
def seo_profundidad_clics(ctx):
    g = ctx.sitio.grafo()
    ini = ctx.sitio.normaliza("") or "index.html"
    prof = {ini: 0}
    cola = [ini]
    while cola:
        a = cola.pop(0)
        for b in g.get(a, ()):
            if b not in prof:
                prof[b] = prof[a] + 1
                cola.append(b)
    ind = {p.ruta for p in indexables(ctx)}
    hondas = sorted([r for r in ind if prof.get(r, 99) > 3 and prof.get(r, 99) != 99], key=lambda r: -prof[r])
    sin = sorted(r for r in ind if r not in prof)
    dist = Counter(min(v, 6) for r, v in prof.items() if r in ind)
    ctx.estado("seo_profundidad_clics", {"distribucion": dict(dist), "a_mas_de_3_clics": len(hondas), "sin_camino": len(sin), "ejemplos": hondas[:20], "sin_camino_ejemplos": sin[:20]})
    carp = Counter(r.rsplit("/", 1)[0] if "/" in r else "(raiz)" for r in hondas + sin)
    if hondas or sin:
        prop(ctx, "seo_profundidad_clics", "Paginas lejos de la portada",
             "Distribucion por clics desde la portada: %s\n\nA mas de 3 clics: %d · sin camino desde la portada: %d.\n\nCarpetas con mas paginas lejanas (candidatas a un indice o portal intermedio enlazado desde la portada):\n\n%s" % (dict(sorted(dist.items())), len(hondas), len(sin), tabla(["Carpeta", "Paginas"], carp.most_common(15))))
    return R("%d paginas a mas de 3 clics y %d sin camino desde la portada" % (len(hondas), len(sin)), len(hondas) + len(sin), 1 if (hondas or sin) else 0)


@motor("seo_descripciones_arreglo", "seo", "Revisa la longitud de las meta descripciones (120-160) y propone una version a partir del primer parrafo real; mejora el porcentaje de clics en Google.", ventas=True, freq="semanal")
def seo_descripciones_arreglo(ctx):
    mal = []
    for p in grandes(ctx, 120):
        n = len(p.desc)
        if n and (n < 90 or n > 165):
            prim = primer_parrafo(crudo(ctx, p))
            mal.append((p.ruta, n, corto(prim, 155) if prim else "(escribir)"))
    ctx.estado("seo_descripciones_arreglo", {"fuera_de_rango": len(mal), "lista": mal[:80]})
    if mal:
        prop(ctx, "seo_descripciones_arreglo", "Descripciones fuera de rango", tabla(["Pagina", "Largo actual", "Propuesta"], mal, 60))
    return R("%d descripciones fuera de 90-165 caracteres" % len(mal), len(mal), 1 if mal else 0)


# ================================================================= CONTENIDO
@motor("contenido_actualizacion", "contenido", "Ordena las paginas por urgencia de renovar (antiguedad de su fecha de comprobacion x enlaces entrantes) y deja la cola de la semana con lo que hay que verificar.", ventas=True)
def contenido_actualizacion(ctx):
    inl = inlinks(ctx)
    hoy_d = ahora().date()
    filas = []
    for p in grandes(ctx, 200):
        f = fecha_texto(p)
        if not f:
            continue
        try:
            edad = (hoy_d - datetime.date.fromisoformat(f)).days
        except Exception:
            continue
        filas.append((round(edad * (1 + inl.get(p.ruta, 0) ** 0.5), 1), edad, inl.get(p.ruta, 0), p.ruta, f))
    filas.sort(reverse=True)
    cola = [{"ruta": r, "edad_dias": e, "entrantes": i, "fecha": f} for _, e, i, r, f in filas[:40]]
    ctx.estado("contenido_actualizacion", {"con_fecha": len(filas), "cola": cola})
    if filas and filas[0][1] >= 30:
        prop(ctx, "contenido_actualizacion", "Cola de renovacion de contenido",
             "Paginas con la fecha de comprobacion mas antigua y mas visibles por enlaces internos. Para cada una: abrir la fuente oficial, confirmar cifras y plazos y cambiar la fecha solo si se ha comprobado.\n\n" + tabla(["Pagina", "Dias sin comprobar", "Enlaces entrantes", "Fecha"], [(c["ruta"], c["edad_dias"], c["entrantes"], c["fecha"]) for c in cola], 30))
    return R("%d paginas con fecha; la mas urgente: %s" % (len(filas), filas[0][3] if filas else "-"), len(filas), 1 if filas else 0, top=("Renovar %s (%d dias sin comprobar)" % (filas[0][3], filas[0][1])) if filas and filas[0][1] >= 30 else None)


@motor("contenido_glosario", "contenido", "Reune los terminos que se repiten en los encabezados de varias paginas y deja un borrador de glosario por idioma enlazando a cada guia (SEO de definiciones).", ventas=True, freq="semanal")
def contenido_glosario(ctx):
    cuenta = defaultdict(set)
    for p in grandes(ctx, 150):
        for t in p.h2:
            tt = t.lower().strip(" :.¿?")
            if 2 <= len(tt.split()) <= 4 and not t.endswith("?"):
                cuenta[(tt, p.lang)].add(p.ruta)
    terms = sorted(((k, v) for k, v in cuenta.items() if len(v) >= 2), key=lambda kv: (-len(kv[1]), kv[0][0]))
    n = 0
    for lang in idiomas_activos(ctx):
        sel = [(k[0], sorted(v)) for k, v in terms if k[1] == lang][:40]
        if not sel:
            continue
        n += len(sel)
        li = "".join('<li><strong>%s</strong>: %s</li>\n' % (esc(t.capitalize()), ", ".join('<a href="/%s">%s</a>' % (esc(r), esc(r.rsplit("/", 1)[-1].replace(".html", "").replace("-", " "))) for r in rs[:3])) for t, rs in sel)
        h = '<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s | %s</title><meta name="robots" content="noindex"></head><body><main style="width:100%%;padding:24px"><h1>%s</h1><ul>\n%s</ul></main></body></html>\n' % (
            lang, "Glosario" if lang == "es" else "Glossary", esc(ctx.marca), "Glosario" if lang == "es" else "Glossary", li)
        escribir_texto("propuestas/landings/glosario-%s.html" % lang, h)
    ctx.estado("glosario", {"terminos": n})
    return R("%d terminos de glosario en borradores por idioma" % n, n, 1 if n else 0)


@motor("contenido_resumen_arriba", "contenido", "Detecta guias largas sin resumen al principio y propone el resumen de 2-3 lineas (lo que mas leen los visitantes con prisa y lo que Google suele citar).", ventas=True, freq="semanal")
def contenido_resumen_arriba(ctx):
    filas = []
    for p in rot(ctx, [q for q in grandes(ctx, 500)], 300):
        h = crudo(ctx, p)
        cuerpo = h[h.lower().find("<h1"):][:3500] if "<h1" in h.lower() else h[:3500]
        if re.search(r"(?i)resumen|en breve|tl;dr|key points|in short|at a glance|lo esencial|summary", cuerpo):
            continue
        filas.append((p.ruta, p.palabras, corto(primer_parrafo(h), 200) or "(escribir)"))
    ctx.estado("contenido_resumen_arriba", {"sin_resumen": len(filas), "lista": filas[:60]})
    if filas:
        prop(ctx, "contenido_resumen_arriba", "Guias largas sin resumen inicial", "Plantilla: «En breve: [respuesta en 1 frase] · Plazo: [dato oficial] · Fuente: [enlace oficial]».\n\n" + tabla(["Pagina", "Palabras", "Primer parrafo actual (base del resumen)"], filas, 40))
    return R("%d guias largas sin resumen inicial" % len(filas), len(filas), 1 if filas else 0)


@motor("contenido_legibilidad", "contenido", "Mide la longitud media de las frases de cada pagina clave; mas de 25 palabras por frase aleja a quien lee en movil. Lista las mas densas.", freq="semanal")
def contenido_legibilidad(ctx):
    filas = []
    for p in grandes(ctx, 200):
        frases = [f for f in re.split(r"(?<=[.!?])\s+", p.texto) if len(f.split()) >= 4]
        if len(frases) < 5:
            continue
        m = sum(len(f.split()) for f in frases) / len(frases)
        if m > 24:
            filas.append((round(m, 1), p.ruta, len(frases)))
    filas.sort(reverse=True)
    ctx.estado("contenido_legibilidad", {"densas": len(filas), "lista": filas[:50]})
    if filas:
        prop(ctx, "contenido_legibilidad", "Paginas con frases demasiado largas", "Objetivo: menos de 20 palabras por frase en las instrucciones y los pasos.\n\n" + tabla(["Palabras por frase", "Pagina", "Frases medidas"], filas, 40))
    return R("%d paginas con frases largas (media >24 palabras)" % len(filas), len(filas), 1 if filas else 0)


# ================================================================= CALIDAD
@motor("calidad_velocidad_real", "calidad", "Mide la velocidad real con PageSpeed Insights (API gratuita) de 3 paginas clave al dia en movil y guarda la tendencia.", fuente="PageSpeed Insights")
def calidad_velocidad_real(ctx):
    if ctx.sin_red:
        return R("sin red: no se mide hoy", 0, 0)
    clave = os.environ.get("PSI_API_KEY", "")
    temas_ = [t["url"] for t in T(ctx, 9, None)] or [ctx.sitio.web + "/"]
    urls = [ctx.sitio.web + "/"] + rot(ctx, temas_, 2)
    hist = leer_json("estado/calidad_velocidad_real.json", {}) or {}
    datos = (hist.get("resultado") or {}).get("medidas", {})
    mal = []
    for u in urls[:3]:
        q = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?strategy=mobile&category=performance&url=" + urllib.parse.quote(u, safe="") + ("&key=" + clave if clave else "")
        st, txt = get(ctx, q, timeout=45, max_bytes=3_000_000)
        if st != 200 or not txt:
            datos.setdefault(u, []).append({"f": hoy(), "error": st})
            datos[u] = datos[u][-30:]
            continue
        try:
            j = json.loads(txt)
            lh = j["lighthouseResult"]
            sc = int(round(100 * lh["categories"]["performance"]["score"]))
            au = lh["audits"]
            fila = {"f": hoy(), "puntos": sc, "lcp_s": round(au["largest-contentful-paint"]["numericValue"] / 1000, 1), "cls": round(au["cumulative-layout-shift"]["numericValue"], 3),
                    "tbt_ms": int(au["total-blocking-time"]["numericValue"])}
        except Exception:
            datos.setdefault(u, []).append({"f": hoy(), "error": "respuesta no valida"})
            continue
        datos.setdefault(u, []).append(fila)
        datos[u] = datos[u][-30:]
        if sc < 70:
            mal.append((u, sc, fila["lcp_s"]))
    ctx.estado("calidad_velocidad_real", {"medidas": datos})
    ok = sum(1 for u in datos.values() if u and "puntos" in u[-1])
    limitado = [u for u in urls[:3] if datos.get(u) and datos[u][-1].get("error") in (429, 403)]
    if limitado and not clave:
        return R("Google limita PageSpeed sin clave gratuita (PSI_API_KEY): %d de %d mediciones rechazadas" % (len(limitado), len(urls[:3])), 0, 0)
    if mal:
        prop(ctx, "calidad_velocidad_real", "Paginas lentas en movil", tabla(["Pagina", "Puntos (0-100)", "LCP (s)"], mal) + "\n\nSuele arreglarse con: imagenes mas ligeras y con ancho/alto, fuentes con font-display y menos scripts de terceros.")
    return R("%d paginas medidas; %d por debajo de 70 puntos" % (ok, len(mal)), len(mal), 1 if mal else 0, top=("Mejorar la velocidad movil de %s (%s puntos)" % (mal[0][0], mal[0][1])) if mal else None)


@motor("calidad_contraste", "calidad", "Calcula el contraste de los colores de texto sobre el fondo (variables CSS de cada tema, claro y oscuro) frente al minimo de accesibilidad 4.5:1 y avisa de los pares que no llegan.")
def calidad_contraste(ctx):
    css = css_todo(ctx)
    bloques, vistos = [], set()
    for sel, cuerpo in re.findall(r"([^{}]+)\{([^{}]*--[a-z0-9-]+\s*:\s*#[0-9a-fA-F]{3,6}[^{}]*)\}", css):
        cols = {}
        for n, v in re.findall(r"--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b", cuerpo):
            if len(v) in (4, 7):
                cols[n] = v
        clave = tuple(sorted(cols.items()))
        if len(cols) >= 3 and clave not in vistos:
            vistos.add(clave)
            bloques.append((sel.strip().split("\n")[-1][:40], cols))
    filas, mal = [], []
    for sel, cols in bloques:
        fondos = [n for n in cols if re.fullmatch(r"bg|card|panel|surface|background|bg2|fondo", n)]
        textos = [n for n in cols if re.search(r"^(text|txt|muted|mut|ink|fg|color|link|green|gold|red|acc|acc2|accent|primary|brand)$", n)]
        for f in fondos:
            for t in textos:
                c = contraste(cols[t], cols[f])
                filas.append((sel, t, cols[t], f, cols[f], round(c, 2)))
                if c < 4.5:
                    mal.append((sel, t, cols[t], f, cols[f], round(c, 2)))
    ctx.estado("calidad_contraste", {"temas": len(bloques), "pares": len(filas), "bajos": [list(m) for m in mal[:30]]})
    if mal:
        prop(ctx, "calidad_contraste", "Pares de colores con poco contraste", "Minimo recomendado 4.5:1 para texto normal (3:1 para texto grande o iconos). Los colores de acento solo sirven como texto si llegan al minimo; si no, usarlos solo en fondos de boton con texto oscuro.\n\n" + tabla(["Tema", "Texto", "Color", "Fondo", "Color fondo", "Contraste"], mal, 30))
    return R("%d temas de color y %d pares medidos; %d bajo 4.5:1" % (len(bloques), len(filas), len(mal)), len(mal), 1 if mal else 0)


@motor("calidad_schema_valido", "calidad", "Comprueba que cada bloque de datos estructurados (JSON-LD) se lee como JSON valido y tiene @context y @type; un bloque roto hace perder los resultados enriquecidos.")
def calidad_schema_valido(ctx):
    mal, total = [], 0
    for p in ctx.sitio.paginas():
        h = crudo(ctx, p)
        for blk in re.findall(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h):
            total += 1
            try:
                j = json.loads(blk)
                for it in (j if isinstance(j, list) else [j]):
                    if isinstance(it, dict) and "@graph" not in it and ("@type" not in it or "@context" not in it):
                        raise ValueError("falta @type o @context")
            except Exception as ex:  # noqa: BLE001
                mal.append((p.ruta, str(ex)[:70]))
    ctx.estado("calidad_schema_valido", {"bloques": total, "rotos": len(mal), "lista": mal[:40]})
    if mal:
        prop(ctx, "calidad_schema_valido", "Datos estructurados con errores", tabla(["Pagina", "Error"], mal, 40))
    return R("%d bloques JSON-LD revisados; %d con error" % (total, len(mal)), len(mal), 1 if mal else 0, top=("Corregir %d bloques JSON-LD rotos" % len(mal)) if mal else None)


@motor("calidad_imagenes_dimensiones", "calidad", "Cuenta las imagenes sin ancho y alto declarados (provocan saltos de diseno al cargar) y las pagina con mas casos.", freq="semanal")
def calidad_imagenes_dimensiones(ctx):
    sin, total, por = 0, 0, Counter()
    for p in ctx.sitio.paginas():
        for src, alt, tag in p.imgs:
            total += 1
            if not (re.search(r"\bwidth\s*=", tag, re.I) and re.search(r"\bheight\s*=", tag, re.I)):
                if "aspect-ratio" in tag or re.search(r"style\s*=\s*[\"'][^\"']*(width|height)", tag, re.I):
                    continue
                sin += 1
                por[p.ruta] += 1
    ctx.estado("calidad_imagenes_dimensiones", {"imagenes": total, "sin_dimensiones": sin, "top": por.most_common(20)})
    if sin:
        prop(ctx, "calidad_imagenes_dimensiones", "Imagenes sin ancho y alto", "Anadir `width` y `height` (o `aspect-ratio` en CSS) reduce el salto de diseno (CLS), una de las tres medidas de velocidad de Google.\n\n" + tabla(["Pagina", "Imagenes sin dimensiones"], por.most_common(25)))
    return R("%d de %d imagenes sin ancho y alto" % (sin, total), sin, 1 if sin else 0)


@motor("calidad_accesibilidad_extra", "calidad", "Revisa lo que otros motores no miran: saltos en el orden de encabezados, iframes sin titulo, tablas sin cabecera y enlaces con solo un icono.", freq="semanal")
def calidad_accesibilidad_extra(ctx):
    hall = defaultdict(list)
    for p in rot(ctx, ctx.sitio.paginas(), 500):
        h = crudo(ctx, p)
        niv = [int(x) for x in re.findall(r"(?i)<h([1-6])\b", h)]
        if any(b - a > 1 for a, b in zip(niv, niv[1:])):
            hall["salto de encabezados"].append(p.ruta)
        if re.search(r"(?is)<iframe\b(?![^>]*\btitle\s*=)", h):
            hall["iframe sin title"].append(p.ruta)
        if re.search(r"(?is)<table\b(?:(?!</table>).)*</table>", h) and not re.search(r"(?i)<th\b", h):
            hall["tabla sin th"].append(p.ruta)
        if re.search(r'(?is)<a\b(?![^>]*aria-label)[^>]*>\s*(<(?:svg|img|i)\b[^>]*>(?:</i>)?)\s*</a>', h) and re.search(r'(?is)<a\b(?![^>]*aria-label)[^>]*>\s*<img\b(?![^>]*\balt\s*=\s*"[^"]+")', h):
            hall["enlace con icono sin nombre"].append(p.ruta)
    tot = sum(len(v) for v in hall.values())
    ctx.estado("calidad_accesibilidad_extra", {k: {"paginas": len(v), "ejemplos": v[:8]} for k, v in hall.items()})
    if tot:
        prop(ctx, "calidad_accesibilidad_extra", "Accesibilidad: casos adicionales", tabla(["Tipo", "Paginas", "Ejemplos"], [(k, len(v), ", ".join(v[:3])) for k, v in hall.items()]))
    return R("%d casos de accesibilidad extra en %d tipos" % (tot, len(hall)), tot, 1 if tot else 0)


def _png_tam(ruta):
    try:
        with open(os.path.join(RAIZ, ruta), "rb") as f:
            b = f.read(32)
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(b[16:20], "big"), int.from_bytes(b[20:24], "big")
    except Exception:
        pass
    return None


@motor("calidad_og_imagen", "calidad", "Comprueba que la imagen social (og:image) de cada pagina existe, es PNG/JPG y mide al menos 1200x630 (si es PNG); si no, el enlace compartido sale sin imagen o recortado.", ventas=True, freq="semanal")
def calidad_og_imagen(ctx):
    mal, usadas = [], Counter()
    base = ctx.sitio.web
    for p in indexables(ctx):
        u = p.og.get("og:image", "")
        if not u:
            continue
        usadas[u] += 1
        loc = u[len(base) + 1:] if u.startswith(base + "/") else (u if not u.startswith("http") else None)
        if loc is None:
            continue
        if not os.path.exists(os.path.join(RAIZ, loc)):
            mal.append((p.ruta, u, "archivo no existe"))
        elif loc.lower().endswith(".svg"):
            mal.append((p.ruta, u, "SVG: Facebook y X no lo muestran"))
        elif loc.lower().endswith(".png"):
            t = _png_tam(loc)
            if t and (t[0] < 1200 or t[1] < 630) and not (abs(t[0] / max(t[1], 1) - 1) < 0.05):
                mal.append((p.ruta, u, "%dx%d (<1200x630)" % t))
    unicas = {m[1]: m for m in mal}
    ctx.estado("calidad_og_imagen", {"imagenes_distintas": len(usadas), "problemas": len(mal), "por_imagen": [list(v) for v in unicas.values()][:30]})
    if mal:
        prop(ctx, "calidad_og_imagen", "Imagenes sociales con problemas", tabla(["Pagina (ejemplo)", "Imagen", "Problema"], list(unicas.values()), 30) + "\n\nTodas las imagenes sociales deben llevar el logo de la marca y tener aspecto de foto real; nada de renders planos ni recortes con borde feo.")
    return R("%d imagenes sociales distintas; %d con problema" % (len(usadas), len(unicas)), len(unicas), 1 if unicas else 0)


@motor("calidad_fuentes_web", "calidad", "Detecta paginas que cargan fuentes de Google sin preconexion ni font-display (retrasan el primer texto visible) y prepara la linea exacta.", freq="semanal")
def calidad_fuentes_web(ctx):
    sin = []
    for p in ctx.sitio.paginas():
        h = crudo(ctx, p)
        if "fonts.googleapis.com" in h and "rel=\"preconnect\"" not in h and "rel='preconnect'" not in h:
            sin.append(p.ruta)
        elif "fonts.googleapis.com" in h and "display=swap" not in h:
            sin.append(p.ruta)
    por = Counter(r.rsplit("/", 1)[0] if "/" in r else "(raiz)" for r in sin)
    ctx.estado("calidad_fuentes_web", {"paginas": len(sin), "por_carpeta": dict(por.most_common(10))})
    if sin:
        prop(ctx, "calidad_fuentes_web", "Fuentes de Google sin optimizar",
             "Anadir en el `<head>` (o en la plantilla que genera estas paginas):\n\n```html\n<link rel=\"preconnect\" href=\"https://fonts.googleapis.com\">\n<link rel=\"preconnect\" href=\"https://fonts.gstatic.com\" crossorigin>\n```\n\ny usar `&display=swap` en la direccion de la fuente.\n\n" + tabla(["Carpeta", "Paginas"], por.most_common(10)))
    return R("%d paginas con fuentes de Google sin optimizar" % len(sin), len(sin), 1 if sin else 0)
