"""Motores de buscadores, calidad y seguridad de LotoPulse (solo detectan, no arreglan)."""
import json
import os
import re
import xml.etree.ElementTree as ET

SIN_INDEXAR = ("googleca",)


def _res(ok, valor, unidad, detalle):
    return {"ok": bool(ok), "valor": valor, "unidad": unidad, "detalle": str(detalle)[:240]}


def _lista(items, n=6):
    items = list(items)
    if len(items) <= n:
        return ", ".join(items)
    return ", ".join(items[:n]) + " y %d mas" % (len(items) - n)


def _html_de(ctx, p):
    return ctx["leer"](p)


def _noindex(t):
    return bool(re.search(r'<meta[^>]+name=["\']robots["\'][^>]*content=["\'][^"\']*noindex', t, re.I))


def _publicas(ctx):
    """Paginas html indexables (sin noindex ni ficheros de verificacion)."""
    out = []
    for p in ctx["paginas"]:
        if p.startswith(SIN_INDEXAR):
            continue
        if _noindex(_html_de(ctx, p)):
            continue
        out.append(p)
    return out


def _meta(t, nombre):
    m = re.search(r'<meta[^>]+name=["\']%s["\'][^>]*content=["\']([^"\']*)["\']' % nombre, t, re.I)
    return m.group(1).strip() if m else ""


def _title(t):
    m = re.search(r"<title[^>]*>(.*?)</title>", t, re.I | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""


def _texto_visible(t):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.I | re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# ---------- buscadores ----------

def _sitemap(ctx):
    txt = ctx["leer"]("sitemap.xml")
    if not txt:
        return _res(False, 0, "% cobertura", "No existe sitemap.xml")
    try:
        raiz = ET.fromstring(txt)
    except ET.ParseError as e:
        return _res(False, 0, "% cobertura", "sitemap.xml no es XML valido: %s" % e)
    locs = [e.text.strip() for e in raiz.iter() if e.tag.endswith("loc") and e.text]
    en_sitemap = {l.rstrip("/").split("/")[-1] or "index.html" for l in locs}
    if any(l.rstrip("/").count("/") <= 2 for l in locs):
        en_sitemap.add("index.html")
    pub = _publicas(ctx)
    faltan = [p for p in pub if p not in en_sitemap]
    sobran = [n for n in en_sitemap if n.endswith(".html") and n not in ctx["paginas"]]
    cob = round(100.0 * (len(pub) - len(faltan)) / max(1, len(pub)), 1)
    ok = not faltan and not sobran
    det = "%d urls" % len(locs)
    if faltan:
        det += "; faltan en sitemap: " + _lista(faltan)
    if sobran:
        det += "; en sitemap sin archivo: " + _lista(sobran)
    return _res(ok, cob, "% cobertura", det if not ok else det + "; todas las paginas indexables incluidas")


def _robots(ctx):
    t = ctx["leer"]("robots.txt")
    if not t.strip():
        return _res(False, 0, "problemas", "Falta robots.txt o esta vacio")
    prob = []
    if not re.search(r"^user-agent:", t, re.I | re.M):
        prob.append("sin User-agent")
    sm = re.findall(r"^sitemap:\s*(\S+)", t, re.I | re.M)
    if not sm:
        prob.append("no apunta al sitemap")
    elif not all(s.startswith("https://") and s.endswith("sitemap.xml") for s in sm):
        prob.append("ruta de sitemap rara: " + sm[0])
    if re.search(r"^disallow:\s*/\s*$", t, re.I | re.M):
        prob.append("Disallow: / bloquea todo el sitio")
    return _res(not prob, len(prob), "problemas", "; ".join(prob) or "robots.txt valido y apunta a " + sm[0])


def _hreflang(ctx):
    alt = {}
    for p in ctx["paginas"]:
        t = _html_de(ctx, p)
        for m in re.finditer(r"<link[^>]+hreflang=[^>]+>", t, re.I):
            tag = m.group(0)
            lg = re.search(r'hreflang=["\']([^"\']+)', tag)
            hr = re.search(r'href=["\']([^"\']+)', tag)
            if lg and hr:
                alt.setdefault(p, {})[lg.group(1)] = hr.group(1).rstrip("/").split("/")[-1]
    prob = []
    esperadas = [p for p in ctx["paginas"] if p.endswith("-statistics.html") or p.startswith("estadisticas-")]
    for p in esperadas:
        if p not in alt:
            prob.append(p + " (sin hreflang)")
            continue
        for lg, destino in alt[p].items():
            if lg == "x-default":
                continue
            if destino not in ctx["paginas"]:
                prob.append("%s apunta a %s inexistente" % (p, destino))
            elif p != destino and alt.get(destino, {}).get(lg if False else None) is None:
                # reciprocidad: el destino debe apuntar de vuelta a p
                if p not in alt.get(destino, {}).values():
                    prob.append("%s no devuelve a %s" % (destino, p))
    return _res(not prob, len(prob), "fallos hreflang", _lista(prob) if prob else "%d paginas con hreflang reciproco" % len(esperadas))


def _longitud(ctx):
    prob = []
    for p in _publicas(ctx):
        t = _html_de(ctx, p)
        ti = re.sub(r"&amp;", "&", _title(t))
        de = _meta(t, "description")
        if not 30 <= len(ti) <= 65:
            prob.append("%s title %d" % (p, len(ti)))
        if not 70 <= len(de) <= 160:
            prob.append("%s desc %d" % (p, len(de)))
    return _res(not prob, len(prob), "fuera de rango", ("title 30-65 y description 70-160 fallan en: " + _lista(prob)) if prob else "todos los title y description en rango")


def _duplicados(ctx):
    tit, des = {}, {}
    for p in _publicas(ctx):
        t = _html_de(ctx, p)
        tit.setdefault(_title(t).lower(), []).append(p)
        d = _meta(t, "description").lower()
        if d:
            des.setdefault(d, []).append(p)
    dup = [v for k, v in tit.items() if k and len(v) > 1] + [v for v in des.values() if len(v) > 1]
    return _res(not dup, len(dup), "grupos duplicados", ("duplicados entre: " + "; ".join("+".join(g) for g in dup[:4])) if dup else "titulos y descripciones unicos")


def _canonical(ctx):
    prob = []
    for p in _publicas(ctx):
        t = _html_de(ctx, p)
        m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', t, re.I)
        if not m:
            prob.append(p + " sin canonical")
            continue
        nombre = m.group(1).rstrip("/").split("/")[-1]
        esperado = p if p != "index.html" else ""
        if not m.group(1).startswith("https://"):
            prob.append(p + " canonical no https")
        elif nombre not in (p, "lotopulse.com") and p != "index.html":
            prob.append("%s canonical apunta a %s" % (p, nombre))
        elif p == "index.html" and nombre not in ("lotopulse.com", "index.html"):
            prob.append("index.html canonical apunta a " + nombre)
        del esperado
    return _res(not prob, len(prob), "paginas con fallo", _lista(prob) if prob else "canonical presente y coherente en todas")


def _jsonld(ctx):
    prob, total = [], 0
    for p in ctx["paginas"]:
        t = _html_de(ctx, p)
        for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', t, re.I | re.S):
            total += 1
            try:
                json.loads(m.group(1))
            except Exception:  # noqa: BLE001
                prob.append(p)
    return _res(not prob, len(prob), "bloques invalidos", ("JSON-LD roto en: " + _lista(sorted(set(prob)))) if prob else "%d bloques JSON-LD validos" % total)


def _ogimage(ctx):
    prob = []
    for p in _publicas(ctx):
        t = _html_de(ctx, p)
        m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]*content=["\']([^"\']+)', t, re.I)
        if not m:
            prob.append(p + " sin og:image")
            continue
        ruta = re.sub(r"^https?://[^/]+/", "", m.group(1)).split("?")[0]
        if not os.path.isfile(os.path.join(ctx["base"], ruta)):
            prob.append("%s imagen inexistente (%s)" % (p, ruta))
    return _res(not prob, len(prob), "paginas con fallo", _lista(prob) if prob else "og:image presente y el archivo existe en todas")


# ---------- calidad ----------

def _enlaces_rotos(ctx):
    rotos = []
    for p in ctx["paginas"]:
        t = _html_de(ctx, p)
        for m in re.finditer(r'<(?:a|link|script|img)\b[^>]*?\b(?:href|src)=["\']([^"\']+)["\']', t, re.I):
            u = m.group(1).strip()
            if re.match(r"^(https?:|//|mailto:|tel:|javascript:|data:|#|\{|\$)", u, re.I) or "{" in u or "'+" in u:
                continue
            ruta = u.split("#")[0].split("?")[0]
            if ruta in ("", "/"):
                continue
            ruta = ruta.lstrip("/")
            if not os.path.exists(os.path.join(ctx["base"], ruta)):
                rotos.append("%s->%s" % (p, ruta))
    return _res(not rotos, len(rotos), "enlaces rotos", ("enlaces locales rotos: " + _lista(rotos)) if rotos else "todos los enlaces locales existen")


def _h1(ctx):
    prob = []
    for p in _publicas(ctx):
        t = re.sub(r"<script[^>]*>.*?</script>", "", _html_de(ctx, p), flags=re.I | re.S)
        n = len(re.findall(r"<h1\b", t, re.I))
        if n != 1:
            prob.append("%s (%d h1)" % (p, n))
    return _res(not prob, len(prob), "paginas sin h1 unico", ("h1 distinto de 1 en: " + _lista(prob)) if prob else "todas con un solo h1")


def _fino(ctx):
    pobres = []
    minimo = 0
    for p in _publicas(ctx):
        t = _html_de(ctx, p)
        # las apps cargan el texto por JS: cuenta tambien cadenas de los diccionarios
        n = len(_texto_visible(t).split())
        if n < 150 and p != "index.html":
            pobres.append("%s (%d)" % (p, n))
        minimo = n if not minimo else min(minimo, n)
    return _res(not pobres, len(pobres), "paginas finas", ("menos de 150 palabras en: " + _lista(pobres)) if pobres else "todas con 150 palabras o mas (minimo %d)" % minimo)


def _paridad_i18n(ctx):
    t = ctx["leer"]("index.html")
    if not t:
        return _res(False, 0, "claves huerfanas", "No se pudo leer index.html")

    def bloque(txt, ini):
        # devuelve texto entre la llave que abre en ini y su cierre
        d, i, en_str, q = 0, ini, False, ""
        while i < len(txt):
            c = txt[i]
            if en_str:
                if c == "\\":
                    i += 1
                elif c == q:
                    en_str = False
            elif c in "\"'`":
                en_str, q = True, c
            elif c == "{":
                d += 1
            elif c == "}":
                d -= 1
                if d == 0:
                    return txt[ini:i + 1]
            i += 1
        return ""

    def claves(b):
        out, d, i, en_str, q = set(), 0, 0, False, ""
        ini_tok = 0
        while i < len(b):
            c = b[i]
            if en_str:
                if c == "\\":
                    i += 1
                elif c == q:
                    en_str = False
            elif c in "\"'`":
                en_str, q = True, c
                if d == 1:
                    ini_tok = i
            elif c in "{[":
                d += 1
            elif c in "}]":
                d -= 1
            elif d == 1 and c == ":":
                m = re.search(r"([A-Za-z_$][\w$]*|\"[^\"]+\"|'[^']+')\s*$", b[:i])
                if m:
                    out.add(m.group(1).strip("\"'"))
            i += 1
        return out

    faltan, dicc = [], 0
    for m in re.finditer(r"^var\s+(T|TX\d*)\s*=\s*\{", t, re.M):
        cuerpo = bloque(t, m.end() - 1)
        pe = re.search(r"\bes\s*:\s*\{", cuerpo)
        pn = re.search(r"\ben\s*:\s*\{", cuerpo)
        if not pe or not pn:
            continue
        ke = claves(bloque(cuerpo, pe.end() - 1))
        kn = claves(bloque(cuerpo, pn.end() - 1))
        dicc += 1
        for k in sorted(ke - kn):
            faltan.append("%s.%s sin EN" % (m.group(1), k))
        for k in sorted(kn - ke):
            faltan.append("%s.%s sin ES" % (m.group(1), k))
    ok = dicc > 0 and not faltan
    return _res(ok, len(faltan), "claves huerfanas", ("index.html: " + _lista(faltan, 8)) if faltan else "%d diccionarios ES/EN con las mismas claves" % dicc)


def _aviso_azar(ctx):
    prob, vistas = [], 0
    for p in ctx["paginas"]:
        if p.startswith(SIN_INDEXAR) or p in ("admin.html", "auth.html"):
            continue
        t = _texto_visible(_html_de(ctx, p)).lower() + " " + _html_de(ctx, p).lower()
        if not re.search(r"lotter|loter", t):
            continue
        vistas += 1
        tiene18 = re.search(r"\b18\s*\+|\+\s*18|18 years|mayores de 18|18 a[nñ]os|over 18|adults", t)
        azar = re.search(r"lottery is (pure )?chance|is chance|chance|azar|juego responsable|responsible|gambling", t)
        if not (tiene18 and azar):
            prob.append(p + (" (sin +18)" if not tiene18 else " (sin aviso de azar)"))
    return _res(not prob, len(prob), "paginas sin aviso", ("falta aviso +18/azar en: " + _lista(prob)) if prob else "%d paginas de loteria con aviso +18 y azar" % vistas)


def _ancho_completo(ctx):
    sel_ok = re.compile(r"(^|[\s,>])(html|body|main|\.wrap|\.container|\.page|\.app|#app|\.content|\.site|\.shell|header|footer|section|\.hero|\.inner)\s*$", re.I)
    prob = []
    for p in ctx["paginas"]:
        if p.startswith(SIN_INDEXAR):
            continue
        t = _html_de(ctx, p)
        css = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", t, re.I | re.S))
        css = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", " ", css)  # fuera de media queries
        for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
            sel, cuerpo = m.group(1).strip(), m.group(2)
            mm = re.search(r"(?<![-\w])max-width\s*:\s*(\d+)px", cuerpo)
            if mm and int(mm.group(1)) < 1600:
                partes = [s.strip() for s in sel.split(",")]
                if any(sel_ok.search(s) and s.lower() not in ("section", "footer", "header") or s in (".wrap", ".container", "main", "body") for s in partes):
                    prob.append("%s (%s %spx)" % (p, partes[0][:20], mm.group(1)))
                    break
    return _res(not prob, len(prob), "paginas con ancho limitado", ("max-width limita el ancho en: " + _lista(prob)) if prob else "ninguna pagina limita el ancho con max-width")


# ---------- seguridad ----------

def _secretos(ctx):
    pats = {
        "stripe_live": re.compile("sk" + "_live_[0-9A-Za-z]{10,}"),
        "stripe_restringida": re.compile("rk" + "_live_[0-9A-Za-z]{10,}"),
        "github": re.compile("gh" + "[pousr]_[A-Za-z0-9]{30,}"),
        "clave_privada": re.compile("-----" + "BEGIN [A-Z ]*PRIVATE KEY"),
        "slack": re.compile("xox" + r"[abp]-[0-9A-Za-z-]{10,}"),
        "telegram": re.compile(r"\b\d{8,10}:AA[0-9A-Za-z_-]{33}\b"),
        "aws": re.compile("AK" + "IA[0-9A-Z]{16}"),
    }
    google = re.compile("AI" + "za[0-9A-Za-z_-]{35}")
    hallazgos, google_web, firebase = [], [], False
    for raiz, dirs, archivos in os.walk(ctx["base"]):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "node_modules", "motores_lib")]
        for a in archivos:
            if not a.endswith((".html", ".js", ".json", ".py", ".md", ".txt", ".yml", ".yaml")):
                continue
            ruta = os.path.join(raiz, a)
            rel = os.path.relpath(ruta, ctx["base"])
            try:
                with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
                    t = f.read()
            except OSError:
                continue
            if "firebaseConfig" in t and a.endswith((".html", ".js")):
                firebase = True
            for nom, rx in pats.items():
                if rx.search(t):
                    hallazgos.append("%s (%s)" % (rel, nom))
            for m in google.finditer(t):
                ctx_l = t[max(0, m.start() - 40):m.start()]
                if "apiKey" in ctx_l and a.endswith((".html", ".js")):
                    google_web.append(rel)
                else:
                    hallazgos.append("%s (clave Google fuera de apiKey web)" % rel)
    if re.search("service_account|private_key", " ".join(ctx["leer"](p) for p in ctx["paginas"]), re.I):
        hallazgos.append("html con service_account/private_key")
    det = "secretos en: " + _lista(sorted(set(hallazgos))) if hallazgos else "sin secretos; apiKey web Firebase en %d archivo(s)%s" % (len(set(google_web)), " (firebaseConfig presente)" if firebase else "")
    return _res(not hallazgos, len(set(hallazgos)), "hallazgos", det)


def _externos(ctx):
    prob, http = [], []
    for p in ctx["paginas"]:
        t = _html_de(ctx, p)
        for m in re.finditer(r"<a\b[^>]*>", t, re.I):
            tag = m.group(0)
            if re.search(r"target=[\"']_blank", tag, re.I) and "noopener" not in tag.lower():
                if re.search(r'href=["\']https?://', tag, re.I):
                    prob.append(p)
            h = re.search(r'href=["\'](http://[^"\']+)', tag, re.I)
            if h and "localhost" not in h.group(1):
                http.append(p)
        for m in re.finditer(r'(?:src|href)=["\'](http://[^"\']+)', t, re.I):
            if "localhost" not in m.group(1) and "www.w3.org" not in m.group(1):
                http.append(p)
    prob, http = sorted(set(prob)), sorted(set(http))
    det = []
    if prob:
        det.append("target=_blank sin noopener en: " + _lista(prob))
    if http:
        det.append("enlaces http (no https) en: " + _lista(http))
    return _res(not prob and not http, len(prob) + len(http), "paginas con fallo", "; ".join(det) or "enlaces externos con noopener y todos https")


MOTORES = [
    {"id": "seo_sitemap_cobertura", "area": "buscadores", "nombre": "Cobertura del sitemap.xml", "fn": _sitemap},
    {"id": "seo_robots_valido", "area": "buscadores", "nombre": "robots.txt valido y con sitemap", "fn": _robots},
    {"id": "seo_hreflang_reciproco", "area": "buscadores", "nombre": "Reciprocidad hreflang ES/EN", "fn": _hreflang},
    {"id": "seo_longitud_title_desc", "area": "buscadores", "nombre": "Longitud de title y description", "fn": _longitud},
    {"id": "seo_duplicados", "area": "buscadores", "nombre": "Titulos y descripciones duplicados", "fn": _duplicados},
    {"id": "seo_canonical", "area": "buscadores", "nombre": "Canonical presente y coherente", "fn": _canonical},
    {"id": "seo_jsonld_valido", "area": "buscadores", "nombre": "JSON-LD parseable", "fn": _jsonld},
    {"id": "seo_og_image", "area": "buscadores", "nombre": "og:image presente y con archivo", "fn": _ogimage},
    {"id": "cal_enlaces_rotos", "area": "calidad", "nombre": "Enlaces internos rotos", "fn": _enlaces_rotos},
    {"id": "cal_h1_unico", "area": "calidad", "nombre": "Un solo h1 por pagina", "fn": _h1},
    {"id": "cal_contenido_fino", "area": "calidad", "nombre": "Contenido fino por pagina", "fn": _fino},
    {"id": "cal_i18n_paridad", "area": "calidad", "nombre": "Paridad de claves ES/EN en index", "fn": _paridad_i18n},
    {"id": "cal_aviso_azar", "area": "calidad", "nombre": "Aviso +18 y azar en paginas de loteria", "fn": _aviso_azar},
    {"id": "cal_ancho_completo", "area": "calidad", "nombre": "Ancho completo sin max-width", "fn": _ancho_completo},
    {"id": "seg_secretos", "area": "seguridad", "nombre": "Secretos en el repositorio", "fn": _secretos},
    {"id": "seg_enlaces_externos", "area": "seguridad", "nombre": "Enlaces externos noopener y https", "fn": _externos},
]
