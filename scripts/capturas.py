#!/usr/bin/env python3
"""master-web · capturas.py — capturas de la web a 375, 768 y 1280 px para la revisión visual.

Uso: python capturas.py <carpeta_o_url> [--salida .master-web/capturas] [--alto 2400]
Usa Chrome/Edge sin ventana (headless). Si no hay navegador, intenta `npx playwright screenshot`.
Sirve la carpeta con un servidor local temporal para que las rutas relativas funcionen."""
import argparse, functools, http.server, os, re, shutil, socketserver, subprocess, sys, threading
from pathlib import Path

ANCHOS = [375, 768, 1280]
CANDIDATOS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser", "chrome", "msedge",
]


def navegador():
    for c in CANDIDATOS:
        if os.path.isabs(c) and Path(c).exists():
            return c
        if not os.path.isabs(c) and shutil.which(c):
            return shutil.which(c)
    return None


def servir(carpeta):
    class Callado(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    h = functools.partial(Callado, directory=str(carpeta))
    srv = socketserver.TCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def capturar(objetivo, salida, alto):
    salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    srv = None
    if not objetivo.startswith("http"):
        carpeta = Path(objetivo)
        for sub in ("out", "dist", "build"):
            if not (carpeta / "index.html").exists() and (carpeta / sub / "index.html").exists():
                carpeta = carpeta / sub
        srv, url = servir(carpeta)
    else:
        url = objetivo
    nav = navegador(); hechas = []

    def una(ancho, alto_ventana, archivo):
        if nav:
            # Chrome headless no baja de ~500 px de ventana: los anchos menores van dentro de un iframe
            # del ancho exacto y luego se recorta. Movimiento reducido: todo visible sin hacer scroll.
            destino, ventana = url, ancho
            if ancho < 520:
                ventana = 520
                marco = salida.resolve() / f"_marco-{ancho}-{alto_ventana}.html"
                marco.write_text("<!doctype html><style>body{margin:0}</style>"
                                 f"<iframe src='{url}' width='{ancho}' height='{alto_ventana}' style='border:0;display:block'></iframe>",
                                 encoding="utf-8")
                destino = marco.as_uri()
            cmd = [nav, "--headless=new", "--disable-gpu", "--force-prefers-reduced-motion", "--hide-scrollbars",
                   "--force-device-scale-factor=1", f"--window-size={ventana},{alto_ventana}", "--virtual-time-budget=4000",
                   f"--screenshot={archivo}", destino]
        else:
            npx = shutil.which("npx") or shutil.which("npx.cmd")
            if not npx or not re.fullmatch(r"https?://[A-Za-z0-9.\-:/_~?=#+]+", url):  # sin & % ^ | < > " ! (npx.cmd pasa por cmd.exe)
                return
            cmd = [npx, "--yes", "playwright", "screenshot", f"--viewport-size={ancho},{alto_ventana}", url, str(archivo)]
        subprocess.run(cmd, capture_output=True, timeout=90)
        if archivo.exists() and nav and ancho < 520:
            try:
                from PIL import Image
                with Image.open(archivo) as im:
                    im.crop((0, 0, ancho, im.height)).save(archivo)
            except ImportError:
                pass
        for m in salida.glob("_marco-*.html"):
            m.unlink()
        if archivo.exists():
            hechas.append(str(archivo))

    try:
        for ancho in ANCHOS:
            # 1) primera pantalla con alto real: lo que el cliente ve al entrar (100vh/100svh se ven bien)
            una(ancho, 812 if ancho < 520 else 900, (salida / f"pantalla-{ancho}.png").resolve())
            # 2) página larga: OJO, con ventana alta las secciones de 100vh se estiran; mírala solo para el resto
            una(ancho, alto, (salida / f"captura-{ancho}.png").resolve())
    finally:
        if srv: srv.shutdown()
    return hechas, bool(nav)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(); ap.add_argument("objetivo")
    ap.add_argument("--salida", default=".master-web/capturas"); ap.add_argument("--alto", type=int, default=2400)
    a = ap.parse_args()
    hechas, con_nav = capturar(a.objetivo, a.salida, a.alto)
    if not hechas:
        print("No pude capturar: no hay Chrome/Edge ni Playwright. Di en la entrega: 'no revisé visualmente'.")
        sys.exit(1)
    print(f"Capturas ({'Chrome headless' if con_nav else 'Playwright'}):")
    for h in hechas: print("  " + h)
    print("Míralas con Read una por una. pantalla-*: primera pantalla real; captura-*: página larga (las secciones de 100vh salen estiradas).")


if __name__ == "__main__":
    main()
