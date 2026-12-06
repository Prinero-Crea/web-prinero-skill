#!/usr/bin/env python3
"""master-web · preparar.py — revisa el computador e instala lo que falta para Master Web.

Uso:
  python preparar.py              # revisa e instala lo que falta (modo automático)
  python preparar.py --revisar    # solo revisa, no instala nada
  python preparar.py --json       # resultado en JSON (para que Claude lo lea)

Qué instala (solo si falta y solo con gestores oficiales del sistema):
  - Pillow (pip, para el usuario actual)                       → optimizar imágenes
  - ffmpeg (winget en Windows, brew en macOS, apt/dnf en Linux) → visor 360 desde video
  - Vercel CLI (npm i -g vercel)                                → publicar
Qué NO hace nunca: iniciar sesión en Vercel, crear cuentas, poner llaves ni conectar conectores de Claude.
Eso lo hace la persona (el script le dice cómo). Chrome/Edge no se instala: si falta, se avisa.
"""
import argparse, json, platform, shutil, subprocess, sys

SO = platform.system()  # Windows | Darwin | Linux


def correr(cmd, timeout=900):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, (r.stdout or "") + (r.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)


def hay(*nombres):
    for n in nombres:
        p = shutil.which(n)
        if p:
            return p
    return None


def chequear():
    estado = {}
    estado["python"] = {"ok": sys.version_info >= (3, 9), "detalle": platform.python_version()}
    try:
        import PIL  # noqa: F401
        estado["pillow"] = {"ok": True, "detalle": PIL.__version__}
    except ImportError:
        estado["pillow"] = {"ok": False, "detalle": "falta"}
    estado["git"] = {"ok": bool(hay("git")), "detalle": hay("git") or "falta"}
    nav = None
    for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]:
        if shutil.os.path.exists(c):
            nav = c
    nav = nav or hay("google-chrome", "chromium", "chromium-browser", "msedge", "chrome")
    estado["navegador"] = {"ok": bool(nav), "detalle": nav or "falta Chrome o Edge (instálalo desde su sitio oficial)"}
    estado["node"] = {"ok": bool(hay("node")), "detalle": hay("node") or "falta (solo para la CLI de Vercel)"}
    estado["ffmpeg"] = {"ok": bool(hay("ffmpeg")), "detalle": hay("ffmpeg") or "falta (opcional: visor 360)"}
    vc = hay("vercel", "vercel.cmd")
    sesion = False
    if vc:
        ok, _ = correr([vc, "whoami"], timeout=60)
        sesion = ok
    estado["vercel"] = {"ok": bool(vc), "detalle": vc or "falta (opcional: publicar)", "sesion": sesion}
    return estado


def instalar(clave):
    if clave == "pillow":
        return correr([sys.executable, "-m", "pip", "install", "--user", "--upgrade", "pillow"])
    if clave == "ffmpeg":
        if SO == "Windows" and hay("winget"):
            return correr(["winget", "install", "-e", "--id", "Gyan.FFmpeg", "--accept-source-agreements",
                           "--accept-package-agreements", "--silent"])
        if SO == "Darwin" and hay("brew"):
            return correr(["brew", "install", "ffmpeg"])
        if SO == "Linux" and hay("apt-get"):
            return correr(["sudo", "-n", "apt-get", "install", "-y", "ffmpeg"])
        if SO == "Linux" and hay("dnf"):
            return correr(["sudo", "-n", "dnf", "install", "-y", "ffmpeg"])
        return False, "no encontré winget, brew, apt ni dnf: instala ffmpeg desde ffmpeg.org"
    if clave == "vercel":
        npm = hay("npm", "npm.cmd")
        if not npm:
            return False, "falta Node.js (nodejs.org) para instalar la CLI de Vercel"
        return correr([npm, "install", "-g", "vercel"])
    return False, "no sé instalar esto"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--revisar", action="store_true", help="solo revisa, no instala")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--sin-opcionales", action="store_true", help="no instala ffmpeg ni Vercel")
    a = ap.parse_args()

    estado = chequear()
    hechos = []
    if not a.revisar:
        pendientes = [k for k in ("pillow", "ffmpeg", "vercel") if not estado[k]["ok"]]
        if a.sin_opcionales:
            pendientes = [k for k in pendientes if k == "pillow"]
        for k in pendientes:
            ok, salida = instalar(k)
            hechos.append({"que": k, "ok": ok, "detalle": salida.strip().splitlines()[-1][:200] if salida.strip() else ""})
        if hechos:
            estado = chequear()

    falta_persona = []
    if not estado["vercel"].get("sesion"):
        falta_persona.append("Iniciar sesión en Vercel: escribe en la terminal `vercel login` (solo si vas a publicar).")
    if not estado["navegador"]["ok"]:
        falta_persona.append("Instalar Chrome o Edge desde su sitio oficial (para las capturas de revisión).")
    falta_persona.append("Conectar Magnific o Higgsfield en Claude (Configuración › Conectores), si quieres piezas gráficas con IA.")
    if hechos and any(h["que"] == "ffmpeg" and h["ok"] for h in hechos):
        falta_persona.append("Cierra y vuelve a abrir la terminal para que ffmpeg quede en el PATH.")

    if a.json:
        print(json.dumps({"sistema": SO, "estado": estado, "instalado": hechos, "falta_persona": falta_persona},
                         ensure_ascii=False, indent=2))
        return
    print(f"Master Web · preparación ({SO})\n")
    print(f"{'Qué':12} {'Estado':8} Detalle")
    for k, v in estado.items():
        extra = " · sesión iniciada" if k == "vercel" and v.get("sesion") else ""
        print(f"{k:12} {'✅' if v['ok'] else '❌':8} {v['detalle']}{extra}")
    if hechos:
        print("\nInstalado ahora:")
        for h in hechos:
            print(f"  {'✅' if h['ok'] else '❌'} {h['que']}: {h['detalle']}")
    print("\nLo que te toca a ti:")
    for f in falta_persona:
        print(f"  - {f}")


if __name__ == "__main__":
    main()
