# -*- coding: utf-8 -*-
"""Ayudas comunes de los catalogos de motores."""
import datetime
import re
from collections import Counter, defaultdict

from nucleo import (Ctx, Pagina, bloque_marcado, esc, hash_obj, hoy, insertar_antes, leer_json, leer_texto,
                    limpia, motor, palabras_clave, tiene_marca, http, ahora, escribir_texto, guardar_json,
                    RAIZ, REGISTRO)


def R(resumen, hallazgos=0, acciones=0, datos=None, top=None):
    return {"resumen": resumen, "hallazgos": int(hallazgos), "acciones": int(acciones),
            "datos": datos or {}, "top": top}


def noindex(html_o_pagina):
    return False


def recorre_rotando(ctx, paginas):
    """Paginas en orden rotativo diario para no tocar siempre las mismas primero."""
    ps = sorted(paginas, key=lambda p: p.ruta)
    if not ps:
        return ps
    n = datetime.date.today().timetuple().tm_yday * max(ctx.limite, 20)
    i = n % len(ps)
    return ps[i:] + ps[:i]


def aplicar_a_paginas(ctx, filtro, transformar, paginas=None):
    """Aplica transformar(html, pagina)->nuevo|None a las paginas que pasan filtro, hasta el tope diario."""
    n = 0
    for p in recorre_rotando(ctx, paginas if paginas is not None else ctx.sitio.paginas()):
        if not ctx.puede_aplicar():
            break
        if filtro and not filtro(p):
            continue
        if p.ruta in ctx.volatiles() or es_noindex(p) or re.search(ctx.cfg.get("no_tocar", r"^(admin|auth)\.html$"), p.ruta):
            continue
        html = ctx.contenido(p.ruta)
        try:
            nuevo = transformar(html, p)
        except Exception:
            nuevo = None
        if nuevo and nuevo != html and ctx.editar(p.ruta, nuevo):
            n += 1
    return n


def es_noindex(p, ctx=None):
    t = leer_texto(p.ruta)[:6000].lower()
    return bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', t))


def sin_marca(titulo, marca):
    t = re.split(r"\s[|–—-]\s", titulo)[0].strip() if titulo else ""
    return t or titulo


def inlinks(ctx):
    c = Counter()
    for o, ds in ctx.sitio.grafo().items():
        for d in ds:
            c[d] += 1
    return c


def evitar(ctx, p):
    pat = ctx.cfg.get("evitar_en_redes")
    return bool(pat and (re.search(pat, p.ruta, re.I) or re.search(pat, p.titulo or "", re.I)))


def temas(ctx, n=12, lang=None, para_redes=False):
    """Paginas reales mas importantes (por enlaces entrantes y contenido), sin duplicar tema."""
    inl = inlinks(ctx)
    portadas = set(ctx.cfg.get("portadas", []))
    base = [p for p in ctx.sitio.paginas() if p.titulo and p.palabras >= 60 and p.ruta not in portadas and (not lang or p.lang == lang)]
    if para_redes:
        base = [p for p in base if not evitar(ctx, p)]
    base.sort(key=lambda p: (-inl.get(p.ruta, 0), -p.palabras, p.ruta))
    out, vistos = [], set()
    for p in base:
        t = sin_marca(p.titulo, ctx.marca)
        clave = " ".join(sorted(palabras_clave(t, 4)))
        if clave in vistos:
            continue
        vistos.add(clave)
        out.append({"titulo": t, "url": p.url, "ruta": p.ruta, "lang": p.lang, "desc": p.desc,
                    "h1": (p.h1[0] if p.h1 else t), "entrantes": inl.get(p.ruta, 0)})
        if len(out) >= n:
            break
    return out


def utm(url, canal, campana):
    sep = "&" if "?" in url else "?"
    return "%s%sutm_source=%s&utm_medium=social&utm_campaign=%s" % (url, sep, canal, campana)


def lang_base(ctx):
    return ctx.cfg.get("idioma_base", "es")


def idiomas(ctx):
    return ctx.cfg.get("idiomas", ["es", "en"])


def corto(t, n=140):
    t = re.sub(r"\s+", " ", t or "").strip()
    return t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0] + "…"


def primer_parrafo(html):
    for m in re.finditer(r"(?is)<p\b[^>]*>(.*?)</p>", html):
        t = limpia(m.group(1))
        if len(t) >= 70 and "©" not in t:
            return t
    return ""


def borrador(ctx, mid, titulo, prompt, plantilla, max_tokens=1800, pide_idiomas=True):
    """Genera un borrador: IA gratuita si hay clave; si no, plantilla propia. Siempre queda como propuesta."""
    txt, prov = ctx.ia(prompt, max_tokens)
    if txt:
        cuerpo = txt
        origen = "IA gratuita (%s) — borrador pendiente de revisión por Claude antes de publicarse" % prov
    else:
        cuerpo = plantilla()
        origen = "plantilla propia con datos reales de la web (sin IA hoy)"
    ctx.propuesta(mid, titulo, "**Origen:** %s\n\n%s" % (origen, cuerpo), "borrador")
    return origen, cuerpo
