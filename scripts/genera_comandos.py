#!/usr/bin/env python3
"""genera_comandos.py · Master Web

Una sola fuente: catalogo/catalogo.json. De ahí salen:
  - mods/master-web/hooks/catalogo.ts  (comandos /mw- y panel del mod)
  - references/estilos.md             (lo que lee la skill)
  - demos/catalogo.js                 (la galería de demos)

Uso:  python scripts/genera_comandos.py [--revisar]
      --revisar  no escribe nada; falla si algún archivo generado está desactualizado o falta una demo.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
REPO = SKILL.parent.parent.parent
CATALOGO = SKILL / "catalogo" / "catalogo.json"
SALIDA_TS = REPO / "mods" / "master-web" / "hooks" / "catalogo.ts"
SALIDA_MD = SKILL / "references" / "estilos.md"
SALIDA_JS = REPO / "demos" / "catalogo.js"
DEMOS = REPO / "demos"

COMANDOS_FIJOS = {"mw-catalogo", "mw-estilo", "mw-efecto", "mw-goal", "mw-loop",
                  "mw-tienda", "mw-pagos", "mw-seo", "mw-aeo", "mw-cro", "mw-fotos"}  # módulos de negocio (hooks/modulos.ts)


def cargar(ruta: Path = CATALOGO) -> dict:
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    familias = {f["id"] for f in datos["familias"]}
    vistos: set[str] = set()
    for p in datos["piezas"]:
        for campo in ("id", "familia", "nombre", "cuando", "prompt", "estado"):
            if not p.get(campo):
                raise ValueError(f"pieza {p.get('id', '?')}: falta «{campo}»")
        if p["familia"] not in familias:
            raise ValueError(f"pieza {p['id']}: familia desconocida «{p['familia']}»")
        if p["id"] in vistos:
            raise ValueError(f"pieza repetida: {p['id']}")
        if p["estado"] not in ("listo", "receta"):
            raise ValueError(f"pieza {p['id']}: estado debe ser listo o receta")
        vistos.add(p["id"])
        p["comando"] = "mw-" + p["id"]
        p["demo"] = f"demos/{p['familia']}/{p['id']}.html"
        if p["comando"] in COMANDOS_FIJOS:
            raise ValueError(f"pieza {p['id']}: su comando choca con uno fijo")
    return datos


def demos_faltantes(datos: dict) -> list[str]:
    return [p["demo"] for p in datos["piezas"] if not (REPO / p["demo"]).exists()]


def a_ts(datos: dict) -> str:
    cuerpo = json.dumps({"familias": datos["familias"], "piezas": [
        {k: p[k] for k in ("id", "familia", "nombre", "cuando", "prompt", "estado", "comando", "demo")}
        for p in datos["piezas"]]}, ensure_ascii=False, indent=2)
    return (
        "// ARCHIVO GENERADO por .claude/skills/master-web/scripts/genera_comandos.py desde catalogo/catalogo.json.\n"
        "// No lo edites a mano: cambia el JSON y vuelve a correr el script.\n\n"
        "export type Familia = { id: string; nombre: string; descripcion: string }\n"
        "export type Pieza = { id: string; familia: string; nombre: string; cuando: string; prompt: string;"
        " estado: 'listo' | 'receta'; comando: string; demo: string }\n\n"
        f"export const CATALOGO: {{ familias: Familia[]; piezas: Pieza[] }} = {cuerpo}\n"
    )


def a_js(datos: dict) -> str:
    cuerpo = json.dumps({"familias": datos["familias"], "piezas": [
        {k: p[k] for k in ("id", "familia", "nombre", "cuando", "estado", "comando", "demo")}
        for p in datos["piezas"]]}, ensure_ascii=False, indent=1)
    return "// Generado por genera_comandos.py: no editar a mano.\nwindow.MW_CATALOGO = " + cuerpo + ";\n"


def a_md(datos: dict) -> str:
    l = [
        "# Catálogo de estilos y efectos",
        "",
        "> Archivo generado desde `catalogo/catalogo.json` con `scripts/genera_comandos.py`. Cambia el JSON, no este archivo.",
        "",
        "Un estilo es una dirección de arte de partida, no una plantilla: el concepto de cada web sigue saliendo del",
        "negocio (`conceptos.md`). Los efectos son piezas de movimiento; cada uno respeta `motion.md` (un solo momento",
        "firma, reduced-motion, solo transform/opacity). Cada pieza tiene una demo viva en `demos/` y un comando en el mod:",
        "`/mw-catalogo` (panel), `/mw-estilo <id>`, `/mw-efecto <id>` o el atajo `/mw-<id>`.",
        "",
        "**Estado:** `listo` = hay código en `plantillas/base/` o es solo dirección de arte; `receta` = el constructor lo",
        "escribe siguiendo el prompt (la demo sirve de referencia).",
        "",
    ]
    for f in datos["familias"]:
        piezas = [p for p in datos["piezas"] if p["familia"] == f["id"]]
        if not piezas:
            continue
        l += [f"## {f['nombre']}", "", f["descripcion"], "", "| Pieza | Cuándo | Estado | Comando | Demo |", "|---|---|---|---|---|"]
        for p in piezas:
            l.append(f"| **{p['nombre']}** | {p['cuando']} | {p['estado']} | `/{p['comando']}` | `{p['demo']}` |")
        l.append("")
        for p in piezas:
            l += [f"### {p['nombre']} · `{p['id']}`", "```", p["prompt"], "```", ""]
    l += [
        "## Reglas para cualquier efecto",
        "- Uno es el momento firma; los demás no compiten con él (si dudas, quítalo).",
        "- Todo efecto con imágenes o video de IA: estima el costo antes y muestra el oficio, nunca personas reales del negocio.",
        "- Movimiento reducido y sin JavaScript: contenido completo y quieto.",
        "- Efectos de cursor solo con `(hover: hover) and (pointer: fine)`.",
        "- Peso: video ≤ 2 MB, secuencias ≤ 1 MB (72 cuadros WebP de 1600 px rondan 800 KB).",
        "- Después de agregarlo: `audita_web.py` en 0 graves y el crítico vuelve a mirar el movimiento.",
        "",
    ]
    return "\n".join(l)


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    revisar = "--revisar" in argv
    datos = cargar()
    salidas = {SALIDA_TS: a_ts(datos), SALIDA_MD: a_md(datos), SALIDA_JS: a_js(datos)}
    errores = []
    for ruta, texto in salidas.items():
        if revisar:
            if not ruta.exists() or ruta.read_text(encoding="utf-8") != texto:
                errores.append(f"desactualizado: {ruta.relative_to(REPO)}")
        else:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(texto, encoding="utf-8", newline="\n")
    faltan = demos_faltantes(datos)
    if faltan:
        errores += [f"falta demo: {d}" for d in faltan]
    n = len(datos["piezas"])
    if errores:
        print("\n".join(errores))
        print(f"{n} piezas · {len(errores)} problemas")
        return 1 if revisar else 0
    print(f"{n} piezas · {len(datos['familias'])} familias · generados: catalogo.ts, estilos.md, catalogo.js")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
