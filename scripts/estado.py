#!/usr/bin/env python3
"""master-web · estado.py — fase y datos de la web en curso (.master-web/estado.json).

El mod master-web lee este archivo para pintar la banda y para bloquear el deploy a
producción cuando la última auditoría tiene fallos graves.

Uso:
  python estado.py ver
  python estado.py fase <1-8>                 # avanza o vuelve a una fase
  python estado.py set clave=valor [...]      # negocio=..., modo=..., carpeta=..., url=...
  python estado.py reset
Opción global: --raiz <carpeta del proyecto> (por defecto, la carpeta actual).
"""
import argparse, json, sys
from datetime import datetime
from pathlib import Path

FASES = ["Brief", "Referente", "Concepto", "Dirección de arte", "Piezas gráficas",
         "Construcción", "Auditoría y crítica", "Publicación"]


def ruta(raiz="."):
    return Path(raiz) / ".master-web" / "estado.json"


def leer(raiz="."):
    p = ruta(raiz)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"fase": 1, "nombre": FASES[0]}


def guardar(datos, raiz="."):
    p = ruta(raiz)
    p.parent.mkdir(parents=True, exist_ok=True)
    datos["actualizado"] = datetime.now().isoformat(timespec="seconds")
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    return datos


def fase(n, raiz="."):
    if not 1 <= n <= len(FASES):
        raise SystemExit(f"fase fuera de rango (1-{len(FASES)})")
    d = leer(raiz)
    d["fase"], d["nombre"] = n, FASES[n - 1]
    hist = d.setdefault("historial", [])
    hist.append({"fase": n, "fecha": datetime.now().isoformat(timespec="seconds")})
    d["historial"] = hist[-30:]
    return guardar(d, raiz)


def fijar(pares, raiz="."):
    d = leer(raiz)
    for par in pares:
        if "=" not in par:
            raise SystemExit(f"usa clave=valor (recibí {par!r})")
        k, v = par.split("=", 1)
        d[k.strip()] = v.strip()
    return guardar(d, raiz)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ver")
    f = sub.add_parser("fase"); f.add_argument("n", type=int)
    s = sub.add_parser("set"); s.add_argument("pares", nargs="+")
    sub.add_parser("reset")
    a = ap.parse_args()
    if a.cmd == "ver":
        d = leer(a.raiz)
    elif a.cmd == "fase":
        d = fase(a.n, a.raiz)
    elif a.cmd == "set":
        d = fijar(a.pares, a.raiz)
    else:
        d = guardar({"fase": 1, "nombre": FASES[0]}, a.raiz)
    print(json.dumps(d, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
