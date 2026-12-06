#!/usr/bin/env python3
"""master-web · nuevo_brief.py — crea DESIGN.md (brief, concepto, tokens, motion) y arranca el estado.
Uso: python nuevo_brief.py --negocio "Panadería La Esquina" --ciudad Envigado --oficio panadería \
        --whatsapp <NUMERO_CON_INDICATIVO> [--out carpeta_proyecto] [--referente URL ...] [--accion "pedir por WhatsApp"]
El Máster IA."""
import argparse, re, sys
from pathlib import Path
from urllib.parse import quote

PLANTILLA = """# DESIGN.md · {negocio}

## Brief
- Negocio: {negocio} ({oficio}) en {ciudad}
- Acción que debe hacer el visitante: {accion} → https://wa.me/{whatsapp}?text={mensaje}
- A quién le vende: [POR CONFIRMAR: cliente típico]
- Datos reales que tenemos: nombre, oficio, ciudad, WhatsApp
- Datos que faltan (NO inventar): [POR CONFIRMAR: horarios] · [POR CONFIRMAR: precios] · [POR CONFIRMAR: fotos reales] · [POR CONFIRMAR: dirección]
- Modo: {modo}
- Referentes: {referentes}

## Referentes / Mercado
(mw-referentes escribe aquí lo que se toma y lo que no; sin referente, mw-investigador escribe "Lo que todos hacen igual" y "El espacio libre")

## 3 conceptos (territorios distintos)
| # | Territorio | Idea en una frase | Originalidad 1-5 | Encaje 1-5 |
|---|---|---|---|---|
| 1 | nombre | | | |
| 2 | material del oficio | | | |
| 3 | lugar / gesto / proceso | | | |

**Ganador:** "La web es ___ y el momento firma es ___."

## Dirección de arte (tokens)
```css
:root {{
  --color-fondo: ;     /* nunca #FFF ni #000 puros */
  --color-texto: ;     /* contraste ≥ 4.5:1 con el fondo */
  --color-acento: ;
  --color-apoyo: ;
  --font-titular: ;    /* Google Fonts, justificada por el concepto */
  --font-cuerpo: ;
  --espacio: 8px;      /* escala: 1, 2, 3, 5, 8, 13 × espacio */
  --ancho-max: 72rem;
}}
```
- Por qué estas fuentes: ___
- Retícula y ritmo entre secciones: ___

## Movimiento
- Momento firma (único): qué se mueve ___ · disparador (carga/scroll/hover/clic) ___ · curva ___ · duración ___ ms
- Lo demás: `data-revela` en secciones, `.mw-mascara` en el titular, `.mw-press` en botones. Nada más se mueve.
- Movimiento reducido y sin JS: contenido completo y quieto.

## Secciones (una función por pantalla)
1. Hero: ___
2. ___
3. ___
4. Cierre con WhatsApp

## Piezas gráficas
(piezas.json: qué trae el cliente y qué se genera con Higgsfield/Magnific)

## Prueba anti-genérico
Marca los 10 ítems de references/anti-generico.md.

## Pendientes por confirmar con el dueño
(se llena con los [POR CONFIRMAR] de la página)
"""


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    for k in ("negocio", "ciudad", "oficio", "whatsapp"): ap.add_argument("--" + k, required=True)
    ap.add_argument("--out", default=".")
    ap.add_argument("--referente", nargs="*", default=[])
    ap.add_argument("--accion", default="escribir por WhatsApp")
    ap.add_argument("--ficha", default="", help="ficha-negocio.md: su contenido va a DESIGN.md como contexto")
    a = ap.parse_args()
    num = re.sub(r"\D", "", a.whatsapp)
    if len(num) < 10: raise SystemExit("WhatsApp inválido: usa código de país + número, solo dígitos (ej. <NUMERO_CON_INDICATIVO>)")
    msg = quote(f"Hola, vi la web de {a.negocio} y quiero más información")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    f = out / "DESIGN.md"
    if f.exists():
        raise SystemExit(f"{f} ya existe: no lo piso. Bórralo tú si quieres empezar de cero.")
    modo = "con referente" if a.referente else "sin referente"
    contexto = ""
    if a.ficha:
        fp = Path(a.ficha)
        if not fp.exists():
            raise SystemExit(f"No encontré la ficha {fp}")
        cuerpo = fp.read_text(encoding="utf-8")
        cuerpo = cuerpo.split("\n## ", 1)[1] if "\n## " in cuerpo else cuerpo
        contexto = "\n## Contexto del negocio (de la ficha)\n### " + cuerpo.strip().replace("\n## ", "\n### ") + "\n"
    texto = PLANTILLA.format(negocio=a.negocio, ciudad=a.ciudad, oficio=a.oficio, whatsapp=num, mensaje=msg,
                             accion=a.accion, modo=modo, referentes=", ".join(a.referente) or "ninguno")
    if contexto:
        texto = texto.replace("\n## Referentes / Mercado", contexto + "\n## Referentes / Mercado", 1)
    f.write_text(texto, encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).parent))
    import estado
    estado.fase(1, out)
    estado.fijar([f"negocio={a.negocio}", f"whatsapp={num}", f"modo={modo}"], out)
    print(f"Creado {f} · estado en {out / '.master-web' / 'estado.json'} (fase 1 Brief)")


if __name__ == "__main__":
    main()
