# -*- coding: utf-8 -*-
"""Vigia de horarios de LotoPulse (solo libreria estandar).

GitHub a veces se salta las ejecuciones programadas: el 09/12/2026 los resultados
solo se actualizaron una vez (12:47 UTC) en vez de cuatro, la «Mejora diaria» (pagina
«Numeros de hoy») no corrio y los «Motores» nunca han corrido por horario.

Este vigia mira cuando corrio por ultima vez cada tarea con horario y, si lleva mas
horas de las que le tocan, la lanza una vez. No guarda estado: la ejecucion lanzada
aparece al momento como la ultima, asi que la siguiente pasada del vigia ya no la
vuelve a lanzar. No toca datos, precios ni pagos.

Uso: python scripts/vigia_horarios.py           (en GitHub Actions, lanza lo atrasado)
     python scripts/vigia_horarios.py --seco    (solo informa, no lanza nada)
Necesita GITHUB_TOKEN y GITHUB_REPOSITORY (los pone GitHub Actions)."""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

# archivo del flujo -> horas maximas sin ejecutarse (su horario + margen)
MAX_HORAS = {
    "loteria.yml": 7,        # resultados y estadisticas, 4 veces al dia
    "mejora.yml": 26,        # pagina «Numeros de hoy», combinaciones Premium, paginas de EE. UU.
    "motores.yml": 26,       # motores diarios
    "mantenimiento.yml": 7,  # noticias y revision, cada 3 horas
}

# tareas diarias: (hora, minuto) UTC de su horario; si a esa hora + 1 h aun no han corrido hoy, se lanzan
DIARIOS = {"mejora.yml": (6, 40), "motores.yml": (5, 20)}


def api(ruta, datos=None):
    req = urllib.request.Request(
        "https://api.github.com/repos/" + os.environ["GITHUB_REPOSITORY"] + ruta,
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "Accept": "application/vnd.github+json", "User-Agent": "lotopulse-vigia"},
        method="POST" if datos is not None else "GET")
    if datos is not None:
        req.data = json.dumps(datos).encode()
    with urllib.request.urlopen(req, timeout=25) as r:
        b = r.read()
        return json.loads(b) if b else {}


def decidir(runs, maximo, diario=None, ahora=None):
    """Devuelve (lanzar, motivo) a partir de las ultimas ejecuciones del flujo."""
    ahora = ahora or datetime.now(timezone.utc)
    if runs and runs[0].get("status") in ("queued", "in_progress", "waiting", "requested", "pending"):
        return False, "en marcha"
    if not runs:
        return True, "nunca ha corrido"
    ult = datetime.fromisoformat(runs[0]["created_at"].replace("Z", "+00:00"))
    h = (ahora - ult).total_seconds() / 3600
    if diario:
        hora = ahora.replace(hour=diario[0], minute=diario[1], second=0, microsecond=0)
        if (ahora - hora).total_seconds() >= 3600 and ult < hora:
            return True, "hoy no ha corrido (le tocaba a las %02d:%02d UTC)" % diario
    if h > maximo:
        return True, "atrasado %.1f h (maximo %d h)" % (h, maximo)
    return False, "al dia (hace %.1f h)" % h


def main():
    seco = "--seco" in sys.argv
    if not (os.environ.get("GITHUB_TOKEN") and os.environ.get("GITHUB_REPOSITORY")):
        print("Sin entorno de GitHub: nada que hacer.")
        return 0
    flujos = api("/actions/workflows?per_page=100").get("workflows", [])
    for w in flujos:
        archivo = w["path"].split("/")[-1]
        if archivo not in MAX_HORAS or w.get("state") != "active":
            continue
        runs = api("/actions/workflows/%d/runs?per_page=1&branch=main" % w["id"]).get("workflow_runs", [])
        lanzar, motivo = decidir(runs, MAX_HORAS[archivo], DIARIOS.get(archivo))
        if lanzar and not seco:
            try:
                api("/actions/workflows/%d/dispatches" % w["id"], {"ref": "main"})
                motivo += " -> lanzado"
            except Exception as ex:  # no rompe el vigia por un flujo
                motivo += " -> no se pudo lanzar (%s)" % type(ex).__name__
        elif lanzar:
            motivo += " -> se lanzaria (en seco)"
        print("%-20s %s" % (archivo, motivo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
