# -*- coding: utf-8 -*-
"""Ayudas comunes de la ola de 150 motores. Solo biblioteca estandar. Todo lo que lee o escribe vive dentro de este repositorio."""
import datetime
import hashlib
import json
import os
import re
import urllib.parse
from collections import Counter, defaultdict
from html import unescape

from base import *  # noqa: F401,F403
import nucleo
from nucleo import RAIZ, ahora, escribir_texto, guardar_json, hoy, leer_json, leer_texto, limpia, motor, esc  # noqa: F401
from m_ventas import T, frase_titulo, idiomas_activos, cabecera_ia, STOP  # noqa: F401

ANCLAS_GENERICAS = {"aqui", "aquí", "click here", "here", "mas", "más", "leer mas", "leer más", "read more", "ver mas", "ver más", "more", "link",
                    "enlace", "pulsa aqui", "pulsa aquí", "haz clic aqui", "haz clic aquí", "this", "esto", "ver", "learn more", "click", "clic"}


def dias_hasta(ctx=None):
    return ahora().date()


def crudo(ctx, p):
    """HTML en bruto de una pagina (con cache en el contexto)."""
    c = ctx.__dict__.setdefault("_crudo", {})
    if p.ruta not in c:
        c[p.ruta] = ctx.contenido(p.ruta)
    return c[p.ruta]


def indexables(ctx):
    """Paginas con H1 que no estan marcadas noindex y no son verificaciones de buscadores (cache)."""
    c = ctx.__dict__.get("_indexables")
    if c is None:
        c = []
        for p in ctx.sitio.paginas():
            if not p.h1 or es_noindex(p):
                continue
            c.append(p)
        ctx._indexables = c
    return c


def grandes(ctx, minimo=250, lang=None):
    return [p for p in indexables(ctx) if p.palabras >= minimo and (lang is None or p.lang == lang)]


def rot(ctx, lista, n):
    """n elementos de la lista, rotando cada dia, para repartir el trabajo."""
    lista = list(lista)
    if not lista:
        return lista
    i = (hoy_ord() * n) % len(lista)
    return (lista[i:] + lista[:i])[:n]


def hoy_ord():
    return ahora().date().toordinal()


def tabla(cabs, filas, tope=60):
    L = ["| " + " | ".join(cabs) + " |", "|" + "---|" * len(cabs)]
    for f in filas[:tope]:
        L.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in f) + " |")
    if len(filas) > tope:
        L.append("\n_(y %d mas; la lista completa esta en estado/)_" % (len(filas) - tope))
    return "\n".join(L)


def aviso_borrador(ctx, lang="es"):
    a = ctx.cfg.get("aviso_borradores") or {}
    return a.get(lang) or a.get("es") or ""


def violaciones(ctx, texto):
    rx = ctx.cfg.get("prohibido_regex")
    return bool(rx and re.search(rx, texto, re.I))


def prop(ctx, mid, titulo, cuerpo, tipo="propuesta"):
    """Escribe propuestas/<mid>.md con el aviso de la marca y, si el texto rompe una regla de la marca, no lo publica como propuesta."""
    if violaciones(ctx, cuerpo):
        cuerpo = "Se descarto el borrador porque contenia una frase que la marca nunca debe decir. Se regenerara mañana."
    av = aviso_borrador(ctx)
    if av:
        cuerpo = cuerpo.rstrip() + "\n\n> " + av
    ctx.propuesta(mid, titulo, cuerpo, tipo)


def ha_cambiado(ctx, mid, clave):
    """True si el hash de contenido cambio respecto al estado guardado (evita reescribir archivos iguales)."""
    prev = (leer_json("estado/%s.json" % mid, {}) or {}).get("resultado", {}).get("clave")
    return prev != clave


def paginas_conversion(ctx):
    rx = ctx.cfg.get("cta_destinos") or "premium|cuenta|planes"
    return re.compile(rx, re.I)


def enlaza_conversion(ctx, p):
    rx = paginas_conversion(ctx)
    return any(rx.search(h) for h in p.enlaces)


def correo(ctx):
    return ctx.cfg.get("correo_marca", "")


def slug(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:70]


def anclas(html):
    """[(href, texto)] de los enlaces de una pagina."""
    return [(unescape(h), limpia(t)) for h, t in re.findall(r'(?is)<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', html)]


def mejor_pagina(ctx, texto, lang=None, excluir=()):
    """La pagina propia que mejor encaja con un texto (palabras del titulo/h1/h2)."""
    tk = set(palabras_clave(texto, 8, 4))
    mejor, pg = 0.0, None
    if not tk:
        return None
    for p in indexables(ctx):
        if (lang and p.lang != lang) or p.ruta in excluir or p.palabras < 80:
            continue
        campos = set(palabras_clave(" ".join([p.titulo] + p.h1 + p.h2[:6]), 20, 4))
        s = len(tk & campos) / len(tk)
        if s > mejor:
            mejor, pg = s, p
    return pg if mejor >= 0.34 else None


def lum(hexa):
    h = hexa.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def css_todo(ctx):
    """Todo el CSS local (hojas del repo + bloques <style> de las portadas y de una muestra de paginas)."""
    c = ctx.__dict__.get("_css")
    if c is None:
        partes = []
        for f in ctx.sitio.archivos():
            if f.endswith(".css"):
                partes.append(leer_texto(f))
        for p in ctx.sitio.paginas()[:400]:
            partes += re.findall(r"(?is)<style[^>]*>(.*?)</style>", crudo(ctx, p))
        c = "\n".join(partes)
        ctx._css = c
    return c


def red_ok(ctx):
    return not ctx.sin_red


def get(ctx, url, timeout=15, max_bytes=600_000):
    """Descarga publica (respeta sin_red). Devuelve (codigo, texto) o (None, '')."""
    if ctx.sin_red:
        return None, ""
    try:
        st, b = nucleo.http(url, timeout=timeout, max_bytes=max_bytes)
        return st, b.decode("utf-8", "ignore")
    except Exception as ex:  # noqa: BLE001
        code = getattr(ex, "code", None)
        return code, ""


def hilo_dia(ctx, mid, n_max=1):
    """Dia de la semana fijo del motor pesado (0-6), para rotar cargas."""
    return int(hashlib.md5(mid.encode()).hexdigest(), 16) % 7


def fecha_texto(p):
    f = [x for x in (p.fechas or []) if x <= hoy()]
    return max(f) if f else None


def marca_url(ctx, ruta=""):
    return ctx.sitio.web + "/" + ruta.lstrip("/")


def lang_otro(ctx, lang):
    return "en" if lang == "es" else "es"


def top_paginas(ctx, n=10, lang=None):
    return T(ctx, n, lang)


def pasos_de(h, minimo=3, maximo=8):
    """Pasos de una guia: [(titulo, detalle)] de la primera lista (ol o ul) con al menos `minimo` elementos dentro de <main>."""
    i = h.lower().find("<main")
    cuerpo = h[i:] if i >= 0 else h
    for m in re.finditer(r"(?is)<(ol|ul)\b[^>]*>(.*?)</\1>", cuerpo):
        lis = re.findall(r"(?is)<li\b[^>]*>(.*?)</li>", m.group(2))
        if len(lis) < minimo:
            continue
        out = []
        for x in lis[:maximo]:
            b = re.search(r"(?is)<b>(.*?)</b>", x)
            t = limpia(b.group(1)) if b else limpia(x)
            d = limpia(re.sub(r"(?is)<a\b.*?</a>", "", x))
            if b:
                d = d.replace(t, "", 1).strip()
            if len(t) >= 6:
                out.append((corto(t, 110), corto(d, 200) if b else ""))
        if len(out) >= minimo:
            return out
    return []
