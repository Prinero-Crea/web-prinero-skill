// Master Web · api/checkout.js para Mercado Pago — Checkout Pro (preferencia creada en el servidor).
// Variables de entorno (las pone el dueño en Vercel):
//   MP_ACCESS_TOKEN  Access Token (TEST-... en pruebas, APP_USR-... en producción). Nunca en el navegador.
//   SITIO_URL        https://tudominio.com
// Antes de producción: verifica campos con la documentación vigente de Mercado Pago y prueba con usuarios de prueba.
const { cotizar, referencia, sitio, cuerpo, soloPost, exigir } = require('./_tienda')

module.exports = async (req, res) => {
  if (!soloPost(req, res)) return
  try {
    exigir(['MP_ACCESS_TOKEN'])
    const { lineas, moneda } = cotizar(await cuerpo(req))
    const base = sitio(req), ref = referencia()
    const r = await fetch('https://api.mercadopago.com/checkout/preferences', {
      method: 'POST',
      headers: { Authorization: `Bearer ${process.env.MP_ACCESS_TOKEN}`, 'Content-Type': 'application/json', 'X-Idempotency-Key': ref },
      body: JSON.stringify({
        items: lineas.map(l => ({ id: l.id, title: l.nombre, quantity: l.cantidad, unit_price: l.precio, currency_id: moneda })),
        external_reference: ref,
        back_urls: { success: `${base}/tienda/gracias/`, pending: `${base}/tienda/gracias/`, failure: `${base}/tienda/carrito/` },
        auto_return: 'approved',
        notification_url: `${base}/api/webhook`,
      }),
    })
    const j = await r.json()
    if (!r.ok || !j.init_point) throw new Error('Mercado Pago no creó el pago')
    res.status(200).json({ url: j.init_point, referencia: ref })
  } catch (e) {
    res.status(e.faltan ? 500 : 400).json({ error: e.message })
  }
}
