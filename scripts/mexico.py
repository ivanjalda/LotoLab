"""Loterias de Mexico (Melate, Revancha, Revanchita): guarda el historico real.
Fuente oficial: https://www.loterianacional.gob.mx/Melate/Resultados (ultimos 15 sorteos).
Cada dia anade los sorteos nuevos a data/mx_historial.json. Solo libreria estandar.
Si la fuente no responde, no cambia nada y termina sin error."""
import html as _html, json, os, re, sys, urllib.request
from datetime import datetime, timezone

URL = "https://www.loterianacional.gob.mx/Melate/Resultados"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA = os.path.join(RAIZ, "data", "mx_historial.json")
JUEGOS = {"melate": ("Melate", True), "revancha": ("Revancha", False), "revanchita": ("Revanchita", False)}
FILA = re.compile(r"(\d{3,5})\s+(\d{2})/(\d{2})/(\d{4})\s+((?:\d{2}\s+){5}\d{2})(?:\s*-\s*(\d{2}))?")
CAB = re.compile(r"Hist[oó]rico\s+(Melate|Revancha|Revanchita)\b(?!\s+Retro)", re.I)


def descargar():
    for _ in range(3):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; LotoPulseBot/1.0; +https://lotopulse.com)", "Accept-Language": "es"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            print("Aviso: no se pudo leer la fuente:", e)
    return ""


def analizar(html):
    txt = re.sub(r"<[^>]+>", " ", html)
    txt = _html.unescape(txt).replace("\xa0", " ")
    txt = re.sub(r"\s+", " ", txt)
    marcas = [(m.start(), m.group(1).lower()) for m in CAB.finditer(txt)]
    out = {k: {} for k in JUEGOS}
    for i, (pos, clave) in enumerate(marcas):
        fin = marcas[i + 1][0] if i + 1 < len(marcas) else len(txt)
        for f in FILA.finditer(txt[pos:fin]):
            n, dd, mm, aa, nums, extra = f.groups()
            bolas = [int(x) for x in nums.split()]
            if len(set(bolas)) != 6 or not all(1 <= b <= 60 for b in bolas):
                continue
            d = {"n": int(n), "d": f"{aa}-{mm}-{dd}", "m": sorted(bolas)}
            if extra and clave == "melate":
                d["b"] = int(extra)
            out[clave][d["n"]] = d
    return out


def main():
    try:
        with open(RUTA, encoding="utf-8") as fh:
            H = json.load(fh)
    except Exception:
        H = {"games": {k: {"name": v[0], "has_bonus": v[1], "max": 56, "draws": []} for k, v in JUEGOS.items()}}
    nuevos = analizar(descargar())
    total = 0
    for k in JUEGOS:
        g = H["games"].setdefault(k, {"name": JUEGOS[k][0], "has_bonus": JUEGOS[k][1], "max": 56, "draws": []})
        ya = {d["n"]: d for d in g["draws"]}
        for n, d in nuevos[k].items():
            if n not in ya:
                ya[n] = d
                total += 1
        g["draws"] = sorted(ya.values(), key=lambda d: d["n"], reverse=True)
    if total:
        H["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        H["source"] = URL
        with open(RUTA, "w", encoding="utf-8") as fh:
            json.dump(H, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"Mexico: {total} sorteos nuevos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
