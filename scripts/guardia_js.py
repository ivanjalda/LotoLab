"""Guardia de JavaScript: se ejecuta antes de cada commit automatico.
Si un motor deja una pagina .html (o chat.js) con un error de JavaScript, esa pagina vuelve
a la ultima version buena del repositorio y no se sube rota. Misma guardia que VisaGlobo y
Aurora Alma (alli una "Mejora diaria" dejo la portada en blanco)."""
import os, re, subprocess, sys, tempfile

PATRON = re.compile(r'<script(?![^>]*\bsrc=)(?![^>]*(?:json|text/template))[^>]*>(.*?)</script>', re.S | re.I)

def js_valido(codigo):
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(codigo)
    try:
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)
    if r.returncode:
        print("  ", " / ".join(r.stderr.strip().splitlines()[:3]))
    return r.returncode == 0

def archivo_valido(ruta):
    texto = open(ruta, encoding="utf-8", errors="replace").read()
    if ruta.endswith(".js"):
        return js_valido(texto)
    return all(js_valido(js) for js in PATRON.findall(texto))

def cambiados():
    salida = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"],
                            capture_output=True, text=True).stdout.splitlines()
    rutas = []
    for linea in salida:
        ruta = linea[3:].split(" -> ")[-1].strip('"')
        if (ruta.endswith(".html") or ruta.endswith(".js")) and os.path.isfile(ruta):
            rutas.append((linea[:2], ruta))
    return rutas

def main():
    if subprocess.run(["node", "--version"], capture_output=True).returncode:
        print("guardia_js: node no disponible, se omite"); return 0
    malos = 0
    for estado, ruta in cambiados():
        if ruta.startswith(("node_modules/", "assets/vendor/")):
            continue
        if archivo_valido(ruta):
            continue
        malos += 1
        if estado.strip() == "??":
            os.remove(ruta)
            print(f"guardia_js: {ruta} nuevo con error de JavaScript; no se sube")
        else:
            subprocess.run(["git", "checkout", "HEAD", "--", ruta])
            print(f"guardia_js: {ruta} tenia un error de JavaScript; restaurado a la ultima version buena")
    print("guardia_js: todo correcto" if not malos else f"guardia_js: {malos} archivo(s) protegidos")
    return 0

if __name__ == "__main__":
    sys.exit(main())
