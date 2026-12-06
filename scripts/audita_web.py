#!/usr/bin/env python3
"""master-web · audita_web.py — auditoría de una web antes de entregarla o publicarla.

Uso: python audita_web.py <carpeta> [--json] [--raiz <proyecto>] [--no-estado]
- <carpeta>: la carpeta con index.html (estática) o la raíz de un Next.js exportado (usa out/).
- Guarda el resumen en <raiz>/.master-web/estado.json (lo lee el mod para bloquear --prod).
Sale con código 1 si hay fallos GRAVES. El Máster IA."""
import sys, re, json, argparse
from datetime import datetime
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

FRASES_PLANTILLA = [
    "llevamos tu negocio al siguiente nivel", "al siguiente nivel", "elevamos tu marca", "soluciones integrales",
    "soluciones innovadoras", "transformamos tu futuro", "somos apasionados", "equipo de profesionales altamente",
    "lorem ipsum", "tu socio estratégico", "experiencia única", "calidad y compromiso", "a la vanguardia",
    "de vanguardia", "descubre el poder", "revoluciona tu", "sumérgete en", "potencia tu negocio",
    "en el corazón de", "más que un negocio", "tu mejor aliado", "sin igual",
]
PREMIOS = re.compile(r"(premio|award|ganador|galardon|certificad)", re.I)
CIFRAS = re.compile(r"\b\d{2,}\s*(\+|%|clientes|años|proyectos|reseñas)", re.I)
MORADO = re.compile(r"linear-gradient\([^)]*(purple|violet|#7c3aed|#8b5cf6|#a855f7|#6366f1|#9333ea)[^)]*\)", re.I)
EASE_LITERAL = re.compile(r"(transition|animation)(-timing-function)?\s*:[^;}]*\b(ease-in-out|ease-in|ease)\b(?!-)", re.I)
KEYFRAMES = re.compile(r"@keyframes\s+[\w-]+\s*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", re.I)
PROP_LAYOUT = re.compile(r"(?<![\w-])(width|height|top|left|right|bottom|margin(-\w+)?)\s*:", re.I)
CTA = re.compile(r'<(a|button)\b[^>]*?(href="[^"]*(wa\.me/|api\.whatsapp|tel:|mailto:|#(pedido|reserv|contact|cotiz|compr|agend)|tienda|carrito|reserv|agenda|calendly)|type="submit")', re.I)
BOTONES_GENERICOS = {"enviar", "click aquí", "clic aquí", "haz clic aquí", "aquí", "más información", "mas informacion",
                     "leer más", "ver más", "submit", "click here", "learn more", "saber más"}
SALTAR_DIR = {"node_modules", "_next", "api", ".vercel", ".git", "insumos", "demos"}
DURACION = re.compile(r"(transition|animation)(-duration)?\s*:[^;}]*?(\d+(?:\.\d+)?)(ms|s)\b", re.I)


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.h1 = 0; s.imgs = []; s.meta = {}; s.title = ""; s._t = False
        s.lang = None; s.links = []; s.text = []; s.skip = 0; s.h_levels = []; s.ids = set()
        s.rels = []; s.scripts = []; s.ldjson = 0; s._ld = False; s.estilos = []; s.fuentes_src = []
        s.acciones = []; s._acc = None; s.forms = []; s.ld_textos = []
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag in ("a", "button"): s._acc = [tag, a.get("href", "") or "", ""]
        if tag == "form": s.forms.append(0)
        if tag in ("input", "select", "textarea") and s.forms and (a.get("type") or "").lower() not in ("hidden", "submit", "button"): s.forms[-1] += 1
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json": s._ld = True
        if a.get("id"): s.ids.add(a["id"])
        if tag == "html": s.lang = a.get("lang")
        if tag == "h1": s.h1 += 1
        if tag in ("h1", "h2", "h3", "h4"): s.h_levels.append(int(tag[1]))
        if tag == "img": s.imgs.append(a)
        if tag == "source" and a.get("srcset"): s.fuentes_src.append(a["srcset"].split()[0])
        if tag == "meta": s.meta[(a.get("name") or a.get("property") or "").lower()] = a.get("content", "")
        if tag == "title": s._t = True
        if tag == "a": s.links.append(a.get("href", ""))
        if tag == "link": s.rels.append(((a.get("rel") or "").lower(), a.get("href", "")))
        if tag == "script":
            if (a.get("type") or "").lower() == "application/ld+json": s.ldjson += 1
            if a.get("src"): s.scripts.append(a["src"])
        if tag in ("script", "style"): s.skip += 1
    def handle_endtag(s, tag):
        if tag in ("a", "button") and s._acc: s.acciones.append(tuple(s._acc)); s._acc = None
        if tag == "script": s._ld = False
        if tag == "title": s._t = False
        if tag in ("script", "style"): s.skip -= 1
    def handle_data(s, d):
        if s._acc is not None: s._acc[2] += d
        if s._ld: s.ld_textos.append(d)
        if s._t: s.title += d
        elif not s.skip: s.text.append(d)


def es_local(url):
    if not url or url.startswith(("#", "mailto:", "tel:", "data:", "javascript:")): return False
    u = urlparse(url)
    return not u.scheme and not u.netloc


def resolver(base, url):
    ruta = unquote(urlparse(url).path)
    if not ruta: return None
    return (base / ruta.lstrip("/")) if ruta.startswith("/") else (base / ruta)


def carpeta_publicable(carpeta):
    base = Path(carpeta)
    if (base / "index.html").exists(): return base
    for sub in ("out", "dist", "build", "public"):
        if (base / sub / "index.html").exists(): return base / sub
    return base


def auditar(carpeta):
    base = carpeta_publicable(carpeta)
    res = []
    def add(n, m): res.append((n, m))
    idx = base / "index.html"
    if not idx.exists():
        add("GRAVE", f"No existe index.html en {base} (para Next.js: next build con output: 'export' genera out/)"); return res
    html = idx.read_text(encoding="utf-8", errors="ignore")
    archivos_css = [p for p in base.rglob("*.css") if "node_modules" not in p.parts]
    css = "".join(p.read_text(encoding="utf-8", errors="ignore") for p in archivos_css)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)  # los comentarios no cuentan
    p = P(); p.feed(html)
    texto = " ".join(p.text); bajo = (texto + " " + html).lower()
    todo = css + re.sub(r"<!--.*?-->", "", html, flags=re.S)

    # --- Básicos ---
    add("OK" if (p.lang or "").startswith("es") else "GRAVE", f'lang="{p.lang}" ' + ("(español)" if (p.lang or "").startswith("es") else "→ debe ser es"))
    add("OK" if 10 <= len(p.title.strip()) <= 65 else "AVISO", f"title ({len(p.title.strip())} caracteres, ideal 10-65)")
    d = p.meta.get("description", "")
    add("OK" if 50 <= len(d) <= 170 else "AVISO", f"meta description ({len(d)} caracteres, ideal 50-170)")
    add("OK" if "viewport" in p.meta else "GRAVE", "meta viewport" + ("" if "viewport" in p.meta else " ausente (se ve mal en celular)"))
    add("OK" if p.h1 == 1 else "GRAVE", f"h1: {p.h1} (debe ser exactamente 1)")
    saltos = [(a, b) for a, b in zip(p.h_levels, p.h_levels[1:]) if b - a > 1]
    add("OK" if not saltos else "AVISO", "jerarquía de títulos " + ("sin saltos" if not saltos else f"con saltos {saltos[:3]}"))

    # --- SEO social y señales para buscadores e IA ---
    og = [k for k in ("og:title", "og:description", "og:image") if p.meta.get(k)]
    add("OK" if len(og) == 3 else "AVISO", f"Open Graph: {len(og)}/3 (og:title, og:description, og:image; así se ve al compartir por WhatsApp)")
    ogi = p.meta.get("og:image", "")
    if ogi and not ogi.startswith("http"):
        add("AVISO", f"og:image relativa ({ogi}): WhatsApp y redes necesitan URL absoluta; ponla con el dominio al publicar")
    add("OK" if p.ldjson else "AVISO", "JSON-LD (LocalBusiness u Organization) " + ("presente" if p.ldjson else "ausente"))
    canon = [h for r, h in p.rels if r == "canonical"]
    add("OK" if canon else "AVISO", "canonical " + ("presente" if canon else "ausente (seo.py --dominio la pone en todas las páginas)"))
    rels = {r for r, _ in p.rels}
    add("OK" if any("icon" in r for r in rels) else "AVISO", "favicon " + ("presente" if any("icon" in r for r in rels) else "ausente"))
    add("OK" if "theme-color" in p.meta else "AVISO", "meta theme-color " + ("presente" if "theme-color" in p.meta else "ausente"))

    # --- Contenido honesto ---
    wa = [l for l in p.links if "wa.me/" in l or "api.whatsapp.com" in l]
    add("OK" if wa else "AVISO", f"enlaces de WhatsApp: {len(wa)}" + ("" if wa else " (el cliente latino escribe por WhatsApp)"))
    if wa and any(re.search(r"wa\.me/\D*$|wa\.me/0+\b|wa\.me/\?", l) for l in wa):
        add("GRAVE", "enlace wa.me sin número válido")
    malas = [f for f in FRASES_PLANTILLA if f in bajo]
    add("OK" if not malas else "GRAVE", "frases de plantilla: " + (", ".join(malas) if malas else "ninguna"))
    pend = re.findall(r"\[POR CONFIRMAR[^\]]*\]", html, flags=re.I)
    add("OK" if not pend else "AVISO", f"pendientes por confirmar con el dueño: {len(pend)}" + (f" → {pend[:5]}" if pend else ""))
    sospechosas = [m.group(0) for m in CIFRAS.finditer(texto)]
    add("OK" if not sospechosas else "AVISO", f"cifras en texto (verifica que cada una tenga fuente): {sospechosas[:5] if sospechosas else 'ninguna'}")
    if PREMIOS.search(texto):
        add("AVISO", "menciona premios/certificados: confirma que sean reales")

    # --- Imágenes y archivos ---
    sin_alt = [i.get("src", "?") for i in p.imgs if i.get("alt") is None or (not i.get("alt").strip() and i.get("role") != "presentation")]
    add("OK" if not sin_alt else "GRAVE", f"imágenes: {len(p.imgs)}, sin alt: {len(sin_alt)} {sin_alt[:3]}")
    sin_dim = [i.get("src", "?") for i in p.imgs if not (i.get("width") and i.get("height"))]
    add("OK" if not sin_dim else "AVISO", f"imágenes sin width/height (saltos de layout, CLS): {len(sin_dim)} {sin_dim[:3]}")
    if len(p.imgs) > 2:
        sin_lazy = [i.get("src", "?") for i in p.imgs[2:] if (i.get("loading") or "") != "lazy"]
        add("OK" if not sin_lazy else "AVISO", f"imágenes bajo el pliegue sin loading=lazy: {len(sin_lazy)}")
    refs = [i.get("src", "") for i in p.imgs] + p.fuentes_src + p.scripts + [h for r, h in p.rels if r in ("stylesheet", "icon", "apple-touch-icon", "manifest")]
    faltan = []
    for r in refs:
        if es_local(r):
            f = resolver(base, r)
            if f is not None and not f.exists(): faltan.append(r)
    ogimg = p.meta.get("og:image", "")
    if es_local(ogimg):
        f = resolver(base, ogimg)
        if f is not None and not f.exists(): faltan.append(ogimg)
    add("OK" if not faltan else "GRAVE", "archivos enlazados que no existen: " + (str(faltan[:5]) if faltan else "ninguno"))
    anclas = [l[1:] for l in p.links if l.startswith("#") and len(l) > 1]
    rotas = [a for a in anclas if a not in p.ids]
    add("OK" if not rotas else "AVISO", "anclas internas rotas: " + (str(rotas[:5]) if rotas else "ninguna"))
    pesadas = [f"{f.name} ({f.stat().st_size // 1024} KB)" for f in base.rglob("*")
               if f.is_file() and f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif") and f.stat().st_size > 400_000]
    add("OK" if not pesadas else "AVISO", "imágenes de más de 400 KB: " + (", ".join(pesadas[:4]) if pesadas else "ninguna"))
    peso = sum(f.stat().st_size for f in base.rglob("*") if f.is_file() and "node_modules" not in f.parts and "_next" not in f.parts)
    add("OK" if peso < 2_500_000 else "AVISO", f"peso total: {peso / 1024:.0f} KB (ideal < 2.500 KB)")

    # --- Diseño y anti-genérico ---
    add("OK" if not MORADO.search(todo) else "GRAVE", "degradado morado: " + ("no" if not MORADO.search(todo) else "sí (look genérico de IA, AI-20)"))
    fuentes = set(f.strip().lower() for f in re.findall(r"font-family\s*:\s*([^;}{]+)", css, re.I) if not f.strip().startswith("var("))
    add("OK" if len(fuentes) >= 2 or "--font" in css or "--mw-font" in css else "AVISO", f"declaraciones font-family distintas: {len(fuentes)} (se esperan titular + cuerpo)")
    solo_default = fuentes and all(re.match(r"['\"]?(inter|roboto|arial|helvetica|system-ui|sans-serif)", f) for f in fuentes)
    if solo_default:
        add("AVISO", "solo fuentes por defecto (Inter/Roboto/sistema): sin decisión tipográfica (AI-21)")
    puros = re.findall(r"background(-color)?\s*:\s*(#000000|#000|#fff|#ffffff)\b", css, re.I)
    if puros:
        add("AVISO", f"fondos #000/#FFF puros: {len(puros)} (AI-24, usa un tono del concepto)")

    # --- Movimiento ---
    hay_rm = "prefers-reduced-motion" in todo
    hay_motion = bool(re.search(r"(transition|animation)\s*:", todo, re.I))
    add("OK" if hay_rm or not hay_motion else "GRAVE", "prefers-reduced-motion " + ("presente" if hay_rm else ("ausente con movimiento en la página" if hay_motion else "no aplica (sin movimiento)")))
    t_all = len(re.findall(r"transition\s*:\s*all\b", todo, re.I))
    add("OK" if not t_all else "AVISO", f"transition: all → {t_all} (anima solo transform y opacity)")
    lit = len(EASE_LITERAL.findall(css))
    add("OK" if not lit else "AVISO", f"curvas literales ease/ease-in/ease-in-out: {lit} (usa --mw-arrive y compañía; AI-06)")
    layout = sum(len(PROP_LAYOUT.findall(k)) for k in KEYFRAMES.findall(css))
    add("OK" if not layout else "AVISO", f"@keyframes que animan propiedades de layout (width/top/margin…): {layout}")
    largas = [m.group(0)[:50] for m in DURACION.finditer(css)
              if (float(m.group(3)) * (1000 if m.group(4).lower() == "s" else 1)) > 1200]
    add("OK" if not largas else "AVISO", f"duraciones > 1,2 s: {len(largas)} (solo el momento firma puede ir lento)")
    infinitas = len(re.findall(r"animation[^;{}]*infinite", css, re.I))
    add("OK" if infinitas <= 1 else "AVISO", f"animaciones infinitas: {infinitas} (más de una = 'todo levita', AI-12)")
    if re.search(r"scale\(\s*0(\.0+)?\s*\)", css):
        add("AVISO", "scale(0) en una animación (AI-07): parte de 0.9-0.96")

    # --- Conversión (CRO): references/cro.md ---
    cuerpo = html.split("<body", 1)[-1]
    m = CTA.search(cuerpo)
    if not m:
        add("AVISO", "acción principal: no encontré ninguna (WhatsApp, llamar, comprar, reservar, formulario)")
    else:
        pos = m.start() / max(1, len(cuerpo))
        add("OK" if pos <= 0.35 else "AVISO", f"acción principal arriba en la página: {'sí' if pos <= 0.35 else 'no'} (primera al {pos:.0%} del contenido)")
    sin_texto = [l for l in wa if "text=" not in l]
    if wa:
        add("OK" if not sin_texto else "AVISO", f"WhatsApp con mensaje prellenado: {len(wa) - len(sin_texto)}/{len(wa)} (?text= dice de dónde viene el cliente)")
    genericos = sorted({t.strip().lower() for _, _, t in p.acciones if t.strip().lower() in BOTONES_GENERICOS})
    add("OK" if not genericos else "AVISO", "botones con texto genérico: " + (", ".join(genericos) if genericos else "ninguno"))
    largos = [n for n in p.forms if n > 5]
    if p.forms:
        add("OK" if not largos else "AVISO", f"formularios: {len(p.forms)}, con más de 5 campos: {len(largos)} (cada campo extra resta envíos)")

    # --- Tienda: references/tienda.md ---
    es_tienda = (base / "tienda" / "productos.json").exists() or '"Product"' in "".join(p.ld_textos)
    if es_tienda:
        faltan_pol = [s for s in ("envios", "cambios", "privacidad") if not (base / "tienda" / "politicas" / s / "index.html").exists()]
        add("OK" if not faltan_pol else "GRAVE", "tienda: políticas de envíos, cambios y privacidad " + ("presentes" if not faltan_pol else f"faltan {faltan_pol}"))

    # --- Las demás páginas (tienda, servicios, blog…) ---
    otras = [f for f in base.rglob("*.html") if f != idx and not set(f.relative_to(base).parts) & SALTAR_DIR]
    problemas, titulos = [], {}
    for f in otras:
        q = P(); q.feed(f.read_text(encoding="utf-8", errors="ignore")); rel = f.relative_to(base).as_posix()
        if not (q.lang or "").startswith("es"): problemas.append(f"{rel}: lang")
        if "viewport" not in q.meta: problemas.append(f"{rel}: viewport")
        if q.h1 != 1 and f.name != "404.html": problemas.append(f"{rel}: h1={q.h1}")
        if any(i.get("alt") is None for i in q.imgs): problemas.append(f"{rel}: imagen sin alt")
        for r in [i.get("src", "") for i in q.imgs] + q.scripts + [h for rr, h in q.rels if rr in ("stylesheet", "icon")]:
            if es_local(r):
                g = resolver(f.parent, r) if not r.startswith("/") else resolver(base, r)
                if g is not None and not g.exists(): problemas.append(f"{rel}: no existe {r}")
        titulos.setdefault(q.title.strip(), []).append(rel)
    if otras:
        add("OK" if not problemas else "GRAVE", f"otras páginas: {len(otras)} revisadas" + (f", problemas: {problemas[:6]}" if problemas else ", sin problemas básicos"))
        rep = [t for t, fs in titulos.items() if len(fs) > 1 or t == p.title.strip()]
        add("OK" if not rep else "AVISO", "títulos repetidos entre páginas: " + (str(rep[:3]) if rep else "ninguno"))
    return res


IGNORAR_HASH = {"piezas.json", ".vercel", ".master-web", ".claude", "node_modules", ".git", "__pycache__"}


def huella(carpeta):
    """sha256 de la carpeta publicable (rutas + contenido). despliega.py la compara antes de publicar."""
    import hashlib
    base = carpeta_publicable(carpeta)
    h = hashlib.sha256()
    for f in sorted(p for p in base.rglob("*") if p.is_file()):
        rel = f.relative_to(base)
        if set(rel.parts) & IGNORAR_HASH or f.name.startswith(".env"):
            continue
        h.update(str(rel).replace("\\", "/").encode()); h.update(f.read_bytes())
    return h.hexdigest()


def guardar_estado(raiz, res, carpeta):
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        import estado
        d = estado.leer(raiz)
        d["auditoria"] = {"graves": sum(1 for n, _ in res if n == "GRAVE"),
                          "avisos": sum(1 for n, _ in res if n == "AVISO"),
                          "carpeta": str(Path(carpeta).resolve()), "huella": huella(carpeta), "fecha": datetime.now().isoformat(timespec="seconds"),
                          "graves_detalle": [m for n, m in res if n == "GRAVE"]}
        estado.guardar(d, raiz)
    except Exception as e:  # la auditoría nunca falla por el estado
        print(f"(no pude guardar el estado: {e})", file=sys.stderr)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(); ap.add_argument("carpeta"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--raiz", default="."); ap.add_argument("--no-estado", action="store_true")
    a = ap.parse_args(); res = auditar(a.carpeta)
    if a.json: print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        icon = {"OK": "✅", "AVISO": "⚠️ ", "GRAVE": "❌"}
        for n, m in res: print(f"{icon[n]} {n:5} {m}")
    graves = sum(1 for n, _ in res if n == "GRAVE"); avisos = sum(1 for n, _ in res if n == "AVISO")
    if not a.no_estado: guardar_estado(a.raiz, res, a.carpeta)
    print(f"\nResultado: {graves} graves · {avisos} avisos · {len(res)} comprobaciones")
    sys.exit(1 if graves else 0)


if __name__ == "__main__":
    main()
