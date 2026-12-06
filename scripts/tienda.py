#!/usr/bin/env python3
"""master-web · tienda.py — tienda virtual con catálogo, fichas, carrito, políticas y pagos, desde una hoja de productos.

Uso:
  python tienda.py plantilla insumos/productos.csv          crea la hoja con las columnas y dos filas de ejemplo
  python tienda.py revisar insumos/productos.csv            valida la hoja sin construir nada
  python tienda.py construir <web> --productos insumos/productos.csv --negocio "Nombre"
                   [--whatsapp <NUMERO_CON_INDICATIVO>] [--pago whatsapp|links|wompi|mercadopago|stripe]
                   [--moneda COP] [--dominio https://tudominio.com] [--css ../estilos.css]

Qué deja en <web>/tienda/: catálogo con filtros, una ficha por producto (con JSON-LD Product), carrito,
página de gracias, políticas (envíos, cambios y retracto, privacidad, términos) y productos.json.
Con --pago wompi|mercadopago|stripe además copia <web>/api/checkout.js, api/webhook.js y vercel.json:
el precio se recalcula en el servidor y las llaves van en las variables de entorno de Vercel (las pone el dueño).

Reglas: nada de precios, stock ni reseñas inventados. Precio vacío = "[POR CONFIRMAR]" y ese producto se pide
por WhatsApp. Las políticas salen con [POR CONFIRMAR] donde falte un dato del dueño. El Máster IA."""
from __future__ import annotations

import argparse, csv, html, json, re, shutil, sys, unicodedata
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
PLANT = SKILL / "plantillas" / "tienda"
COLUMNAS = ["id", "nombre", "categoria", "precio", "precio_antes", "descripcion", "imagen", "alt", "stock",
            "variantes", "link_pago", "destacado"]
PAGOS = ("whatsapp", "links", "wompi", "mercadopago", "stripe")
PEND = "[POR CONFIRMAR]"
e = html.escape


def slug(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60] or "producto"


def numero(t: str):
    t = (t or "").strip()
    if not t or PEND.lower() in t.lower():
        return None
    t = re.sub(r"[^\d,.]", "", t)
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", t):  # 120.000 o 120,000
        t = re.sub(r"[.,]", "", t)
    t = t.replace(",", ".")
    return float(t) if "." in t else int(t)


def leer_hoja(ruta: Path):
    """Devuelve (productos, problemas). Cada problema: (nivel, texto)."""
    problemas, prods, vistos = [], [], set()
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = list(csv.DictReader(f))
    if not filas:
        return [], [("GRAVE", "la hoja no tiene productos")]
    faltan = [c for c in ("nombre", "precio") if c not in filas[0]]
    if faltan:
        return [], [("GRAVE", f"faltan columnas: {faltan} (usa: {', '.join(COLUMNAS)})")]
    for n, f in enumerate(filas, start=2):
        f = {k: (v or "").strip() for k, v in f.items() if k}
        if not f.get("nombre"):
            continue
        pid = slug(f.get("id") or f["nombre"])
        if pid in vistos:
            problemas.append(("GRAVE", f"fila {n}: id repetido «{pid}»")); continue
        vistos.add(pid)
        try:
            precio = numero(f.get("precio", ""))
            antes = numero(f.get("precio_antes", ""))
        except ValueError:
            problemas.append(("GRAVE", f"fila {n} ({f['nombre']}): precio no es un número")); continue
        if precio is None:
            problemas.append(("AVISO", f"{f['nombre']}: precio {PEND} → se pide por WhatsApp"))
        if antes is not None and precio is not None and antes <= precio:
            problemas.append(("AVISO", f"{f['nombre']}: precio_antes no es mayor que el precio; no se muestra")); antes = None
        stock_t = f.get("stock", "")
        stock = None if stock_t == "" else int(numero(stock_t) or 0)
        link = f.get("link_pago", "")
        if link and not link.startswith("https://"):
            problemas.append(("GRAVE", f"{f['nombre']}: link_pago debe empezar por https://")); link = ""
        if not f.get("imagen"):
            problemas.append(("AVISO", f"{f['nombre']}: sin imagen (pon la foto real en insumos/ y procésala con fotos.py)"))
        if not f.get("descripcion"):
            problemas.append(("AVISO", f"{f['nombre']}: sin descripción ({PEND})"))
        prods.append({
            "id": pid, "nombre": f["nombre"], "categoria": f.get("categoria") or "General",
            "precio": precio, "precio_antes": antes, "descripcion": f.get("descripcion") or PEND,
            "imagen": f.get("imagen", ""), "alt": f.get("alt") or f["nombre"], "stock": stock,
            "variantes": [v.strip() for v in f.get("variantes", "").split("|") if v.strip()],
            "link_pago": link, "destacado": f.get("destacado", "").lower() in ("si", "sí", "x", "1", "true"),
        })
    return prods, problemas


def dinero(n, moneda):
    if n is None:
        return "Precio por confirmar"
    if moneda == "COP":
        return "$" + f"{round(n):,}".replace(",", ".")
    return f"{n:,.2f} {moneda}"


def medidas(img: Path):
    try:
        from PIL import Image
        with Image.open(img) as im:
            return im.size
    except Exception:
        return (800, 800)


# ─── páginas ──────────────────────────────────────────────────────────────────────────────
def cabeza(titulo, desc, rel_raiz, canon, a, og_img=""):
    og_img = og_img or a.og
    ogt = ""
    if og_img:
        ogt = f'<meta property="og:image" content="{e(url_abs(a, og_img) or rel_raiz + og_img)}">\n'
    fav = f'<link rel="icon" href="{rel_raiz}{e(a.favicon)}">\n' if a.favicon else ""
    css = f'<link rel="stylesheet" href="{rel_raiz}{a.css}">\n' if a.css else ""
    can = f'<link rel="canonical" href="{e(canon)}">\n<meta property="og:url" content="{e(canon)}">\n' if canon else ""
    return f"""<!doctype html>
<html lang="es-CO">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#f6f1e8">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{ogt}{fav}{can}{css}<link rel="stylesheet" href="{rel_raiz}tienda/tienda.css">
"""


def barra(rel_raiz, a):
    return f"""<header class="mwt-barra"><a class="marca" href="{rel_raiz}index.html">{e(a.negocio)}</a>
<nav aria-label="Tienda"><a href="{rel_raiz}tienda/index.html">Tienda</a><a class="mwt-carrito-btn" href="{rel_raiz}tienda/carrito/index.html">Carrito <b data-carrito-n>0</b></a></nav></header>"""


def pie(rel_raiz, a):
    wa = f'<a href="https://wa.me/{a.whatsapp}">WhatsApp</a>' if a.whatsapp else ""
    links = "".join(f'<a href="{rel_raiz}tienda/politicas/{s}/index.html">{t}</a>' for s, t in POLITICAS_TIT)
    return f'<footer class="mwt-pie">{links}{wa}<span>Pagos: {e(NOMBRE_PAGO[a.pago])}</span></footer>'


def scripts(rel_tienda, base_js):
    return (f'<script>window.MW_BASE={json.dumps(base_js)}</script>\n<script src="{rel_tienda}productos.js"></script>\n'
            f'<script src="{rel_tienda}pago.js"></script>\n<script src="{rel_tienda}carrito.js" defer></script>')


def precio_html(p, moneda):
    if p["precio"] is None:
        return f'<p class="mwt-precio">{PEND.strip("[]").capitalize()}: pregunta por WhatsApp</p>'
    antes = f' <s>{dinero(p["precio_antes"], moneda)}</s>' if p["precio_antes"] else ""
    return f'<p class="mwt-precio">{dinero(p["precio"], moneda)}{antes}</p>'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def url_abs(a, ruta):
    return f"{a.dominio.rstrip('/')}/{ruta}" if a.dominio else ""


def img_tag(p, rel_raiz, web, cls="", lazy=True):
    if not p["imagen"]:
        return ""
    w, h = medidas(web / p["imagen"])
    lz = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'<img{cls} src="{rel_raiz}{e(p["imagen"])}" alt="{e(p["alt"])}" width="{w}" height="{h}"{lz} decoding="async">'


def pagina_catalogo(prods, a, web):
    cats = sorted({p["categoria"] for p in prods})
    filtros = "" if len(cats) < 2 else '<div class="mwt-filtros" role="group" aria-label="Filtrar por categoría"><button type="button" data-cat="*" aria-pressed="true">Todo</button>' + \
        "".join(f'<button type="button" data-cat="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats) + "</div>"
    orden = sorted(prods, key=lambda p: (not p["destacado"], p["nombre"]))
    tarjetas = []
    for i, p in enumerate(orden):
        agot = '<p class="mwt-agotado">Agotado</p>' if p["stock"] == 0 else ""
        tarjetas.append(f'<li class="mwt-card" data-cat="{e(p["categoria"])}"><a href="{p["id"]}/index.html">{img_tag(p, "../", web, lazy=i > 1)}'
                        f'<div class="info"><span class="cat">{e(p["categoria"])}</span><h2>{e(p["nombre"])}</h2>{precio_html(p, a.moneda)}{agot}</div></a></li>')
    desc = f"Catálogo de {a.negocio}: {', '.join(p['nombre'] for p in orden[:4])}. Pide por WhatsApp o paga en línea."[:165]
    lista = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": p["nombre"], **({"url": url_abs(a, f"tienda/{p['id']}/")} if a.dominio else {})}
        for i, p in enumerate(orden)]}
    return cabeza(f"Tienda de {a.negocio}: productos y precios", desc, "../", url_abs(a, "tienda/"), a) + ld(lista) + "\n</head>\n<body class=\"mwt\">\n" + barra("../", a) + f"""
<main class="mwt-main">
<div class="mwt-intro"><h1>Tienda</h1><p>{e(a.intro)}</p></div>
{filtros}
<ul class="mwt-grilla">{''.join(tarjetas)}</ul>
</main>
{pie("../", a)}
{scripts("", "")}
</body>
</html>
"""


def pagina_producto(p, a, web):
    m = a.moneda
    vars_html = ""
    if p["variantes"]:
        vars_html = '<label>Opción<select name="variante">' + "".join(f"<option>{e(v)}</option>" for v in p["variantes"]) + "</select></label>"
    if p["stock"] == 0:
        accion = '<button class="mwt-btn" type="button" disabled>Agotado</button>' + (
            f' <a class="mwt-btn sec" href="https://wa.me/{a.whatsapp}?text={e(_q("Hola, ¿cuándo vuelve " + p["nombre"] + "?"))}">Avísame cuando llegue</a>' if a.whatsapp else "")
    elif p["precio"] is None:
        accion = (f'<a class="mwt-btn mwt-fija" href="https://wa.me/{a.whatsapp}?text={e(_q("Hola, quiero el precio de " + p["nombre"]))}">Preguntar precio por WhatsApp</a>'
                  if a.whatsapp else f'<p class="mwt-nota">{PEND}: precio y forma de pedido</p>')
    else:
        accion = (f'<form data-agregar="{p["id"]}">{vars_html}<label>Cantidad<input name="cantidad" type="number" min="1" max="99" value="1" inputmode="numeric"></label>'
                  f'<button class="mwt-btn mwt-fija" type="submit">Agregar al carrito</button></form>')
    oferta = {}
    if p["precio"] is not None:
        oferta = {"offers": {"@type": "Offer", "price": p["precio"], "priceCurrency": m,
                             "availability": "https://schema.org/" + ("OutOfStock" if p["stock"] == 0 else "InStock"),
                             **({"url": url_abs(a, f"tienda/{p['id']}/")} if a.dominio else {})}}
    prod_ld = {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "sku": p["id"], "category": p["categoria"],
               **({"description": p["descripcion"]} if p["descripcion"] != PEND else {}),
               **({"image": url_abs(a, p["imagen"])} if a.dominio and p["imagen"] else {}), **oferta}
    migas = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Tienda", **({"item": url_abs(a, "tienda/")} if a.dominio else {})},
        {"@type": "ListItem", "position": 2, "name": p["nombre"]}]}
    desc_meta = (p["descripcion"] if p["descripcion"] != PEND else f"{p['nombre']} en {a.negocio}.")
    if len(desc_meta) < 70:
        desc_meta += f" {a.negocio}: pide por WhatsApp o paga en línea."
    desc_meta = desc_meta[:158]
    precio_t = f" · {dinero(p['precio'], m)}" if p["precio"] is not None else ""
    conf = "".join(f"<li>{t}</li>" for t in a.confianza)
    return cabeza(f"{p['nombre']}{precio_t} · {a.negocio}", desc_meta, "../../", url_abs(a, f"tienda/{p['id']}/"), a, og_img=p["imagen"]) + ld(prod_ld) + ld(migas) + \
        "\n</head>\n<body class=\"mwt\">\n" + barra("../../", a) + f"""
<main class="mwt-main">
<nav class="mwt-migas" aria-label="Migas"><a href="../index.html">Tienda</a> / {e(p['categoria'])}</nav>
<div class="mwt-ficha">
<div>{img_tag(p, "../../", web, lazy=False)}</div>
<div>
<p class="cat">{e(p['categoria'])}</p>
<h1>{e(p['nombre'])}</h1>
{precio_html(p, m)}
<p class="desc">{e(p['descripcion'])}</p>
{accion}
<ul class="mwt-confianza">{conf}</ul>
</div>
</div>
</main>
{pie("../../", a)}
{scripts("../", "../")}
</body>
</html>
"""


def _q(t):
    from urllib.parse import quote
    return quote(t)


def pagina_carrito(a):
    pasarela = a.pago in ("wompi", "mercadopago", "stripe")
    botones = []
    if pasarela:
        botones.append('<button class="mwt-btn" type="button" id="mwt-pasarela">Pagar en línea</button>')
    if a.pago == "links":
        botones.append('<a class="mwt-btn" id="mwt-link" href="#" hidden>Pagar en línea</a>')
    if a.whatsapp:
        botones.append(f'<a class="mwt-btn {"sec" if pasarela else ""}" id="mwt-wa" href="https://wa.me/{a.whatsapp}">Pedir por WhatsApp</a>')
    nota_links = '<p class="mwt-nota" id="mwt-nota-link" hidden>Con varios productos, te enviamos el link de pago por WhatsApp.</p>' if a.pago == "links" else ""
    return cabeza(f"Tu carrito · {a.negocio}", f"Revisa tu pedido en {a.negocio} y paga en línea o confírmalo por WhatsApp.", "../../", "", a) + \
        '<meta name="robots" content="noindex">\n</head>\n<body class="mwt">\n' + barra("../../", a) + f"""
<main class="mwt-main">
<h1>Tu carrito</h1>
<div id="mwt-vacio"><p class="mwt-nota">Todavía no has agregado nada.</p><p><a class="mwt-btn" href="../index.html">Ver la tienda</a></p></div>
<div id="mwt-lleno" hidden>
<table class="mwt-tabla"><thead><tr><th>Producto</th><th></th><th>Cantidad</th><th>Subtotal</th></tr></thead><tbody id="mwt-carrito"></tbody></table>
<p class="mwt-total"><span>Total</span><span id="mwt-total"></span></p>
<div class="mwt-pagar">{''.join(botones)}</div>
{nota_links}
<p class="mwt-nota">Antes de pagar revisa <a href="../politicas/envios/index.html">envíos</a> y <a href="../politicas/cambios/index.html">cambios y retracto</a>.</p>
</div>
</main>
{pie("../../", a)}
{scripts("../", "../")}
</body>
</html>
"""


def pagina_gracias(a):
    wa = f'<p><a class="mwt-btn" href="https://wa.me/{a.whatsapp}">Escríbenos por WhatsApp</a></p>' if a.whatsapp else ""
    return cabeza(f"Gracias por tu compra · {a.negocio}", f"Recibimos tu pedido en {a.negocio}. Te confirmamos el envío por WhatsApp o correo.", "../../", "", a) + \
        '<meta name="robots" content="noindex">\n</head>\n<body class="mwt">\n' + barra("../../", a) + f"""
<main class="mwt-main mwt-legal">
<h1>Gracias por tu pedido</h1>
<p>Cuando la pasarela confirme el pago te escribimos con la fecha de envío. Si pagaste y no te llega nada en {e(a.tiempo_respuesta)}, escríbenos.</p>
{wa}
</main>
<script>try{{localStorage.removeItem('mw-carrito')}}catch(e){{}}</script>
{pie("../../", a)}
</body>
</html>
"""


POLITICAS_TIT = [("envios", "Envíos y entregas"), ("cambios", "Cambios y retracto"), ("privacidad", "Privacidad"), ("terminos", "Términos")]
NOMBRE_PAGO = {"whatsapp": "por WhatsApp (transferencia o contraentrega)", "links": "links de pago", "wompi": "Wompi",
               "mercadopago": "Mercado Pago", "stripe": "Stripe"}


def politica(slug_, a):
    n = e(a.negocio)
    textos = {
        "envios": ("Envíos y entregas", f"""<p>Enviamos a {PEND} (ciudades o todo el país) con {PEND} (transportadora).</p>
<ul><li>Tiempo de entrega: {PEND} días hábiles después de confirmado el pago.</li><li>Costo del envío: {PEND} (gratis desde {PEND}).</li>
<li>Seguimiento: te mandamos la guía por WhatsApp o correo.</li></ul>"""),
        "cambios": ("Cambios y retracto", f"""<p>Si el producto llega con un defecto o no es lo que pediste, escríbenos dentro de {PEND} días.</p>
<h2>Derecho de retracto</h2><p>En ventas a distancia en Colombia puedes retractarte dentro de los 5 días hábiles siguientes a la entrega
(Ley 1480 de 2011, art. 47), salvo las excepciones de ley. Devolvemos el dinero dentro de los plazos legales. Cómo hacerlo: {PEND}.</p>
<h2>Reversión del pago</h2><p>Si pagaste con tarjeta o medio electrónico y hubo fraude, no recibiste el producto o llegó defectuoso, puedes pedir la reversión
del pago (Ley 1480 de 2011, art. 51). Escríbenos a {PEND}.</p>
<p><small>Texto base para Colombia. Confírmalo con tu contador o abogado antes de publicar.</small></p>"""),
        "privacidad": ("Privacidad y datos personales", f"""<p>{n} trata tus datos (nombre, teléfono, dirección, correo) solo para despachar tu pedido y responderte,
según la Ley 1581 de 2012 de protección de datos personales.</p>
<ul><li>Responsable: {n}, {PEND} (NIT o cédula), {PEND} (dirección y correo).</li><li>Puedes conocer, actualizar o borrar tus datos escribiendo a {PEND}.</li>
<li>Los pagos los procesa la pasarela; {n} no ve ni guarda los datos de tu tarjeta.</li></ul>
<p><small>Texto base. Confírmalo con tu abogado antes de publicar.</small></p>"""),
        "terminos": ("Términos de compra", f"""<ul><li>Precios en {e(a.moneda)}, con impuestos incluidos: {PEND}.</li><li>El pedido queda confirmado cuando se aprueba el pago.</li>
<li>Si un producto se agota después de tu pago, te devolvemos el dinero o te ofrecemos un cambio.</li><li>Datos del vendedor: {PEND}.</li></ul>"""),
    }
    tit, cuerpo = textos[slug_]
    return cabeza(f"{tit} · {a.negocio}", f"{tit} de {a.negocio}: cómo funciona tu compra, tus derechos y cómo contactarnos.", "../../../", url_abs(a, f"tienda/politicas/{slug_}/"), a) + \
        "</head>\n<body class=\"mwt\">\n" + barra("../../../", a) + f"""
<main class="mwt-main mwt-legal">
<h1>{tit}</h1>
{cuerpo}
</main>
{pie("../../../", a)}
</body>
</html>
"""


def escribir(ruta: Path, texto: str, no_pisar=False):
    if no_pisar and ruta.exists():
        return False
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8", newline="\n")
    return True


def construir(a):
    web = Path(a.web)
    prods, problemas = leer_hoja(Path(a.productos))
    graves = [m for n, m in problemas if n == "GRAVE"]
    for p in prods:
        if p["imagen"] and not (web / p["imagen"]).exists():
            graves.append(f"{p['nombre']}: la imagen {p['imagen']} no existe dentro de {web}")
    if a.pago == "links" and not any(p["link_pago"] for p in prods):
        problemas.append(("AVISO", "modo links sin ningún link_pago: todo se pedirá por WhatsApp"))
    if a.pago in ("whatsapp", "links") and not a.whatsapp:
        graves.append(f"--pago {a.pago} necesita --whatsapp")
    for n, m in problemas:
        print(("❌" if n == "GRAVE" else "⚠️ ") + f" {m}")
    if graves:
        for g in graves:
            print("❌", g)
        print(f"\nNo construí la tienda: {len(graves)} problemas graves.")
        return 1
    t = web / "tienda"
    t.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PLANT / "tienda.css", t / "tienda.css")
    shutil.copy2(PLANT / "carrito.js", t / "carrito.js")
    publicos = [{**p, "url": f"{p['id']}/index.html", "imagen": ("../" + p["imagen"]) if p["imagen"] else ""} for p in prods]
    (t / "productos.json").write_text(json.dumps(prods, ensure_ascii=False, indent=1), encoding="utf-8")
    (t / "productos.js").write_text("// Generado por tienda.py\nwindow.MW_PRODUCTOS = " + json.dumps(publicos, ensure_ascii=False) + ";\n", encoding="utf-8")
    pago = {"modo": a.pago, "whatsapp": a.whatsapp or "", "moneda": a.moneda, "negocio": a.negocio,
            "endpoint": "/api/checkout" if a.pago in ("wompi", "mercadopago", "stripe") else ""}
    (t / "pago.js").write_text("window.MW_PAGO = " + json.dumps(pago, ensure_ascii=False) + ";\n", encoding="utf-8")
    escribir(t / "index.html", pagina_catalogo(prods, a, web))
    for p in prods:
        escribir(t / p["id"] / "index.html", pagina_producto(p, a, web))
    escribir(t / "carrito" / "index.html", pagina_carrito(a))
    escribir(t / "gracias" / "index.html", pagina_gracias(a))
    nuevas = [s for s, _ in POLITICAS_TIT if escribir(t / "politicas" / s / "index.html", politica(s, a), no_pisar=True)]
    extra = ""
    if a.pago in ("wompi", "mercadopago", "stripe"):
        api = web / "api"; api.mkdir(exist_ok=True)
        shutil.copy2(PLANT / "pagos" / "_tienda.js", api / "_tienda.js")
        shutil.copy2(PLANT / "pagos" / f"checkout-{a.pago}.js", api / "checkout.js")
        shutil.copy2(PLANT / "pagos" / "webhook.js", api / "webhook.js")
        vj = web / "vercel.json"
        conf = json.loads(vj.read_text(encoding="utf-8")) if vj.exists() else {}
        conf.setdefault("functions", {})["api/*.js"] = {"includeFiles": "tienda/productos.json"}
        vj.write_text(json.dumps(conf, indent=2), encoding="utf-8")
        envs = {"wompi": "WOMPI_PUBLIC_KEY, WOMPI_INTEGRITY_SECRET, WOMPI_EVENTS_SECRET",
                "mercadopago": "MP_ACCESS_TOKEN, MP_WEBHOOK_SECRET", "stripe": "STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, TIENDA_MONEDA"}[a.pago]
        extra = (f"\nPagos con {a.pago}: api/checkout.js y api/webhook.js copiados. El dueño pone en Vercel (Settings > Environment Variables): "
                 f"{envs}, PASARELA={a.pago} y SITIO_URL. Primero llaves de prueba; webhook apuntando a <dominio>/api/webhook. "
                 "Ver references/pagos.md.")
    print(f"\nTienda lista en {t}: {len(prods)} productos, {len({p['categoria'] for p in prods})} categorías, pago: {a.pago}."
          f"\nPolíticas nuevas: {', '.join(nuevas) or 'ninguna (ya existían, no las pisé)'} · revisa sus {PEND}." + extra +
          f"\nSiguiente: enlaza la tienda desde el menú de la web, corre seo.py y audita_web.py.")
    return 0


def plantilla(ruta: Path):
    if ruta.exists():
        print(f"Ya existe {ruta}; no la piso."); return 1
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(COLUMNAS)
        w.writerow(["pan-masa-madre", "Pan de masa madre", "Panes", "18000", "", "Fermentado 24 horas, corteza crujiente. 800 g.",
                    "img/productos/pan-masa-madre-800.webp", "Pan de masa madre recién horneado", "", "Entero|Tajado", "", "si"])
        w.writerow(["caja-desayuno", "Caja de desayuno", "Cajas", PEND, "", "", "", "", "", "", "", ""])
    print(f"Hoja creada: {ruta}. Llena una fila por producto; lo que no sepas, déjalo vacío o con {PEND}.")
    return 0


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("plantilla"); s1.add_argument("hoja")
    s2 = sub.add_parser("revisar"); s2.add_argument("hoja")
    s3 = sub.add_parser("construir"); s3.add_argument("web")
    s3.add_argument("--productos", required=True); s3.add_argument("--negocio", required=True)
    s3.add_argument("--whatsapp", default=""); s3.add_argument("--pago", choices=PAGOS, default="whatsapp")
    s3.add_argument("--moneda", default="COP"); s3.add_argument("--dominio", default="")
    s3.add_argument("--css", default="", help="hoja de estilos de la web, relativa a la raíz de la web (ej. estilos.css)")
    s3.add_argument("--intro", default="Elige, agrega al carrito y paga en línea o confírmalo por WhatsApp.")
    s3.add_argument("--confianza", nargs="*", default=None, help="frases reales de confianza (envío, garantía, medios de pago)")
    s3.add_argument("--tiempo-respuesta", default="24 horas")
    s3.add_argument("--og", default="", help="imagen para compartir, relativa a la web (por defecto img/og.jpg si existe)")
    a = ap.parse_args(argv)
    if a.cmd == "plantilla":
        return plantilla(Path(a.hoja))
    if a.cmd == "revisar":
        prods, probs = leer_hoja(Path(a.hoja))
        for n, m in probs:
            print(("❌" if n == "GRAVE" else "⚠️ ") + f" {m}")
        g = sum(1 for n, _ in probs if n == "GRAVE")
        print(f"\n{len(prods)} productos · {g} graves · {len(probs) - g} avisos")
        return 1 if g else 0
    a.whatsapp = re.sub(r"\D", "", a.whatsapp)
    web = Path(a.web)
    a.favicon = next((f for f in ("favicon.svg", "img/favicon.svg", "favicon.ico", "img/favicon-32.png", "favicon.png") if (web / f).exists()), "")
    a.og = a.og or next((f for f in ("img/og.jpg", "og.jpg", "img/og.png", "og.png") if (web / f).exists()), "")
    if a.confianza is None:
        a.confianza = [f"Pagos: {NOMBRE_PAGO[a.pago]}", "Envíos y cambios: mira las políticas abajo",
                       "Dudas: escríbenos por WhatsApp" if a.whatsapp else f"Contacto: {PEND}"]
    return construir(a)


if __name__ == "__main__":
    sys.exit(main())
