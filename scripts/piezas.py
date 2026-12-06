#!/usr/bin/env python3
"""master-web · piezas.py — manifiesto y optimización de las piezas gráficas de la web.

  python piezas.py plan <web> --negocio "..." [--secciones 3] [--video] [--textura]
      Crea <web>/piezas.json con cada pieza, su tamaño y un prompt base que mw-piezas completa
      con la dirección de arte. Las piezas que el cliente ya tiene se marcan con --tengo hero,og,...
  python piezas.py optimiza <web> [--calidad 82]
      Convierte PNG/JPG de <web>/img a WebP al ancho del manifiesto y crea favicon-32, apple-touch-icon.
  python piezas.py giro <video> <web> [--cuadros 72] [--ancho 1600] [--calidad 78]
      Convierte un video de órbita (generado con Higgsfield o Magnific, primer y último cuadro iguales)
      en <web>/img/giro/000.webp… para plantillas/base/giro360.js. Necesita ffmpeg. Escribe giro.json.
  python piezas.py verifica <web>
      Lista lo hecho y lo pendiente; sale con 1 si falta alguna pieza obligatoria.
"""
import argparse, json, sys
from pathlib import Path

BASE = [
    {"id": "hero", "ancho": 1600, "alto": 1000, "obligatoria": True, "uso": "imagen principal (escritorio)"},
    {"id": "hero-movil", "ancho": 750, "alto": 1000, "obligatoria": True, "uso": "recorte vertical del hero para celular"},
    {"id": "og", "ancho": 1200, "alto": 630, "obligatoria": True, "uso": "og:image al compartir por WhatsApp; nombre del negocio legible"},
    {"id": "favicon", "ancho": 512, "alto": 512, "obligatoria": True, "uso": "ícono; debe leerse a 32 px"},
]


def plan(web, negocio, secciones, video, textura, tengo):
    piezas = [dict(p) for p in BASE]
    for i in range(1, secciones + 1):
        piezas.append({"id": f"seccion-{i}", "ancho": 1200, "alto": 900, "obligatoria": False, "uso": f"imagen de la sección {i}"})
    if textura:
        piezas.append({"id": "textura", "ancho": 1600, "alto": 1600, "obligatoria": False, "uso": "fondo o textura del concepto (repetible)"})
    if video:
        piezas.append({"id": "hero-video", "ancho": 1280, "alto": 720, "obligatoria": False, "uso": "loop de hero ≤ 6 s, sin audio, ≤ 2 MB, con póster = hero"})
    for p in piezas:
        p.update({"negocio": negocio, "estado": "cliente" if p["id"] in tengo else "pendiente",
                  "prompt": "", "proveedor": "", "archivo": ""})
    destino = Path(web) / "piezas.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps({"negocio": negocio, "piezas": piezas}, ensure_ascii=False, indent=2), encoding="utf-8")
    return destino, piezas


MANTENER = {"favicon-32.png", "favicon-512.png", "apple-touch-icon.png", "og.jpg"}


def optimiza(web, calidad, guardar_originales=True):
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("Falta la librería Pillow: pídele a la persona que la instale (paquete pillow de Python).")
    web = Path(web); img = web / "img"
    manifiesto = web / "piezas.json"
    anchos = {}
    if manifiesto.exists():
        anchos = {p["id"]: p["ancho"] for p in json.loads(manifiesto.read_text(encoding="utf-8"))["piezas"]}
    hechos = []
    for f in sorted(img.glob("*")):
        if f.suffix.lower() not in (".png", ".jpg", ".jpeg") or f.name in MANTENER:
            continue  # los derivados (favicon-32, og.jpg…) no se vuelven a convertir
        im = Image.open(f)
        ancho = anchos.get(f.stem, 1600)
        if f.stem == "favicon":
            im = im.convert("RGBA")
            im.resize((32, 32), Image.LANCZOS).save(img / "favicon-32.png", optimize=True)
            im.resize((180, 180), Image.LANCZOS).save(img / "apple-touch-icon.png", optimize=True)
            im.resize((512, 512), Image.LANCZOS).save(img / "favicon-512.png", optimize=True)
            hechos.append("favicon → favicon-32.png, apple-touch-icon.png, favicon-512.png")
            continue
        if im.width > ancho:
            im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
        salida = f.with_suffix(".webp")
        modo = "RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB"
        im.convert(modo).save(salida, "WEBP", quality=calidad, method=6)
        if f.stem == "og":  # og:image en JPG: WhatsApp y algunas redes no leen WebP
            im.convert("RGB").save(f.with_name("og.jpg"), "JPEG", quality=85, optimize=True, progressive=True)
        hechos.append(f"{f.name} → {salida.name} ({salida.stat().st_size // 1024} KB, {im.width}×{im.height})")
    if guardar_originales:  # los originales pesan y no se publican: van a <proyecto>/.master-web/originales
        destino = web.resolve().parent / ".master-web" / "originales"
        destino.mkdir(parents=True, exist_ok=True)
        for f in sorted(img.glob("*")):
            if f.suffix.lower() in (".png", ".jpg", ".jpeg") and f.name not in MANTENER and (f.with_suffix(".webp").exists() or f.name == "favicon.png"):
                f.replace(destino / f.name)
                hechos.append(f"original {f.name} → {destino}")
    return hechos


def giro(video, web, cuadros=72, ancho=1600, calidad=78):
    """Cuadros equiespaciados de un video de órbita. Descarta el último si repite el primero (loop)."""
    import shutil, subprocess, tempfile
    ff = shutil.which("ffmpeg"); fp = shutil.which("ffprobe")
    if not ff or not fp:
        raise SystemExit("Falta ffmpeg/ffprobe (pide permiso antes de instalarlo).")
    dur = float(subprocess.run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                               capture_output=True, text=True, check=True).stdout.strip())
    destino = Path(web) / "img" / "giro"
    destino.mkdir(parents=True, exist_ok=True)
    for f in destino.glob("*.webp"):
        f.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        # cuadros+1 muestras en toda la duración; la última suele ser igual a la primera y se descarta
        fps = (cuadros + 1) / dur
        subprocess.run([ff, "-v", "error", "-i", str(video), "-vf", f"fps={fps:.5f},scale={ancho}:-2:flags=lanczos",
                        "-frames:v", str(cuadros + 1), str(Path(tmp) / "c%03d.png")], check=True)
        pngs = sorted(Path(tmp).glob("c*.png"))[:cuadros]
        try:
            from PIL import Image
        except ImportError:
            raise SystemExit("Falta la librería Pillow: pídele a la persona que la instale (paquete pillow de Python).")
        alto = 0
        for i, png in enumerate(pngs):
            with Image.open(png) as im:
                alto = im.height
                im.convert("RGB").save(destino / f"{i:03d}.webp", "WEBP", quality=calidad, method=6)
    total = len(list(destino.glob("*.webp")))
    peso = sum(f.stat().st_size for f in destino.glob("*.webp"))
    info = {"total": total, "ext": "webp", "ancho": ancho, "alto": alto, "ruta": "img/giro/", "peso_kb": peso // 1024,
            "duracion_video_s": round(dur, 2)}
    (Path(web) / "img" / "giro" / "giro.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    return info


def verifica(web):
    m = Path(web) / "piezas.json"
    if not m.exists():
        raise SystemExit(f"No hay {m}. Corre: python piezas.py plan {web} --negocio ...")
    data = json.loads(m.read_text(encoding="utf-8"))
    faltan, filas = [], []
    for p in data["piezas"]:
        archivo = p.get("archivo") or ""
        existe = bool(archivo) and (Path(web) / archivo).exists()
        ok = p["estado"] in ("hecha", "cliente") and (existe or p["estado"] == "cliente")
        filas.append(f"{'✅' if ok else ('⏳' if not p['obligatoria'] else '❌')} {p['id']:12} {p['estado']:9} {archivo}")
        if p["obligatoria"] and not ok:
            faltan.append(p["id"])
    return filas, faltan


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("web"); p.add_argument("--negocio", required=True)
    p.add_argument("--secciones", type=int, default=3); p.add_argument("--video", action="store_true")
    p.add_argument("--textura", action="store_true"); p.add_argument("--tengo", default="")
    o = sub.add_parser("optimiza"); o.add_argument("web"); o.add_argument("--calidad", type=int, default=82)
    o.add_argument("--dejar-originales", action="store_true")
    v = sub.add_parser("verifica"); v.add_argument("web")
    g = sub.add_parser("giro"); g.add_argument("video"); g.add_argument("web")
    g.add_argument("--cuadros", type=int, default=72); g.add_argument("--ancho", type=int, default=1600)
    g.add_argument("--calidad", type=int, default=78)
    a = ap.parse_args()
    if a.cmd == "plan":
        destino, piezas = plan(a.web, a.negocio, a.secciones, a.video, a.textura, {t.strip() for t in a.tengo.split(",") if t.strip()})
        print(f"{destino}: {len(piezas)} piezas ({sum(1 for x in piezas if x['estado'] == 'pendiente')} por generar)")
    elif a.cmd == "optimiza":
        for h in optimiza(a.web, a.calidad, not a.dejar_originales): print("  " + h)
    elif a.cmd == "giro":
        info = giro(a.video, a.web, a.cuadros, a.ancho, a.calidad)
        print(f"{info['total']} cuadros en {a.web}/img/giro/ ({info['peso_kb']} KB, {info['ancho']}×{info['alto']})")
    else:
        filas, faltan = verifica(a.web)
        print("\n".join(filas))
        print(f"\nFaltan obligatorias: {', '.join(faltan) if faltan else 'ninguna'}")
        sys.exit(1 if faltan else 0)


if __name__ == "__main__":
    main()
