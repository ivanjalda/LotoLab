# -*- coding: utf-8 -*-
"""Motores de cumplimiento: frases prohibidas, textos legales, avisos obligatorios, consentimiento y fuentes."""
import json
import re

from base import *


@motor("leg_frases_prohibidas", "cumplimiento", "Busca en toda la web y en las colas de redes promesas o frases que la marca nunca debe decir.")
def leg_frases_prohibidas(ctx):
    rx = ctx.cfg.get("prohibido_regex")
    if not rx:
        return R("sin frases prohibidas definidas", 0, 0)
    pat = re.compile(rx, re.I)
    hall = []
    for p in ctx.sitio.paginas():
        m = pat.search(p.texto)
        if m:
            hall.append((p.ruta, m.group(0)[:60]))
    for f in ctx.cfg.get("colas_redes", []):
        t = leer_texto(f)
        m = pat.search(t)
        if m:
            hall.append((f, m.group(0)[:60]))
    ctx.estado("leg_frases_prohibidas", {"hallazgos": hall[:40], "regla": rx[:200]})
    if hall:
        ctx.propuesta("leg_frases_prohibidas", "Frases a revisar o retirar", "\n".join("- `%s`: «%s»" % h for h in hall[:40]))
    return R("%d textos con frases a revisar" % len(hall), len(hall), 1 if hall else 0, top=("Revisar frase prohibida en %s" % hall[0][0]) if hall else None)


@motor("leg_paginas_legales", "cumplimiento", "Comprueba que existen privacidad, terminos y cookies y que se enlazan desde las paginas.")
def leg_paginas_legales(ctx):
    legales = ctx.cfg.get("paginas_legales", {"privacidad": r"privacid|privacy", "terminos": r"t[eé]rminos|terms|condicion", "cookies": r"cookie"})
    arch = ctx.sitio.archivos()
    faltan = [k for k, rx in legales.items() if not any(re.search(rx, f, re.I) for f in arch if f.endswith(".html"))]
    rx_all = re.compile("|".join(legales.values()), re.I)
    sin_enlace = [p.ruta for p in ctx.sitio.paginas() if p.palabras > 100 and not any(rx_all.search(h) for h in p.enlaces)]
    ctx.estado("leg_paginas_legales", {"paginas_legales_que_faltan": faltan, "paginas_sin_enlace_legal": len(sin_enlace), "ejemplos": sin_enlace[:25]})
    return R("faltan: %s; %d paginas sin enlace a lo legal" % (faltan or "ninguna", len(sin_enlace)), len(faltan) + len(sin_enlace), 1 if (faltan or sin_enlace) else 0)


@motor("leg_avisos_pie", "cumplimiento", "Anade el aviso obligatorio de la marca (no es asesoria, juego responsable, seguridad...) a las paginas que lo necesitan.", aplica=True)
def leg_avisos_pie(ctx):
    total = 0
    pend = 0
    for av in ctx.cfg.get("avisos", []):
        ap_rx = re.compile(av["aplicar_a"])
        det = re.compile(av["detectar"], re.I)
        nombre = av["nombre"]

        def tr(html, p, av=av, nombre=nombre):
            if tiene_marca(html, "aviso-" + nombre) or det.search(re.sub(r"(?is)<script.*?</script>", "", html)):
                return None
            txt = av.get(p.lang) or av.get("en") or av.get("es")
            b = bloque_marcado("aviso-" + nombre, '<aside role="note" aria-label="%s" style="width:100%%;padding:14px clamp(16px,3vw,48px);font-size:.9rem;opacity:.9;border-top:1px solid rgba(128,128,128,.35)">%s</aside>' % (esc(av.get("etiqueta", "Aviso")), txt))
            for cierre in ("</footer>", "</main>", "</body>"):
                r = insertar_antes(html, cierre, b) if cierre != "</footer>" else None
                if r:
                    return r
            return None
        cand = [p for p in ctx.sitio.paginas() if ap_rx.search(p.ruta) and p.palabras > 80 and not det.search(p.texto)]
        pend += len(cand)
        ctx.limite = max(ctx.limite, int(av.get("por_dia", 80)))
        total += aplicar_a_paginas(ctx, None, tr, paginas=cand)
    ctx.estado("leg_avisos_pie", {"anadidos": total, "pendientes": max(0, pend - total)})
    return R("%d avisos anadidos; %d paginas aun por cubrir" % (total, max(0, pend - total)), pend, 0)


@motor("leg_cookies_analitica", "cumplimiento", "Comprueba que las paginas con analitica o seguimiento mencionan el consentimiento de cookies.")
def leg_cookies_analitica(ctx):
    sin = []
    con = 0
    for p in ctx.sitio.paginas():
        h = leer_texto(p.ruta)
        if re.search(r"analitica|googletagmanager|gtag\(|fbq\(|plausible|clarity\.ms", h, re.I):
            con += 1
            if not re.search(r"consent|cookies|consentimiento", h, re.I):
                sin.append(p.ruta)
    ctx.estado("leg_cookies_analitica", {"con_analitica": con, "sin_aviso_consentimiento": len(sin), "ejemplos": sin[:25]})
    return R("%d paginas con analitica, %d sin mencion de consentimiento" % (con, len(sin)), len(sin), 1 if sin else 0)


@motor("leg_identidad_empresa", "cumplimiento", "Verifica que portada y paginas legales muestran el titular (Community16 LLC), su direccion y el correo de la marca.")
def leg_identidad_empresa(ctx):
    req = ctx.cfg.get("identidad", ["Community16 LLC", "Albuquerque"])
    falta = []
    for p in ctx.sitio.paginas():
        if re.search(r"privac|terms|termin|legal|condicion|cookie", p.ruta, re.I) or p.ruta == "index.html":
            h = leer_texto(p.ruta)
            f = [r for r in req if r not in h]
            if f:
                falta.append((p.ruta, f))
    ctx.estado("leg_identidad_empresa", {"paginas_con_faltas": falta[:30]})
    return R("%d paginas legales o de portada sin los datos de la empresa" % len(falta), len(falta), 1 if falta else 0)


@motor("leg_fuentes", "cumplimiento", "Comprueba que las paginas que dan informacion delicada citan fuentes oficiales o de referencia.")
def leg_fuentes(ctx):
    rx_rut = ctx.cfg.get("requiere_fuente_regex")
    rx_dom = ctx.cfg.get("dominios_fuente")
    if not rx_rut or not rx_dom:
        return R("este negocio no exige fuentes oficiales", 0, 0)
    sin = []
    n = 0
    for p in ctx.sitio.paginas():
        if re.search(rx_rut, p.ruta, re.I) and p.palabras > 100:
            n += 1
            if not any(re.search(rx_dom, h, re.I) for h in p.enlaces):
                sin.append(p.ruta)
    ctx.estado("leg_fuentes", {"paginas_revisadas": n, "sin_fuente": len(sin), "ejemplos": sin[:30]})
    return R("%d de %d paginas sin enlace a fuente oficial" % (len(sin), n), len(sin), 1 if sin else 0)
