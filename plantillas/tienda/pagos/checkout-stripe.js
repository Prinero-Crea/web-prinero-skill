// Master Web · api/checkout.js para Stripe — Checkout Session.
// Solo si la empresa está registrada en un país donde Stripe opera (revisa stripe.com/global).
// Variables de entorno (las pone el dueño en Vercel):
//   STRIPE_SECRET_KEY  sk_test_... en pruebas, sk_live_... en producción. Nunca en el navegador.
//   SITIO_URL          https://tudominio.com
//   TIENDA_MONEDA      p. ej. USD, MXN, EUR (en minúsculas o mayúsculas)
const { cotizar, referencia, sitio, cuerpo, soloPost, exigir } = require('./_tienda')

// Monedas sin decimales en Stripe (lista parcial): el monto va en unidades, no en centavos.
const SIN_DECIMALES = new Set(['clp', 'jpy', 'krw', 'pyg', 'vnd', 'xaf', 'xof'])

module.exports = async (req, res) => {
  if (!soloPost(req, res)) return
  try {
    exigir(['STRIPE_SECRET_KEY'])
    const { lineas, moneda } = cotizar(await cuerpo(req))
    const mon = moneda.toLowerCase(), base = sitio(req), ref = referencia()
    const f = new URLSearchParams({ mode: 'payment', success_url: `${base}/tienda/gracias/`, cancel_url: `${base}/tienda/carrito/`, client_reference_id: ref })
    lineas.forEach((l, i) => {
      f.append(`line_items[${i}][quantity]`, String(l.cantidad))
      f.append(`line_items[${i}][price_data][currency]`, mon)
      f.append(`line_items[${i}][price_data][unit_amount]`, String(SIN_DECIMALES.has(mon) ? l.precio : Math.round(l.precio * 100)))
      f.append(`line_items[${i}][price_data][product_data][name]`, l.nombre)
    })
    const r = await fetch('https://api.stripe.com/v1/checkout/sessions', {
      method: 'POST',
      headers: { Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}`, 'Content-Type': 'application/x-www-form-urlencoded', 'Idempotency-Key': ref },
      body: f.toString(),
    })
    const j = await r.json()
    if (!r.ok || !j.url) throw new Error('Stripe no creó el pago')
    res.status(200).json({ url: j.url, referencia: ref })
  } catch (e) {
    res.status(e.faltan ? 500 : 400).json({ error: e.message })
  }
}
