# -*- coding: utf-8 -*-
"""Motores de SEO y de calidad tecnica de la web. Cambios en vivo solo los aditivos e idempotentes."""
import json
import re
from collections import Counter

from base import *


# ------------------------------------------------------------------ auditorias SEO
@motor("seo_titulos", "seo", "Audita titulos: vacios, cortos, largos y repetidos; lista los 25 peores.")
def seo_titulos(ctx):
    ps = ctx.sitio.paginas()
    cnt = Counter(p.titulo for p in ps if p.titulo)
    mal = []
    for p in ps:
        t = p.titulo
        if not t:
            mal.append((p.ruta, "sin titulo"))
        elif len(t) < 20:
            mal.append((p.ruta, "corto (%d)" % len(t)))
        elif len(t) > 65:
            mal.append((p.ruta, "largo (%d)" % len(t)))
        elif cnt[t] > 1:
            mal.append((p.ruta, "repetido x%d" % cnt[t]))
    ctx.estado("seo_titulos", {"paginas": len(ps), "con_problema": len(mal), "ejemplos": mal[:25]})
    return R("%d de %d paginas con titulo mejorable" % (len(mal), len(ps)), len(mal), 1 if mal else 0)


@motor("seo_h1", "seo", "Comprueba que cada pagina tenga un unico H1.")
def seo_h1(ctx):
    mal = [(p.ruta, len(p.h1)) for p in ctx.sitio.paginas() if len(p.h1) != 1]
    ctx.estado("seo_h1", {"sin_h1_unico": len(mal), "ejemplos": mal[:30]})
    return R("%d paginas sin H1 unico" % len(mal), len(mal), 1 if mal else 0)


@motor("seo_hreflang", "seo", "Verifica que los pares de idioma (hreflang) se enlacen en los dos sentidos.")
def seo_hreflang(ctx):
    por_url = {p.url: p for p in ctx.sitio.paginas()}
    mal = []
    con = 0
    for p in ctx.sitio.paginas():
        for lg, href in p.hreflang.items():
            con += 1
            q = por_url.get(href) or por_url.get(href.rstrip("/") + "/") or por_url.get(href.rstrip("/"))
            if not q:
                mal.append((p.ruta, "destino no existe: " + href[:80]))
            elif p.url not in q.hreflang.values() and (p.canon or p.url) not in q.hreflang.values():
                mal.append((p.ruta, "no reciproco con " + q.ruta))
    ctx.estado("seo_hreflang", {"enlaces_hreflang": con, "fallos": len(mal), "ejemplos": mal[:30]})
    return R("%d enlaces hreflang, %d fallos" % (con, len(mal)), len(mal), 1 if mal else 0)


@motor("seo_huerfanas", "seo", "Encuentra paginas a las que no llega ningun enlace interno.")
def seo_huerfanas(ctx):
    inl = inlinks(ctx)
    hu = [p.ruta for p in ctx.sitio.paginas() if inl.get(p.ruta, 0) == 0 and p.ruta != "index.html"]
    ctx.estado("seo_huerfanas", {"huerfanas": len(hu), "ejemplos": hu[:40]})
    return R("%d paginas huerfanas" % len(hu), len(hu), 1 if hu else 0)


@motor("seo_enlaces_rotos", "seo", "Detecta enlaces internos e imagenes que apuntan a archivos que no existen.")
def seo_enlaces_rotos(ctx):
    s = ctx.sitio
    rotos = []
    for p in s.paginas():
        for h in p.enlaces:
            r = s.resolver(p.ruta, h)
            if r is None or r == "":
                continue
            if not s.existe(r):
                rotos.append((p.ruta, h[:90]))
        for src, _, _ in p.imgs:
            r = s.resolver(p.ruta, src)
            if r and not s.existe(r):
                rotos.append((p.ruta, "img " + src[:80]))
    ctx.estado("seo_enlaces_rotos", {"rotos": len(rotos), "ejemplos": rotos[:40]})
    return R("%d enlaces internos o imagenes rotos" % len(rotos), len(rotos), 1 if rotos else 0)


@motor("seo_contenido_fino", "seo", "Lista paginas con poco texto que Google puede ignorar.")
def seo_contenido_fino(ctx):
    umbral = int(ctx.cfg.get("palabras_minimas", 200))
    f = sorted([(p.ruta, p.palabras) for p in ctx.sitio.paginas() if p.palabras < umbral], key=lambda x: x[1])
    ctx.estado("seo_contenido_fino", {"umbral": umbral, "paginas": len(f), "peores": f[:40]})
    return R("%d paginas con menos de %d palabras" % (len(f), umbral), len(f), 1 if f else 0)


@motor("seo_duplicados", "seo", "Busca paginas con descripcion casi identica.")
def seo_duplicados(ctx):
    d = Counter(p.desc for p in ctx.sitio.paginas() if p.desc and len(p.desc) > 40)
    rep = [(k[:80], v) for k, v in d.items() if v > 1]
    ctx.estado("seo_duplicados", {"descripciones_repetidas": len(rep), "ejemplos": sorted(rep, key=lambda x: -x[1])[:20]})
    return R("%d descripciones repetidas" % len(rep), len(rep), 1 if rep else 0)


@motor("seo_canibalizacion", "seo", "Detecta paginas que compiten por las mismas palabras clave en el titulo.", ventas=True)
def seo_canibalizacion(ctx):
    grupos = {}
    for p in ctx.sitio.paginas():
        if not p.titulo:
            continue
        clave = tuple(sorted(palabras_clave(sin_marca(p.titulo, ctx.marca), 4, 4)))
        if len(clave) >= 3:
            grupos.setdefault((clave, p.lang), []).append(p.ruta)
    comp = [(" ".join(k[0]), v[:6]) for k, v in grupos.items() if len(v) > 1]
    comp.sort(key=lambda x: -len(x[1]))
    ctx.estado("seo_canibalizacion", {"grupos": len(comp), "ejemplos": comp[:25]})
    return R("%d grupos de paginas que compiten entre si" % len(comp), len(comp), 1 if comp else 0)


@motor("seo_frescura", "seo", "Detecta paginas con contenido sin renovar desde hace meses (fechas visibles).")
def seo_frescura(ctx):
    import datetime
    lim = (ahora().date() - datetime.timedelta(days=int(ctx.cfg.get("dias_obsoleto", 120)))).isoformat()
    viejas = []
    for p in ctx.sitio.paginas():
        if p.fechas:
            ultima = max(p.fechas)
            if ultima < lim:
                viejas.append((p.ruta, ultima))
    viejas.sort(key=lambda x: x[1])
    ctx.estado("seo_frescura", {"limite": lim, "viejas": len(viejas), "mas_antiguas": viejas[:40]})
    return R("%d paginas con ultima fecha anterior a %s" % (len(viejas), lim), len(viejas), 1 if viejas else 0)


@motor("seo_robots", "seo", "Mantiene robots.txt: mapa del sitio declarado y carpetas internas fuera de buscadores.", aplica=True)
def seo_robots(ctx):
    t = ctx.contenido("robots.txt")
    if not t:
        return R("no hay robots.txt", 1, 1)
    nuevo = t
    if "Disallow: /propuestas/" not in nuevo:
        extra = "Disallow: /estado/\nDisallow: /propuestas/\nDisallow: /motores/\n"
        if re.search(r"(?im)^user-agent:\s*\*\s*$", nuevo):
            nuevo = re.sub(r"(?im)^(user-agent:\s*\*\s*\n)", lambda m: m.group(1) + extra, nuevo, count=1)
        else:
            nuevo = "User-agent: *\n" + extra + nuevo
    if "sitemap:" not in nuevo.lower() and ctx.sitio.web:
        nuevo = nuevo.rstrip("\n") + "\n\nSitemap: %s/sitemap.xml\n" % ctx.sitio.web
    ap = ctx.editar("robots.txt", nuevo) if nuevo != t else False
    return R("robots.txt revisado" + (" y corregido" if ap else ", sin cambios"), 0, 0)


@motor("seo_sitemap_huerfanas", "seo", "Publica sitemap-motores.xml con las paginas indexables que faltan en los mapas del sitio.", aplica=True, ventas=True)
def seo_sitemap_huerfanas(ctx):
    en_mapa = set()
    for f in ctx.sitio.archivos():
        if re.match(r"(?i)sitemap.*\.xml$", f.split("/")[-1]) and f != "sitemap-motores.xml":
            for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", leer_texto(f)):
                en_mapa.add(u.rstrip("/"))
    faltan = []
    for p in ctx.sitio.paginas():
        if p.url.rstrip("/") not in en_mapa and not es_noindex(p) and (not p.canon or p.canon.rstrip("/") == p.url.rstrip("/")):
            faltan.append(p.url)
    faltan = sorted(set(faltan))[:5000]
    if faltan:
        xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (esc(u), hoy()) for u in faltan) + "</urlset>\n")
        ctx.editar("sitemap-motores.xml", xml)
        rb = ctx.contenido("robots.txt")
        if rb and "sitemap-motores.xml" not in rb and ctx.sitio.web:
            ctx.editar("robots.txt", rb.rstrip("\n") + "\nSitemap: %s/sitemap-motores.xml\n" % ctx.sitio.web)
    ctx.estado("seo_sitemap_huerfanas", {"en_mapas": len(en_mapa), "faltaban": len(faltan), "ejemplos": faltan[:20]})
    return R("%d paginas indexables faltaban en los mapas del sitio" % len(faltan), len(faltan), 0)


@motor("seo_indexnow", "seo", "Avisa a Bing/Yandex (IndexNow) de las paginas nuevas o cambiadas por los motores.", ventas=True, fuente="IndexNow")
def seo_indexnow(ctx):
    clave = None
    for f in ctx.sitio.archivos():
        m = re.match(r"^([A-Za-z0-9-]{8,128})\.txt$", f)
        if m and "/" not in f and leer_texto(f).strip() == m.group(1):
            clave = m.group(1)
            break
    urls = [ctx.sitio.url_de(r) for r in ctx.cambios if r.endswith(".html")]
    prev = leer_json("estado/indexnow_enviadas.json", {"urls": []})
    nuevas = [u for u in urls if u not in prev.get("urls", [])]
    if not clave or not nuevas or ctx.sin_red or not ctx.sitio.web:
        return R("sin clave IndexNow o sin paginas cambiadas hoy (%d)" % len(nuevas), 0, 0)
    host = re.sub(r"^https?://", "", ctx.sitio.web)
    try:
        st, _ = http("https://api.indexnow.org/indexnow", {"host": host, "key": clave,
                     "keyLocation": "%s/%s.txt" % (ctx.sitio.web, clave), "urlList": nuevas[:500]})
        guardar_json("estado/indexnow_enviadas.json", {"urls": (prev.get("urls", []) + nuevas)[-1000:]})
        return R("IndexNow aceptado (%s) para %d URL" % (st, len(nuevas)), 0, len(nuevas))
    except Exception as ex:
        return R("IndexNow no disponible hoy (%s)" % type(ex).__name__, 0, 0)


# ------------------------------------------------------------------ correcciones SEO aditivas
@motor("seo_meta_descripcion", "seo", "Anade meta description (desde el primer parrafo real) a las paginas que no tienen.", aplica=True)
def seo_meta_descripcion(ctx):
    def tr(html, p):
        if re.search(r'(?i)<meta[^>]+name=["\']description["\']', html):
            return None
        d = primer_parrafo(html) or (p.h1[0] if p.h1 else "")
        d = corto(d, 155)
        if len(d) < 40:
            return None
        return insertar_antes(html, "</head>", '<meta name="description" content="%s">' % esc(d))
    n = aplicar_a_paginas(ctx, lambda p: not p.desc and p.titulo, tr)
    faltan = sum(1 for p in ctx.sitio.paginas() if not p.desc)
    return R("%d descripciones anadidas; quedan %d paginas sin ella" % (n, max(0, faltan - n)), faltan, 0)


@motor("seo_canonical", "seo", "Anade la direccion canonica a las paginas que no la tienen.", aplica=True)
def seo_canonical(ctx):
    if not ctx.sitio.web:
        return R("sin direccion web configurada", 0, 0)

    def tr(html, p):
        if re.search(r'(?i)<link[^>]+rel=["\']canonical', html) or re.search(r'(?i)name=["\']robots["\'][^>]+noindex', html):
            return None
        return insertar_antes(html, "</head>", '<link rel="canonical" href="%s">' % esc(p.url))
    n = aplicar_a_paginas(ctx, lambda p: not p.canon, tr)
    faltan = sum(1 for p in ctx.sitio.paginas() if not p.canon)
    return R("%d canonicals anadidos; quedan %d" % (n, max(0, faltan - n)), faltan, 0)


@motor("seo_og", "seo", "Completa las etiquetas Open Graph (titulo, descripcion, imagen) para que los enlaces compartidos luzcan bien.", aplica=True, ventas=True)
def seo_og(ctx):
    img = ctx.cfg.get("og_imagen", "")

    def falta(p):
        return not (p.og.get("og:title") and p.og.get("og:description") and (p.og.get("og:image") or not img))

    def tr(html, p):
        add = ""
        if not p.og.get("og:title") and p.titulo:
            add += '<meta property="og:title" content="%s">' % esc(sin_marca(p.titulo, ctx.marca))
        if not p.og.get("og:description") and p.desc:
            add += '<meta property="og:description" content="%s">' % esc(p.desc)
        if not p.og.get("og:image") and img:
            add += '<meta property="og:image" content="%s">' % esc(img)
        if not p.og.get("og:type"):
            add += '<meta property="og:type" content="website">'
        if not p.og.get("og:site_name"):
            add += '<meta property="og:site_name" content="%s">' % esc(ctx.marca)
        return insertar_antes(html, "</head>", add) if add else None
    n = aplicar_a_paginas(ctx, falta, tr)
    faltan = sum(1 for p in ctx.sitio.paginas() if falta(p))
    return R("%d paginas completadas con Open Graph; quedan %d" % (n, max(0, faltan - n)), faltan, 0)


@motor("seo_schema_web", "seo", "Anade datos estructurados de organizacion y sitio web (con el correo propio de la marca) a las portadas.", aplica=True)
def seo_schema_web(ctx):
    homes = ctx.cfg.get("portadas", ["index.html"])
    ps = ctx.sitio.por_ruta()
    n = 0
    for r in homes:
        p = ps.get(r)
        if not p or tiene_marca(ctx.contenido(r), "schema"):
            continue
        tipos = set(p.jsonld)
        bloques = []
        if "Organization" not in tipos and "Corporation" not in tipos:
            org = {"@context": "https://schema.org", "@type": "Organization", "name": ctx.marca, "url": ctx.sitio.web + "/",
                   "logo": ctx.cfg.get("logo_url", ""), "email": ctx.cfg.get("correo_marca", "") if ctx.cfg.get("correo_confirmado") else "",
                   "parentOrganization": {"@type": "Organization", "name": "Community16 LLC"}}
            if ctx.cfg.get("redes"):
                org["sameAs"] = ctx.cfg["redes"]
            bloques.append({k: v for k, v in org.items() if v})
        if "WebSite" not in tipos:
            bloques.append({"@context": "https://schema.org", "@type": "WebSite", "name": ctx.marca, "url": ctx.sitio.web + "/",
                            "inLanguage": ctx.cfg.get("idiomas", ["es", "en"])})
        if not bloques:
            continue
        js = "".join('<script type="application/ld+json">%s</script>' % json.dumps(b, ensure_ascii=False) for b in bloques)
        nuevo = insertar_antes(ctx.contenido(r), "</head>", bloque_marcado("schema", js))
        if nuevo and ctx.editar(r, nuevo):
            n += 1
    return R("%d portadas con datos estructurados nuevos" % n, 0, 0)


@motor("seo_faq_schema", "seo", "Convierte las preguntas visibles de cada pagina en datos estructurados FAQ (resultados enriquecidos).", aplica=True, ventas=True)
def seo_faq_schema(ctx):
    patron = re.compile(r"(?is)<h[23][^>]*>\s*([^<]{8,160}\?)\s*</h[23]>\s*<p[^>]*>(.*?)</p>")

    def tr(html, p):
        if tiene_marca(html, "faq") or "FAQPage" in html:
            return None
        if not re.search(r"(?i)faq|preguntas frecuentes|frequently asked|preguntas habituales", html):
            return None
        pares = [(limpia(a), limpia(b)) for a, b in patron.findall(html)]
        pares = [(q, r) for q, r in pares if len(r) >= 60][:8]
        if len(pares) < 3:
            return None
        js = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": corto(r, 400)}} for q, r in pares]}
        bloque = bloque_marcado("faq", '<script type="application/ld+json">%s</script>' % json.dumps(js, ensure_ascii=False))
        return insertar_antes(html, "</head>", bloque)
    cand = [p for p in ctx.sitio.paginas() if "FAQPage" not in p.jsonld and any(h.endswith("?") for h in p.h2)]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con FAQ estructurada nueva (de %d candidatas)" % (n, len(cand)), len(cand), 0)


@motor("seo_alt_imagenes", "seo", "Anade texto alternativo a las imagenes que no lo tienen (accesibilidad y buscadores).", aplica=True)
def seo_alt_imagenes(ctx):
    def alt_de(src):
        base = re.sub(r"\.[a-z0-9]{2,4}$", "", src.split("?")[0].split("/")[-1], flags=re.I)
        base = re.sub(r"[-_]+", " ", base).strip()
        if re.search(r"logo|icon|favicon", base, re.I):
            return ctx.marca
        base = re.sub(r"\b\d{4,}\b", "", base).strip()
        return ("%s — %s" % (base, ctx.marca)) if len(base) > 2 else ctx.marca

    def tr(html, p):
        def f(m):
            tag = m.group(0)
            if "${" in tag or "{{" in tag or re.search(r"(?i)\balt\s*=", tag):
                return tag
            s = re.search(r'(?i)\bsrc\s*=\s*["\']([^"\']+)', tag)
            if not s:
                return tag
            return tag[:4] + ' alt="%s"' % esc(alt_de(s.group(1))) + tag[4:]
        n = re.sub(r"(?is)<img\b[^>]*>", f, html)
        return n if n != html else None
    cand = [p for p in ctx.sitio.paginas() if any(a is None for _, a, _t in p.imgs)]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con alt anadido; %d con imagenes sin alt" % (n, len(cand)), len(cand), 0)


@motor("seo_enlaces_internos", "seo", "Anade un bloque «Te puede interesar» con enlaces internos utiles a las paginas con pocos enlaces.", aplica=True, ventas=True)
def seo_enlaces_internos(ctx):
    ps = ctx.sitio.paginas()
    inl = inlinks(ctx)
    g = ctx.sitio.grafo()
    claves = {p.ruta: set(palabras_clave(sin_marca(p.titulo, ctx.marca), 6, 4)) for p in ps}
    por_lang = {}
    for p in ps:
        if p.titulo and p.palabras >= 150 and not es_noindex(p):
            por_lang.setdefault(p.lang, []).append(p)
    cand = [p for p in ps if len(g.get(p.ruta, ())) < 4 and p.ruta != "index.html" and p.palabras >= 120]
    textos = {"es": "Te puede interesar", "en": "You may also like"}

    def tr(html, p):
        if tiene_marca(html, "rel"):
            return None
        pool = [q for q in por_lang.get(p.lang, []) if q.ruta != p.ruta and q.ruta not in g.get(p.ruta, ())]
        pool = [(len(claves[p.ruta] & claves[q.ruta]), inl.get(q.ruta, 0), q) for q in pool]
        pool = [x for x in pool if x[0] >= 1]
        pool.sort(key=lambda x: (-x[0], -x[1], x[2].ruta))
        sel = [x[2] for x in pool[:3]]
        if len(sel) < 2:
            return None
        li = "".join('<li><a href="/%s">%s</a></li>' % (q.ruta, esc(sin_marca(q.titulo, ctx.marca))) for q in sel)
        tit = textos.get(p.lang, textos["en"])
        b = bloque_marcado("rel", '<nav aria-label="%s" style="width:100%%;padding:18px clamp(16px,3vw,48px)"><h2 style="font-size:1.05rem">%s</h2><ul>%s</ul></nav>' % (tit, tit, li))
        for cierre in ("</main>", "</body>"):
            r = insertar_antes(html, cierre, b)
            if r:
                return r
        return None
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con enlaces internos nuevos (%d candidatas)" % (n, len(cand)), len(cand), 0)


# ------------------------------------------------------------------ calidad tecnica
@motor("web_peso_paginas", "calidad", "Mide el peso de cada pagina HTML y senala las que pasan de 300 KB.")
def web_peso_paginas(ctx):
    pes = sorted([(p.ruta, p.tam // 1024) for p in ctx.sitio.paginas() if p.tam > 300 * 1024], key=lambda x: -x[1])
    tot = sum(p.tam for p in ctx.sitio.paginas()) // 1024
    ctx.estado("web_peso_paginas", {"total_kb": tot, "pesadas": len(pes), "ejemplos": pes[:25]})
    return R("%d paginas > 300 KB (total %d KB)" % (len(pes), tot), len(pes), 1 if pes else 0)


@motor("web_imagenes_pesadas", "calidad", "Busca imagenes de mas de 250 KB que frenan la web, para comprimir.")
def web_imagenes_pesadas(ctx):
    import os
    gr = []
    for f in ctx.sitio.archivos():
        if re.search(r"\.(png|jpe?g|gif|webp)$", f, re.I):
            try:
                kb = os.path.getsize(os.path.join(RAIZ, f)) // 1024
            except OSError:
                continue
            if kb > 250:
                gr.append((f, kb))
    gr.sort(key=lambda x: -x[1])
    ctx.estado("web_imagenes_pesadas", {"pesadas": len(gr), "ejemplos": gr[:25]})
    return R("%d imagenes > 250 KB" % len(gr), len(gr), 1 if gr else 0)


@motor("web_lazy_loading", "calidad", "Activa la carga diferida en imagenes (velocidad): a partir de la tercera de cada pagina.", aplica=True)
def web_lazy_loading(ctx):
    def tr(html, p):
        k = [0]

        def f(m):
            tag = m.group(0)
            k[0] += 1
            if k[0] <= 2 or "${" in tag or "{{" in tag or re.search(r"(?i)\bloading\s*=", tag):
                return tag
            return tag[:4] + ' loading="lazy" decoding="async"' + tag[4:]
        n = re.sub(r"(?is)<img\b[^>]*>", f, html)
        return n if n != html else None
    cand = [p for p in ctx.sitio.paginas() if len(p.imgs) > 2 and any("loading" not in t.lower() for _, _, t in p.imgs[2:])]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con carga diferida activada (%d candidatas)" % (n, len(cand)), len(cand), 0)


@motor("web_enlaces_seguros", "calidad", "Anade rel=noopener a los enlaces que abren pestana nueva (seguridad y rendimiento).", aplica=True)
def web_enlaces_seguros(ctx):
    def tr(html, p):
        def f(m):
            tag = m.group(0)
            if "_blank" not in tag or re.search(r"(?i)\brel\s*=", tag) or "${" in tag:
                return tag
            return tag[:2] + ' rel="noopener"' + tag[2:]
        n = re.sub(r"(?is)<a\b[^>]*>", f, html)
        return n if n != html else None
    cand = [p for p in ctx.sitio.paginas() if re.search(r"(?is)<a\b[^>]*_blank(?![^>]*\brel=)[^>]*>", ctx.contenido(p.ruta))]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    return R("%d paginas con enlaces externos protegidos (%d candidatas)" % (n, len(cand)), len(cand), 0)


@motor("web_enlaces_externos_vivos", "calidad", "Muestrea 40 enlaces externos al dia y avisa de los caidos.", fuente="red")
def web_enlaces_externos_vivos(ctx):
    import concurrent.futures as cf
    import random
    ext = {}
    host = ctx.sitio.web.replace("https://", "")
    for p in ctx.sitio.paginas():
        for h in p.enlaces:
            if re.match(r"https?://", h, re.I) and host not in h:
                ext.setdefault(h.split("#")[0], p.ruta)
    muestra = random.Random(hoy()).sample(sorted(ext), min(40, len(ext)))
    if ctx.sin_red:
        return R("sin red: %d enlaces externos conocidos" % len(ext), 0, 0)

    def ver(u):
        try:
            st, _ = http(u, timeout=10, metodo="HEAD", max_bytes=1000)
            return u, st
        except Exception as ex:
            return u, getattr(ex, "code", None) or type(ex).__name__
    caidos = []
    with cf.ThreadPoolExecutor(8) as pool:
        for u, st in pool.map(ver, muestra):
            if not (isinstance(st, int) and st < 400) and st not in (403, 405, 429, 999, 401):
                caidos.append((ext[u], u[:100], str(st)))
    ctx.estado("web_enlaces_externos_vivos", {"revisados": len(muestra), "total_externos": len(ext), "caidos": caidos})
    return R("%d de %d enlaces externos revisados estan caidos" % (len(caidos), len(muestra)), len(caidos), 1 if caidos else 0)


@motor("web_accesibilidad", "calidad", "Revisa accesibilidad basica: idioma, botones sin nombre, campos sin etiqueta, imagenes sin alt.")
def web_accesibilidad(ctx):
    mal = []
    for p in ctx.sitio.paginas()[:1500]:
        h = ctx.contenido(p.ruta)
        pr = []
        if not re.search(r"(?i)<html[^>]+lang=", h):
            pr.append("sin lang")
        if re.search(r"(?is)<button\b(?![^>]*aria-label)[^>]*>\s*</button>", h):
            pr.append("boton vacio")
        if any(a is None for _, a, _t in p.imgs):
            pr.append("img sin alt")
        if re.search(r'(?is)<input\b(?![^>]*(aria-label|placeholder|type=["\']?(hidden|submit|button|checkbox|radio)))[^>]*>', h) and "<label" not in h.lower():
            pr.append("campo sin etiqueta")
        if pr:
            mal.append((p.ruta, ", ".join(pr)))
    ctx.estado("web_accesibilidad", {"con_problemas": len(mal), "ejemplos": mal[:40]})
    return R("%d paginas con avisos de accesibilidad" % len(mal), len(mal), 1 if mal else 0)


@motor("web_ancho_completo", "calidad", "Regla del dueno: toda pagina ocupa todo el ancho; detecta contenedores con max-width fijo.")
def web_ancho_completo(ctx):
    mal = [(p.ruta, p.estilos_ancho[:3]) for p in ctx.sitio.paginas() if any(int(x) < 1500 for x in p.estilos_ancho)]
    ctx.estado("web_ancho_completo", {"paginas_con_ancho_limitado": len(mal), "ejemplos": mal[:30]})
    return R("%d paginas con max-width fijo en su CSS (revisar si limitan el ancho)" % len(mal), len(mal), 1 if mal else 0)


@motor("web_movil", "calidad", "Comprueba viewport movil en todas las paginas.")
def web_movil(ctx):
    mal = [p.ruta for p in ctx.sitio.paginas() if not p.viewport]
    ctx.estado("web_movil", {"sin_viewport": len(mal), "ejemplos": mal[:30]})
    return R("%d paginas sin viewport movil" % len(mal), len(mal), 1 if mal else 0)


@motor("web_html_valido", "calidad", "Comprueba el equilibrio de etiquetas HTML clave (div, section, ul, table, main) en cada pagina.")
def web_html_valido(ctx):
    mal = []
    for p in ctx.sitio.paginas()[:1500]:
        h = re.sub(r"(?is)<(script|style).*?</\1>", "", ctx.contenido(p.ruta))
        for t in ("div", "section", "ul", "table", "main", "nav"):
            a, b = len(re.findall(r"<%s\b" % t, h, re.I)), len(re.findall(r"</%s>" % t, h, re.I))
            if a != b:
                mal.append((p.ruta, "%s abre %d cierra %d" % (t, a, b)))
                break
    ctx.estado("web_html_valido", {"desequilibradas": len(mal), "ejemplos": mal[:30]})
    return R("%d paginas con etiquetas desequilibradas" % len(mal), len(mal), 1 if mal else 0)


@motor("web_recursos_http", "calidad", "Busca recursos cargados por http (contenido mixto) que el navegador bloquea.")
def web_recursos_http(ctx):
    mal = []
    for p in ctx.sitio.paginas()[:1500]:
        h = ctx.contenido(p.ruta)
        m = re.findall(r'(?i)(?:src|href)\s*=\s*["\'](http://[^"\']+)', h)
        m = [x for x in m if "w3.org" not in x and "localhost" not in x]
        if m:
            mal.append((p.ruta, m[0][:80]))
    ctx.estado("web_recursos_http", {"paginas": len(mal), "ejemplos": mal[:30]})
    return R("%d paginas con recursos http" % len(mal), len(mal), 1 if mal else 0)


@motor("web_json_datos", "calidad", "Valida que todos los archivos .json del repositorio se puedan leer.")
def web_json_datos(ctx):
    mal = []
    n = 0
    for f in ctx.sitio.archivos():
        if f.endswith(".json"):
            n += 1
            try:
                json.loads(leer_texto(f) or "null")
            except Exception as ex:
                mal.append((f, str(ex)[:60]))
    ctx.estado("web_json_datos", {"revisados": n, "rotos": mal})
    return R("%d archivos JSON, %d rotos" % (n, len(mal)), len(mal), 1 if mal else 0)


@motor("web_py_compile", "calidad", "Compila todos los scripts Python del repositorio para detectar errores antes de que fallen.")
def web_py_compile(ctx):
    mal = []
    n = 0
    for f in ctx.sitio.archivos():
        if f.endswith(".py"):
            n += 1
            try:
                compile(leer_texto(f), f, "exec")
            except Exception as ex:
                mal.append((f, str(ex)[:100]))
    ctx.estado("web_py_compile", {"scripts": n, "con_error": mal})
    return R("%d scripts, %d con error" % (n, len(mal)), len(mal), 1 if mal else 0)


@motor("web_feed_manifest", "calidad", "Valida mapas del sitio y feed RSS (XML bien formado).")
def web_feed_manifest(ctx):
    import xml.dom.minidom as md
    mal, n = [], 0
    for f in ctx.sitio.archivos():
        if f.endswith(".xml") and len(f.split("/")) <= 2:
            n += 1
            try:
                md.parseString(leer_texto(f).encode("utf-8"))
            except Exception as ex:
                mal.append((f, str(ex)[:60]))
    ctx.estado("web_feed_manifest", {"revisados": n, "mal": mal})
    return R("%d XML revisados, %d mal formados" % (n, len(mal)), len(mal), 1 if mal else 0)


@motor("web_logo_marca", "calidad", "Regla del dueno: comprueba que el logo y el nombre de la marca estan en cada pagina.")
def web_logo_marca(ctx):
    logo = (ctx.cfg.get("logo_archivo") or "logo").lower()
    marca = ctx.marca.lower()
    sin_logo, sin_nombre = [], []
    for p in ctx.sitio.paginas()[:1500]:
        h = ctx.contenido(p.ruta).lower()
        if logo not in h:
            sin_logo.append(p.ruta)
        if marca not in h:
            sin_nombre.append(p.ruta)
    ctx.estado("web_logo_marca", {"sin_logo": len(sin_logo), "sin_nombre_marca": len(sin_nombre), "ejemplos": sin_logo[:20]})
    return R("%d paginas sin logo, %d sin el nombre de la marca" % (len(sin_logo), len(sin_nombre)), len(sin_logo) + len(sin_nombre), 1 if sin_logo else 0)


@motor("web_correo_marca", "cumplimiento", "Decision del dueno: el contacto visible es el correo de la marca, nunca el personal.", aplica=True)
def web_correo_marca(ctx):
    personal = ctx.cfg.get("correos_personales", ["community16jalda@gmail.com"])
    marca = ctx.cfg.get("correo_marca", "")
    visibles = []
    for p in ctx.sitio.paginas():
        fuera = re.sub(r"(?is)<script.*?</script>", "", ctx.contenido(p.ruta))
        if any(c in fuera for c in personal):
            visibles.append(p.ruta)
    if not visibles:
        ctx.estado("web_correo_marca", {"paginas_con_correo_personal": 0})
        return R("ninguna pagina muestra el correo personal", 0, 0)
    if not marca or not ctx.cfg.get("correo_confirmado", False):
        ctx.estado("web_correo_marca", {"paginas_con_correo_personal": len(visibles), "ejemplos": visibles[:20],
                                         "pendiente": "el dueno debe confirmar el correo de la marca (%s)" % (marca or "sin definir")})
        ctx.propuesta("web_correo_marca", "Correo de contacto de la marca pendiente de confirmar",
                      "%d paginas muestran el correo personal. Para cambiarlo solo hace falta confirmar que **%s** existe y reenvia al correo principal "
                      "(poner `correo_confirmado: true` en motores/negocio.json).\n\nPaginas: %s" % (len(visibles), marca or "(sin definir)", ", ".join(visibles[:15])))
        return R("%d paginas con correo personal; falta confirmar el correo de la marca" % len(visibles), len(visibles), 1)

    def tr(html, p):
        partes = re.split(r"(?is)(<script.*?</script>)", html)
        out = []
        for x in partes:
            if x.lower().startswith("<script"):
                out.append(x)
            else:
                for c in personal:
                    x = x.replace(c, marca)
                out.append(x)
        return "".join(out)
    n = aplicar_a_paginas(ctx, None, tr, paginas=[p for p in ctx.sitio.paginas() if p.ruta in set(visibles)])
    return R("%d paginas ahora muestran el correo de la marca" % n, len(visibles), 0)
