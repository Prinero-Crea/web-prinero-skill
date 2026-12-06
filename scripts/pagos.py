#!/usr/bin/env python3
"""master-web · pagos.py — ayuda a conectar los pagos de la tienda y prueba que la integración sea segura.

Uso:
  python pagos.py guia <wompi|mercadopago|stripe|links|whatsapp>   paso a paso para el dueño (cuentas, llaves, webhook)
  python pagos.py revisar <web>                                   qué falta: archivos, vercel.json, variables en Vercel
  python pagos.py probar <web>                                    prueba local SIN cobrar: checkout y webhook con llaves falsas

`probar` corre api/checkout.js y api/webhook.js con Node y llaves inventadas, sin tocar la pasarela:
  - el monto sale de tienda/productos.json aunque el navegador mande otro precio,
  - rechaza productos sin precio, agotados, variantes que no existen y cantidades raras,
  - el webhook acepta un evento con firma válida y rechaza uno con firma falsa (formatos verificados con la
    documentación oficial de Wompi, Mercado Pago y Stripe, noviembre de 2026).
La prueba de verdad (un pago aprobado y uno rechazado con llaves de prueba en el preview de Vercel) la hace el dueño.
Guía: references/pagos.md. El Máster IA."""
from __future__ import annotations

import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ENV = {
    "wompi": ["WOMPI_PUBLIC_KEY", "WOMPI_INTEGRITY_SECRET", "WOMPI_EVENTS_SECRET"],
    "mercadopago": ["MP_ACCESS_TOKEN", "MP_WEBHOOK_SECRET"],
    "stripe": ["STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET", "TIENDA_MONEDA"],
}
COMUNES = ["PASARELA", "SITIO_URL"]

GUIAS = {
    "whatsapp": """Pedido por WhatsApp (sin pasarela)
1. Nada que configurar: el carrito arma el pedido con total y lo manda a tu WhatsApp.
2. Cobras como hoy: transferencia, Nequi, Daviplata o contraentrega.
3. Cuando quieras cobrar en línea: links de pago (sin código) o checkout (wompi, mercadopago).""",
    "links": """Links de pago (sin código)
1. En el panel de tu pasarela (Wompi, Mercado Pago, Bold, PayU o ePayco) crea un link de pago por producto.
2. Pega cada link en la columna link_pago de insumos/productos.csv (debe empezar por https://).
3. python tienda.py construir <web> ... --pago links
4. Con un solo producto en el carrito aparece "Pagar en línea"; con varios, el pedido va por WhatsApp.""",
    "wompi": """Wompi (Colombia: tarjeta, PSE, Nequi, Bancolombia) · Web Checkout
1. Crea tu cuenta de comercio en wompi.co y entra al dashboard (empieza en modo Sandbox / pruebas).
2. Desarrolladores > Llaves del API: copia la llave pública de pruebas (pub_test_...).
3. Desarrolladores > Secretos para integración técnica: copia el secreto de Integridad y el de Eventos.
4. En Vercel > tu proyecto > Settings > Environment Variables (entorno Preview primero):
   WOMPI_PUBLIC_KEY, WOMPI_INTEGRITY_SECRET, WOMPI_EVENTS_SECRET, PASARELA=wompi, SITIO_URL=https://tu-preview...
5. En el dashboard de Wompi, URL de eventos: https://<tu-dominio>/api/webhook
6. Publica el preview y paga con los datos de prueba de Wompi: un pago APROBADO y uno DECLINADO.
   En Vercel > Logs de la función, el webhook debe registrar el aprobado y nada del rechazado.
7. Solo entonces cambia a llaves de producción (pub_prod_..., secretos de producción) y publica con tu sí.""",
    "mercadopago": """Mercado Pago · Checkout Pro
1. Entra a mercadopago.com/developers > Tus integraciones > Crear aplicación (Checkout Pro).
2. Credenciales de prueba: copia el Access Token (TEST-...). Crea usuarios de prueba comprador y vendedor.
3. Tus integraciones > Webhooks: URL https://<tu-dominio>/api/webhook, evento "Pagos". Copia la clave secreta.
4. En Vercel > Settings > Environment Variables (Preview primero):
   MP_ACCESS_TOKEN, MP_WEBHOOK_SECRET, PASARELA=mercadopago, SITIO_URL
5. Publica el preview y paga con el usuario comprador de prueba y las tarjetas de prueba: aprobado y rechazado.
6. Producción: Access Token APP_USR-... de producción y la clave secreta del webhook de producción.""",
    "stripe": """Stripe · Checkout (solo si tu empresa está registrada en un país donde Stripe opera)
1. dashboard.stripe.com > Developers > API keys: copia la Secret key de prueba (sk_test_...).
2. Developers > Webhooks > Add endpoint: https://<tu-dominio>/api/webhook, evento checkout.session.completed.
   Copia el Signing secret (whsec_...).
3. En Vercel (Preview primero): STRIPE_SECRET_KEY, STRIPE_WEBHOOK_SECRET, TIENDA_MONEDA (ej. USD), PASARELA=stripe, SITIO_URL
4. Paga con la tarjeta de prueba 4242 4242 4242 4242 y prueba un rechazo con 4000 0000 0000 0002.
5. Producción: sk_live_... y el whsec_ del endpoint de producción.""",
}

ARNES = r"""
const path = require('path'), fs = require('fs'), crypto = require('crypto'), { Readable } = require('stream')
const [web, pasarela] = process.argv.slice(2)
process.chdir(web)
const prods = JSON.parse(fs.readFileSync('tienda/productos.json', 'utf8'))
const conPrecio = prods.find(p => typeof p.precio === 'number' && p.stock !== 0)
const sinPrecio = prods.find(p => typeof p.precio !== 'number')
const res = () => ({ c: 0, j: null, status(c) { this.c = c; return this }, json(j) { this.j = j; return this }, end() { return this } })
const fallas = [], ok = m => console.log('OK   ' + m), mal = m => { fallas.push(m); console.log('FALLA ' + m) }
const env = { wompi: { WOMPI_PUBLIC_KEY: 'pub_test_prueba', WOMPI_INTEGRITY_SECRET: 'test_integrity_x', WOMPI_EVENTS_SECRET: 'test_events_x' },
  mercadopago: { MP_ACCESS_TOKEN: 'TEST-prueba', MP_WEBHOOK_SECRET: 'secreto_mp' }, stripe: { STRIPE_SECRET_KEY: 'sk_test_prueba', STRIPE_WEBHOOK_SECRET: 'whsec_prueba', TIENDA_MONEDA: 'USD' } }[pasarela]
Object.assign(process.env, env, { PASARELA: pasarela, SITIO_URL: 'https://prueba.example' })
// Las pasarelas no se tocan: fetch responde como lo haría cada una.
const llamadas = []
global.fetch = async (url, op = {}) => {
  llamadas.push({ url: String(url), body: op.body })
  if (String(url).includes('checkout/preferences')) return { ok: true, json: async () => ({ init_point: 'https://www.mercadopago.com.co/checkout/v1/redirect?pref_id=prueba' }) }
  if (String(url).includes('checkout/sessions')) return { ok: true, json: async () => ({ url: 'https://checkout.stripe.com/c/pay/prueba' }) }
  if (String(url).includes('/v1/payments/')) return { ok: true, json: async () => ({ status: 'approved', external_reference: 'mw-1', transaction_amount: 1000 }) }
  return { ok: true, json: async () => ({}) }
}
;(async () => {
  const checkout = require(path.resolve('api/checkout.js')), webhook = require(path.resolve('api/webhook.js'))
  if (!conPrecio) { mal('no hay ningún producto con precio y stock para probar'); process.exit(1) }
  let r = res(); await checkout({ method: 'POST', body: { items: [{ id: conPrecio.id, cantidad: 2, variante: (conPrecio.variantes || [])[0] || '' }] }, headers: { host: 'x' } }, r)
  const esperado = conPrecio.precio * 2
  if (r.c !== 200 || !r.j.url) mal('checkout no devolvió url: ' + JSON.stringify(r.j))
  else {
    const u = r.j.url, todo = decodeURIComponent(u + ' ' + llamadas.map(l => l.body).join(' '))
    const centavos = String(Math.round(esperado * 100)), unidades = String(conPrecio.precio)
    const montoOk = pasarela === 'wompi' ? u.includes('amount-in-cents=' + centavos) : pasarela === 'stripe' ? todo.includes('unit_amount]=' + Math.round(conPrecio.precio * 100)) && todo.includes('quantity]=2') : todo.includes('"unit_price":' + unidades)
    montoOk ? ok(`checkout cobra ${esperado} por 2 × ${conPrecio.nombre} (precio del servidor)`) : mal('el monto del checkout no coincide con productos.json')
    if (pasarela === 'wompi') {
      const q = new URL(u).searchParams, firma = crypto.createHash('sha256').update(q.get('reference') + q.get('amount-in-cents') + q.get('currency') + env.WOMPI_INTEGRITY_SECRET).digest('hex')
      firma === q.get('signature:integrity') ? ok('firma de integridad Wompi = SHA256(referencia + monto + moneda + secreto)') : mal('firma de integridad Wompi incorrecta')
      u.startsWith('https://checkout.wompi.co/p/?') ? ok('redirige al Web Checkout de Wompi') : mal('URL de Wompi inesperada')
    }
  }
  const casos = [
    ['precio falso desde el navegador', { items: [{ id: conPrecio.id, cantidad: 1, precio: 1, variante: (conPrecio.variantes || [])[0] || '' }] }, 200],
    ['producto que no existe', { items: [{ id: 'no-existe', cantidad: 1 }] }, 400],
    ['cantidad 0', { items: [{ id: conPrecio.id, cantidad: 0 }] }, 400],
    ['variante inventada', { items: [{ id: conPrecio.id, cantidad: 1, variante: 'inventada' }] }, 400],
    ['carrito vacío', { items: [] }, 400],
  ]
  if (sinPrecio) casos.push(['producto sin precio', { items: [{ id: sinPrecio.id, cantidad: 1 }] }, 400])
  for (const [nombre, body, codigo] of casos) {
    llamadas.length = 0; r = res(); await checkout({ method: 'POST', body, headers: {} }, r)
    if (nombre.startsWith('precio falso')) {
      const todo = decodeURIComponent((r.j && r.j.url || '') + ' ' + llamadas.map(l => l.body).join(' '))
      const real = pasarela === 'wompi' ? 'amount-in-cents=' + Math.round(conPrecio.precio * 100) : pasarela === 'stripe' ? 'unit_amount]=' + Math.round(conPrecio.precio * 100) : '"unit_price":' + conPrecio.precio
      r.c === 200 && todo.includes(real) ? ok('ignora el precio falso que manda el navegador y cobra el real') : mal('el precio falso cambió el monto')
    } else r.c === codigo ? ok(`rechaza: ${nombre}`) : mal(`no rechazó: ${nombre} (${r.c})`)
  }
  r = res(); await checkout({ method: 'GET', headers: {} }, r); r.c === 405 ? ok('checkout solo acepta POST') : mal('checkout acepta GET')
  // Webhook: firma válida y firma falsa
  const pedir = (cuerpo, headers = {}, url = '/api/webhook') => Object.assign(Readable.from([Buffer.from(cuerpo)]), { method: 'POST', headers, url })
  const hmac = (k, t) => crypto.createHmac('sha256', k).update(t).digest('hex')
  let buena, mala
  if (pasarela === 'wompi') {
    const t = Math.floor(Date.now() / 1000), data = { transaction: { id: 't1', status: 'APPROVED', amount_in_cents: 100000, reference: 'mw-1' } }
    const props = ['transaction.id', 'transaction.status', 'transaction.amount_in_cents']
    const ev = s => JSON.stringify({ event: 'transaction.updated', data, timestamp: t, signature: { properties: props, checksum: crypto.createHash('sha256').update('t1APPROVED100000' + t + s).digest('hex') } })
    buena = pedir(ev(env.WOMPI_EVENTS_SECRET)); mala = pedir(ev('otro'))
  } else if (pasarela === 'mercadopago') {
    const ts = String(Date.now()), id = '123456', rid = 'req-1', man = `id:${id};request-id:${rid};ts:${ts};`
    buena = pedir('{}', { 'x-signature': `ts=${ts},v1=${hmac(env.MP_WEBHOOK_SECRET, man)}`, 'x-request-id': rid }, `/api/webhook?data.id=${id}&type=payment`)
    mala = pedir('{}', { 'x-signature': `ts=${ts},v1=${hmac('otro', man)}`, 'x-request-id': rid }, `/api/webhook?data.id=${id}&type=payment`)
  } else {
    const t = Math.floor(Date.now() / 1000), cuerpo = JSON.stringify({ type: 'checkout.session.completed', data: { object: { payment_status: 'paid', client_reference_id: 'mw-1', amount_total: 1000 } } })
    buena = pedir(cuerpo, { 'stripe-signature': `t=${t},v1=${hmac(env.STRIPE_WEBHOOK_SECRET, t + '.' + cuerpo)}` })
    mala = pedir(cuerpo, { 'stripe-signature': `t=${t},v1=${hmac('otro', t + '.' + cuerpo)}` })
  }
  const log = console.log; console.log = () => {}
  r = res(); await webhook(buena, r); const c1 = r.c
  r = res(); await webhook(mala, r); const c2 = r.c
  console.log = log
  c1 === 200 ? ok('webhook acepta un evento con firma válida') : mal('webhook rechazó la firma válida (' + c1 + ')')
  c2 === 401 ? ok('webhook rechaza un evento con firma falsa') : mal('webhook aceptó una firma falsa (' + c2 + ')')
  // Falla cerrado: sin secretos, ni el webhook ni el checkout aceptan nada (una firma hecha con "undefined" no debe pasar)
  const guardados = {}; for (const k of Object.keys(env)) { guardados[k] = process.env[k]; delete process.env[k] }
  if (pasarela === 'wompi') {
    const t = Math.floor(Date.now() / 1000), data = { transaction: { id: 't1', status: 'APPROVED', amount_in_cents: 100000, reference: 'mw-1' } }
    const props = ['transaction.id', 'transaction.status', 'transaction.amount_in_cents']
    mala = pedir(JSON.stringify({ event: 'transaction.updated', data, timestamp: t, signature: { properties: props, checksum: crypto.createHash('sha256').update('t1APPROVED100000' + t + 'undefined').digest('hex') } }))
  } else mala = pedir('{}', {}, '/api/webhook?data.id=1')
  console.log = () => {}
  r = res(); await webhook(mala, r); const c3 = r.c
  r = res(); await checkout({ method: 'POST', body: { items: [{ id: conPrecio.id, cantidad: 1, variante: (conPrecio.variantes || [])[0] || '' }] }, headers: {} }, r); const c4 = r.c
  console.log = log
  Object.assign(process.env, guardados)
  c3 === 500 ? ok('sin secreto configurado, el webhook no acepta ningún aviso (ni uno firmado con "undefined")') : mal('webhook sin secreto respondió ' + c3)
  c4 === 500 ? ok('sin llaves configuradas, el checkout no crea pagos') : mal('checkout sin llaves respondió ' + c4)
  console.log(fallas.length ? `\n${fallas.length} fallas` : '\nTodo en orden. Falta la prueba con llaves de prueba reales en el preview de Vercel (pagos.py guia ' + pasarela + ').')
  process.exit(fallas.length ? 1 : 0)
})().catch(e => { console.log('FALLA ' + e.message); process.exit(1) })
"""


def pasarela_de(web: Path):
    c = web / "api" / "checkout.js"
    if not c.exists():
        return None
    t = c.read_text(encoding="utf-8")
    for p in ("wompi", "mercadopago", "stripe"):
        if f"checkout.js para {'Mercado Pago' if p == 'mercadopago' else p.capitalize()}" in t:
            return p
    return "wompi" if "wompi" in t.lower() else "mercadopago" if "mercadopago" in t.lower() else "stripe" if "stripe" in t.lower() else None


def revisar(web: Path):
    res = []
    if not (web / "tienda" / "productos.json").exists():
        return [("GRAVE", "no hay tienda: corre tienda.py construir primero")]
    pago = json.loads((web / "tienda" / "pago.js").read_text(encoding="utf-8").split("=", 1)[1].rstrip().rstrip(";")) if (web / "tienda" / "pago.js").exists() else {}
    modo = pago.get("modo", "?")
    res.append(("OK", f"modo de pago de la tienda: {modo}"))
    if modo in ("whatsapp", "links"):
        if not pago.get("whatsapp"):
            res.append(("GRAVE", "sin número de WhatsApp en la tienda"))
        if modo == "links":
            prods = json.loads((web / "tienda" / "productos.json").read_text(encoding="utf-8"))
            con = [p for p in prods if p.get("link_pago")]
            res.append(("OK" if con else "AVISO", f"productos con link de pago: {len(con)} de {len(prods)}"))
        return res
    p = pasarela_de(web)
    for f in ("api/_tienda.js", "api/checkout.js", "api/webhook.js"):
        res.append(("OK" if (web / f).exists() else "GRAVE", f"{f} " + ("presente" if (web / f).exists() else "falta")))
    vj = web / "vercel.json"
    inc = vj.exists() and "tienda/productos.json" in vj.read_text(encoding="utf-8")
    res.append(("OK" if inc else "GRAVE", "vercel.json incluye tienda/productos.json en las funciones" if inc else "vercel.json sin includeFiles: la función no verá los precios"))
    if not (web / "tienda" / "gracias" / "index.html").exists():
        res.append(("AVISO", "falta tienda/gracias/"))
    necesarias = ENV.get(p, []) + COMUNES
    vercel = shutil.which("vercel") or shutil.which("vercel.cmd")
    if vercel and (web / ".vercel" / "project.json").exists():
        try:
            out = subprocess.run([vercel, "env", "ls"], cwd=web, capture_output=True, text=True, encoding="utf-8", timeout=60).stdout
            faltan = [v for v in necesarias if v not in out]
            res.append(("OK" if not faltan else "GRAVE", "variables en Vercel: " + ("todas" if not faltan else f"faltan {faltan} (las pone el dueño; sin ellas el checkout y el webhook rechazan todo)")))
        except Exception as e:  # sin sesión o sin red: no es grave
            res.append(("AVISO", f"no pude leer las variables de Vercel ({e.__class__.__name__}); revísalas a mano: {necesarias}"))
    else:
        res.append(("AVISO", f"proyecto sin enlazar a Vercel: el dueño debe crear {necesarias} (pagos.py guia {p})"))
    return res


def probar(web: Path):
    p = pasarela_de(web)
    if not p:
        print("❌ No hay api/checkout.js: esta tienda cobra por WhatsApp o links (nada que probar en el servidor)."); return 1
    node = shutil.which("node")
    if not node:
        print("❌ Falta Node.js para probar las funciones."); return 1
    with tempfile.TemporaryDirectory() as d:
        arnes = Path(d) / "arnes.cjs"
        arnes.write_text(ARNES, encoding="utf-8")
        print(f"Probando el checkout y el webhook de {p} con llaves falsas (no se cobra nada):\n", flush=True)
        r = subprocess.run([node, str(arnes), str(web.resolve()), p], text=True, encoding="utf-8")
        return r.returncode


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("guia"); g.add_argument("pasarela", choices=list(GUIAS))
    rv = sub.add_parser("revisar"); rv.add_argument("web")
    pr = sub.add_parser("probar"); pr.add_argument("web")
    a = ap.parse_args(argv)
    if a.cmd == "guia":
        print(GUIAS[a.pasarela]); print("\nNunca pegues llaves secretas en el chat ni en archivos del proyecto."); return 0
    web = Path(a.web)
    if a.cmd == "revisar":
        res = revisar(web)
        for n, m in res:
            print({"OK": "✅", "AVISO": "⚠️ ", "GRAVE": "❌"}[n] + f" {m}")
        g = sum(1 for n, _ in res if n == "GRAVE")
        print(f"\nPagos: {g} graves · {sum(1 for n, _ in res if n == 'AVISO')} avisos")
        return 1 if g else 0
    return probar(web)


if __name__ == "__main__":
    sys.exit(main())
