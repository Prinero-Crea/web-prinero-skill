#!/usr/bin/env python3
"""master-web · fotos.py — adecúa las fotos REALES del negocio para la web (producto, local, trabajos, equipo).

Uso:
  python fotos.py <foto_o_carpeta> <salida> [--formato ficha|hero|vertical|banner|original] [--fondo #f4efe6|ninguno]
                  [--sin-fondo] [--foco 0.5,0.4] [--anchos 480,960,1600] [--sin-mejora] [--ia "magnific: upscale x2"]

Qué hace con cada foto (sin inventar nada de lo que hay en ella):
  1. Endereza según el celular (EXIF) y BORRA los metadatos: GPS, modelo del teléfono, fecha.
  2. Mejora suave: niveles, balance de blancos, un poco de nitidez y color. Nunca cambia el producto.
  3. Recorta al formato: ficha 1:1 (tienda), hero 16:9, vertical 4:5 (redes y celular), banner 3:1, original.
     --foco x,y (0 a 1) dice dónde está lo importante; por defecto el centro.
  4. --sin-fondo: recorta el producto (necesita `pip install rembg`) y lo pone sobre --fondo con sombra suave.
  5. Exporta WebP en varios anchos + fotos.json (qué se le hizo a cada una) + el <img srcset> listo para pegar.
Remasterizar con IA (Magnific, Higgsfield: mejor luz, más resolución, fondo de estudio) va aparte y se anota con --ia.
Guía y límites: references/fotos.md. El Máster IA."""
from __future__ import annotations

import argparse, json, os, sys
from pathlib import Path

FORMATOS = {"ficha": (1, 1), "hero": (16, 9), "vertical": (4, 5), "banner": (3, 1), "original": None}
EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".tif", ".tiff", ".bmp"}


def pil():
    try:
        from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageStat
        return Image, ImageOps, ImageEnhance, ImageFilter, ImageStat
    except ImportError:
        print("❌ Falta Pillow: corre preparar.py o `pip install Pillow`"); sys.exit(1)


def abrir(ruta: Path):
    Image, ImageOps, *_ = pil()
    if ruta.suffix.lower() in (".heic", ".heif"):
        try:
            import pillow_heif; pillow_heif.register_heif_opener()
        except ImportError:
            raise SystemExit(f"❌ {ruta.name}: para fotos de iPhone (HEIC) instala `pip install pillow-heif` o expórtalas en JPG")
    im = Image.open(ruta)
    im = ImageOps.exif_transpose(im)  # endereza
    if im.mode in ("P", "LA"):
        im = im.convert("RGBA")
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    # Copia limpia: sin EXIF, GPS ni perfil del teléfono
    limpia = Image.new(im.mode, im.size); limpia.paste(im)
    return limpia


def mejorar(im):
    Image, ImageOps, ImageEnhance, ImageFilter, ImageStat = pil()
    alfa = im.getchannel("A") if im.mode == "RGBA" else None
    rgb = im.convert("RGB")
    rgb = ImageOps.autocontrast(rgb, cutoff=0.6)
    # Balance de blancos "mundo gris", con tope para no teñir fotos de color dominante (comida, madera)
    r, g, b = ImageStat.Stat(rgb).mean
    gris = (r + g + b) / 3
    fac = [max(0.88, min(1.12, gris / max(c, 1))) for c in (r, g, b)]
    canales = [c.point(lambda v, f=f: max(0, min(255, int(v * f)))) for c, f in zip(rgb.split(), fac)]
    rgb = Image.merge("RGB", canales)
    rgb = ImageEnhance.Color(rgb).enhance(1.06)
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=3))
    if alfa is not None:
        rgb.putalpha(alfa)
    return rgb


def recortar(im, prop, foco):
    if not prop:
        return im
    w, h = im.size; pw, ph = prop
    if w / h > pw / ph:
        nw, nh = int(h * pw / ph), h
    else:
        nw, nh = w, int(w * ph / pw)
    cx, cy = foco[0] * w, foco[1] * h
    x = int(min(max(cx - nw / 2, 0), w - nw)); y = int(min(max(cy - nh / 2, 0), h - nh))
    return im.crop((x, y, x + nw, y + nh))


def hex_rgb(t):
    t = t.lstrip("#")
    return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))


def quitar_fondo(im):
    try:
        from rembg import new_session, remove
    except ImportError:
        raise SystemExit("❌ --sin-fondo necesita `pip install rembg` (o usa remove_background de Magnific/Higgsfield y "
                         "pasa aquí el PNG ya recortado).")
    # Modelo por defecto: isnet-general-use (~170 MB, se baja una vez). Algunas versiones de rembg traen por defecto uno de 1 GB.
    # Otro modelo: MW_REMBG=u2net o u2netp (4 MB, más rápido).
    global _SESION
    if "_SESION" not in globals():
        modelo = os.environ.get("MW_REMBG", "isnet-general-use")
        print(f"   recortando con rembg/{modelo} (la primera vez descarga el modelo)")
        _SESION = new_session(modelo)
    return remove(im.convert("RGBA"), session=_SESION)


def sobre_fondo(recorte, color, prop):
    Image, ImageOps, ImageEnhance, ImageFilter, _ = pil()
    caja = recorte.getbbox() or (0, 0, *recorte.size)
    obj = recorte.crop(caja)
    pw, ph = prop or (1, 1)
    lado = max(obj.width / 0.78, obj.height / 0.78 * pw / ph)
    W, H = int(lado), int(lado * ph / pw)
    lienzo = Image.new("RGB", (W, H), color)
    sombra = Image.new("L", (W, H), 0)
    x, y = (W - obj.width) // 2, int(H * 0.53 - obj.height / 2)
    elipse = Image.new("L", (W, H), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(elipse).ellipse((x + obj.width * 0.12, y + obj.height * 0.93, x + obj.width * 0.88, y + obj.height * 1.04), fill=90)
    sombra = elipse.filter(ImageFilter.GaussianBlur(max(6, obj.width // 30)))
    oscuro = Image.new("RGB", (W, H), tuple(int(c * 0.55) for c in color))
    lienzo = Image.composite(oscuro, lienzo, sombra)
    lienzo.paste(obj, (x, y), obj)
    return lienzo


def procesar(ruta: Path, salida: Path, a, prop, foco, fondo):
    im = abrir(ruta)
    ops = ["enderezada", "metadatos borrados (GPS, teléfono, fecha)"]
    if not a.sin_mejora:  # antes de recortar: los niveles se calculan con la foto completa, no con el vacío del recorte
        im = mejorar(im); ops.append("mejora suave: niveles, blancos, nitidez")
    if a.sin_fondo:
        im = quitar_fondo(im); ops.append("fondo quitado")
        # bordes y huecos semitransparentes (rayos, pelo, vidrio) dejan neblina del fondo viejo: se limpian
        im.putalpha(im.getchannel("A").point(lambda v: 0 if v < 70 else (255 if v > 200 else v)))
    if a.sin_fondo or (im.mode == "RGBA" and fondo):
        im = sobre_fondo(im, fondo or (244, 239, 230), prop); ops.append(f"fondo de estudio {a.fondo}")
    else:
        im = recortar(im.convert("RGB"), prop, foco)
        if prop: ops.append(f"recorte {a.formato} {prop[0]}:{prop[1]} (foco {foco[0]:.2f},{foco[1]:.2f})")
    base = ruta.stem.lower().replace(" ", "-")
    hechos = []
    for ancho in sorted(set(a.anchos)):
        if ancho > im.width and hechos:
            continue
        w = min(ancho, im.width); h = round(im.height * w / im.width)
        out = salida / f"{base}-{w}.webp"
        im.resize((w, h), pil()[0].LANCZOS).save(out, "WEBP", quality=82, method=6)
        hechos.append({"archivo": out.name, "ancho": w, "alto": h, "kb": round(out.stat().st_size / 1024)})
    return {"original": ruta.name, "formato": a.formato, "operaciones": ops, "ia": a.ia or None, "salidas": hechos}


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada"); ap.add_argument("salida")
    ap.add_argument("--formato", choices=list(FORMATOS), default="original")
    ap.add_argument("--fondo", default="ninguno", help="color de fondo para --sin-fondo, ej. #f4efe6")
    ap.add_argument("--sin-fondo", action="store_true")
    ap.add_argument("--foco", default="0.5,0.5")
    ap.add_argument("--anchos", default="480,960,1600")
    ap.add_argument("--sin-mejora", action="store_true")
    ap.add_argument("--ia", default="", help="anota si la foto se remasterizó con IA (herramienta y operación)")
    a = ap.parse_args(argv)
    a.anchos = [int(x) for x in a.anchos.split(",") if x.strip()]
    prop = FORMATOS[a.formato]
    foco = tuple(max(0.0, min(1.0, float(x))) for x in a.foco.split(","))
    fondo = None if a.fondo in ("ninguno", "", "none") else hex_rgb(a.fondo)
    if a.sin_fondo and not prop:
        prop = (1, 1)
    entrada, salida = Path(a.entrada), Path(a.salida)
    fotos = [entrada] if entrada.is_file() else sorted(f for f in entrada.rglob("*") if f.suffix.lower() in EXT)
    if not fotos:
        print(f"❌ No hay fotos en {entrada}"); return 1
    salida.mkdir(parents=True, exist_ok=True)
    reg = salida / "fotos.json"
    previo = json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else []
    hechos = {r["original"]: r for r in previo}
    for f in fotos:
        r = procesar(f, salida, a, prop, foco, fondo)
        hechos[f.name] = r
        s = r["salidas"]; mayor = s[-1]
        srcset = ", ".join(f"{x['archivo']} {x['ancho']}w" for x in s)
        print(f"✅ {f.name} → {len(s)} tamaños ({', '.join(str(x['kb']) + ' KB' for x in s)})")
        print(f'   <img src="{mayor["archivo"]}" srcset="{srcset}" sizes="(max-width: 720px) 100vw, 50vw" '
              f'width="{mayor["ancho"]}" height="{mayor["alto"]}" alt="[describe lo que se ve]" loading="lazy">')
    reg.write_text(json.dumps(list(hechos.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n{len(fotos)} fotos listas en {salida} · registro: fotos.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
