# -*- coding: utf-8 -*-
"""Ola 150 · conversion, captacion, redes, correo y comunidad. Todo son propuestas y borradores que se quedan dentro de este negocio."""
import json
import re

from h150 import *  # noqa: F401,F403


def _lb(ctx):
    return ctx.cfg.get("idioma_base", "es")


def _cta(ctx, lang):
    return (ctx.cfg.get("cta") or {}).get(lang) or ("Descubre mas" if lang == "es" else "Learn more")


def _oferta(ctx, lang):
    o = ctx.cfg.get("oferta") or {}
    return o.get(lang) or ("Guia gratuita" if lang == "es" else "Free guide")


def _conv_url(ctx):
    c = (ctx.cfg.get("cta_url") or "")
    return c or (ctx.sitio.web + "/")


def _sin_urgencia(ctx):
    return bool(ctx.cfg.get("sin_urgencia"))


# ================================================================= CONVERSION
@motor("cro_prueba_ab_real", "conversion", "Define experimentos A/B listos para medir (titular y boton de las 5 paginas clave, con reparto estable y muestra minima) y lee el resultado cuando la analitica propia tenga datos.", ventas=True, freq="semanal")
def cro_prueba_ab_real(ctx):
    exp = []
    for lang in idiomas_activos(ctx)[:2]:
        for t in T(ctx, 3, lang):
            a = t["h1"]
            b = (frase_titulo(a) + (": lo esencial, paso a paso" if lang == "es" else ": the essentials, step by step")) if len(a) < 55 else frase_titulo(a)[:50]
            exp.append({"id": "ab-%s-%s" % (lang, slug(t["ruta"])[:30]), "pagina": t["ruta"], "idioma": lang, "elemento": "titular", "A": a, "B": b,
                        "metrica": "clic en el boton de conversion", "muestra_minima_por_variante": 400})
    ana = leer_json("data/analitica_resumen.json", {}) or {}
    medido = bool(ana.get("dias"))
    ctx.estado("cro_prueba_ab_real", {"experimentos": exp, "analitica_con_datos": medido,
                                      "clave": hash_obj(exp)})
    snip = ("```js\n// reparto estable por navegador (sin cookies de seguimiento): A o B segun un numero guardado en localStorage\n"
            "var v=localStorage.getItem('ab_v')||(Math.random()<.5?'A':'B');localStorage.setItem('ab_v',v);\n"
            "if(v==='B'){var h=document.querySelector('h1');if(h)h.textContent=window.AB_TITULAR_B;}\n"
            "// al hacer clic en el boton de conversion: registrar {experimento, variante} en la analitica propia con consentimiento\n```")
    prop(ctx, "cro_prueba_ab_real", "Plan de pruebas A/B",
         "Estado de la medicion: **%s**.\n\nRegla de decision: no elegir ganador con menos de 400 visitas por variante ni antes de 14 dias; solo se cambia el titular si la variante B mejora la tasa de clics en la conversion de forma estable.\n\n" % ("hay datos de analitica" if medido else "sin datos todavia (la analitica propia no esta activa)") +
         tabla(["Experimento", "Pagina", "Idioma", "A (actual)", "B (variante)"], [(e["id"], e["pagina"], e["idioma"], e["A"][:60], e["B"][:60]) for e in exp], 12) + "\n\n" + snip)
    return R("%d experimentos A/B definidos; analitica %s" % (len(exp), "con datos" if medido else "pendiente"), len(exp), 1 if exp else 0, {"clave": hash_obj(exp)})


@motor("cro_popup_salida", "conversion", "Prepara un aviso de salida accesible (una vez por visita, se cierra con Esc, solo escritorio) que ofrece el recurso gratuito mas relevante de cada pagina; sin descuentos ni urgencia. Solo propuesta.", ventas=True, freq="semanal")
def cro_popup_salida(ctx):
    filas = []
    for lang in idiomas_activos(ctx)[:2]:
        for t in T(ctx, 4, lang):
            tema = frase_titulo(t["titulo"])
            oferta = ("Lista de pasos de «%s» para guardar (gratis)" % tema) if lang == "es" else ("Step-by-step checklist for “%s” (free)" % tema)
            filas.append((t["ruta"], lang, oferta))
    es = _lb(ctx) == "es"
    url = esc(_conv_url(ctx))
    js = ("```html\n<div id=\"salida\" role=\"dialog\" aria-modal=\"true\" aria-labelledby=\"salida-t\" hidden style=\"position:fixed;inset:0;background:#0009;display:flex;align-items:center;justify-content:center;z-index:9999\">\n"
          "  <div style=\"background:#fff;color:#111;padding:24px;border-radius:12px;width:min(92vw,420px)\">\n"
          "    <p id=\"salida-t\"><strong>{OFERTA}</strong></p>\n    <p><a href=\"%s\">%s</a></p>\n    <button type=\"button\" id=\"salida-x\">%s</button>\n  </div>\n</div>\n"
          "<script>\n(function(){var d=document.getElementById('salida'),k='salida_vista';if(sessionStorage.getItem(k)||matchMedia('(pointer:coarse)').matches)return;\n"
          "function m(){d.hidden=false;sessionStorage.setItem(k,1);document.getElementById('salida-x').focus();}\n"
          "document.addEventListener('mouseout',function(e){if(e.clientY<=0&&!e.relatedTarget)m();});\n"
          "function c(){d.hidden=true;}document.getElementById('salida-x').onclick=c;document.addEventListener('keydown',function(e){if(e.key==='Escape')c();});})();\n</script>\n```") % (
        url, esc(_oferta(ctx, _lb(ctx))), "Cerrar" if es else "Close")
    nota = "Sin cuenta atras, sin «ultima oportunidad» y sin descuentos: solo un recurso util." + (" Obligatorio por la regla de juego responsable de la marca." if _sin_urgencia(ctx) else "")
    prop(ctx, "cro_popup_salida", "Aviso de salida con recurso gratuito", nota + "\n\nOferta por pagina:\n\n" + tabla(["Pagina", "Idioma", "Texto de la oferta"], filas, 16) + "\n\nCodigo base (sustituir {OFERTA} por el texto de la pagina):\n\n" + js)
    return R("%d ofertas de salida por pagina preparadas" % len(filas), len(filas), 1, top="Revisar el aviso de salida propuesto (propuestas/cro_popup_salida.md)")


@motor("cro_checkout_friccion", "conversion", "Puntua de 0 a 100 las paginas de alta y de Premium: pasos hasta pagar, campos pedidos, precio y cancelacion visibles, salidas por correo; solo lectura, no toca precios ni pagos.", ventas=True)
def cro_checkout_friccion(ctx):
    rx = paginas_conversion(ctx)
    cand = [p for p in ctx.sitio.paginas() if rx.search(p.ruta) or p.ruta in ("index.html", "premium.html", "cuenta.html", "auth.html")]
    filas = []
    for p in cand[:8]:
        h = crudo(ctx, p).lower()
        pts, notas = 100, []
        campos = len(re.findall(r"<input\b(?![^>]*type=[\"'](?:hidden|checkbox|submit)[\"'])", h))
        if campos > 4:
            pts -= 8 * (campos - 4)
            notas.append("%d campos pedidos" % campos)
        vende = bool(re.search(r"premium|suscri|subscri|plan de pago|paid plan", h))
        if vende and not re.search(r"[€$£]\s?\d|\d\s?[€$£]|\d\s?(eur|usd)|\[precio|precio vigente|current price", h):
            pts -= 15
            notas.append("no se ve el precio")
        if vende and not re.search(r"cancel", h):
            pts -= 15
            notas.append("no dice como cancelar")
        if any(re.search(r"premium|reserv|plan", h[max(0, m.start() - 200):m.end() + 200]) for m in re.finditer(r"mailto:", h)):
            pts -= 20
            notas.append("el alta pasa por un correo (reserva), no por un boton de alta")
        if not re.search(r"politica de privacidad|privacidad|privacy", h):
            pts -= 8
            notas.append("sin enlace a privacidad junto al alta")
        salidas = len(re.findall(r'href="https?://(?!%s)' % re.escape(ctx.sitio.web.replace("https://", "")), h))
        if salidas > 8:
            pts -= 8
            notas.append("%d salidas a otras webs" % salidas)
        filas.append((max(0, pts), p.ruta, "; ".join(notas) or "sin fricciones evidentes"))
    filas.sort()
    ctx.estado("cro_checkout_friccion", {"paginas": [list(f) for f in filas]})
    bajas = [f for f in filas if f[0] < 70]
    if filas:
        prop(ctx, "cro_checkout_friccion", "Friccion en las paginas de alta y de Premium", "Solo lectura. Los cambios de precio, boton de pago o Stripe los decide el dueno.\n\n" + tabla(["Puntos", "Pagina", "Fricciones"], filas, 10))
    return R("%d paginas de alta/Premium puntuadas; %d con friccion" % (len(filas), len(bajas)), len(bajas), 1 if bajas else 0,
             top=("Reducir la friccion de %s (%d/100: %s)" % (bajas[0][1], bajas[0][0], bajas[0][2].split(";")[0])) if bajas else None)


@motor("cro_cta_flotante_movil", "conversion", "Cuenta las paginas sin boton de conversion fijo en movil y prepara el bloque (HTML y CSS) de barra inferior discreta con el texto de la marca.", ventas=True, freq="semanal")
def cro_cta_flotante_movil(ctx):
    sin = []
    for p in grandes(ctx, 300):
        h = crudo(ctx, p)
        if re.search(r"position\s*:\s*(fixed|sticky)[^}]{0,200}(bottom|top)", h, re.I) and enlaza_conversion(ctx, p):
            continue
        sin.append(p.ruta)
    cuerpo = ("Texto ES: «%s» · Texto EN: «%s». Destino: %s\n\n```html\n<a class=\"cta-fija\" href=\"%s\">%s</a>\n<style>.cta-fija{position:fixed;left:12px;right:12px;bottom:12px;z-index:50;display:none;text-align:center;"
              "padding:14px;border-radius:12px;font-weight:700;background:var(--acc,#2ee6a6);color:#04121a;text-decoration:none}"
              "@media(max-width:700px){.cta-fija{display:block}body{padding-bottom:72px}}</style>\n```\n\nNo tapar el aviso legal ni el boton del asistente: probar en movil.") % (
        _cta(ctx, "es"), _cta(ctx, "en"), _conv_url(ctx), esc(_conv_url(ctx)), esc(_cta(ctx, _lb(ctx))))
    ctx.estado("cro_cta_flotante_movil", {"sin_barra": len(sin), "ejemplos": sin[:30]})
    prop(ctx, "cro_cta_flotante_movil", "Barra de conversion fija en movil", cuerpo + "\n\nPaginas sin barra: %d (ejemplos: %s)" % (len(sin), ", ".join(sin[:8])))
    return R("%d paginas sin boton fijo en movil" % len(sin), len(sin), 1 if sin else 0)


@motor("cro_upsell_premium_bloques", "conversion", "Redacta bloques de venta cruzada dentro de la misma marca (de la guia gratuita al plan de pago) usando solo lo que el plan incluye hoy segun la propia web; sin precios nuevos.", ventas=True, freq="semanal")
def cro_upsell_premium_bloques(ctx):
    feats = []
    for p in ctx.sitio.paginas():
        if p.ruta in ("index.html", "premium.html"):
            h = crudo(ctx, p)
            for m in re.finditer(r"(?is)<(ul|ol)\b[^>]*>(.*?)</\1>", h):
                bloque = limpia(m.group(2))
                if re.search(r"premium|pro\b|plan", h[max(0, m.start() - 600):m.start()], re.I):
                    feats += [limpia(x) for x in re.findall(r"(?is)<li\b[^>]*>(.*?)</li>", m.group(2))]
            if feats:
                break
    feats = [f for f in feats if 8 <= len(f) <= 120][:8]
    ctx.estado("cro_upsell_premium_bloques", {"caracteristicas_halladas": feats})
    if not feats:
        return R("no se hallaron las caracteristicas del plan de pago en la web; sin bloques", 0, 0)
    es = _lb(ctx) == "es"
    html_ = "".join("<li>%s</li>" % esc(f) for f in feats[:5])
    bloque = '<aside class="c" style="margin:18px 0;padding:16px;border:1px solid var(--line,#ccc);border-radius:12px"><strong>%s</strong><ul>%s</ul><a class="btn p" href="%s">%s</a></aside>' % (
        "Quieres ir mas lejos? Con Premium:" if es else "Want to go further? With Premium:", html_, esc(_conv_url(ctx)), esc(_cta(ctx, _lb(ctx))))
    prop(ctx, "cro_upsell_premium_bloques", "Bloque de venta cruzada hacia el plan de pago",
         "Solo contiene lo que la web ya dice que incluye el plan; no cita precio (se mantiene [precio vigente]) ni promete resultados.\n\nCaracteristicas halladas:\n" + "\n".join("- " + f for f in feats) + "\n\n```html\n" + bloque + "\n```\n\nColocar tras el tercer encabezado de las guias mas leidas, no antes.")
    return R("bloque de venta cruzada con %d caracteristicas reales del plan" % len(feats), len(feats), 1, top="Colocar el bloque de venta cruzada en las guias mas leidas (propuestas/cro_upsell_premium_bloques.md)")


@motor("cro_cross_sell_guias", "conversion", "Para las paginas mas visibles genera el bloque «sigue con tu plan» con 3 guias relacionadas de la misma marca y el paso gratuito, en HTML listo para pegar.", ventas=True)
def cro_cross_sell_guias(ctx):
    bloques = []
    for lang in idiomas_activos(ctx)[:2]:
        base = [t for t in T(ctx, 24, lang)]
        for t in rot(ctx, base, 6):
            origen = por_ruta(ctx).get(t["ruta"])
            tk = set(palabras_clave(t["titulo"] + " " + " ".join(origen.h2[:4] if origen else []), 10, 4))
            sc = []
            for p in grandes(ctx, 150, lang):
                if p.ruta == t["ruta"]:
                    continue
                s = len(tk & set(palabras_clave(" ".join([p.titulo] + p.h1 + p.h2[:4]), 14, 4)))
                if s:
                    sc.append((s, p))
            sc.sort(key=lambda x: -x[0])
            rel = [p for _, p in sc[:3]]
            if not rel:
                continue
            li = "".join('<li><a href="%s">%s</a></li>' % (esc(p.url), esc(frase_titulo(p.titulo))) for p in rel)
            frag = '<section class="c"><h2>%s</h2><ul>%s</ul><a class="btn p" href="%s">%s</a></section>' % ("Sigue con tu plan" if lang == "es" else "Keep going with your plan", li, esc(_conv_url(ctx)), esc(_cta(ctx, lang)))
            bloques.append((t["ruta"], lang, frag))
    ctx.estado("cro_cross_sell_guias", {"bloques": len(bloques)})
    if bloques:
        prop(ctx, "cro_cross_sell_guias", "Bloques «sigue con tu plan»", "Cada bloque enlaza solo a paginas de esta misma marca.\n\n" + "\n\n".join("### %s (%s)\n```html\n%s\n```" % b for b in bloques[:14]))
    return R("%d bloques de venta cruzada interna" % len(bloques), len(bloques), 1 if bloques else 0, top="Pegar los bloques «sigue con tu plan» en las paginas mas visitadas" if bloques else None)


def por_ruta(ctx):
    return ctx.sitio.por_ruta()


@motor("cro_cta_mitad_pagina", "conversion", "En las guias largas con un solo enlace de conversion (o ninguno) propone un bloque de llamada a la accion tras la mitad del contenido, ya redactado en el idioma de la pagina.", ventas=True)
def cro_cta_mitad_pagina(ctx):
    rx = paginas_conversion(ctx)
    filas = []
    for p in grandes(ctx, 900):
        n = sum(1 for h in p.enlaces if rx.search(h))
        if n <= 1:
            filas.append((p.ruta, p.palabras, n, _cta(ctx, p.lang)))
    ctx.estado("cro_cta_mitad_pagina", {"paginas": len(filas), "lista": filas[:60]})
    if filas:
        prop(ctx, "cro_cta_mitad_pagina", "Guias largas con pocas llamadas a la accion", "Insertar tras el 50 % del contenido un bloque con el texto indicado (sin urgencia) y el enlace de conversion.\n\n" + tabla(["Pagina", "Palabras", "Enlaces de conversion", "Texto propuesto"], filas, 40))
    return R("%d guias largas con 0-1 enlaces de conversion" % len(filas), len(filas), 1 if filas else 0, top=("Poner una llamada a la accion a mitad de %d guias largas" % len(filas)) if filas else None)


@motor("cro_pagina_gracias", "conversion", "Comprueba que exista una pagina de confirmacion tras el alta y, si falta, deja el borrador por idioma con los siguientes pasos (3 guias utiles y compartir).", ventas=True, freq="semanal")
def cro_pagina_gracias(ctx):
    ya = [p.ruta for p in ctx.sitio.paginas() if re.search(r"gracias|thank|bienvenid|welcome|confirm", p.ruta, re.I)]
    if ya:
        ctx.estado("cro_pagina_gracias", {"existe": ya})
        return R("ya existe pagina de confirmacion (%s)" % ya[0], 0, 0)
    for lang in idiomas_activos(ctx)[:2]:
        es = lang == "es"
        li = "".join('<li><a href="%s">%s</a></li>' % (esc(t["url"]), esc(frase_titulo(t["titulo"]))) for t in T(ctx, 3, lang))
        h = ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s | %s</title><meta name="robots" content="noindex"></head>'
             '<body><main style="width:100%%;padding:24px clamp(16px,3vw,48px)"><h1>%s</h1><p>%s</p><ul>%s</ul><p>%s</p></main></body></html>\n') % (
            lang, "Gracias" if es else "Thank you", esc(ctx.marca), "Ya estas dentro" if es else "You're in", "Estos son tus tres primeros pasos:" if es else "Here are your first three steps:", li,
            esc(aviso_borrador(ctx, lang)))
        escribir_texto("propuestas/landings/gracias-%s.html" % lang, h)
    ctx.estado("cro_pagina_gracias", {"existe": [], "borradores": True})
    return R("no hay pagina de gracias; borradores ES/EN en propuestas/landings/", 1, 2, top="Crear la pagina de gracias tras el alta (borradores listos)")


@motor("cro_404_util", "conversion", "Comprueba que exista una pagina 404 con enlaces utiles y, si falta, deja el borrador con las mejores paginas y el boton de conversion para no perder visitas.", ventas=True, freq="semanal")
def cro_404_util(ctx):
    p404 = [p for p in ctx.sitio.paginas() if p.ruta.lower() == "404.html"]
    if p404 and len(p404[0].enlaces) >= 4:
        ctx.estado("cro_404_util", {"existe": True, "enlaces": len(p404[0].enlaces)})
        return R("la 404 existe y tiene %d enlaces" % len(p404[0].enlaces), 0, 0)
    li = "".join('<li><a href="%s">%s</a></li>' % (esc(t["url"]), esc(frase_titulo(t["titulo"]))) for t in T(ctx, 6, _lb(ctx)))
    es = _lb(ctx) == "es"
    h = ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s | %s</title><meta name="robots" content="noindex"></head>'
         '<body><main style="width:100%%;padding:24px clamp(16px,3vw,48px)"><h1>%s</h1><p>%s</p><ul>%s</ul><p><a href="%s">%s</a></p></main></body></html>\n') % (
        _lb(ctx), "No encontrada" if es else "Page not found", esc(ctx.marca), "No hemos encontrado esa pagina" if es else "We could not find that page",
        "Estas son las guias mas consultadas:" if es else "These are the most visited guides:", li, esc(ctx.sitio.web + "/"), esc(_cta(ctx, _lb(ctx))))
    escribir_texto("propuestas/landings/404.html", h)
    ctx.estado("cro_404_util", {"existe": bool(p404)})
    return R("%s; borrador util en propuestas/landings/404.html" % ("la 404 tiene pocos enlaces" if p404 else "no hay 404.html"), 1, 1, top="Publicar una 404 util (borrador listo)")


@motor("cro_confianza_bloque", "conversion", "Calcula cifras de confianza verificables en el propio repositorio (paginas, idiomas, fuentes oficiales citadas, fecha de la ultima revision) y las deja en un bloque HTML sin superlativos.", ventas=True)
def cro_confianza_bloque(ctx):
    oficial = re.compile(ctx.cfg.get("dominios_fuente") or r"$^", re.I)
    dom = set()
    for p in ctx.sitio.paginas():
        for h in p.enlaces:
            if h.startswith("http") and oficial.search(h):
                dom.add(urllib.parse.urlparse(h).netloc.replace("www.", ""))
    n_pag = len(indexables(ctx))
    fechas = [f for p in ctx.sitio.paginas() for f in (p.fechas or []) if f <= hoy()]
    ult = max(fechas) if fechas else None
    cifras = {"paginas": n_pag, "idiomas": len({p.lang for p in indexables(ctx)}), "fuentes_oficiales_distintas": len(dom), "ultima_fecha_en_paginas": ult}
    ctx.estado("cro_confianza_bloque", cifras)
    es = _lb(ctx) == "es"
    li = ["%d %s" % (n_pag, "paginas publicadas" if es else "published pages"), "%d %s" % (cifras["idiomas"], "idiomas" if es else "languages")]
    if dom:
        li.append("%d %s" % (len(dom), "fuentes oficiales distintas enlazadas" if es else "different official sources linked"))
    if ult:
        li.append(("ultima fecha de revision visible: %s" if es else "latest visible review date: %s") % ult)
    bloque = '<ul class="confianza">' + "".join("<li>%s</li>" % esc(x) for x in li) + "</ul>"
    prop(ctx, "cro_confianza_bloque", "Bloque de confianza con cifras reales", "Cifras calculadas hoy con las propias paginas (no inventadas). Colocar junto a los botones de alta.\n\n```html\n%s\n```\n\n%s" % (bloque, json.dumps(cifras, ensure_ascii=False)))
    return R("cifras de confianza: %d paginas, %d fuentes oficiales" % (n_pag, len(dom)), 0, 1)


@motor("cro_microcopy_botones", "conversion", "Revisa el texto de los botones (Enviar, Aqui, Mas) y propone textos que dicen la accion y el beneficio; un boton claro convierte mas.", ventas=True, freq="semanal")
def cro_microcopy_botones(ctx):
    malos = {"enviar", "submit", "aqui", "aquí", "here", "click", "clic", "mas", "más", "more", "ok", "ir", "go", "siguiente", "next", "send"}
    filas, ejemplo = Counter(), {}
    for p in rot(ctx, ctx.sitio.paginas(), 300):
        h = crudo(ctx, p)
        for t in re.findall(r'(?is)<(?:a|button)\b[^>]*class="[^"]*\b(?:btn|button|boton)\b[^"]*"[^>]*>(.*?)</(?:a|button)>', h):
            tt = limpia(t).lower().strip(" .:→>")
            if tt in malos:
                filas[(tt, p.lang)] += 1
                ejemplo.setdefault((tt, p.lang), p.ruta)
    prop_es = {"enviar": "Recibir la guia gratis", "submit": "Get the free guide", "aqui": "Ver la guia completa", "here": "See the full guide", "mas": "Ver como funciona", "more": "See how it works", "send": "Get the free guide", "siguiente": "Continuar con el paso 2", "next": "Continue to step 2"}
    out = [(k[0], k[1], v, ejemplo[k], prop_es.get(k[0].replace("á", "a").replace("í", "i").replace("é", "e"), _cta(ctx, k[1]))) for k, v in filas.most_common(30)]
    ctx.estado("cro_microcopy_botones", {"botones_genericos": sum(filas.values()), "variantes": len(filas)})
    if out:
        prop(ctx, "cro_microcopy_botones", "Botones con texto generico", tabla(["Texto", "Idioma", "Veces", "Ejemplo", "Propuesta"], out, 30))
    return R("%d botones con texto generico" % sum(filas.values()), sum(filas.values()), 1 if out else 0)


@motor("cro_embudo_por_idioma", "conversion", "Compara los idiomas: porcentaje de paginas que llevan a la conversion y clics medios desde la portada; si un idioma convierte peor, lo senala.", ventas=True)
def cro_embudo_por_idioma(ctx):
    g = ctx.sitio.grafo()
    rx = paginas_conversion(ctx)
    ini = ctx.sitio.normaliza("") or "index.html"
    prof = {ini: 0}
    cola = [ini]
    while cola:
        a = cola.pop(0)
        for b in g.get(a, ()):
            if b not in prof:
                prof[b] = prof[a] + 1
                cola.append(b)
    res = {}
    for lang in idiomas_activos(ctx):
        ps = [p for p in grandes(ctx, 150, lang)]
        if not ps:
            continue
        con = sum(1 for p in ps if any(rx.search(h) for h in p.enlaces))
        res[lang] = {"paginas": len(ps), "con_conversion_pct": round(100 * con / len(ps), 1),
                     "clics_medios_desde_portada": round(sum(prof.get(p.ruta, 6) for p in ps) / len(ps), 2)}
    ctx.estado("cro_embudo_por_idioma", res)
    if len(res) >= 2:
        a, b = sorted(res.items(), key=lambda kv: kv[1]["con_conversion_pct"])[:2]
        dif = b[1]["con_conversion_pct"] - a[1]["con_conversion_pct"]
        if dif >= 10:
            prop(ctx, "cro_embudo_por_idioma", "Un idioma convierte menos", "El idioma **%s** lleva a la conversion en %.0f %% de sus paginas frente a %.0f %% en **%s**. Copiar los bloques de conversion del idioma fuerte.\n\n%s" % (a[0], a[1]["con_conversion_pct"], b[1]["con_conversion_pct"], b[0], json.dumps(res, ensure_ascii=False, indent=1)))
            return R("%s tiene %.0f puntos menos de cobertura de conversion que %s" % (a[0], dif, b[0]), 1, 1, top="Igualar la conversion de %s con la de %s" % (a[0], b[0]))
    return R("cobertura de conversion por idioma: %s" % {k: v["con_conversion_pct"] for k, v in res.items()}, 0, 0)


@motor("cro_captura_email_cobertura", "conversion", "Lista las guias con contenido que no ofrecen ningun formulario ni enlace de suscripcion o aviso (cada visita sin captura es un contacto perdido) y propone donde ponerlo.", ventas=True)
def cro_captura_email_cobertura(ctx):
    rx = re.compile(r"suscri|subscribe|newsletter|bolet[ií]n|alerta|alert|telegram|<form|type=\"email\"", re.I)
    sin = [p for p in grandes(ctx, 500) if not rx.search(crudo(ctx, p))]
    por = Counter(p.ruta.rsplit("/", 1)[0] if "/" in p.ruta else "(raiz)" for p in sin)
    ctx.estado("cro_captura_email_cobertura", {"sin_captura": len(sin), "por_carpeta": dict(por.most_common(10))})
    if sin:
        prop(ctx, "cro_captura_email_cobertura", "Guias sin captura de contactos", "Anadir al final de cada guia un bloque de alta gratuita (aviso de cambios oficiales, lista de pasos) con casilla de consentimiento y enlace a privacidad.\n\n" + tabla(["Carpeta", "Paginas sin captura"], por.most_common(10)) + "\n\nEjemplos: " + ", ".join(p.ruta for p in sin[:8]))
    return R("%d guias largas sin captura de contactos" % len(sin), len(sin), 1 if sin else 0, top=("Poner captura de contactos en %d guias largas" % len(sin)) if sin else None)


# ================================================================= CAPTACION
@motor("captacion_directorios", "captacion", "Comprueba que sitio esta verificado en Search Console, Bing, Pinterest y Facebook (etiquetas de verificacion) y deja el estado de alta de cada directorio gratuito del sector.", ventas=True, freq="semanal")
def captacion_directorios(ctx):
    home = next((p for p in ctx.sitio.paginas() if p.ruta == "index.html"), None)
    h = crudo(ctx, home).lower() if home else ""
    arch = " ".join(ctx.sitio.archivos())
    ver = {"Google Search Console": bool(re.search(r"google-site-verification", h)) or bool(re.search(r"(^| )google[0-9a-f]{10,}\.html", arch)),
           "Bing Webmaster Tools": "msvalidate.01" in h or "BingSiteAuth.xml" in arch,
           "Pinterest (reclamar sitio)": "p:domain_verify" in h,
           "Facebook / Meta (dominio)": "facebook-domain-verification" in h,
           "Yandex Webmaster": "yandex-verification" in h}
    soc = (leer_json("data/site_config.json", {}) or {}).get("socials", {}) or {}
    perfiles = {k: bool(v) for k, v in soc.items()}
    extra = ctx.cfg.get("directorios_extra", [])
    ctx.estado("captacion_directorios", {"verificaciones": ver, "perfiles": perfiles, "directorios": extra})
    pend = [k for k, v in ver.items() if not v]
    cuerpo = "Verificaciones detectadas en la portada:\n\n" + tabla(["Servicio", "Estado"], [(k, "hecho" if v else "pendiente") for k, v in ver.items()])
    if perfiles:
        cuerpo += "\n\nPerfiles en redes configurados:\n\n" + tabla(["Red", "Estado"], [(k, "configurado" if v else "pendiente") for k, v in perfiles.items()])
    if extra:
        cuerpo += "\n\nDirectorios y listados gratuitos del sector (alta manual, un perfil por marca, siempre con la direccion y el correo de la marca):\n\n" + "\n".join("- " + e for e in extra)
    cuerpo += "\n\nLa verificacion de Search Console o Bing la hace el dueno desde la cuenta de la marca; el motor solo comprueba que la etiqueta este puesta."
    prop(ctx, "captacion_directorios", "Verificaciones y directorios", cuerpo)
    return R("%d verificaciones pendientes de %d" % (len(pend), len(ver)), len(pend), 1 if pend else 0, top=("Verificar el sitio en: " + ", ".join(pend[:3])) if pend else None)


@motor("captacion_colaboradores", "captacion", "Para cada tipo de colaborador del negocio genera busquedas para encontrarlos, criterios de calidad y el mensaje de propuesta (honesto, con intercambio claro); nunca se envia solo.", ventas=True, freq="semanal")
def captacion_colaboradores(ctx):
    tipos = list(dict.fromkeys(ctx.cfg.get("backlinks", []) + ctx.cfg.get("alianzas", [])))
    mejores = T(ctx, 3, _lb(ctx))
    es = _lb(ctx) == "es"
    L = []
    for t in tipos:
        q = '"%s" %s' % (t.split("(")[0].strip(), "contacto OR colaborar" if es else "contact OR contribute")
        L.append("### %s\n- Busqueda sugerida: `%s`\n- Criterios: web activa, sin spam ni contenido engañoso, audiencia afin; descartar cualquier enlace de pago o intercambio masivo.\n- Qué ofrecer: contenido util y verificable (%s)." % (t, q, "; ".join(frase_titulo(x["titulo"]) for x in mejores)))
    msg = ("Hola, soy del equipo de %s (%s). Vi que vuestra web ayuda a [audiencia]. Tenemos [guia concreta] con fuentes oficiales y datos al dia; si os encaja, podemos aportar un recurso o enlazarnos mutuamente donde tenga sentido para vuestros lectores. Sin compromiso. Un saludo." % (ctx.marca, ctx.sitio.web)) if es else (
        "Hi, I'm from the %s team (%s). Your site helps [audience]. We have [specific guide] with official sources and up-to-date data; if it fits, we can contribute a resource or link to each other where it makes sense for your readers. No strings attached. Best." % (ctx.marca, ctx.sitio.web))
    ctx.estado("captacion_colaboradores", {"tipos": tipos})
    if tipos:
        prop(ctx, "captacion_colaboradores", "Colaboradores y enlaces (guia de busqueda y mensaje)", "\n\n".join(L) + "\n\n## Mensaje base\n\n" + msg + "\n\nSeguimiento: un solo recordatorio a los 7 dias; si no responde, no insistir.")
    return R("%d tipos de colaborador con busquedas y mensaje" % len(tipos), len(tipos), 1 if tipos else 0)


@motor("captacion_digital_pr_datos", "captacion", "Convierte cifras reales y verificables de la web (rutas cubiertas, paginas, cambios oficiales detectados) en 3 angulos de nota de prensa o de dato para medios y bloggers.", ventas=True, freq="semanal")
def captacion_digital_pr_datos(ctx):
    cif = leer_json("estado/cro_confianza_bloque.json", {}) or {}
    cif = (cif.get("resultado") or {}) if cif else {}
    nf = leer_json("data/news_feed.json", {}) or {}
    n_news = len(nf.get("items", [])) if isinstance(nf, dict) else 0
    cambios = (leer_json("estado/datos_cambios_dia.json", {}) or {}).get("resultado", {}) or {}
    hechos = ["%s paginas publicadas en %s idiomas" % (cif.get("paginas", "?"), cif.get("idiomas", "?"))]
    if n_news:
        hechos.append("%d avisos o noticias oficiales recogidos" % n_news)
    if cif.get("fuentes_oficiales_distintas"):
        hechos.append("%d fuentes oficiales distintas enlazadas" % cif["fuentes_oficiales_distintas"])
    prensa = ctx.cfg.get("prensa", [])
    ang = "\n".join("%d. %s — dato de apoyo: %s" % (i, a, hechos[(i - 1) % len(hechos)]) for i, a in enumerate(prensa or ["Dato propio del negocio"], 1))
    ctx.estado("captacion_digital_pr_datos", {"hechos": hechos, "angulos": prensa})
    prop(ctx, "captacion_digital_pr_datos", "Angulos de prensa con datos propios", "Cifras que se pueden comprobar en el repositorio hoy:\n" + "\n".join("- " + h for h in hechos) +
         "\n\nAngulos:\n" + ang + "\n\nRegla: citar siempre la fuente oficial y la fecha de comprobacion; nada de cifras sin respaldo.")
    return R("%d angulos de prensa con %d datos reales" % (max(1, len(prensa)), len(hechos)), len(hechos), 1)


@motor("captacion_afiliacion_lista", "captacion", "Lista categorias de afiliacion gratuita que encajan con el negocio, con las reglas para hacerlo bien (aviso visible, rel sponsored, nunca ligado a un resultado) y cuenta cuantos enlaces de afiliado hay hoy.", ventas=True, freq="semanal")
def captacion_afiliacion_lista(ctx):
    cat = ctx.cfg.get("afiliacion_categorias", [])
    if not cat:
        return R("este negocio no usa afiliacion", 0, 0)
    rx = re.compile(AFILIADO_RX, re.I)
    n = sum(1 for p in ctx.sitio.paginas() for h in p.enlaces if rx.search(h))
    ctx.estado("captacion_afiliacion_lista", {"categorias": cat, "enlaces_afiliado_hoy": n})
    prop(ctx, "captacion_afiliacion_lista", "Afiliacion que encaja",
         "Enlaces de afiliado detectados hoy en la web: **%d**.\n\nCategorias a explorar (solo programas gratuitos, que paguen por venta real y sin condicionar el contenido):\n" % n + "\n".join("- " + c for c in cat) +
         "\n\nReglas: aviso visible en la propia pagina («puede recibir una comision»), `rel=\"sponsored nofollow\"`, nunca prometer un resultado y no posicionar un servicio por encima de la fuente oficial.")
    return R("%d categorias de afiliacion; %d enlaces de afiliado hoy" % (len(cat), n), len(cat), 1)


AFILIADO_RX = r"[?&](tag|aff|affid|aff_id|ref|refid|partner|aid|irclickid|clickid)=|amzn\.to|awin1\.com|shareasale|impact\.com|clickbank|hotmart\.com/.*off=|tkqlhce|go\.skimresources|/go/|/out/"


# ================================================================= REDES
@motor("soc_mejor_hora", "social", "Aprende el mejor dia y hora de publicacion de los datos de viralidad; mientras no haya datos usa una hipotesis razonada por zona horaria del publico y la deja como plan a medir 14 dias.", ventas=True)
def soc_mejor_hora(ctx):
    v = leer_json("data/viralidad.json", {}) or {}
    mejor = v.get("mejor") or {}
    med = int(v.get("publicaciones_medidas") or 0)
    h_mejor, d_mejor = mejor.get("hora_utc"), mejor.get("dia")
    prior = ctx.cfg.get("horas_prior_utc") or [13, 17, 23]
    horas = [h_mejor] if (h_mejor is not None and med >= 20) else prior
    canales = ctx.cfg.get("canales", ["instagram"])
    plan = []
    d0 = ahora().date()
    for i in range(14):
        d = d0 + datetime.timedelta(days=i)
        c = canales[i % len(canales)]
        plan.append((d.isoformat(), c, "%02d:00 UTC" % horas[i % len(horas)], "medir" if med < 20 else "mejor hora aprendida"))
    ctx.estado("soc_mejor_hora", {"publicaciones_medidas": med, "mejor_hora_utc": h_mejor, "mejor_dia": d_mejor, "horas_usadas": horas, "clave": hash_obj(plan)})
    prop(ctx, "soc_mejor_hora", "Horas de publicacion", ("Hay %d publicaciones medidas: " % med) + ("se usa la mejor hora aprendida." if med >= 20 else "aun son pocas (<20); se prueba un plan de horas de 14 dias y se medira con `data/viralidad.json`.") +
         "\n\n" + tabla(["Fecha", "Canal", "Hora", "Motivo"], plan, 14) + "\n\nLas publicaciones siguen pasando por la revision y el aviso de Telegram con «No publicar».")
    return R("plan de horas de 14 dias (%s)" % ("aprendido" if med >= 20 else "hipotesis, %d medidas" % med), 0, 1)


def _cola_posts(ctx):
    """Publicaciones anteriores de las colas de redes: [(fecha, texto)] leidas de los JSON de colas."""
    out = []
    for f in ctx.cfg.get("colas_redes", []):
        d = leer_json(f, None)
        if d is None:
            continue
        def rec(o, f_hint=None):
            if isinstance(o, dict):
                fecha = o.get("date") or o.get("fecha") or f_hint
                txt = o.get("caption_es") or o.get("caption") or o.get("texto") or o.get("text")
                if fecha and isinstance(txt, str) and re.match(r"\d{4}-\d\d-\d\d", str(fecha)):
                    out.append((str(fecha)[:10], txt))
                for k, v in o.items():
                    rec(v, k if re.match(r"\d{4}-\d\d-\d\d", str(k)) else f_hint)
            elif isinstance(o, list):
                for x in o:
                    rec(x, f_hint)
        rec(d)
    return out


@motor("soc_reciclaje_contenido", "social", "Reutiliza cada 60 dias las piezas ya publicadas con un gancho nuevo (las colas de redes de la propia marca) y avisa de cuando habra la primera pieza elegible.", ventas=True)
def soc_reciclaje_contenido(ctx):
    posts = _cola_posts(ctx)
    hoy_d = ahora().date()
    viejos = []
    for f, t in posts:
        try:
            if (hoy_d - datetime.date.fromisoformat(f)).days >= 60:
                viejos.append((f, t))
        except Exception:
            pass
    ganchos = ["Por si te lo perdiste:", "Sigue vigente:", "Guarda esto para mas tarde:", "Repasamos lo esencial:"] if _lb(ctx) == "es" else ["In case you missed it:", "Still relevant:", "Save this for later:", "A quick refresher:"]
    nuevos = [(f, ganchos[i % len(ganchos)] + " " + corto(t.split("\n")[0], 110)) for i, (f, t) in enumerate(sorted(viejos)[:10])]
    primera = min((f for f, _ in posts), default=None)
    ctx.estado("soc_reciclaje_contenido", {"piezas_en_colas": len(posts), "elegibles": len(viejos), "primera_pieza": primera})
    if nuevos:
        prop(ctx, "soc_reciclaje_contenido", "Piezas a reutilizar", tabla(["Fecha original", "Texto nuevo"], nuevos, 10) + "\n\nPasan por el mismo filtro de calidad (foto real con logo, sin renders planos) y por el veto de Telegram.")
    return R("%d piezas en las colas, %d con mas de 60 dias (primera: %s)" % (len(posts), len(viejos), primera or "-"), len(viejos), 1 if nuevos else 0)


@motor("soc_videos_cortos_guion_largo", "social", "Convierte las guias mas leidas en guiones de video de 3-5 minutos (gancho, un apartado por encabezado, fuentes en pantalla y cierre), con la IA gratuita si hay clave.", ventas=True, ia=True, freq="semanal")
def soc_videos_cortos_guion_largo(ctx):
    cand = rot(ctx, [p for p in grandes(ctx, 400) if p.lang == _lb(ctx)], 3)
    if not cand:
        return R("no hay guias largas", 0, 0)
    def pl():
        L = []
        for p in cand:
            sec = [h for h in p.h2 if 8 <= len(h) <= 80][:5]
            L.append("## %s\n- 0:00 Gancho (10 s): la pregunta que se hace quien llega aqui.\n%s- %s Cierre: resumen en una frase, enlace en la descripcion (%s) y aviso: %s\n- En pantalla: logo de la marca y la fuente oficial citada." % (
                p.h1[0], "".join("- %d:%02d %s (30-40 s)\n" % ((i * 40 + 10) // 60, (i * 40 + 10) % 60, s) for i, s in enumerate(sec, 0)), "%d:%02d" % ((len(sec) * 40 + 10) // 60, (len(sec) * 40 + 10) % 60), p.url, ctx.cfg.get("aviso_borradores", {}).get(_lb(ctx), "informacion general")))
        return "\n\n".join(L)
    datos = json.dumps([{"titulo": p.h1[0], "url": p.url, "apartados": p.h2[:8]} for p in cand], ensure_ascii=False)
    o, _ = borrador(ctx, "soc_videos_cortos_guion_largo", "Guiones de video largo desde las guias",
                    "Escribe un guion de video de 3-5 minutos para cada guia (gancho, un apartado por encabezado, fuente oficial en pantalla, cierre). Material real: %s" % datos, pl)
    return R("%d guiones de video (%s)" % (len(cand), o.split(" ")[0]), len(cand), len(cand))


@motor("soc_bio_link", "social", "Prepara la pagina «enlace en la bio» (Instagram y TikTok) con las mejores paginas y la conversion, con UTM por red y el logo de la marca; borrador listo.", ventas=True, freq="semanal")
def soc_bio_link(ctx):
    es = _lb(ctx) == "es"
    top = T(ctx, 6, _lb(ctx))
    logo = ctx.cfg.get("logo_url", "")
    li = "".join('<a class="btn" href="%s">%s</a>' % (esc(utm(t["url"], "bio", "enlace_bio")), esc(frase_titulo(t["titulo"]))) for t in top)
    h = ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><meta name="robots" content="noindex"></head>'
         '<body style="margin:0;font-family:system-ui,sans-serif"><main style="width:100%%;padding:24px clamp(16px,4vw,64px);text-align:center"><img src="%s" alt="%s" width="72" height="72"><h1>%s</h1><p>%s</p>'
         '<a class="btn" href="%s">%s</a>%s</main></body></html>\n') % (_lb(ctx), esc(ctx.marca), esc(logo), esc(ctx.marca), esc(ctx.marca),
                                                                      esc((ctx.cfg.get("propuesta") or {}).get(_lb(ctx), "")), esc(utm(_conv_url(ctx), "bio", "enlace_bio")), esc(_cta(ctx, _lb(ctx))), li)
    escribir_texto("propuestas/landings/bio.html", h)
    ctx.estado("soc_bio_link", {"enlaces": len(top)})
    return R("pagina de enlaces para la bio con %d destinos y UTM" % len(top), len(top), 1)


# ================================================================= CORREO
@motor("mail_segmentos", "email", "Define los segmentos de Brevo (idioma, interes por tema, nuevos, activos, dormidos, Premium) con los atributos y filtros exactos para crearlos; solo propuesta.", ventas=True, freq="semanal")
def mail_segmentos(ctx):
    seg = [("Nuevos 14 dias", "fecha de alta en los ultimos 14 dias", "bienvenida"), ("Activos 30 dias", "abrio o hizo clic en 30 dias", "boletin"), ("Dormidos 60 dias", "sin apertura en 60 dias y alta hace mas de 60", "reactivacion"),
           ("Premium", "atributo PLAN = premium", "novedades del plan"), ("Sin confirmar", "alta sin confirmar a los 3 dias", "recordatorio unico")]
    for lang in idiomas_activos(ctx):
        seg.append(("Idioma %s" % lang.upper(), "atributo IDIOMA = %s" % lang, "todas las comunicaciones en ese idioma"))
        for t in T(ctx, 3, lang):
            seg.append(("Interes: %s (%s)" % (frase_titulo(t["titulo"])[:40], lang), "hizo clic en enlaces de %s" % t["ruta"], "contenido de ese tema"))
    ctx.estado("mail_segmentos", {"segmentos": len(seg)})
    prop(ctx, "mail_segmentos", "Segmentos de Brevo", "Atributos a tener en Brevo: IDIOMA, PLAN, FUENTE (web, telegram), INTERES. Respetar siempre la baja y el consentimiento.\n\n" + tabla(["Segmento", "Filtro", "Uso"], seg, 30))
    return R("%d segmentos de Brevo definidos" % len(seg), len(seg), 1)


@motor("mail_pruebas_asunto", "email", "Revisa los asuntos de correo (repetidos, largos, con palabras que activan el spam) y propone 3 variantes por asunto con un plan de prueba 20/20/60.", ventas=True, freq="semanal")
def mail_pruebas_asunto(ctx):
    d = (leer_json("estado/mail_asuntos.json", {}) or {}).get("resultado", {}) or {}
    asuntos = [a.get("asunto", "") for a in d.get("asuntos", []) if isinstance(a, dict)]
    cuenta = Counter(asuntos)
    rep = [(a, n) for a, n in cuenta.items() if n > 1]
    spam = re.compile(r"gratis!!|100\s?%|urgente|ultima oportunidad|last chance|act now|garantizad|guarantee|\$\$|!!!", re.I)
    prob = [(a, "largo (%d)" % len(a)) for a in cuenta if len(a) > 55] + [(a, "palabra de spam") for a in cuenta if spam.search(a)]
    filas = []
    for a in list(cuenta)[:8]:
        base = re.sub(r"[.…]+$", "", a).strip()
        es = _lb(ctx) == "es"
        filas.append((base, ("¿%s?" % base[:50]) if es else ("%s?" % base[:50]), ("3 cosas: %s" % base[:45]) if es else ("3 things: %s" % base[:45]), base[:38] + ("" if len(base) <= 38 else "…")))
    ctx.estado("mail_pruebas_asunto", {"asuntos": len(asuntos), "distintos": len(cuenta), "repetidos": rep[:10], "problemas": len(prob)})
    if filas:
        prop(ctx, "mail_pruebas_asunto", "Asuntos: duplicados y variantes a probar", "Asuntos repetidos entre correos: **%d** (un mismo asunto en varios envios baja la apertura).\n\nPlan: enviar cada variante a 20 %% de la lista (A) y 20 %% (B), y la ganadora al 60 %% restante a las 4 horas; decidir solo por aperturas unicas con al menos 200 envios por variante.\n\n" % len(rep) +
             tabla(["Asunto actual", "Variante pregunta", "Variante lista", "Variante corta"], filas, 8))
    return R("%d asuntos (%d distintos, %d repetidos, %d con problema)" % (len(asuntos), len(cuenta), len(rep), len(prob)), len(rep) + len(prob), 1 if filas else 0, top=("Variar los asuntos de correo: %d repetidos" % len(rep)) if rep else None)


@motor("mail_baja_encuesta", "email", "Borrador de la encuesta de 3 preguntas al darse de baja y del correo de recuperacion a los 14 dias con novedades reales de la web.", ventas=True, freq="semanal")
def mail_baja_encuesta(ctx):
    es = _lb(ctx) == "es"
    nov = T(ctx, 3, _lb(ctx))
    c = ("**Encuesta de baja (una pantalla)**\n1. ¿Cual es el motivo principal? (demasiados correos / no era lo que buscaba / ya resolvi mi tramite / otro)\n2. ¿Que habria sido util?\n3. ¿Quieres seguir recibiendo solo los avisos importantes? (si/no)\n\n"
         "**Correo a los 14 dias (solo si marco «solo avisos importantes»)**\nAsunto: «Lo que ha cambiado desde que te fuiste»\nCuerpo: tres novedades reales: %s.\nPie: enlace para volver a darse de baja con un clic.") % ", ".join("%s (%s)" % (frase_titulo(t["titulo"]), t["url"]) for t in nov) if es else (
        "**Unsubscribe survey (one screen)**\n1. Main reason? (too many emails / not what I wanted / I solved my case / other)\n2. What would have helped?\n3. Keep only important alerts? (yes/no)\n\n**Email at 14 days (only if they chose important alerts)**\nSubject: “What has changed since you left”\nBody: three real updates: %s.\nFooter: one-click unsubscribe link.") % ", ".join("%s (%s)" % (frase_titulo(t["titulo"]), t["url"]) for t in nov)
    prop(ctx, "mail_baja_encuesta", "Encuesta de baja y recuperacion", c + "\n\nEl envio de cualquier correo a clientes lo aprueba el dueno; aqui solo queda el borrador.")
    return R("encuesta de baja y correo de recuperacion (borrador)", 0, 2)


# ================================================================= COMUNIDAD
@motor("com_respuestas_resenas", "comunidad", "Redacta respuestas tipo para resenas recibidas (positiva, neutra, queja, peticion de consejo que no se puede dar) en cada idioma, para aprobar; nunca se publican solas.", ventas=True, freq="semanal")
def com_respuestas_resenas(ctx):
    L = []
    for lang in idiomas_activos(ctx)[:2]:
        es = lang == "es"
        av = ctx.cfg.get("respuesta_limite", {}).get(lang) or ""
        L.append("### %s\n- **Positiva:** %s\n- **Neutra:** %s\n- **Queja:** %s\n- **Pide algo que no podemos dar:** %s" % (
            lang.upper(),
            "Gracias por contarlo. Nos alegra haber ayudado; si echas algo en falta, escribenos a %s." % correo(ctx) if es else "Thank you for sharing. Glad we could help; if something is missing, write to %s." % correo(ctx),
            "Gracias por tu opinion. Tomamos nota de lo que mejorarias y lo revisaremos." if es else "Thanks for your feedback. We have noted what you would improve and will review it.",
            "Lamentamos la experiencia. Cuentanos por correo (%s) que paso y lo revisamos personalmente." % correo(ctx) if es else "We are sorry about your experience. Tell us by email (%s) what happened and we will review it personally." % correo(ctx),
            av or ("Entendemos la necesidad, pero no podemos ofrecer ese servicio. Te dejamos la fuente oficial." if es else "We understand, but we cannot offer that service. Here is the official source.")))
    prop(ctx, "com_respuestas_resenas", "Respuestas tipo a resenas", "Reglas: responder en 48 horas, sin discutir, sin prometer lo que no se puede cumplir y sin pedir resenas a cambio de nada.\n\n" + "\n\n".join(L))
    return R("respuestas tipo a resenas en %d idiomas" % len(idiomas_activos(ctx)[:2]), 0, 4)


@motor("com_telegram_bienvenida", "comunidad", "Redacta el mensaje de bienvenida y las normas fijadas del canal o grupo de Telegram de la marca, con los avisos obligatorios del negocio.", freq="semanal")
def com_telegram_bienvenida(ctx):
    L = []
    for lang in idiomas_activos(ctx)[:2]:
        es = lang == "es"
        aviso = (ctx.cfg.get("aviso_borradores") or {}).get(lang, "")
        L.append("### %s\n%s\n\nNormas: 1) respeto; 2) sin spam ni enlaces ajenos; 3) nada de datos personales ni documentos; 4) %s\n\nQue vas a recibir: %s.\nAviso: %s" % (
            lang.upper(), ("Bienvenido/a a %s." if es else "Welcome to %s.") % ctx.marca, "no pedimos ni damos asesoria personalizada" if es else "we do not ask for or give personalised advice",
            ("avisos de cambios y guias nuevas" if es else "alerts about changes and new guides"), aviso))
    prop(ctx, "com_telegram_bienvenida", "Bienvenida y normas de Telegram", "\n\n".join(L))
    return R("bienvenida y normas del canal en %d idiomas" % len(L), 0, len(L))


@motor("com_asistente_respuestas_nuevas", "comunidad", "Redacta preguntas y respuestas listas para anadir a la base del asistente virtual para los temas fuertes que aun no conoce, con enlace a la pagina y cita de fuente.", ventas=True, freq="semanal")
def com_asistente_respuestas_nuevas(ctx):
    kb = leer_json("asistente/kb.json", None)
    if kb is None:
        return R("este negocio no tiene base del asistente", 0, 0)
    txt = json.dumps(kb, ensure_ascii=False).lower()
    nuevos = []
    for lang in idiomas_activos(ctx)[:2]:
        for t in T(ctx, 20, lang):
            ks = palabras_clave(frase_titulo(t["titulo"]), 3, 5)
            if ks and not all(k in txt for k in ks[:2]):
                p = por_ruta(ctx).get(t["ruta"])
                resp = corto(primer_parrafo(crudo(ctx, p)), 260) if p else ""
                if resp:
                    nuevos.append((lang, "¿%s?" % frase_titulo(t["titulo"]) if lang == "es" else "%s?" % frase_titulo(t["titulo"]), resp, t["url"]))
    ctx.estado("com_asistente_respuestas_nuevas", {"pares": len(nuevos)})
    if nuevos:
        prop(ctx, "com_asistente_respuestas_nuevas", "Preguntas y respuestas para el asistente", "La respuesta sale del primer parrafo real de cada pagina; revisar antes de anadir y mantener el aviso de que no es asesoria.\n\n" + tabla(["Idioma", "Pregunta", "Respuesta (de la pagina)", "Enlace"], nuevos, 20))
    return R("%d preguntas nuevas para el asistente" % len(nuevos), len(nuevos), 1 if nuevos else 0)


# ================================================================= APRENDIZAJE
@motor("apr_ranking_ventas", "aprendizaje", "Pone en un solo ranking los motores de ventas: cuantas acciones y hallazgos han producido en 14 dias y cuales llevan una semana sin aportar nada (candidatos a cambiar).", ventas=True)
def apr_ranking_ventas(ctx):
    filas = []
    for mid, m in REGISTRO.items():
        if not m["ventas"] or mid not in getattr(ctx, "activos", []):
            continue
        h = _hist_corto(mid)
        if not h:
            continue
        acc = sum(e.get("a", 0) + e.get("ap", 0) for e in h)
        hall = sum(e.get("h", 0) for e in h)
        sin = len(h) >= 5 and acc == 0
        filas.append((acc, hall, mid, len(h), "sin acciones en %d ejecuciones" % len(h) if sin else ""))
    filas.sort(reverse=True)
    mudos = [f[2] for f in filas if f[4]]
    ctx.estado("apr_ranking_ventas", {"motores_de_ventas": len(filas), "mudos": mudos})
    if filas:
        prop(ctx, "apr_ranking_ventas", "Ranking de motores de ventas (14 dias)", tabla(["Acciones", "Hallazgos", "Motor", "Ejecuciones", "Nota"], filas, 40))
    return R("%d motores de ventas en ranking; %d sin acciones" % (len(filas), len(mudos)), len(mudos), 1 if mudos else 0)


def _hist_corto(mid, n=14):
    ruta = os.path.join(RAIZ, "estado", "historial", mid + ".jsonl")
    if not os.path.exists(ruta):
        return []
    out = []
    for l in open(ruta, encoding="utf-8").read().splitlines()[-n:]:
        try:
            out.append(json.loads(l))
        except Exception:
            pass
    return out
