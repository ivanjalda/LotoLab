# -*- coding: utf-8 -*-
"""Motores de datos, fiabilidad y vigilancia del propio repositorio."""
import datetime
import hashlib
import json
import os
import re
from collections import Counter

from base import *


def _tok():
    return (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or "").strip()


def _gh(ctx, ruta):
    repo = ctx.cfg.get("repo")
    if not repo or ctx.sin_red:
        return None
    cab = {"Accept": "application/vnd.github+json"}
    if _tok():
        cab["Authorization"] = "Bearer " + _tok()
    try:
        _, b = http("https://api.github.com/repos/%s/%s" % (repo, ruta), cab=cab, timeout=25, max_bytes=4_000_000)
        return json.loads(b)
    except Exception:
        return None


def _valor(obj, ruta):
    cur = obj
    for k in ruta.split("."):
        if k == "<ultimo>" and isinstance(cur, dict) and cur:
            cur = cur[sorted(cur)[-1]]
            continue
        if k.startswith("len:"):
            return len(cur) if hasattr(cur, "__len__") else None
        if isinstance(cur, list):
            try:
                cur = cur[int(k)]
            except Exception:
                return None
        elif isinstance(cur, dict):
            cur = cur.get(k)
        else:
            return None
    return cur


@motor("datos_kpi", "datos", "Recoge las cifras clave del negocio (altas, suscriptores, paginas, visitas) y su evolucion diaria.", ventas=True)
def datos_kpi(ctx):
    vals = {}
    for k in ctx.cfg.get("kpi", []):
        d = leer_json(k["archivo"], None)
        v = None
        if d is not None:
            ruta = k["ruta"]
            if ruta.startswith("len:"):
                v = _valor(d, ruta[4:])
                v = len(v) if hasattr(v, "__len__") else None
            else:
                v = _valor(d, ruta)
        vals[k["etiqueta"]] = v
    vals["paginas_publicadas"] = len(ctx.sitio.paginas())
    hist = leer_json("estado/kpi_historial.json", {}) or {}
    hist[hoy()] = vals
    for d in sorted(hist)[:-90]:
        del hist[d]
    guardar_json("estado/kpi_historial.json", hist)
    prev = [d for d in sorted(hist) if d < hoy()]
    cambios = {}
    if prev:
        for k, v in vals.items():
            p = hist[prev[-1]].get(k)
            if isinstance(v, (int, float)) and isinstance(p, (int, float)):
                cambios[k] = round(v - p, 2)
    ctx.estado("datos_kpi", {"hoy": vals, "cambio_vs_ultimo": cambios})
    return R("%d cifras clave recogidas" % len(vals), 0, 0, {"kpi": vals, "cambios": cambios})


@motor("datos_frescura", "datos", "Detecta archivos de datos (data/*.json) que no se han actualizado en los dias esperados.")
def datos_frescura(ctx):
    lim = int(ctx.cfg.get("dias_datos_atrasados", 3))
    hoy_d = datetime.date.today()
    viejos, n = [], 0
    for f in ctx.sitio.archivos():
        if f.startswith("data/") and f.endswith(".json") and f.count("/") == 1:
            d = leer_json(f, None)
            if not isinstance(d, dict):
                continue
            fecha = None
            for k in ("actualizado", "updated", "fecha", "updated_at", "generado", "date"):
                v = d.get(k)
                if isinstance(v, str) and re.match(r"\d{4}-\d\d-\d\d", v):
                    fecha = v[:10]
                    break
            if fecha:
                n += 1
                try:
                    dias = (hoy_d - datetime.date.fromisoformat(fecha)).days
                except ValueError:
                    continue
                if dias > lim:
                    viejos.append((f, fecha, dias))
    viejos.sort(key=lambda x: -x[2])
    ctx.estado("datos_frescura", {"con_fecha": n, "atrasados": viejos[:30], "limite_dias": lim})
    return R("%d de %d archivos de datos con mas de %d dias" % (len(viejos), n, lim), len(viejos), 1 if viejos else 0)


_CACHE_EJ = {}


def _ejecuciones(ctx):
    """Lee una sola vez por vuelta las ultimas 30 ejecuciones de cada flujo."""
    with ctx.lock:
        if "x" in _CACHE_EJ:
            return _CACHE_EJ["x"]
    filas = None
    wf = _gh(ctx, "actions/workflows?per_page=100")
    if wf:
        filas = {}
        for w in wf.get("workflows", []):
            if w.get("state") != "active" or w["path"].startswith("dynamic/"):
                continue
            r = _gh(ctx, "actions/workflows/%s/runs?per_page=30" % w["id"]) or {}
            runs = [x for x in r.get("workflow_runs", []) if x.get("conclusion")]
            if not runs:
                continue
            ok = sum(1 for x in runs if x.get("conclusion") == "success")
            dur, fechas = [], []
            for x in runs:
                try:
                    a = datetime.datetime.fromisoformat(x["run_started_at"].replace("Z", "+00:00"))
                    b = datetime.datetime.fromisoformat(x["updated_at"].replace("Z", "+00:00"))
                    dur.append((b - a).total_seconds())
                    fechas.append(a)
                except Exception:
                    pass
            racha = 0
            for x in runs:
                if x.get("conclusion") in ("failure", "timed_out", "cancelled"):
                    racha += 1
                elif x.get("conclusion") == "success":
                    break
            span = max(1.0, (max(fechas) - min(fechas)).total_seconds() / 86400.0) if len(fechas) > 1 else 1.0
            filas[w["path"].split("/")[-1]] = {"nombre": w["name"], "ejecuciones": len(runs), "exitos": ok, "fiabilidad": round(ok / len(runs), 2),
                                               "seg_medio": round(sum(dur) / len(dur), 1) if dur else None, "racha_fallos": racha,
                                               "ultima": runs[0].get("conclusion"), "ejec_por_dia": round(len(runs) / span, 2)}
    with ctx.lock:
        _CACHE_EJ["x"] = filas
    return filas


@motor("datos_ejecuciones", "datos", "Lee de GitHub las ultimas 30 ejecuciones de cada flujo y calcula fiabilidad y duracion.", fuente="API de GitHub")
def datos_ejecuciones(ctx):
    filas = _ejecuciones(ctx)
    if not filas:
        return R("sin acceso a la API de GitHub en esta ejecucion", 0, 0)
    malos = [k for k, v in filas.items() if v["fiabilidad"] < 0.8 or v["racha_fallos"] >= 2]
    ctx.estado("datos_ejecuciones", {"flujos": filas, "con_problemas": malos})
    return R("%d flujos leidos, %d con fiabilidad baja o fallos seguidos (%s)" % (len(filas), len(malos), ", ".join(malos[:4])), len(malos), 1 if malos else 0, {"flujos": filas})


@motor("datos_presupuesto_minutos", "datos", "Suma el tiempo diario de todos los flujos del repositorio y avisa si pasa del tope de 20 minutos al dia.")
def datos_presupuesto_minutos(ctx):
    fl = _ejecuciones(ctx)
    if not fl:
        return R("sin acceso a la API de GitHub en esta ejecucion", 0, 0)
    tot = sum((v["seg_medio"] or 0) * v["ejec_por_dia"] for v in fl.values()) / 60.0
    caros = sorted(((k, round((v["seg_medio"] or 0) * v["ejec_por_dia"] / 60, 1)) for k, v in fl.items()), key=lambda x: -x[1])[:8]
    tope = int(ctx.cfg.get("tope_minutos_dia", 20))
    ctx.estado("datos_presupuesto_minutos", {"minutos_dia_estimados": round(tot, 1), "tope": tope, "mas_caros": caros})
    return R("%.1f min/dia estimados en todos los flujos (tope %d; repositorio publico: minutos gratis)" % (tot, tope), 1 if tot > tope else 0, 1 if tot > tope else 0,
             top=("Reducir la frecuencia de %s (%.1f min/dia)" % caros[0]) if tot > tope and caros else None)


@motor("datos_workflows_audit", "datos", "Audita los flujos de GitHub Actions: tiempo limite, concurrencia y permisos.")
def datos_workflows_audit(ctx):
    mal = []
    n = 0
    import glob
    for f in sorted(glob.glob(os.path.join(RAIZ, ".github", "workflows", "*.y*ml"))):
        n += 1
        t = open(f, encoding="utf-8", errors="ignore").read()
        pr = []
        if "timeout-minutes" not in t:
            pr.append("sin timeout-minutes")
        if "concurrency" not in t:
            pr.append("sin concurrency")
        if "permissions" not in t:
            pr.append("sin permissions")
        if re.search(r"actions/(checkout|setup-python)@v[1-3]\b", t):
            pr.append("accion antigua")
        if pr:
            mal.append((os.path.basename(f), ", ".join(pr)))
    ctx.estado("datos_workflows_audit", {"flujos": n, "con_avisos": mal})
    return R("%d flujos, %d con avisos" % (n, len(mal)), len(mal), 1 if mal else 0)


PATRONES_SECRETOS = [("clave de AWS", r"AKIA[0-9A-Z]{16}"), ("token de GitHub", r"gh[pousr]_[A-Za-z0-9]{30,}"), ("clave secreta de Stripe", r"sk_live_[0-9A-Za-z]{16,}"),
                     ("token de bot de Telegram", r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"), ("clave privada", r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"),
                     ("token de Slack", r"xox[abprs]-[A-Za-z0-9-]{10,}"), ("clave de Google", r"AIza[0-9A-Za-z_-]{35}")]


@motor("datos_secretos", "cumplimiento", "Busca claves o datos personales que no deben estar en un repositorio publico. Nunca imprime el valor.")
def datos_secretos(ctx):
    hall = []
    for f in ctx.sitio.archivos():
        if not re.search(r"\.(html|js|json|py|md|txt|yml|yaml|xml|csv)$", f) or f.startswith(("estado/", "motores/")):
            continue
        try:
            if os.path.getsize(os.path.join(RAIZ, f)) > 1_500_000:
                continue
        except OSError:
            continue
        t = leer_texto(f)
        for nombre, rx in PATRONES_SECRETOS:
            if re.search(rx, t):
                # La clave web de Firebase/Google Maps es publica por diseno: se informa aparte.
                if nombre == "clave de Google" and re.search(r"firebase|apiKey", t, re.I):
                    nombre = "clave web publica de Firebase (normal)"
                hall.append((f, nombre))
    graves = [h for h in hall if "normal" not in h[1]]
    ctx.estado("datos_secretos", {"graves": graves[:30], "informativos": len(hall) - len(graves)})
    return R("%d posibles secretos reales y %d claves web publicas" % (len(graves), len(hall) - len(graves)), len(graves), 1 if graves else 0)


@motor("datos_tamano_repo", "datos", "Vigila el tamano del repositorio y los archivos grandes que lo hacen lento.")
def datos_tamano_repo(ctx):
    gr, tot = [], 0
    for f in ctx.sitio.archivos():
        try:
            s = os.path.getsize(os.path.join(RAIZ, f))
        except OSError:
            continue
        tot += s
        if s > 3_000_000:
            gr.append((f, s // 1024))
    ctx.estado("datos_tamano_repo", {"total_mb": round(tot / 1048576, 1), "archivos_mayores_3mb": gr[:20]})
    return R("repositorio de %.1f MB; %d archivos > 3 MB" % (tot / 1048576, len(gr)), len(gr), 0)


@motor("datos_cambios_dia", "datos", "Compara la web con la de ayer: paginas nuevas, borradas y cambiadas (crecimiento real).", ventas=True)
def datos_cambios_dia(ctx):
    ant = leer_json("estado/indice_paginas.json", {}) or {}
    vistas = ant.get("vistas", {})
    hashes = ant.get("hash", {})
    nuevos_h, nuevas, cambiadas = {}, [], []
    for p in ctx.sitio.paginas():
        h = hashlib.md5((p.titulo + "|" + p.desc + "|" + str(p.palabras)).encode()).hexdigest()[:8]
        nuevos_h[p.ruta] = h
        if p.ruta not in vistas:
            if vistas:
                nuevas.append(p.ruta)
            vistas[p.ruta] = hoy()
        elif hashes.get(p.ruta) and hashes[p.ruta] != h:
            cambiadas.append(p.ruta)
    borradas = [r for r in list(vistas) if r not in nuevos_h]
    for r in borradas:
        del vistas[r]
    lim = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    nuevas_7d = sorted([r for r, d in vistas.items() if d >= lim and d != min(vistas.values())])[:200]
    guardar_json("estado/indice_paginas.json", {"actualizado": hoy(), "total": len(nuevos_h), "vistas": vistas, "hash": nuevos_h,
                                                "nuevas_hoy": nuevas[:100], "borradas_hoy": borradas[:100], "nuevas_7d": nuevas_7d})
    return R("%d paginas: %d nuevas, %d cambiadas, %d borradas desde la ultima vez" % (len(nuevos_h), len(nuevas), len(cambiadas), len(borradas)),
             len(borradas), 0, {"nuevas": len(nuevas), "cambiadas": len(cambiadas)})


@motor("datos_idiomas", "datos", "Compara los idiomas: paginas que no tienen su version en el otro idioma.")
def datos_idiomas(ctx):
    langs = idiomas(ctx)
    if len(langs) < 2:
        return R("negocio de un solo idioma", 0, 0)
    por_url = {p.url: p for p in ctx.sitio.paginas()}
    sin_par, n = [], 0
    for p in ctx.sitio.paginas():
        if p.lang not in langs or not p.palabras > 100:
            continue
        n += 1
        otros = [l for l in langs if l != p.lang]
        if not any(l in p.hreflang for l in otros):
            sin_par.append(p.ruta)
    cnt = Counter(p.lang for p in ctx.sitio.paginas())
    ctx.estado("datos_idiomas", {"paginas_por_idioma": dict(cnt), "sin_version_en_otro_idioma": len(sin_par), "ejemplos": sin_par[:30]})
    return R("%s; %d de %d paginas sin enlace a su version en el otro idioma" % (dict(cnt), len(sin_par), n), len(sin_par), 1 if sin_par else 0)
