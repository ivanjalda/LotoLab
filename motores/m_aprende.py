# -*- coding: utf-8 -*-
"""Capa de autoaprendizaje (aprendizaje + evolucion) e informe diario al director. Solo propone: nunca borra motores."""
import json
import math
import os

from base import *
import nucleo

BANCO_IDEAS = [
    {"id": "seo_titulos_arreglo", "rol": "seo", "ventas": True, "desc": "Reescribe y aplica titulos demasiado largos o cortos pasando la puerta de calidad."},
    {"id": "seo_migas_schema", "rol": "seo", "ventas": True, "desc": "Anade datos estructurados de migas de pan (BreadcrumbList) a las secciones con carpetas."},
    {"id": "seo_paginas_pais_ciudad", "rol": "seo", "ventas": True, "desc": "Crea paginas de aterrizaje nuevas para huecos de busqueda con datos propios de la web."},
    {"id": "cro_prueba_ab_real", "rol": "conversion", "ventas": True, "desc": "Reparte variantes de titular y mide cual consigue mas altas con la analitica propia."},
    {"id": "cro_popup_salida", "rol": "conversion", "ventas": True, "desc": "Propone un aviso de salida que ofrece el iman de captacion mas relevante a cada pagina."},
    {"id": "soc_mejor_hora", "rol": "social", "ventas": True, "desc": "Aprende el mejor dia y hora de publicacion con los datos de viralidad y ajusta el calendario."},
    {"id": "soc_reciclaje_contenido", "rol": "social", "ventas": True, "desc": "Reutiliza las piezas que mejor funcionaron cada 60 dias con un gancho nuevo."},
    {"id": "soc_videos_cortos_guion_largo", "rol": "social", "ventas": True, "desc": "Convierte las guias mas leidas en guiones de video de 3-5 minutos."},
    {"id": "mail_segmentos", "rol": "email", "ventas": True, "desc": "Propone segmentos de Brevo segun idioma, tema de interes y actividad."},
    {"id": "mail_pruebas_asunto", "rol": "email", "ventas": True, "desc": "Compara asuntos de correo y recomienda el que mas abre."},
    {"id": "captacion_directorios", "rol": "captacion", "ventas": True, "desc": "Lista de directorios gratuitos del sector con el estado de alta de cada uno."},
    {"id": "captacion_colaboradores", "rol": "captacion", "ventas": True, "desc": "Busca cuentas y blogs pequenos del sector para proponer colaboraciones."},
    {"id": "com_respuestas_resenas", "rol": "comunidad", "ventas": True, "desc": "Redacta respuestas a resenas recibidas para aprobar."},
    {"id": "datos_embudo_real", "rol": "datos", "ventas": True, "desc": "Calcula el embudo visita-alta-premium cuando la analitica propia tenga datos."},
    {"id": "datos_competencia_precios", "rol": "datos", "ventas": True, "desc": "Compara la estructura de planes con los competidores publicos."},
    {"id": "calidad_velocidad_real", "rol": "calidad", "ventas": False, "desc": "Mide la velocidad real con PageSpeed (API gratuita) de las 10 paginas clave."},
    {"id": "calidad_contraste", "rol": "calidad", "ventas": False, "desc": "Comprueba el contraste de colores de texto y fondo en las paginas clave."},
    {"id": "cumplimiento_cambios_normativa", "rol": "cumplimiento", "ventas": False, "desc": "Vigila cambios en las normas oficiales que afectan al negocio."},
    {"id": "idiomas_nuevos", "rol": "contenido", "ventas": True, "desc": "Propone el siguiente idioma a anadir segun demanda de busquedas."},
    {"id": "contenido_actualizacion", "rol": "contenido", "ventas": True, "desc": "Reescribe las paginas mas antiguas con datos de este mes."},
]

ROLES_DEF = {"seo": "SEO y visibilidad", "contenido": "Contenido y producto", "conversion": "Conversion y ventas", "captacion": "Captacion y alianzas",
             "social": "Redes sociales", "email": "Correo y retencion", "calidad": "Calidad tecnica", "datos": "Datos y fiabilidad",
             "cumplimiento": "Cumplimiento y legal", "comunidad": "Atencion y comunidad", "aprendizaje": "Aprendizaje y evolucion", "negocio": "Especialidad del negocio"}


def _hist(mid, n=30):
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


def _ingesta(ctx):
    """Adaptadores: guarda el resultado diario de motores antiguos (p.ej. data/motores.json) como historial propio."""
    n = 0
    for ad in ctx.cfg.get("adaptadores", []):
        d = leer_json(ad["archivo"], None)
        if d is None:
            continue
        lista = d
        for k in ad["lista"].split("."):
            lista = lista.get(k, []) if isinstance(lista, dict) else []
        for m in lista if isinstance(lista, list) else []:
            mid = ad.get("prefijo", "") + str(m.get(ad["id"]))
            ruta = os.path.join(RAIZ, "estado", "historial", mid + ".jsonl")
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            previas = open(ruta, encoding="utf-8").read().splitlines() if os.path.exists(ruta) else []
            ok = bool(m.get(ad.get("ok", "ok"), True))
            e = {"f": hoy(), "ok": True, "s": 0, "h": 0 if ok else 1, "a": 0, "ap": 0,
                 "x": hash_obj([m.get(ad.get("valor", "valor")), m.get(ad.get("detalle", "detalle"))])}
            if previas and json.loads(previas[-1]).get("f") == hoy():
                previas[-1] = json.dumps(e)
            else:
                previas.append(json.dumps(e))
            with open(ruta, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(previas[-60:]) + "\n")
            n += 1
            ctx.ingeridos = getattr(ctx, "ingeridos", {})
            ctx.ingeridos[mid] = {"rol": ad.get("rol", "datos"), "ventas": False, "origen": ad["archivo"]}
    return n


def puntuar(h):
    n = len(h)
    if n == 0:
        return None
    fiab = sum(1 for e in h if e.get("ok")) / n
    prod = sum(1 for e in h if (e.get("h", 0) + e.get("a", 0) + e.get("ap", 0)) > 0) / n
    nov = (sum(1 for a, b in zip(h, h[1:]) if a.get("x") != b.get("x")) / (n - 1)) if n > 1 else 0.5
    imp = min(1.0, (sum(e.get("ap", 0) * 2 + e.get("a", 0) + e.get("h", 0) * 0.3 for e in h) / n) / 8.0)
    score = round(100 * (0.30 * fiab + 0.25 * prod + 0.20 * nov + 0.25 * imp), 1)
    conf = "alta" if n >= 30 else ("media" if n >= 10 else "baja")
    return {"runs": n, "score": score, "fiabilidad": round(fiab, 2), "productividad": round(prod, 2), "novedad": round(nov, 2), "impacto": round(imp, 2), "confianza": conf,
            "seg_medio": round(sum(e.get("s", 0) for e in h) / n, 1)}


@motor("aprendizaje", "aprendizaje", "Puntua la utilidad de cada motor en sus ultimas 30 ejecuciones (fiabilidad, productividad, novedad, impacto) y ordena el ranking.")
def aprendizaje(ctx):
    ing = _ingesta(ctx)
    ids = list(getattr(ctx, "activos", []))
    for mid in getattr(ctx, "ingeridos", {}):
        ids.append(mid)
    filas = []
    for mid in ids:
        if mid in ("aprendizaje", "evolucion", "informe_director"):
            continue
        s = puntuar(_hist(mid))
        if not s:
            continue
        meta = REGISTRO.get(mid) or getattr(ctx, "ingeridos", {}).get(mid, {})
        filas.append(dict(id=mid, rol=meta.get("rol", "?"), ventas=bool(meta.get("ventas")), **s))
    filas.sort(key=lambda x: (x["score"], x["id"]))
    k = max(1, math.ceil(len(filas) * 0.10)) if filas else 0
    peor = [f["id"] for f in filas[:k]]
    mejor = [f["id"] for f in filas[-k:]][::-1] if filas else []
    por_rol = {}
    for f in filas:
        por_rol.setdefault(f["rol"], []).append(f["score"])
    media_rol = {r: round(sum(v) / len(v), 1) for r, v in por_rol.items()}
    ej = ((leer_json("estado/datos_ejecuciones.json", {}) or {}).get("resultado") or {}).get("flujos", {})
    ej = {k: v for k, v in ej.items() if "fiabilidad" in v}
    flujos = sorted([{"flujo": k_, "fiabilidad": v["fiabilidad"], "seg_medio": v["seg_medio"], "racha_fallos": v["racha_fallos"]} for k_, v in ej.items()], key=lambda x: x["fiabilidad"])
    conf = "baja" if not filas or max(f["runs"] for f in filas) < 10 else ("media" if max(f["runs"] for f in filas) < 30 else "alta")
    out = {"fecha": hoy(), "motores_puntuados": len(filas), "adaptados_de_motores_antiguos": ing, "confianza_global": conf, "peor_10pct": peor, "mejor_10pct": mejor,
           "media_por_rol": media_rol, "ranking": filas, "flujos_existentes": flujos,
           "metodo": "score = 100*(0.30 fiabilidad + 0.25 productividad + 0.20 novedad + 0.25 impacto) sobre las ultimas 30 ejecuciones; con menos de 10 ejecuciones la confianza es baja y no se debe decidir nada."}
    ctx.estado("aprendizaje", out)
    lin = ["Ranking de utilidad de los motores (ultimas 30 ejecuciones). Confianza global: **%s**.\n" % conf, "| Motor | Rol | Puntos | Ejec. | Fiab. | Product. | Novedad | Impacto |", "|---|---|---|---|---|---|---|---|"]
    for f in (filas[::-1][:10] + [None] + filas[:k]):
        if f is None:
            lin.append("| ... | | | | | | | |")
        else:
            lin.append("| %s | %s | %s | %d | %s | %s | %s | %s |" % (f["id"], f["rol"], f["score"], f["runs"], f["fiabilidad"], f["productividad"], f["novedad"], f["impacto"]))
    ctx.propuesta("aprendizaje", "Aprendizaje: utilidad de cada motor", "\n".join(lin), "informe")
    return R("%d motores puntuados (confianza %s); peores: %s" % (len(filas), conf, ", ".join(peor[:5])), len(peor), 1, {"peor": peor})


@motor("evolucion", "aprendizaje", "Propone sustituir el 10% de motores menos utiles y crear motores nuevos para los huecos detectados. Solo propone; no borra nada.")
def evolucion(ctx):
    ap = (leer_json("estado/aprendizaje.json", {}) or {}).get("resultado") or {}
    ranking = {f["id"]: f for f in ap.get("ranking", [])}
    peores = ap.get("peor_10pct", [])
    activos = set(getattr(ctx, "activos", []))
    banco = [b for b in BANCO_IDEAS if b["id"] not in activos and b["id"] not in REGISTRO]
    usados = set()
    reemplazos = []
    for mid in peores:
        f = ranking.get(mid, {})
        if f.get("fiabilidad", 1) < 0.7:
            accion, motivo = "arreglar", "falla en el %d%% de las ejecuciones" % round((1 - f["fiabilidad"]) * 100)
        elif f.get("productividad", 1) < 0.2 and f.get("novedad", 1) < 0.3:
            accion, motivo = "sustituir o bajar a semanal", "casi nunca encuentra ni propone nada nuevo (productividad %s, novedad %s)" % (f.get("productividad"), f.get("novedad"))
        else:
            accion, motivo = "ajustar", "utilidad baja frente al resto (%s puntos)" % f.get("score")
        cand = next((b for b in banco if b["rol"] == (f.get("rol") or "") and b["id"] not in usados), None) or next((b for b in banco if b["id"] not in usados), None)
        if cand:
            usados.add(cand["id"])
        reemplazos.append({"motor": mid, "puntos": f.get("score"), "ejecuciones": f.get("runs"), "accion": accion, "motivo": motivo,
                           "propuesta_reemplazo": cand})
    # huecos: roles con pocos motores o sin motores de ventas, y hallazgos que nadie corrige
    por_rol = {}
    for mid in activos:
        m = REGISTRO.get(mid)
        if m:
            por_rol.setdefault(m["rol"], []).append(m)
    nuevos = []
    for rol, ms in sorted(por_rol.items()):
        if rol in ("aprendizaje",):
            continue
        v = sum(1 for m in ms if m["ventas"])
        if len(ms) < 3:
            c = next((b for b in banco if b["rol"] == rol and b["id"] not in usados), None)
            nuevos.append({"hueco": "el rol «%s» tiene solo %d motores" % (rol, len(ms)), "propuesta": c})
            if c:
                usados.add(c["id"])
    persistentes = []
    for mid in activos:
        m = REGISTRO.get(mid)
        h = _hist(mid)
        if m and not m["aplica"] and not m["ventas"] and len(h) >= 5 and sum(1 for e in h if e.get("h", 0) > 0) / len(h) >= 0.8:
            persistentes.append(mid)
    for mid in persistentes[:6]:
        nuevos.append({"hueco": "«%s» encuentra problemas casi todos los dias y nadie los corrige" % mid,
                       "propuesta": {"id": mid + "_arreglo", "rol": REGISTRO[mid]["rol"], "ventas": False, "desc": "Aplica automaticamente la correccion segura del hallazgo de %s y pasa la puerta de calidad." % mid}})
    for b in [b for b in banco if b["id"] not in usados and b["ventas"]][:4]:
        nuevos.append({"hueco": "idea con impacto en ventas aun sin cubrir", "propuesta": b})
    refinado = None
    if ctx.ia_disponible() and (reemplazos or nuevos):
        txt, prov = ctx.ia("Para cada propuesta (sustituciones y motores nuevos) di en una linea: fuente de datos gratuita, metrica de exito y riesgo. Propuestas: %s" % json.dumps({"reemplazos": reemplazos[:8], "nuevos": nuevos[:8]}, ensure_ascii=False), 1200)
        refinado = (txt, prov) if txt else None
    out = {"fecha": hoy(), "confianza": ap.get("confianza_global", "baja"), "reemplazos": reemplazos, "nuevos": nuevos,
           "nota": "Solo propuestas. Ningun motor se borra ni se cambia solo; Claude y el dueno deciden."}
    ctx.estado("evolucion", out)
    cuerpo = ["Confianza de los datos: **%s**%s\n" % (out["confianza"], " (aun hay pocas ejecuciones: no tomar decisiones definitivas)" if out["confianza"] == "baja" else "")]
    cuerpo.append("## Candidatos a sustituir (10%% con menos utilidad)\n")
    for r in reemplazos:
        cand = r["propuesta_reemplazo"]
        cuerpo.append("- **%s** (%s pts, %s ejec.): %s → %s. %s" % (r["motor"], r["puntos"], r["ejecuciones"], r["motivo"], r["accion"],
                      ("Reemplazo sugerido: `%s` — %s" % (cand["id"], cand["desc"])) if cand else ""))
    cuerpo.append("\n## Motores nuevos para huecos\n")
    for n in nuevos:
        c = n["propuesta"]
        cuerpo.append("- %s → %s" % (n["hueco"], ("`%s` (%s): %s" % (c["id"], c["rol"], c["desc"])) if c else "definir motor nuevo"))
    if refinado:
        cuerpo.append("\n## Detalle sugerido por IA (%s; revisar)\n\n%s" % (refinado[1], refinado[0]))
    ctx.propuesta("evolucion", "Evolucion: sustituciones y motores nuevos", "\n".join(cuerpo), "propuesta")
    return R("%d sustituciones y %d motores nuevos propuestos (confianza %s)" % (len(reemplazos), len(nuevos), out["confianza"]), len(reemplazos), len(nuevos) + len(reemplazos),
             top="Revisar la propuesta de evolucion de motores (confianza %s)" % out["confianza"])


def necesidades_dueno(ctx):
    n = list(ctx.cfg.get("necesita_dueno", []))
    if not any(os.environ.get(k) for k in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "CLOUDFLARE_API_TOKEN")):
        n.append("Anadir al menos una clave de IA gratuita como secreto del repositorio (GEMINI_API_KEY, GROQ_API_KEY u OPENROUTER_API_KEY): hasta entonces los borradores usan plantillas propias.")
    if "calidad_velocidad_real" in getattr(ctx, "activos", []) and not os.environ.get("PSI_API_KEY"):
        n.append("Crear una clave gratuita de PageSpeed (Google Cloud, API «PageSpeed Insights») y guardarla como secreto PSI_API_KEY: sin ella Google rechaza las mediciones de velocidad (error 429).")
    if ctx.cfg.get("correo_marca") and not ctx.cfg.get("correo_confirmado"):
        n.append("Confirmar que el correo de la marca (%s) existe y reenvia al correo principal, para retirar el correo personal de la web." % ctx.cfg["correo_marca"])
    return n


@motor("informe_director", "aprendizaje", "Escribe INFORME_AL_DIRECTOR.md: ventas y clientes nuevos, 5 acciones, cambios aplicados y lo que necesita el dueno.")
def informe_director(ctx):
    res = getattr(ctx, "resultados", {})
    kpi = ((leer_json("estado/datos_kpi.json", {}) or {}).get("resultado") or {})
    l = []
    l.append("# Informe diario al Director — %s" % ctx.marca)
    l.append("\n**Fecha:** %s · **De:** equipo %s · **Para:** ALTAIR (Direccion de Producto, Contenido y Portafolio) → SIRIUS (CEO) → dueno" % (hoy(), ctx.equipo))
    cn = conteo_motores(ctx.cfg, getattr(ctx, "activos", []))
    l.append("**Motores:** %d reales (%d existentes + %d de la ola 80 + %d de la ola 150; %d de los nuevos son de ventas) · detalle en `MOTORES.md`\n" % (cn["total"], cn["existentes"], cn["ola80"], cn["ola150"], cn["ventas_nuevos"]))
    l.append("## 1. Ventas y clientes nuevos")
    hoyk, cam = kpi.get("hoy", {}), kpi.get("cambio_vs_ultimo", {})
    if hoyk:
        for k, v in hoyk.items():
            c = cam.get(k)
            l.append("- %s: **%s**%s" % (k.replace("_", " "), v if v is not None else "sin dato todavia", (" (%+g vs ayer)" % c) if c else ""))
    else:
        l.append("- Sin cifras de ventas conectadas todavia.")
    for a in ctx.cfg.get("ventas_nota", []):
        l.append("- " + a)
    # acciones: primero las de ventas
    cand = []
    for mid, r in res.items():
        t = r.get("top")
        if t:
            cand.append((0 if REGISTRO.get(mid, {}).get("ventas") else 1, mid, t))
    cand.sort()
    l.append("\n## 2. Cinco acciones principales para ALTAIR")
    for i, (_, mid, t) in enumerate(cand[:5], 1):
        l.append("%d. %s _(motor %s)_" % (i, t, mid))
    if not cand:
        l.append("1. Sin acciones nuevas hoy; revisar las propuestas pendientes en `propuestas/`.")
    ap = {m: r.get("aplicados", 0) for m, r in res.items() if r.get("aplicados")}
    l.append("\n## 3. Aplicado hoy en la web (solo cambios seguros que pasaron la puerta de calidad)")
    pc = leer_json("estado/puerta_calidad.json", {}) or {}
    l.append("- Archivos cambiados: **%d**; revertidos por la puerta de calidad: **%d**" % (pc.get("cambios_aceptados", 0), len(pc.get("rechazados", []))))
    for m, n in sorted(ap.items()):
        l.append("  - %s: %d" % (m, n))
    l.append("- Precios, pagos, Stripe, descuentos, correos a clientes y publicaciones en redes: **no se tocan**; solo propuestas.")
    try:
        props = sorted(os.listdir(os.path.join(RAIZ, "propuestas")))
    except OSError:
        props = []
    l.append("\n## 4. Propuestas y borradores pendientes de revision (%d)" % len(props))
    l.append("Estan en `propuestas/`: " + ", ".join(p.replace(".md", "") for p in props[:25]) + (" ..." if len(props) > 25 else ""))
    l.append("Todo lo que redacte una IA de respaldo lo revisa Claude antes de publicarse.")
    l.append("\n## 5. Necesita al dueno")
    nd = necesidades_dueno(ctx)
    for x in nd or ["Nada urgente hoy."]:
        l.append("- " + x)
    fall = [m for m, r in res.items() if not r.get("ok")]
    l.append("\n## 6. Salud de los motores")
    l.append("- Ejecutados hoy: **%d**, con fallo: **%d**%s" % (len(res), len(fall), (" (" + ", ".join(fall[:6]) + ")") if fall else ""))
    l.append("- Tiempo total: %.0f s · IA usada: %s" % (nucleo.ahora().timestamp() - getattr(ctx, "t_inicio", nucleo.ahora().timestamp()), ctx.ia_usada or "ninguna (plantillas propias)"))
    ap_ = (leer_json("estado/aprendizaje.json", {}) or {}).get("resultado") or {}
    if ap_:
        l.append("- Aprendizaje: %d motores puntuados, confianza %s; menos utiles: %s" % (ap_.get("motores_puntuados", 0), ap_.get("confianza_global"), ", ".join(ap_.get("peor_10pct", [])[:6])))
    l.append("\n— %s, equipo de %s · reporta a ALTAIR" % (ctx.equipo, ctx.marca))
    escribir_texto("INFORME_AL_DIRECTOR.md", "\n".join(l) + "\n")
    return R("informe diario escrito (%d acciones, %d necesidades del dueno)" % (min(5, len(cand)), len(nd)), 0, 1)


# ------------------------------------------------------------------ MOTORES.md
def _ingest_lista(cfg):
    ingest = []
    for ad in cfg.get("adaptadores", []):
        d = leer_json(ad["archivo"], None) or {}
        lista = d
        for k in ad["lista"].split("."):
            lista = lista.get(k, []) if isinstance(lista, dict) else []
        for m in lista if isinstance(lista, list) else []:
            ingest.append((ad.get("prefijo", "") + str(m.get(ad["id"])), m.get(ad.get("nombre", "nombre")) or m.get(ad["id"]), m.get("area", ad.get("rol", "")), m.get("ok", True)))
    return ingest


def conteo_motores(cfg, ids):
    """Cuenta los motores reales: existentes (scripts + adaptados) + nuevos (ola 80 y ola 150)."""
    exist = len(cfg.get("existentes", [])) + len(_ingest_lista(cfg))
    o150 = set(cfg.get("ola150", []))
    n150 = sum(1 for i in ids if i in o150)
    n80 = len(ids) - n150
    ventas = sum(1 for i in ids if i in REGISTRO and REGISTRO[i]["ventas"])
    return {"total": exist + len(ids), "existentes": exist, "ola80": n80, "ola150": n150, "ventas_nuevos": ventas, "ventas_ola150": sum(1 for i in ids if i in o150 and i in REGISTRO and REGISTRO[i]["ventas"])}


def escribir_motores_md(ctx, ids):
    cfg = ctx.cfg
    exist = cfg.get("existentes", [])
    ingest = _ingest_lista(cfg)
    o150 = set(cfg.get("ola150", []))
    nuevos = [i for i in ids if i not in o150] + [i for i in ids if i in o150]
    cn = conteo_motores(cfg, ids)
    ventas = sum(1 for i in nuevos if REGISTRO[i]["ventas"])
    total = len(exist) + len(ingest) + len(nuevos)
    L = ["# Motores de %s — equipo %s" % (cfg["marca"], cfg.get("equipo", "")), "",
         "Informa cada dia a **ALTAIR** (Direccion de Producto, Contenido y Portafolio) con `INFORME_AL_DIRECTOR.md`. Todo queda dentro de este negocio.", "",
         "**Resumen:** %d motores reales = %d que ya existian + %d de la ola 80 + %d de la ola 150 (de los %d nuevos, %d impulsan ventas o captacion de clientes, %d%%; de la ola 150: %d)." % (
             total, len(exist) + len(ingest), cn["ola80"], cn["ola150"], len(nuevos), ventas, round(100 * ventas / max(1, len(nuevos))), cn["ventas_ola150"])]
    L += ["", "Todos los motores nuevos corren en una sola vuelta diaria (`motores/ejecutar.py`, flujo `motores80.yml`), en paralelo y con tope de tiempo. Los que usan IA gratuita (Gemini, Groq, OpenRouter, Cloudflare) se reparten por dias de la semana y, sin claves, usan plantillas propias con datos reales de la web. Los cambios en la web solo son aditivos y pasan una puerta de calidad que revierte lo que falle; precios, pagos, correos a clientes y publicaciones en redes solo son propuestas.", "",
          "## Equipo", "", "| Rol | Responsable | Que hace |", "|---|---|---|"]
    for rid, desc in ROLES_DEF.items():
        r = (cfg.get("roles") or {}).get(rid)
        if r and any(REGISTRO[i]["rol"] == rid for i in nuevos):
            L.append("| %s | **%s** (%s) | %s |" % (rid, r["nombre"], r["cargo"], desc))
    L += ["", "## Motores nuevos (%d: ola 80 + ola 150)" % len(nuevos), "", "| # | Motor | Ola | Rol | Que hace | Datos | Frecuencia | Ventas | Cambia la web | Estado |", "|---|---|---|---|---|---|---|---|---|---|"]
    for n, i in enumerate(nuevos, 1):
        m = REGISTRO[i]
        h = _hist(i)
        est = "operativo" if h and h[-1].get("ok") else ("con fallo" if h else "nuevo")
        r = (cfg.get("roles") or {}).get(m["rol"], {"nombre": m["rol"]})
        L.append("| %d | `%s` | %s | %s | %s | %s | %s | %s | %s | %s |" % (n, i, "150" if i in o150 else "80", r["nombre"], m["desc"], m["fuente"] + (" + IA gratuita" if m["ia"] else ""),
                 "diario" if m["freq"] == "diario" else "semanal", "si" if m["ventas"] else "", "si (aditivo)" if m["aplica"] else "no (propuesta/estado)", est))
    L += ["", "## Motores que ya existian (%d)" % (len(exist) + len(ingest)), "", "| # | Motor | Archivo | Estado |", "|---|---|---|---|"]
    k = 0
    for e in exist:
        k += 1
        L.append("| %d | %s | `%s` | %s |" % (k, e["nombre"], e["archivo"], e.get("estado", "operativo")))
    for mid, nom, area, ok in ingest:
        k += 1
        L.append("| %d | %s (%s) | `%s` | %s |" % (k, nom, area, "scripts/motores_lib", "operativo" if ok else "avisa de un hallazgo"))
    L += ["", "## Autoaprendizaje", "", "`aprendizaje` puntua cada motor con sus ultimas 30 ejecuciones y `evolucion` propone sustituir el 10% menos util y crear motores para los huecos. Resultados en `estado/aprendizaje.json`, `estado/evolucion.json` y `propuestas/`. Nunca borra nada solo.", ""]
    escribir_texto("MOTORES.md", "\n".join(L))
    print("MOTORES.md escrito: %d motores (%d existentes + %d nuevos, %d de ventas)" % (total, len(exist) + len(ingest), len(nuevos), ventas))
