# -*- coding: utf-8 -*-
"""Nucleo de los motores (solo libreria estandar). Cada web tiene su propia copia y su propio negocio.json.
Aqui viven: registro de motores, lectura de la web, cadena de IA gratuita, escritura de estado y propuestas.
Nunca toca precios, pagos ni Stripe, no envia correos a clientes y no publica en redes: solo propone."""
import hashlib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html import unescape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.environ.get
REGISTRO = {}          # id -> meta
FUNCIONES = {}         # id -> funcion
SALTAR_DIRS = {".git", ".github", "motores", "estado", "propuestas", "node_modules", "__pycache__"}


def motor(id, rol, desc, ventas=False, ia=False, aplica=False, freq="diario", fuente="sitio"):
    """Registra un motor. freq: diario | semanal (un dia fijo por motor)."""
    def deco(fn):
        REGISTRO[id] = dict(id=id, rol=rol, desc=desc, ventas=ventas, ia=ia, aplica=aplica,
                            freq=freq, fuente=fuente)
        FUNCIONES[id] = fn
        return fn
    return deco


def ahora():
    return datetime.now(timezone.utc)


def hoy():
    return ahora().strftime("%Y-%m-%d")


def leer_json(ruta, defecto=None):
    try:
        with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return defecto


def guardar_json(ruta, obj):
    p = os.path.join(RAIZ, ruta)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=False)
        f.write("\n")


def leer_texto(ruta):
    try:
        with open(os.path.join(RAIZ, ruta), encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""


def escribir_texto(ruta, txt):
    p = os.path.join(RAIZ, ruta)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)



# Modelos de Gemini en orden (comprobados en la documentación de Google el 16/12/2026).
MODELOS_GEMINI = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest"]


def modelos_gemini():
    pref = [(E("GEMINI_MODEL") or "").strip()] + [m.strip() for m in (E("GEMINI_MODELS") or "").split(",")]
    return list(dict.fromkeys([m for m in pref if m] + MODELOS_GEMINI))

def http(url, datos=None, cab=None, timeout=20, metodo=None, max_bytes=2_000_000):
    req = urllib.request.Request(url, headers=cab or {}, method=metodo)
    if datos is not None:
        req.data = json.dumps(datos).encode()
        req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "c16-motores/1.0 (+lectura publica)")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(max_bytes)


def limpia(t):
    t = re.sub(r"(?is)<(script|style|noscript|svg).*?</\1>", " ", t)
    t = re.sub(r"(?s)<!--.*?-->", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", unescape(t)).strip()


# --------------------------------------------------------------------------------------------
# Lectura de la web
# --------------------------------------------------------------------------------------------
class Pagina:
    __slots__ = ("ruta", "url", "lang", "titulo", "desc", "canon", "h1", "h2", "palabras", "imgs",
                 "enlaces", "jsonld", "og", "viewport", "tam", "texto", "hreflang", "tiene_main",
                 "fechas", "scripts", "estilos_ancho")

    def __repr__(self):
        return "<Pagina %s>" % self.ruta


def _attr(tag, nombre):
    m = re.search(r'(?is)\b%s\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))' % nombre, tag)
    if not m:
        return None
    return unescape(m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4)))


class Sitio:
    def __init__(self, cfg):
        self.cfg = cfg
        self.web = (cfg.get("web") or "").rstrip("/")
        self._pag = None
        self._archivos = None
        self._grafo = None
        self.lock = threading.Lock()

    # ---- archivos
    def archivos(self):
        with self.lock:
            if self._archivos is None:
                res = []
                for d, ds, fs in os.walk(RAIZ):
                    ds[:] = [x for x in ds if x not in SALTAR_DIRS]
                    for f in fs:
                        res.append(os.path.relpath(os.path.join(d, f), RAIZ).replace(os.sep, "/"))
                self._archivos = sorted(res)
            return self._archivos

    def conjunto(self):
        return set(self.archivos())

    # ---- paginas
    def url_de(self, ruta):
        r = ruta
        if r.endswith("index.html"):
            r = r[: -len("index.html")]
        return self.web + "/" + r

    def paginas(self):
        with self.lock:
            if self._pag is not None:
                return self._pag
        res = []
        for ruta in self.archivos():
            if not ruta.endswith(".html") or os.path.basename(ruta).startswith("google"):
                continue
            try:
                with open(os.path.join(RAIZ, ruta), encoding="utf-8", errors="ignore") as f:
                    h = f.read()
            except Exception:
                continue
            if "<html" not in h[:2000].lower() and "<!doctype" not in h[:200].lower():
                continue
            res.append(self._parse(ruta, h))
        with self.lock:
            self._pag = res
        return res

    def _parse(self, ruta, h):
        p = Pagina()
        p.ruta = ruta
        p.url = self.url_de(ruta)
        p.tam = len(h.encode("utf-8", "ignore"))
        m = re.search(r"(?is)<html[^>]*>", h)
        p.lang = ((_attr(m.group(0), "lang") if m else None) or "").lower()[:2]
        if not p.lang:
            p.lang = "en" if re.search(self.cfg.get("dirs_en", r"(^|/)en(/|$)"), ruta) else (self.cfg.get("idioma_base") or "es")
        m = re.search(r"(?is)<title[^>]*>(.*?)</title>", h)
        p.titulo = limpia(m.group(1)) if m else ""
        p.desc, p.canon, p.og, p.hreflang, p.viewport = "", "", {}, {}, False
        for t in re.findall(r"(?is)<meta\b[^>]*>", h):
            n = (_attr(t, "name") or "").lower()
            pr = (_attr(t, "property") or "").lower()
            c = _attr(t, "content") or ""
            if n == "description":
                p.desc = c
            elif n == "viewport":
                p.viewport = True
            elif pr.startswith("og:"):
                p.og[pr] = c
        for t in re.findall(r"(?is)<link\b[^>]*>", h):
            rel = (_attr(t, "rel") or "").lower()
            if rel == "canonical":
                p.canon = _attr(t, "href") or ""
            elif rel == "alternate" and _attr(t, "hreflang"):
                p.hreflang[_attr(t, "hreflang").lower()] = _attr(t, "href") or ""
        p.h1 = [limpia(x) for x in re.findall(r"(?is)<h1[^>]*>(.*?)</h1>", h)]
        p.h2 = [limpia(x) for x in re.findall(r"(?is)<h[23][^>]*>(.*?)</h[23]>", h)][:60]
        p.imgs = []
        for t in re.findall(r"(?is)<img\b[^>]*>", h):
            p.imgs.append((_attr(t, "src") or "", _attr(t, "alt"), t))
        p.enlaces = [unescape(x) for x in re.findall(r'(?is)<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\']', h)]
        p.jsonld = []
        for blk in re.findall(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h):
            p.jsonld += re.findall(r'"@type"\s*:\s*"([^"]+)"', blk)
        p.scripts = re.findall(r'(?is)<script\b[^>]*\bsrc\s*=\s*["\']([^"\']+)', h)
        p.tiene_main = bool(re.search(r"(?i)<main\b", h))
        txt = limpia(h)
        p.palabras = len(txt.split())
        p.texto = txt[:9000]
        p.fechas = re.findall(r"\b(20\d\d-\d\d-\d\d)\b", h)[:20]
        p.estilos_ancho = re.findall(r"max-width\s*:\s*(\d{3,4})px", h)[:12]
        return p

    def por_ruta(self):
        return {p.ruta: p for p in self.paginas()}

    # ---- enlaces
    def resolver(self, origen, href):
        """Ruta interna (relativa a RAIZ) a la que apunta href, o None si es externo/ancla/etc."""
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:", "sms:", "whatsapp:", "tg:")):
            return None
        if "${" in href or "{{" in href or "'+" in href or '"+' in href or "<%" in href:
            return None
        href = href.split("#")[0].split("?")[0]
        if href.startswith("//"):
            return None
        if re.match(r"^https?://", href, re.I):
            base = self.web
            alt = base.replace("https://", "http://")
            if href.lower().startswith((base.lower() + "/", alt.lower() + "/")) or href.lower() in (base.lower(), alt.lower()):
                href = href[len(base):] or "/"
            else:
                return None
        if not href:
            return None
        if href.startswith("/"):
            ruta = href.lstrip("/")
        else:
            ruta = os.path.normpath(os.path.join(os.path.dirname(origen), href)).replace(os.sep, "/")
        if ruta.startswith(".."):
            return None
        if ruta == ".":
            ruta = ""
        return ruta

    def existe(self, ruta):
        """True si la ruta (de un enlace) existe como archivo, .html o carpeta con index."""
        arch = self.conjunto()
        r = ruta.rstrip("/")
        if r == "":
            return "index.html" in arch
        if r in arch or (r + ".html") in arch or (r + "/index.html") in arch:
            return True
        return False

    def normaliza(self, ruta):
        arch = self.conjunto()
        r = ruta.rstrip("/")
        if r == "":
            return "index.html"
        for c in (r, r + ".html", r + "/index.html"):
            if c in arch:
                return c
        return None

    def grafo(self):
        """dict ruta -> set(rutas html internas enlazadas)"""
        with self.lock:
            if self._grafo is not None:
                return self._grafo
        g = {}
        pr = self.por_ruta()
        for p in self.paginas():
            s = set()
            for h in p.enlaces:
                r = self.resolver(p.ruta, h)
                if r is None:
                    continue
                n = self.normaliza(r)
                if n and n in pr and n != p.ruta:
                    s.add(n)
            g[p.ruta] = s
        with self.lock:
            self._grafo = g
        return g


# --------------------------------------------------------------------------------------------
# Contexto de ejecucion
# --------------------------------------------------------------------------------------------
class Ctx:
    def __init__(self, cfg, sin_red=False, sin_ia=False):
        self.cfg = cfg
        self.sitio = Sitio(cfg)
        self.sin_red = sin_red
        self.sin_ia = sin_ia
        self.cambios = {}          # ruta -> (original, nuevo, motor)
        self.aplicados_por = {}    # motor -> n
        self.motor_actual = None
        self.ia_lock = threading.Semaphore(2)
        self.ia_caidos = set()
        self.ia_usada = {}
        self.lock = threading.Lock()
        self.limite = int(cfg.get("limite_aplicar", 60))

    # ---- config
    @property
    def marca(self):
        return self.cfg.get("marca", "Negocio")

    @property
    def equipo(self):
        return self.cfg.get("equipo", "Equipo")

    def rol(self, rid):
        return (self.cfg.get("roles") or {}).get(rid, {"nombre": rid, "cargo": rid})

    def firma(self, rid=None):
        if rid:
            r = self.rol(rid)
            return "%s, %s de %s" % (r["nombre"], r["cargo"], self.marca)
        return "%s, equipo %s de %s" % (self.equipo, self.equipo, self.marca)

    # ---- estado y propuestas
    def estado(self, mid, resultado):
        rol = REGISTRO.get(mid, {}).get("rol")
        obj = {"motor": mid, "firma": "— " + self.firma(rol), "fecha": hoy(), "resultado": resultado}
        guardar_json("estado/%s.json" % mid, obj)

    def propuesta(self, mid, titulo, cuerpo, tipo="propuesta"):
        rol = REGISTRO.get(mid, {}).get("rol")
        cab = ("# %s\n\n> Motor `%s` · %s · %s\n> Estado: **%s** (solo propuesta; no se publica ni se envia nada sin pasar por la revision y por el aviso de Telegram con «No publicar»).\n\n"
               % (titulo, mid, self.marca, hoy(), tipo))
        pie = "\n\n— %s\n" % self.firma(rol)
        escribir_texto("propuestas/%s.md" % mid, cab + cuerpo.strip() + pie)

    # ---- archivos que otros motores regeneran cada dia: no se editan (evita pisarse)
    def volatiles(self):
        if getattr(self, "_vol", None) is None:
            import subprocess
            cuenta = {}
            try:
                out = subprocess.run(["git", "-C", RAIZ, "log", "-14", "--name-only", "--pretty=format:@@%s"], capture_output=True, text=True, timeout=60).stdout
                for bloque in out.split("@@")[1:]:
                    lineas = bloque.splitlines()
                    if not lineas or lineas[0].startswith("Motores "):
                        continue
                    for f in set(x.strip() for x in lineas[1:] if x.strip()):
                        cuenta[f] = cuenta.get(f, 0) + 1
            except Exception:
                pass
            self._vol = {f for f, n in cuenta.items() if n >= 3}
        return self._vol

    # ---- aplicar cambios a archivos (con tope y con puerta de calidad despues)
    def puede_aplicar(self):
        with self.lock:
            return sum(1 for v in self.cambios.values() if v[2] == self.motor_actual) < self.limite

    def editar(self, ruta, nuevo, motor=None):
        mid = motor or self.motor_actual
        if ruta in self.volatiles():
            return False
        with self.lock:
            if ruta in self.cambios:
                orig = self.cambios[ruta][0]
            else:
                orig = leer_texto(ruta)
            if nuevo == orig:
                return False
            self.cambios[ruta] = (orig, nuevo, mid)
            self.aplicados_por[mid] = self.aplicados_por.get(mid, 0) + 1
        escribir_texto(ruta, nuevo)
        return True

    def contenido(self, ruta):
        with self.lock:
            if ruta in self.cambios:
                return self.cambios[ruta][1]
        return leer_texto(ruta)

    # ---- IA gratuita en cadena
    def ia_disponible(self):
        return (not self.sin_ia) and bool(self._proveedores())

    def _proveedores(self):
        pv = []
        for n in ("GEMINI_API_KEY", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"):
            if (E(n) or "").strip():
                pv.append(("gemini", n))
        if (E("GROQ_API_KEY") or "").strip():
            pv.append(("groq", "GROQ_API_KEY"))
        if (E("OPENROUTER_API_KEY") or "").strip():
            pv.append(("openrouter", "OPENROUTER_API_KEY"))
        if (E("CLOUDFLARE_API_TOKEN") or "").strip() and (E("CLOUDFLARE_ACCOUNT_ID") or "").strip():
            pv.append(("cloudflare", "CLOUDFLARE_API_TOKEN"))
        return [x for x in pv if x[1] not in self.ia_caidos]

    def reglas_ia(self):
        c = self.cfg
        r = ["Marca: %s (%s). Publico: %s." % (self.marca, c.get("web", ""), c.get("audiencia", "")),
             "Escribe en el idioma pedido, con tono claro y profesional, sin inventar cifras, sin prometer resultados y sin afirmaciones no verificables."]
        r += c.get("reglas_ia", [])
        return " ".join(r)

    def ia(self, prompt, max_tokens=1800):
        """Devuelve (texto, proveedor) o (None, None). Revisa lo prohibido de la marca antes de devolver."""
        if self.sin_ia or self.sin_red:
            return None, None
        sistema = self.reglas_ia()
        prohibido = self.cfg.get("prohibido_regex")
        with self.ia_lock:
            for prov, var in list(self._proveedores()):
                try:
                    txt = self._llamar(prov, var, sistema, prompt, max_tokens)
                except urllib.error.HTTPError as ex:
                    if ex.code in (401, 403, 404, 429):
                        self.ia_caidos.add(var)
                    continue
                except Exception:
                    continue
                if not txt:
                    continue
                txt = re.sub(r"^```[a-z]*\n|\n```$", "", txt.strip())
                if prohibido and re.search(prohibido, txt, re.I):
                    continue
                self.ia_usada[prov] = self.ia_usada.get(prov, 0) + 1
                return txt, prov
        return None, None

    def _llamar(self, prov, var, sistema, prompt, max_tokens):
        clave = (E(var) or "").strip()
        if prov == "gemini":
            # Google retira modelos para cuentas nuevas (404): se prueban en orden; GEMINI_MODELS los cambia.
            ultimo = None
            for mod in modelos_gemini():
                url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (mod, urllib.parse.quote(clave))
                try:
                    _, b = http(url, {"systemInstruction": {"parts": [{"text": sistema}]},
                                      "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                                      "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.6}}, timeout=60)
                except urllib.error.HTTPError as ex:
                    if ex.code in (400, 404, 429, 500, 503):
                        ultimo = ex
                        continue  # modelo retirado, sin cuota u ocupado: el siguiente
                    raise
                j = json.loads(b)
                return j["candidates"][0]["content"]["parts"][0]["text"]
            if ultimo:
                raise ultimo
            return None
        if prov in ("groq", "openrouter"):
            if prov == "groq":
                url, mod = "https://api.groq.com/openai/v1/chat/completions", E("GROQ_MODEL") or "openai/gpt-oss-120b"
            else:
                url, mod = "https://openrouter.ai/api/v1/chat/completions", E("OPENROUTER_MODEL") or "openai/gpt-oss-120b:free"
            _, b = http(url, {"model": mod, "max_tokens": max_tokens, "temperature": 0.6,
                              "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": prompt}]},
                        cab={"Authorization": "Bearer " + clave}, timeout=60)
            return json.loads(b)["choices"][0]["message"]["content"]
        if prov == "cloudflare":
            cuenta = (E("CLOUDFLARE_ACCOUNT_ID") or "").strip()
            mod = E("CLOUDFLARE_MODEL") or "@cf/meta/llama-3.1-8b-instruct"
            url = "https://api.cloudflare.com/client/v4/accounts/%s/ai/run/%s" % (cuenta, mod)
            _, b = http(url, {"max_tokens": max_tokens,
                              "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": prompt}]},
                        cab={"Authorization": "Bearer " + clave}, timeout=60)
            return json.loads(b)["result"]["response"]
        return None


# --------------------------------------------------------------------------------------------
# Utilidades de edicion de HTML (idempotentes)
# --------------------------------------------------------------------------------------------
def insertar_antes(html, etiqueta_cierre, bloque):
    """Inserta bloque justo antes de la ultima aparicion de etiqueta_cierre (p.ej. </head>)."""
    i = html.lower().rfind(etiqueta_cierre.lower())
    if i < 0:
        return None
    return html[:i] + bloque + html[i:]


def bloque_marcado(nombre, contenido):
    return "<!--c16:%s-->%s<!--/c16:%s-->" % (nombre, contenido, nombre)


def tiene_marca(html, nombre):
    return ("<!--c16:%s-->" % nombre) in html


def esc(t):
    return (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def palabras_clave(texto, n=12, minimo=4, stop=None):
    stop = stop or set()
    cuenta = {}
    for w in re.findall(r"[a-záéíóúñüçàèìòù]{%d,}" % minimo, texto.lower()):
        if w in stop or w in STOP_BASE:
            continue
        cuenta[w] = cuenta.get(w, 0) + 1
    return [w for w, _ in sorted(cuenta.items(), key=lambda x: -x[1])[:n]]


STOP_BASE = set("""para como esta este esto estos estas pero porque cuando donde desde hasta entre sobre tambien puede pueden
tiene tienen todo todos todas cada otro otra otros otras mucho muchos mas menos muy sin con una uno unos unas del los las que
the and for with that this from have are was were will your you not can all any more most other into than then them they their
what when where which while who how why also its our out has had but been being over under between about after before""".split())


def hash_obj(o):
    return hashlib.md5(json.dumps(o, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:12]


def top(lista, n=10):
    return lista[:n]
