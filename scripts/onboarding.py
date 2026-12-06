#!/usr/bin/env python3
"""master-web · onboarding.py — prepara y revisa el contexto del negocio antes del brief.

  python onboarding.py iniciar [--raiz .]   crea insumos/ (con LEEME) y ficha-negocio.md desde la plantilla
  python onboarding.py resumen [--raiz .]   lista los insumos por tipo y las secciones vacías de la ficha
  python onboarding.py resumen --json       lo mismo en JSON
"""
import argparse, json, re, shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
PLANTILLA = SKILL / "plantillas" / "ficha-negocio.md"
TIPOS = {
    "documentos": {".pdf", ".docx", ".doc", ".txt", ".md", ".rtf", ".odt", ".pptx", ".xlsx", ".csv"},
    "imagenes": {".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".svg", ".heic"},
    "videos": {".mp4", ".mov", ".webm", ".m4v"},
    "audios": {".mp3", ".m4a", ".wav", ".ogg", ".opus"},
}
LEEME = """Pon aquí todo lo que sirva para conocer el negocio: logo, fotos propias, menú o catálogo, PDFs,
presentaciones, capturas de webs que te gustan, notas de voz o un documento con la historia del negocio.
Los enlaces (web, Instagram, Google Maps, referentes) van uno por línea en enlaces.txt.
Fotos de tus productos, tu local o tus trabajos: en la carpeta fotos/ (del celular sirven; Master Web las mejora).
Si vendes en línea, tu lista de productos y precios (Excel, PDF o productos.csv) también va aquí.
Claude lee todo esto antes de diseñar. Nada de esta carpeta se publica en la web salvo lo que tú apruebes.
"""


def iniciar(raiz):
    raiz = Path(raiz)
    ins = raiz / "insumos"
    ins.mkdir(parents=True, exist_ok=True)
    (ins / "fotos").mkdir(exist_ok=True)  # fotos reales del negocio: fotos.py las adecúa
    (ins / "LEEME.txt").write_text(LEEME, encoding="utf-8")
    enl = ins / "enlaces.txt"
    if not enl.exists():
        enl.write_text("", encoding="utf-8")
    ficha = raiz / "ficha-negocio.md"
    creada = False
    if not ficha.exists():
        shutil.copyfile(PLANTILLA, ficha)
        creada = True
    return ins, ficha, creada


def resumen(raiz):
    raiz = Path(raiz)
    ins = raiz / "insumos"
    por_tipo = {k: [] for k in TIPOS}
    otros = []
    if ins.exists():
        for f in sorted(ins.rglob("*")):
            if not f.is_file() or f.name in ("LEEME.txt",):
                continue
            if f.name == "enlaces.txt":
                continue
            tipo = next((k for k, ext in TIPOS.items() if f.suffix.lower() in ext), None)
            (por_tipo[tipo] if tipo else otros).append(str(f.relative_to(raiz)))
    enlaces = []
    if (ins / "enlaces.txt").exists():
        enlaces = [l.strip() for l in (ins / "enlaces.txt").read_text(encoding="utf-8").splitlines()
                   if l.strip().startswith("http")]
    ficha = raiz / "ficha-negocio.md"
    vacios, llenos = [], 0
    if ficha.exists():
        for linea in ficha.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^- \*\*(.+?):\*\*\s*(.*)$", linea)
            if m:
                if m.group(2).strip() and m.group(2).strip().lower() not in ("no sé", "no se"):
                    llenos += 1
                else:
                    vacios.append(m.group(1))
    return {"insumos": por_tipo, "otros": otros, "enlaces": enlaces, "ficha_existe": ficha.exists(),
            "campos_llenos": llenos, "campos_vacios": vacios}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accion", choices=["iniciar", "resumen"])
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.accion == "iniciar":
        ins, ficha, creada = iniciar(a.raiz)
        print(f"Carpeta de insumos: {ins}\nFicha: {ficha} ({'creada desde la plantilla' if creada else 'ya existía, no la toqué'})")
        return
    r = resumen(a.raiz)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2)); return
    print("Insumos:")
    for k, v in r["insumos"].items():
        print(f"  {k}: {len(v)}" + (f" → {', '.join(Path(x).name for x in v[:6])}" if v else ""))
    if r["otros"]: print(f"  otros: {len(r['otros'])}")
    print(f"  enlaces: {len(r['enlaces'])}")
    if not r["ficha_existe"]:
        print("\nNo hay ficha-negocio.md: corre `onboarding.py iniciar`.")
    else:
        print(f"\nFicha: {r['campos_llenos']} campos con datos, {len(r['campos_vacios'])} vacíos.")
        if r["campos_vacios"]:
            print("  Vacíos (pregunta solo los importantes; el resto va [POR CONFIRMAR]):")
            for c in r["campos_vacios"][:40]: print(f"   - {c}")


if __name__ == "__main__":
    main()
