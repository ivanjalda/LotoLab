#!/usr/bin/env python3
"""LotoLab - prueba 4 (copias de Lotoideas para Bonoloto, El Gordo, EuroDreams y Lototurf). Solo libreria estandar. No inventa nada."""
import json, os, re, urllib.request, urllib.error
from datetime import datetime, timezone

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept": "application/json, text/html, */*", "Accept-Encoding": "identity", "Accept-Language": "en-US,en;q=0.9"}
G = "https://docs.google.com/spreadsheets/d/e/"
PRUEBAS = [
    ("Lotoideas Bonoloto 2013-hoy (csv)", G + "2PACX-1vQALTRaLDFfhXOAQmeONPqmFKm9yOiQ4W97rhWgR41BZ7czFsjK5YktD6fnETKHGB9YUnyQ4XBSbhZx/pub?gid=0&single=true&output=csv", "todo"),
    ("Lotoideas El Gordo (csv)", G + "2PACX-1vRR678qNlN_3p2dAxRG0LULS6EYmBbEmpfVhCEmsYky6eiuEH3o_mCRc4c2_EevPru_3BJfSV0QwpG8/pub?output=csv", "todo"),
    ("Lotoideas EuroDreams (csv)", G + "2PACX-1vTZzm-CTUj3li4EdfW1ImthPdc0AGIymq8tbuwPiqjW0OL4F1MWO5G6PfPEtNvLJcY8MpJo4apayTip/pub?output=csv", "todo"),
    ("Lotoideas Lototurf (csv)", G + "2PACX-1vSQxwVULcm6WNNgABV5yWBAqb-McS26NFgiEbm5qmWoiDYA4Yk4Yxqa5gS1jnRRUiEFPXb_yf7utD8G/pub?output=csv", "todo"),
]
def texto(h):
    h = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
    return re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", h))
out = []
for nombre, url, modo in PRUEBAS:
    r = {"nombre": nombre, "url": url}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as resp:
            raw = resp.read(1500000)
            r.update(estado=resp.status, tipo=resp.headers.get("Content-Type", ""),
                     compresion=resp.headers.get("Content-Encoding", ""), bytes=len(raw))
            c = raw.decode("utf-8", "replace")
            if modo.startswith("texto:"):
                t = texto(c); i = max(t.find(modo[6:]), 0); r["muestra"] = t[i:i + 3500]
            else:
                r["muestra"] = c[:1500]; r["final"] = c[-600:]
    except urllib.error.HTTPError as e:
        r.update(estado=e.code, error=str(e))
    except Exception as e:  # noqa: BLE001
        r.update(estado=0, error=str(e))
    print("%s -> %s %s %s" % (nombre, r.get("estado"), r.get("tipo", ""), r.get("error", "")))
    out.append(r)
os.makedirs("data", exist_ok=True)
with open("data/pruebas_fuentes.json", "w", encoding="utf-8") as f:
    json.dump({"generado_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "pruebas": out}, f, ensure_ascii=False, indent=1)
