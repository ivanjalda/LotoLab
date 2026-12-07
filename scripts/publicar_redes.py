#!/usr/bin/env python3
"""LotoPulse · publicación en redes con aviso a Telegram y veto de 2 horas. EN SECO hasta tener cuentas y token.

Pasos (se llaman con: python scripts/publicar_redes.py preparar | veto | publicar):
1) preparar: toma los textos del día de data/publicaciones.json (ya revisados por el motor de la web),
   los pone en data/cola_redes.json como "en_espera" con salida a las 2 horas y avisa a Telegram con el botón «🚫 No publicar».
2) veto: lee las pulsaciones del botón (solo si VETO_POLL=1) y marca el día como "vetado" para siempre.
3) publicar: lo que lleve 2 horas en espera y no esté vetado sale en la página de Facebook.
   Si falta el token de Meta, la página, el aviso de Telegram o VETO_POLL=1, NO publica (modo seco): sin veto posible no se publica nada.
Solo libreria estandar. No abre cuentas, no usa precios ni pagos."""
import datetime, json, os, sys, urllib.parse, urllib.request

COLA = "data/cola_redes.json"
ENTRADA = "data/publicaciones.json"
HORAS_VETO = 2
API = "https://graph.facebook.com/v21.0"
TG_TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("TELEGRAM_TOKEN") or "").strip()
TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
META = os.environ.get("META_TOKEN", "").strip()
PAGINA = os.environ.get("FB_PAGE_ID", "").strip()
SECO = os.environ.get("MODO_SECO", "0") == "1"
VETO_POLL = os.environ.get("VETO_POLL", "0") == "1"


def ahora():
    return datetime.datetime.now(datetime.timezone.utc)


def leer(ruta, defecto):
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return defecto


def guardar(ruta, datos):
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    json.dump(datos, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def tg(metodo, datos):
    if not (TG_TOKEN and TG_CHAT) or SECO:
        return None
    try:
        req = urllib.request.Request(f"https://api.telegram.org/bot{TG_TOKEN}/{metodo}", data=urllib.parse.urlencode(datos).encode())
        return json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print("telegram: fallo", type(e).__name__)
        return None


def preparar():
    cola = leer(COLA, {"dias": {}, "update_offset": 0})
    ent = leer(ENTRADA, {})
    dia, pubs = ent.get("fecha"), ent.get("publicaciones") or []
    if not dia or not pubs:
        print("preparar: no hay publicaciones del día; nada que hacer")
        return
    if dia in cola["dias"]:
        print("preparar: el día", dia, "ya está en la cola")
        return
    salida = ahora() + datetime.timedelta(hours=HORAS_VETO)
    cola["dias"][dia] = {"estado": "en_espera", "publicar_desde": salida.strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "textos": [{"lang": p.get("lang"), "texto": p.get("texto")} for p in pubs if p.get("texto")]}
    r = tg("sendMessage", {"chat_id": TG_CHAT, "text": f"📣 LotoPulse: hay {len(cola['dias'][dia]['textos'])} publicaciones listas para {dia}. Salen solas en {HORAS_VETO} horas.\n\n" + cola["dias"][dia]["textos"][0]["texto"][:600],
                           "reply_markup": json.dumps({"inline_keyboard": [[{"text": "🚫 No publicar", "callback_data": "veto:" + dia}]]})})
    if r and r.get("ok"):
        cola["dias"][dia]["mensaje"] = r["result"]["message_id"]
    guardar(COLA, cola)
    print("preparar: en espera", dia, "(aviso enviado)" if r else "(seco: sin aviso)")


def veto():
    if not VETO_POLL or not TG_TOKEN or SECO:
        print("veto: desactivado (VETO_POLL=1 y bot de Telegram necesarios)")
        return
    cola = leer(COLA, {"dias": {}, "update_offset": 0})
    try:
        r = json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{TG_TOKEN}/getUpdates?offset={cola.get('update_offset', 0)}&allowed_updates=%5B%22callback_query%22%5D", timeout=30))
    except Exception as e:
        print("veto: no se pudo leer", type(e).__name__)
        return
    for u in r.get("result", []):
        cola["update_offset"] = u["update_id"] + 1
        cb = u.get("callback_query") or {}
        if str(cb.get("from", {}).get("id")) != TG_CHAT and str(cb.get("message", {}).get("chat", {}).get("id")) != TG_CHAT:
            continue
        d = (cb.get("data") or "")
        if d.startswith("veto:") and d[5:] in cola["dias"]:
            cola["dias"][d[5:]]["estado"] = "vetado"
            tg("answerCallbackQuery", {"callback_query_id": cb["id"], "text": "Cancelada para siempre"})
    guardar(COLA, cola)


def publicar():
    cola = leer(COLA, {"dias": {}})
    listo = META and PAGINA and VETO_POLL and not SECO
    for dia, it in cola["dias"].items():
        if it["estado"] != "en_espera" or ahora().strftime("%Y-%m-%dT%H:%M:%SZ") < it["publicar_desde"]:
            continue
        if not listo:
            print("publicar: SECO (falta token de Meta, página o veto activo):", dia)
            continue
        fallos = 0
        for t in it["textos"]:
            try:
                req = urllib.request.Request(f"{API}/{PAGINA}/feed", data=urllib.parse.urlencode({"message": t["texto"], "access_token": META}).encode())
                urllib.request.urlopen(req, timeout=30)
            except Exception as e:
                fallos += 1
                print("publicar: fallo", type(e).__name__)
        it["estado"] = "publicado" if not fallos else "con_fallos"
        tg("sendMessage", {"chat_id": TG_CHAT, "text": f"✅ LotoPulse: publicado {dia}" if not fallos else f"⚠️ LotoPulse: {dia} salió con {fallos} fallo(s)"})
    guardar(COLA, cola)


if __name__ == "__main__":
    {"preparar": preparar, "veto": veto, "publicar": publicar}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print("uso: preparar | veto | publicar"))()
