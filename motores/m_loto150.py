# -*- coding: utf-8 -*-
"""Ola 150 · motores propios de LotoPulse (loterias). Solo estadistica informativa: nunca prediccion ni garantia, siempre juego responsable y +18."""
import json
import re
from math import comb

from h150 import *  # noqa: F401,F403
from m_ola_cro import _lb  # noqa: F401

PAGINAS = {"us_powerball": ["estadisticas-powerball.html", "powerball-statistics.html"], "us_megamillions": ["estadisticas-mega-millions.html", "mega-millions-statistics.html"],
           "us_millionaire": ["estadisticas-millionaire-for-life.html", "millionaire-for-life-statistics.html"], "es_primitiva": ["estadisticas-primitiva.html", "la-primitiva-statistics.html"],
           "es_bonoloto": ["estadisticas-bonoloto.html", "bonoloto-statistics.html"], "es_euromillones": ["estadisticas-euromillones.html", "euromillions-statistics.html"],
           "es_elgordo": ["estadisticas-el-gordo.html", "el-gordo-statistics.html"], "es_eurodreams": ["estadisticas-eurodreams.html", "eurodreams-statistics.html"],
           "es_lototurf": ["estadisticas-lototurf.html", "lototurf-statistics.html"]}
GRUPOS_BOTE = {"Estrellas", "Número clave", "Número Sueño", "Caballo"}   # parte del premio mayor (el reintegro y el complementario no lo son)
DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
AYUDA = [("https://www.jugarbien.es/", "jugarbien.es"), ("https://www.ncpgambling.org/help-treatment/", "ncpgambling.org")]


def _reglas(ctx):
    out = {}
    for lid in PAGINAS:
        d = leer_json("data/%s.json" % lid, None)
        if d and isinstance(d.get("rules"), dict):
            out[lid] = (d.get("name") or lid, d["rules"])
    return out


def _combinaciones(r):
    n = comb(int(r["main_max"]), int(r["main_count"]))
    if r.get("bonus_max"):
        n *= int(r["bonus_max"])
    for g in r.get("groups", []):
        if g.get("es") in GRUPOS_BOTE:
            n *= comb(int(g["hi"]) - int(g["lo"]) + 1, len(g.get("idx", [1])) or 1)
    return n


def _num(s):
    return int(re.sub(r"[^0-9]", "", s)) if re.sub(r"[^0-9]", "", s) else None


@motor("loto_probabilidades_oficiales", "negocio", "Calcula la probabilidad exacta del premio mayor de cada loteria con las reglas guardadas en los datos y comprueba que cada pagina diga esa cifra; una probabilidad mal escrita es el error que mas dana la confianza.", ventas=True)
def loto_probabilidades_oficiales(ctx):
    reglas = _reglas(ctx)
    filas, mal = [], []
    for lid, (nombre, r) in reglas.items():
        esperado = _combinaciones(r)
        for pag in PAGINAS[lid]:
            p = next((q for q in ctx.sitio.paginas() if q.ruta == pag), None)
            if not p:
                mal.append((nombre, pag, esperado, "la pagina no existe"))
                continue
            txt = limpia(crudo(ctx, p))
            vistas = {_num(m) for m in re.findall(r"1\s?(?:in|en|/)\s?([\d][\d.,]{4,})", txt)}
            vistas.discard(None)
            ok = esperado in vistas
            filas.append((nombre, pag, "{:,}".format(esperado).replace(",", "."), "si" if ok else "NO", len(vistas)))
            if not ok:
                mal.append((nombre, pag, "{:,}".format(esperado).replace(",", "."), "la pagina no dice esta cifra (dice: %s)" % (", ".join(str(x) for x in sorted(vistas)[:4]) or "ninguna")))
    ctx.estado("loto_probabilidades_oficiales", {"loterias": len(reglas), "paginas": len(filas), "no_coinciden": [list(m) for m in mal]})
    prop(ctx, "loto_probabilidades_oficiales", "Probabilidad del premio mayor: datos frente a paginas",
         "La cifra se calcula con la combinatoria de las reglas de `data/*.json` (numeros principales y, si forman parte del premio mayor, bola extra, estrellas, numero clave, numero sueno o caballo).\n\n" +
         tabla(["Loteria", "Pagina", "Probabilidad exacta (1 entre)", "La pagina la dice", "Cifras distintas halladas"], filas, 20) + ("\n\n## No coinciden\n\n" + tabla(["Loteria", "Pagina", "Esperado", "Problema"], mal) if mal else ""))
    return R("%d paginas de %d loterias comprobadas; %d no coinciden" % (len(filas), len(reglas), len(mal)), len(mal), 1 if mal else 0, top=("Corregir la probabilidad en %s" % mal[0][1]) if mal else None)


@motor("loto_ayuda_juego_enlaces", "cumplimiento", "Comprueba que las paginas con numeros enlazan ayuda para el juego problematico y que esos enlaces siguen vivos (si el enlace de ayuda se cae, el aviso de juego responsable pierde su funcion).", fuente="paginas de ayuda")
def loto_ayuda_juego_enlaces(ctx):
    rx = re.compile(r"jugarbien|1-800-gambler|18006973738|900\s?200\s?225|ncpgambling|jugadores anonimos|gamblers anonymous|responsible gambling|juego responsable", re.I)
    paginas = [p for p in ctx.sitio.paginas() if re.search(r"statistics|estadisticas|hoy|combinaciones|aciertos|checker", p.ruta)]
    sin = [p.ruta for p in paginas if not rx.search(crudo(ctx, p))]
    estados = []
    for url, nombre in AYUDA:
        st, _ = get(ctx, url, timeout=15, max_bytes=50_000)
        estados.append((nombre, url, st if st is not None else "sin comprobar"))
    caidos = [e for e in estados if e[2] not in ("sin comprobar", 200, 301, 302, 403)]
    ctx.estado("loto_ayuda_juego_enlaces", {"paginas_con_numeros": len(paginas), "sin_ayuda": sin, "enlaces": [list(e) for e in estados]})
    if sin or caidos:
        prop(ctx, "loto_ayuda_juego_enlaces", "Ayuda para el juego problematico", "Paginas con numeros sin aviso de ayuda: %s\n\n%s" % (", ".join(sin) or "ninguna", tabla(["Servicio", "Enlace", "Respuesta"], estados)))
    return R("%d paginas con numeros, %d sin ayuda; %d enlaces de ayuda caidos" % (len(paginas), len(sin), len(caidos)), len(sin) + len(caidos), 1 if (sin or caidos) else 0, top=("Poner ayuda para el juego problematico en %d paginas" % len(sin)) if sin else None)


URGENCIA = (r"ultimas?\s+horas|ahora\s+o\s+nunca|no\s+te\s+lo\s+pierdas|no\s+dejes\s+pasar|solo\s+hoy|apres[uú]rate|a\s+punto\s+de\s+(?:caer|explotar)|puede\s+ser\s+tu\s+d[ií]a|tu\s+suerte|tu\s+n[uú]mero\s+de\s+la\s+suerte|"
            r"don'?t\s+miss|hurry|act\s+now|limited\s+time|last\s+chance|today\s+only|could\s+be\s+your\s+day|your\s+lucky|feeling\s+lucky|life[- ]changing|cambia\s+tu\s+vida|hazte\s+rico|get\s+rich")


@motor("loto_lenguaje_urgencia", "cumplimiento", "Busca lenguaje de presion o de suerte («ahora o nunca», «tu dia de suerte», «cambia tu vida») en la web y en las colas de redes; en loterias el marketing debe ser sobrio y sin urgencia.", ventas=True)
def loto_lenguaje_urgencia(ctx):
    rx = re.compile(URGENCIA, re.I)
    hall = []
    fuentes = [(p.ruta, p.texto) for p in ctx.sitio.paginas()]
    fuentes += [(f, leer_texto(f)[:300000]) for f in ctx.cfg.get("colas_redes", [])]
    for ruta, txt in fuentes:
        t = txt.lower()
        for m in rx.finditer(t):
            ant = t[max(0, m.start() - 60):m.start()]
            if any(n in ant for n in NEGACION_L):
                continue
            hall.append((ruta, m.group(0), t[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")))
    ctx.estado("loto_lenguaje_urgencia", {"hallazgos": len(hall), "lista": hall[:40]})
    if hall:
        prop(ctx, "loto_lenguaje_urgencia", "Lenguaje de presion o de suerte", "Sustituir por lenguaje informativo («estadistica de los ultimos N sorteos»).\n\n" + tabla(["Archivo", "Frase", "Contexto"], hall, 30))
    return R("%d frases de presion o de suerte sin negar" % len(hall), len(hall), 1 if hall else 0, top=("Retirar lenguaje de presion en %s" % hall[0][0]) if hall else None)


NEGACION_L = ("no ", "nunca", "ni ", "not ", "never", "n't", "evita", "avoid", "cuidado", "mito", "myth", "falso", "beware", "sin ")


@motor("loto_cola_aviso_18", "cumplimiento", "Antes de publicar, comprueba que cada pieza de las colas de redes lleve +18 y la frase de que es estadistica y no prediccion; lista las que no cumplen para que no salgan.", ventas=True)
def loto_cola_aviso_18(ctx):
    textos = []

    def rec(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("texto", "texto_x", "caption", "text") and isinstance(v, str):
                    textos.append((v, o.get("lang") or ""))
                else:
                    rec(v)
        elif isinstance(o, list):
            for x in o:
                rec(x)
    for f in ctx.cfg.get("colas_redes", []):
        d = leer_json(f, None)
        if d is not None:
            rec(d)
    sin18 = [t[:80] for t, _ in textos if not re.search(r"\+\s?18|18\s?\+|mayores de edad|adults only|18 and over", t, re.I)]
    sinpred = [t[:80] for t, _ in textos if not re.search(r"no (?:es|son|una) (?:una )?predicci|not (?:a )?prediction|no predice|does not predict|estad[ií]stica,? no|statistic[s]?,? not", t, re.I)]
    ctx.estado("loto_cola_aviso_18", {"piezas": len(textos), "sin_aviso_18": len(sin18), "sin_frase_no_prediccion": len(sinpred), "ejemplos": (sin18 + sinpred)[:10]})
    if sin18 or sinpred:
        prop(ctx, "loto_cola_aviso_18", "Piezas de redes sin los avisos obligatorios", "Sin +18: %d · sin la frase «estadistica, no prediccion»: %d.\n\n" % (len(sin18), len(sinpred)) + "\n".join("- " + x for x in (sin18 + sinpred)[:12]))
    return R("%d piezas en colas; %d sin +18 y %d sin frase de no-prediccion" % (len(textos), len(sin18), len(sinpred)), len(sin18) + len(sinpred), 1 if (sin18 or sinpred) else 0, top=("Bloquear %d piezas de redes sin aviso +18" % len(sin18)) if sin18 else None)


@motor("loto_falacia_jugador_contenido", "contenido", "Detecta paginas que muestran numeros calientes, frios o atrasados sin explicar que cada sorteo es independiente, y redacta el bloque explicativo; es la aclaracion que mas protege al lector y mas valor da a la web.", ventas=True)
def loto_falacia_jugador_contenido(ctx):
    muestra = re.compile(r"atrasad|overdue|calient|hot number|fr[ií]os|cold number|due number|due\b", re.I)
    explica = re.compile(r"independien|independent|no (?:tiene|tienen) memoria|no memory|falacia|fallacy|cada sorteo", re.I)
    sin = [p.ruta for p in ctx.sitio.paginas() if muestra.search(crudo(ctx, p)) and not explica.search(crudo(ctx, p))]
    ok = sum(1 for p in ctx.sitio.paginas() if muestra.search(crudo(ctx, p)) and explica.search(crudo(ctx, p)))
    ctx.estado("loto_falacia_jugador_contenido", {"con_explicacion": ok, "sin_explicacion": sin})
    bloque_es = "Que significan «calientes», «frios» y «atrasados»: solo cuentan cuantas veces salio cada numero en el pasado. Cada sorteo es independiente: las bolas no recuerdan lo anterior y un numero «atrasado» no tiene mas probabilidad de salir. Es informacion estadistica, no una prediccion."
    bloque_en = "What “hot”, “cold” and “overdue” mean: they only count how often each number came up in the past. Every draw is independent: the balls have no memory and an “overdue” number is no more likely to come up. This is statistical information, not a prediction."
    prop(ctx, "loto_falacia_jugador_contenido", "Explicacion de calientes, frios y atrasados",
         "Paginas que muestran estos conceptos sin explicarlos: %s. Con explicacion: %d.\n\nBloque ES:\n> %s\n\nBloque EN:\n> %s\n\nIdea de contenido propio: pagina «La falacia del jugador explicada con datos de la web» (con enlace a ayuda para el juego problematico)." % (", ".join(sin) or "ninguna", ok, bloque_es, bloque_en))
    return R("%d paginas sin explicar la independencia de sorteos (%d si lo explican)" % (len(sin), ok), len(sin), 1, top=("Anadir la explicacion de independencia de sorteos a %d paginas" % len(sin)) if sin else None)


@motor("loto_cobertura_idiomas_loteria", "datos", "Comprueba que cada loteria con datos tenga pagina en espanol y en ingles y que se enlacen entre si (hreflang): una de las dos versiones sin su pareja pierde el trafico del otro idioma.", ventas=True)
def loto_cobertura_idiomas_loteria(ctx):
    por = {p.ruta: p for p in ctx.sitio.paginas()}
    falta, rot_h = [], []
    for lid, (es, en) in PAGINAS.items():
        if not leer_json("data/%s.json" % lid, None):
            continue
        pe, pn = por.get(es), por.get(en)
        if not pe or not pn:
            falta.append((lid, "falta " + (es if not pe else en)))
            continue
        if not any((v or "").endswith(en) for v in pe.hreflang.values()):
            rot_h.append((lid, es, "no enlaza a su version en ingles con hreflang"))
        if not any((v or "").endswith(es) for v in pn.hreflang.values()):
            rot_h.append((lid, en, "no enlaza a su version en espanol con hreflang"))
    ctx.estado("loto_cobertura_idiomas_loteria", {"loterias": len(PAGINAS), "sin_pareja": falta, "sin_hreflang": rot_h})
    if falta or rot_h:
        prop(ctx, "loto_cobertura_idiomas_loteria", "Paridad de idiomas por loteria", tabla(["Loteria", "Problema"], falta + [(a, "%s: %s" % (b, c)) for a, b, c in rot_h], 30))
    return R("%d loterias; %d sin pareja de idioma y %d sin hreflang" % (len(PAGINAS), len(falta), len(rot_h)), len(falta) + len(rot_h), 1 if (falta or rot_h) else 0)


@motor("loto_calendario_sorteos", "contenido", "Saca de las reglas de los datos los dias de sorteo de cada loteria y arma el calendario semanal de contenido informativo (resumen despues de cada sorteo); sin urgencia ni «bote» como gancho.", ventas=True)
def loto_calendario_sorteos(ctx):
    reglas = _reglas(ctx)
    sem = defaultdict(list)
    for lid, (nombre, r) in reglas.items():
        dias = r.get("draw_days") if r.get("draw_days") else r.get("days")
        if not dias:
            dias = [0, 1, 2, 3, 4, 5] if lid == "es_bonoloto" else []
        for d in dias:
            sem[int(d)].append(nombre)
    filas = [(DIAS[d], ", ".join(sorted(sem.get(d, []))) or "—", "resumen informativo del dia con los ultimos 20 sorteos y el aviso +18" if sem.get(d) else "contenido evergreen (explicacion de probabilidades, glosario)") for d in range(7)]
    ctx.estado("loto_calendario_sorteos", {"semana": {DIAS[d]: sem.get(d, []) for d in range(7)}})
    prop(ctx, "loto_calendario_sorteos", "Calendario semanal de contenido por sorteos", "Dias tomados de las reglas de `data/*.json` (0 = lunes). Cada pieza: estadistica, no prediccion, +18 y enlace a ayuda para el juego problematico.\n\n" + tabla(["Dia", "Sorteos", "Pieza informativa"], filas))
    return R("calendario semanal con %d loterias" % len(reglas), len(reglas), 1)


@motor("loto_comprobador_cobertura", "contenido", "Revisa que el comprobador de boletos cubra todas las loterias con datos (la busqueda «comprobar boleto de X» es una de las de mas intencion) y lista las que faltan con el esquema de pagina.", ventas=True)
def loto_comprobador_cobertura(ctx):
    pags = [p for p in ctx.sitio.paginas() if re.search(r"checker|comprobar|aciertos", p.ruta)]
    txt = " ".join(crudo(ctx, p).lower() for p in pags)
    nombres = {"us_powerball": "powerball", "us_megamillions": "mega millions", "us_millionaire": "millionaire for life", "es_primitiva": "primitiva", "es_bonoloto": "bonoloto",
               "es_euromillones": "euromillones|euromillions", "es_elgordo": "gordo", "es_eurodreams": "eurodreams", "es_lototurf": "lototurf"}
    sin = [lid for lid, rx in nombres.items() if leer_json("data/%s.json" % lid, None) and not re.search(rx, txt)]
    ctx.estado("loto_comprobador_cobertura", {"paginas_comprobador": [p.ruta for p in pags], "loterias_sin_comprobador": sin})
    if sin:
        prop(ctx, "loto_comprobador_cobertura", "Loterias sin comprobador de boleto",
             "Paginas de comprobador actuales: %s.\n\nFaltan: %s.\n\nEsquema por loteria: titulo «Comprobar boleto de X: resultados oficiales de hoy», formulario de numeros, resultado del ultimo sorteo desde `data/`, tabla de categorias de premio de las reglas, enlace a la fuente oficial, aviso +18 y ayuda para el juego problematico. El comprobador compara numeros: no predice ni recomienda jugar." % (", ".join(p.ruta for p in pags) or "ninguna", ", ".join(sin)))
    return R("%d loterias sin comprobador propio" % len(sin), len(sin), 1 if sin else 0, top=("Crear comprobador para: %s" % ", ".join(sin[:3])) if sin else None)


CALC = r"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Probabilidad real de cada loteria | LotoPulse</title><meta name="robots" content="noindex">
<style>:root{--bg:#f5f7f5;--panel:#fff;--text:#13201a;--muted:#4a5a50;--green:#177a43;--line:#e1e7e2}@media(prefers-color-scheme:dark){:root{--bg:#0c1410;--panel:#14201a;--text:#e7f0e9;--muted:#b3c4b8;--green:#58d68d;--line:#243529}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 system-ui,sans-serif}main{width:100%;padding:24px clamp(16px,4vw,64px)}.c{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;margin:14px 0}
select,input{padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--text)}.r{font-size:1.2rem;font-weight:700}a{color:var(--green)}</style></head><body><main>
<img src="{LOGO}" alt="LotoPulse" width="40" height="40"><h1 id="t">Probabilidad real de cada loteria</h1>
<p id="d">Herramienta informativa: muestra cuantas combinaciones hay y cual es la probabilidad del premio mayor. No predice resultados ni recomienda jugar. Solo mayores de 18 anos.</p>
<div class="c"><label>Loteria <select id="g"></select></label>
<p>Combinaciones: <span class="r" id="n"></span></p><p>Probabilidad del premio mayor en un boleto: <span class="r" id="p"></span></p>
<label>Boletos por semana <input type="number" id="b" min="1" max="1000" value="2"></label> <label>Anos <input type="number" id="y" min="1" max="100" value="30"></label>
<p id="o"></p></div>
<p><small id="av">Cada sorteo es independiente. Si el juego deja de ser un entretenimiento, pide ayuda: <a href="https://www.jugarbien.es/">jugarbien.es</a> (Espana) · 1-800-GAMBLER (EE. UU.).</small></p>
<script>
var G=[["Powerball",69,5,26,52],["Mega Millions",70,5,24,52],["Millionaire for Life",58,5,5,365],["La Primitiva",49,6,1,52],["Euromillones",50,5,66,52],["El Gordo de la Primitiva",54,5,10,52],["EuroDreams",40,6,5,52]];
function C(n,k){var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r);}
var s=document.getElementById('g');G.forEach(function(g,i){var o=document.createElement('option');o.value=i;o.textContent=g[0];s.appendChild(o);});
function f(x){return x.toLocaleString('es-ES');}
function calc(){var g=G[+s.value],n=C(g[1],g[2])*g[3];document.getElementById('n').textContent=f(n);document.getElementById('p').textContent='1 / '+f(n);
var t=Math.max(1,+document.getElementById('b').value)*Math.max(1,+document.getElementById('y').value)*52,pr=1-Math.pow(1-1/n,t);
document.getElementById('o').textContent='Con '+f(t)+' boletos en total la probabilidad acumulada de acertar el premio mayor al menos una vez sigue siendo '+(pr*100).toFixed(6)+' %. Cada boleto tiene la misma probabilidad.';}
['g','b','y'].forEach(function(i){document.getElementById(i).oninput=calc;});calc();
</script></main></body></html>
"""


@motor("loto_calculadora_probabilidad", "captacion", "Genera la calculadora gratuita de probabilidad real de cada loteria (combinaciones, probabilidad del premio mayor y probabilidad acumulada tras anos de juego): una herramienta educativa que blogs de matematicas y medios enlazan; propuesta.", ventas=True, freq="semanal")
def loto_calculadora_probabilidad(ctx):
    h = CALC.replace("{LOGO}", esc(ctx.cfg.get("logo_url", "")))
    clave = hash_obj(h)
    if ha_cambiado(ctx, "loto_calculadora_probabilidad", clave):
        escribir_texto("propuestas/widgets/calculadora-probabilidad.html", h)
    ctx.estado("loto_calculadora_probabilidad", {"clave": clave, "archivo": "propuestas/widgets/calculadora-probabilidad.html"})
    prop(ctx, "loto_calculadora_probabilidad", "Calculadora de probabilidad real", "Archivo listo: `propuestas/widgets/calculadora-probabilidad.html` (ancho completo, claro y oscuro, sin cookies ni envio de datos, con +18 y ayuda para el juego problematico). Antes de publicarla: contrastar las combinaciones con `loto_probabilidades_oficiales`, anadir version en ingles y quitar `noindex`. Su fin es educativo: muestra lo poco probable que es ganar, sin prometer nada.")
    return R("calculadora educativa de probabilidad preparada (propuesta)", 1, 1, {"clave": clave}, top="Revisar y publicar la calculadora educativa de probabilidad real")


@motor("idiomas_nuevos", "contenido", "Propone el siguiente idioma a anadir segun los paises donde se juega cada loteria que la web ya cubre (p. ej. EuroMillions se juega en 9 paises); aviso previo de revisar las normas de publicidad de juego de cada pais.", ventas=True, freq="semanal")
def idiomas_nuevos(ctx):
    cand = ctx.cfg.get("idiomas_candidatos", [])
    top = sorted(cand, key=lambda c: -len(c["paises"]))
    n = len([p for p in indexables(ctx) if p.lang == _lb(ctx)])
    ctx.estado("idiomas_nuevos", {"candidatos": [{"idioma": c["idioma"], "puntos": len(c["paises"]), "paises": c["paises"]} for c in top], "paginas_en_idioma_base": n})
    if top:
        c = top[0]
        prop(ctx, "idiomas_nuevos", "Siguiente idioma propuesto: %s" % c["nombre"],
             "Puntos = paises donde se juega una loteria que la web ya cubre y se habla ese idioma.\n\n" + tabla(["Idioma", "Puntos", "Paises"], [(x["nombre"], len(x["paises"]), ", ".join(x["paises"])) for x in top]) +
             "\n\nPlan para empezar con **%s**: la pagina de EuroMillions y la de probabilidades, con revision humana y las mismas fuentes oficiales. Antes de publicar: revisar la normativa de publicidad de juego del pais (cada pais tiene la suya) y mantener +18, no-prediccion y ayuda para el juego problematico en su idioma." % c["nombre"])
    return R("idioma siguiente propuesto: %s (%d paises)" % (top[0]["nombre"], len(top[0]["paises"])) if top else "sin candidatos", len(top), 1 if top else 0)
