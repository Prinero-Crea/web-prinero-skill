#!/usr/bin/env python3
"""master-web · seo.py — SEO y AEO de TODAS las páginas y los archivos para buscadores y asistentes de IA.

Uso:
  python seo.py <web>                                   revisa cada página y da el informe
  python seo.py <web> --dominio https://tudominio.com   además escribe sitemap.xml, robots.txt y llms.txt
  python seo.py <web> --dominio https://... --aplicar   y pone canonical, og:url y og:image absolutas en cada página

Revisa por página: title (único, 30-65), meta description (única, 70-160), un solo h1, canonical, Open Graph,
JSON-LD, imágenes con alt y medidas, enlaces internos rotos, páginas huérfanas (nadie las enlaza) y contenido
delgado (< 120 palabras). AEO: preguntas con respuesta directa, FAQPage, LocalBusiness, llms.txt y robots.txt
que no bloquea a los asistentes de IA (references/aeo.md). Las páginas con noindex no van al sitemap.
Guía: references/seo.md. No promete posiciones: deja la web legible para Google y para los asistentes de IA. El Máster IA."""
from __future__ import annotations

import argparse, re, sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

SALTAR = {"node_modules", "_next", "api", ".vercel", ".git", "insumos", "demos", ".master-web"}
BOTS_IA = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended"]


class Pagina(HTMLParser):
    def __init__(s):
        super().__init__()
        s.title = ""; s._t = False; s.meta = {}; s.h1 = 0; s.h1_txt = ""; s._h1 = False; s.links = []; s.imgs = []
        s.canon = ""; s.ld = 0; s.texto = []; s.skip = 0; s.lang = None
        s.ld_txt = ""; s._ld = False; s.preguntas = []; s._hq = None; s._esperando = None; s._p = None
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == "html": s.lang = a.get("lang")
        if tag == "title": s._t = True
        if tag == "meta": s.meta[(a.get("name") or a.get("property") or "").lower()] = a.get("content") or ""
        if tag == "h1": s.h1 += 1; s._h1 = True
        if tag == "a" and a.get("href"): s.links.append(a["href"])
        if tag == "img": s.imgs.append(a)
        if tag == "link" and (a.get("rel") or "").lower() == "canonical": s.canon = a.get("href") or ""
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json": s.ld += 1; s._ld = True
        if tag in ("h2", "h3"): s._hq = ""
        if tag == "p" and s._esperando is not None: s._p = ""
        if tag in ("script", "style"): s.skip += 1
    def handle_endtag(s, tag):
        if tag == "script": s._ld = False
        if tag in ("h2", "h3") and s._hq is not None:
            t = " ".join(s._hq.split()); s._hq = None
            if t.endswith("?"): s._esperando = t
        if tag == "p" and s._p is not None and s._esperando is not None:
            s.preguntas.append((s._esperando, len(s._p.split()))); s._esperando = None; s._p = None
        if tag == "title": s._t = False
        if tag == "h1": s._h1 = False
        if tag in ("script", "style"): s.skip -= 1
    def handle_data(s, d):
        if s._ld: s.ld_txt += d
        if s._hq is not None: s._hq += d
        if s._p is not None: s._p += d
        if s._t: s.title += d
        elif not s.skip:
            s.texto.append(d)
            if s._h1: s.h1_txt += d


def paginas(web: Path):
    for f in sorted(web.rglob("*.html")):
        if set(f.relative_to(web).parts) & SALTAR:
            continue
        yield f


def url_de(web: Path, f: Path, dominio: str) -> str:
    rel = f.relative_to(web).as_posix()
    if rel == "index.html": rel = ""
    elif rel.endswith("/index.html"): rel = rel[: -len("index.html")]
    return dominio.rstrip("/") + "/" + rel


def destino(web: Path, f: Path, href: str):
    u = urlparse(href)
    if u.scheme or u.netloc or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return None
    ruta = unquote(u.path)
    if not ruta: return None
    g = (web / ruta.lstrip("/")) if ruta.startswith("/") else (f.parent / ruta)
    g = Path(str(g.resolve()))
    return g / "index.html" if g.is_dir() or not g.suffix else g


def revisar(web: Path):
    datos, res = {}, []
    for f in paginas(web):
        p = Pagina(); p.feed(f.read_text(encoding="utf-8", errors="ignore")); datos[f.resolve()] = (f, p)
    enlazadas = set()
    for f, p in datos.values():
        for h in p.links:
            d = destino(web, f, h)
            if d is not None:
                enlazadas.add(d)
                if not d.exists():
                    res.append(("GRAVE", f"{f.relative_to(web).as_posix()}: enlace roto → {h}"))
    titulos, descs = {}, {}
    for k, (f, p) in datos.items():
        rel = f.relative_to(web).as_posix(); t = p.title.strip(); d = p.meta.get("description", "").strip()
        noindex = "noindex" in p.meta.get("robots", "")
        titulos.setdefault(t, []).append(rel); descs.setdefault(d, []).append(rel)
        if not t: res.append(("GRAVE", f"{rel}: sin title"))
        elif not 30 <= len(t) <= 65 and not noindex: res.append(("AVISO", f"{rel}: title de {len(t)} caracteres (ideal 30-65)"))
        if not d and not noindex: res.append(("AVISO", f"{rel}: sin meta description"))
        elif d and not 70 <= len(d) <= 160 and not noindex: res.append(("AVISO", f"{rel}: description de {len(d)} caracteres (ideal 70-160)"))
        if p.h1 != 1 and f.name != "404.html": res.append(("GRAVE", f"{rel}: {p.h1} h1 (debe haber uno)"))
        if not noindex and not p.canon: res.append(("AVISO", f"{rel}: sin canonical"))
        if not noindex and not p.meta.get("og:image"): res.append(("AVISO", f"{rel}: sin og:image"))
        sin_alt = [i.get("src", "?") for i in p.imgs if i.get("alt") is None]
        if sin_alt: res.append(("GRAVE", f"{rel}: {len(sin_alt)} imágenes sin alt"))
        palabras = len(" ".join(p.texto).split())
        es_contenido = not noindex and "/politicas/" not in "/" + rel and "carrito" not in rel and "gracias" not in rel
        if es_contenido and palabras < 120 and rel != "index.html" and f.name != "404.html":
            res.append(("AVISO", f"{rel}: contenido delgado ({palabras} palabras)"))
        if k not in enlazadas and rel != "index.html" and not noindex and f.name != "404.html":
            res.append(("AVISO", f"{rel}: página huérfana (ninguna otra la enlaza)"))
    # --- AEO: respuestas para asistentes de IA (references/aeo.md) ---
    for k, (f, p) in datos.items():
        rel = f.relative_to(web).as_posix()
        if "noindex" in p.meta.get("robots", "") or rel.startswith("tienda/") or f.name == "404.html":
            continue
        if not p.preguntas:
            res.append(("AVISO", f"{rel}: AEO · ningún título en forma de pregunta (¿…?) con su respuesta debajo"))
        largas = [q for q, n in p.preguntas if n > 50]
        if largas:
            res.append(("AVISO", f"{rel}: AEO · respuesta de más de 50 palabras bajo «{largas[0][:50]}»: la primera frase debe responder"))
        if len(p.preguntas) >= 2 and "FAQPage" not in p.ld_txt:
            res.append(("AVISO", f"{rel}: AEO · {len(p.preguntas)} preguntas sin FAQPage en JSON-LD"))
        if rel == "index.html" and not any(t in p.ld_txt for t in ("LocalBusiness", "Organization", "Store", "Restaurant", "Bakery")):
            res.append(("AVISO", "index.html: AEO · sin LocalBusiness u Organization (los asistentes no saben quién es el negocio)"))
    if not (web / "llms.txt").exists():
        res.append(("AVISO", "AEO · sin llms.txt (seo.py --dominio lo escribe)"))
    rob = web / "robots.txt"
    if rob.exists():
        texto_rob = rob.read_text(encoding="utf-8")
        bloqueados = [b for b in BOTS_IA if re.search(r"User-agent:\s*" + re.escape(b) + r"\s*\n\s*Disallow:\s*/\s*(\n|$)", texto_rob, re.I)]
        if bloqueados:
            res.append(("AVISO", f"AEO · robots.txt bloquea a {bloqueados}: confirma con el dueño que es a propósito"))
    for t, fs in titulos.items():
        if t and len(fs) > 1: res.append(("AVISO", f"title repetido en {len(fs)} páginas: «{t[:50]}»"))
    for d, fs in descs.items():
        if d and len(fs) > 1: res.append(("AVISO", f"description repetida en {len(fs)} páginas"))
    sin_ld = [f.relative_to(web).as_posix() for f, p in datos.values() if not p.ld and "noindex" not in p.meta.get("robots", "")]
    if sin_ld: res.append(("AVISO", f"páginas sin JSON-LD: {len(sin_ld)} {sin_ld[:4]}"))
    return datos, res


def escribir_archivos(web: Path, datos, dominio: str, negocio: str):
    hoy = date.today().isoformat()
    urls = [url_de(web, f, dominio) for f, p in datos.values()
            if "noindex" not in p.meta.get("robots", "") and f.name != "404.html"]
    urls.sort(key=lambda u: (u.count("/"), u))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += [f"  <url><loc>{u}</loc><lastmod>{hoy}</lastmod></url>" for u in urls]
    xml.append("</urlset>")
    (web / "sitemap.xml").write_text("\n".join(xml) + "\n", encoding="utf-8")
    ia = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in BOTS_IA)
    (web / "robots.txt").write_text("# Buscadores y asistentes de IA pueden leer y citar esta web (AEO). Para bloquear uno, cambia Allow por Disallow.\n"
                                    + ia + f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /tienda/carrito/\n\nSitemap: {dominio.rstrip('/')}/sitemap.xml\n", encoding="utf-8")
    inicio = next((p for f, p in datos.values() if f.relative_to(web).as_posix() == "index.html"), None)
    nombre = negocio or (inicio.title.split("·")[0].strip() if inicio else "Sitio")
    resumen = inicio.meta.get("description", "") if inicio else ""
    lineas = [f"# {nombre}", "", f"> {resumen}" if resumen else "", "", "## Páginas"]
    for f, p in datos.values():
        if "noindex" in p.meta.get("robots", "") or f.name == "404.html": continue
        lineas.append(f"- [{p.title.strip() or f.stem}]({url_de(web, f, dominio)}): {p.meta.get('description', '').strip()}")
    (web / "llms.txt").write_text("\n".join(l for l in lineas if l is not None) + "\n", encoding="utf-8")
    return len(urls)


def aplicar(web: Path, datos, dominio: str):
    cambiadas = 0
    for f, p in datos.values():
        if "noindex" in p.meta.get("robots", ""): continue
        h = f.read_text(encoding="utf-8"); orig = h; url = url_de(web, f, dominio)
        if not p.canon:
            h = h.replace("</head>", f'<link rel="canonical" href="{url}">\n</head>', 1)
        if not p.meta.get("og:url"):
            h = h.replace("</head>", f'<meta property="og:url" content="{url}">\n</head>', 1)
        ogi = p.meta.get("og:image", "")
        if ogi and not ogi.startswith("http"):
            absoluta = (web / ogi.lstrip("/")) if ogi.startswith("/") else (f.parent / ogi)
            try:
                rel = Path(str(absoluta.resolve())).relative_to(web.resolve()).as_posix()
                h = re.sub(r'(<meta[^>]+property="og:image"[^>]+content=")' + re.escape(ogi) + '"', lambda m: m.group(1) + dominio.rstrip("/") + "/" + rel + '"', h)
            except ValueError:
                pass
        if h != orig:
            f.write_text(h, encoding="utf-8", newline="\n"); cambiadas += 1
    return cambiadas


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("web"); ap.add_argument("--dominio", default=""); ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--negocio", default="")
    a = ap.parse_args(argv)
    web = Path(a.web)
    if (web / "out" / "index.html").exists(): web = web / "out"
    if not (web / "index.html").exists():
        print(f"❌ No hay index.html en {web}"); return 1
    if a.dominio and not a.dominio.startswith("https://"):
        print("❌ --dominio debe empezar por https://"); return 1
    datos, res = revisar(web)
    if a.dominio:
        if a.aplicar:
            n = aplicar(web, datos, a.dominio)
            print(f"✅ canonical, og:url y og:image absolutas: {n} páginas actualizadas")
            datos, res = revisar(web)
        n = escribir_archivos(web, datos, a.dominio, a.negocio)
        print(f"✅ sitemap.xml ({n} URLs), robots.txt y llms.txt escritos")
        datos, res = revisar(web)  # otra vez, ya con los archivos escritos
    for nivel, m in res:
        print(("❌" if nivel == "GRAVE" else "⚠️ ") + f" {nivel:5} {m}")
    g = sum(1 for n, _ in res if n == "GRAVE")
    print(f"\nSEO: {len(datos)} páginas · {g} graves · {len(res) - g} avisos")
    if not a.dominio:
        print("Con el dominio definitivo: --dominio https://... --aplicar (y en Search Console el dueño envía el sitemap).")
    return 1 if g else 0


if __name__ == "__main__":
    sys.exit(main())
