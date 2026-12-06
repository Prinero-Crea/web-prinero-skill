#!/usr/bin/env python3
"""master-web · arma_equipo.py — decide qué agentes necesita ESTA web y solo crea esos.

Lee el pedido (banderas) y escribe:
  <raiz>/.claude/agents/mw-*.md   solo los agentes elegidos (quedan para las próximas sesiones)
  <raiz>/.master-web/equipo.json  el equipo, las olas en paralelo y el prompt para lanzar cada uno

Uso:
  python arma_equipo.py --raiz . --web mi-web [--referente URL_o_ruta ...] [--sin-textos]
                        [--piezas] [--stack estatica|next] [--publicar] [--sin-firma] [--pocos-datos]
                        [--tienda --pago whatsapp|links|wompi|mercadopago|stripe] [--fotos-reales]

Los agentes se lanzan con la herramienta Agent (subagent_type general-purpose, o el nombre mw-* si la
sesión ya los cargó), en el orden de las olas; los de una misma ola van en UN solo mensaje.
"""
import argparse, json, shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
AGENTES = SKILL / "agentes"


def decidir(a):
    """Devuelve [(agente, motivo)] en el orden en que se lanzan, y las olas."""
    elegidos = []
    if a.referente:
        elegidos.append(("mw-referentes", f"{len(a.referente)} referente(s) para medir"))
    if not a.referente or a.pocos_datos:
        elegidos.append(("mw-investigador", "sin referente: buscar competencia y espacio libre" if not a.referente else "brief con pocos datos"))
    if a.sin_textos:
        elegidos.append(("mw-copy", "el cliente no trae textos"))
    if a.piezas:
        elegidos.append(("mw-piezas", "faltan imágenes: se generan con Higgsfield o Magnific"))
    if a.fotos_reales:
        elegidos.append(("mw-fotos", "hay fotos reales del negocio para adecuar o remasterizar"))
    elegidos.append(("mw-constructor", f"construye en modo {a.stack}"))
    if not a.sin_firma:
        elegidos.append(("mw-motion", "hay momento firma que implementar"))
    if a.tienda:
        elegidos.append(("mw-tienda", f"tienda con catálogo, pago: {a.pago}"))
    elegidos.append(("mw-seo-cro", "SEO, AEO y conversión en todas las páginas (siempre)"))
    elegidos.append(("mw-critico", "crítica independiente (siempre)"))
    if a.publicar:
        elegidos.append(("mw-desplegador", "el pedido incluye publicar en Vercel"))

    nombres = [n for n, _ in elegidos]
    olas = []
    o1 = [n for n in ("mw-referentes", "mw-investigador") if n in nombres]
    if o1: olas.append({"ola": 1, "antes": "fase 2 (referente o mercado)", "agentes": o1})
    olas.append({"ola": len(olas) + 1, "antes": "fases 3-4: el hilo principal decide concepto y DESIGN.md", "agentes": []})
    o3 = [n for n in ("mw-copy", "mw-piezas", "mw-fotos") if n in nombres]
    if o3: olas.append({"ola": len(olas) + 1, "antes": "fase 5 (textos y piezas en paralelo)", "agentes": o3})
    olas.append({"ola": len(olas) + 1, "antes": "fase 6", "agentes": ["mw-constructor"]})
    o6 = [n for n in ("mw-motion", "mw-tienda") if n in nombres]
    if o6: olas.append({"ola": len(olas) + 1, "antes": "fase 6 (momento firma y tienda, en paralelo)", "agentes": o6})
    olas.append({"ola": len(olas) + 1, "antes": "fase 7 (SEO, AEO y CRO antes del crítico)", "agentes": ["mw-seo-cro"]})
    olas.append({"ola": len(olas) + 1, "antes": "fase 7 (bucle crítico, máximo 3 vueltas)", "agentes": ["mw-critico"]})
    if "mw-desplegador" in nombres: olas.append({"ola": len(olas) + 1, "antes": "fase 8 (con OK del dueño)", "agentes": ["mw-desplegador"]})
    return elegidos, olas


def prompt_de(nombre, a, raiz):
    rel = f".claude/agents/{nombre}.md"
    extra = {
        "mw-referentes": f" Referentes: {', '.join(a.referente)}.",
        "mw-constructor": f" Modo: {a.stack}." + (" Deja un enlace 'Tienda' en el menú: mw-tienda la arma." if a.tienda else ""),
        "mw-tienda": f" Pago: {a.pago}. Hoja de productos: insumos/productos.csv.",
        "mw-desplegador": " Solo preview salvo que este mensaje diga que el dueño aprobó producción.",
    }.get(nombre, "")
    return (f"Eres {nombre}. Lee y sigue {rel} (en {raiz}). Skill: {SKILL}. Proyecto: {raiz}. "
            f"Web: {a.web}. Fuente de verdad: DESIGN.md y .master-web/estado.json.{extra} "
            f"Devuelve la respuesta corta que pide tu archivo, sin volcar archivos.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--web", default="mi-web", help="carpeta de la web dentro de la raíz")
    ap.add_argument("--referente", nargs="*", default=[])
    ap.add_argument("--sin-textos", action="store_true")
    ap.add_argument("--piezas", action="store_true")
    ap.add_argument("--stack", choices=["estatica", "next"], default="estatica")
    ap.add_argument("--publicar", action="store_true")
    ap.add_argument("--sin-firma", action="store_true")
    ap.add_argument("--pocos-datos", action="store_true")
    ap.add_argument("--tienda", action="store_true", help="vende en línea: catálogo, carrito y pagos (references/tienda.md)")
    ap.add_argument("--pago", choices=["whatsapp", "links", "wompi", "mercadopago", "stripe"], default="whatsapp")
    ap.add_argument("--fotos-reales", action="store_true", help="hay fotos reales en insumos/fotos para adecuar")
    ap.add_argument("--solo-plan", action="store_true", help="no copia archivos, solo imprime")
    a = ap.parse_args()

    raiz = Path(a.raiz).resolve()
    elegidos, olas = decidir(a)
    destino = raiz / ".claude" / "agents"
    if not a.solo_plan:
        destino.mkdir(parents=True, exist_ok=True)
        for n, _ in elegidos:
            shutil.copyfile(AGENTES / f"{n}.md", destino / f"{n}.md")
    equipo = {
        "web": a.web, "stack": a.stack, "referentes": a.referente,
        "agentes": [{"nombre": n, "motivo": m, "prompt": prompt_de(n, a, raiz)} for n, m in elegidos],
        "no_armados": sorted({p.stem for p in AGENTES.glob("mw-*.md")} - {n for n, _ in elegidos}),
        "olas": olas,
    }
    if not a.solo_plan:
        (raiz / ".master-web").mkdir(parents=True, exist_ok=True)
        (raiz / ".master-web" / "equipo.json").write_text(json.dumps(equipo, ensure_ascii=False, indent=2), encoding="utf-8")
        sys.path.insert(0, str(Path(__file__).parent))
        import estado
        estado.fijar([f"modo={'con referente' if a.referente else 'sin referente'} · {a.stack}",
                      f"carpeta={a.web}", f"agentes={len(elegidos)}"], raiz)

    print(f"Equipo para esta web: {len(elegidos)} agentes (de {len(elegidos) + len(equipo['no_armados'])} posibles)")
    for n, m in elegidos:
        print(f"  + {n:16} {m}")
    if equipo["no_armados"]:
        print("  No se arman: " + ", ".join(equipo["no_armados"]))
    print("\nOlas (los agentes de una ola van en UN solo mensaje, en paralelo):")
    for o in olas:
        print(f"  Ola {o['ola']}: {', '.join(o['agentes']) or '(hilo principal)'} — {o['antes']}")
    if not a.solo_plan:
        print(f"\nCopiados a {destino} · plan en {raiz / '.master-web' / 'equipo.json'}")


if __name__ == "__main__":
    main()
