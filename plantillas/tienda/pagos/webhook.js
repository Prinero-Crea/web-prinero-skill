// Master Web · api/webhook.js — confirma pagos aprobados. Verifica la firma ANTES de creer en el evento.
// Un pedido se da por pagado aquí, nunca porque el cliente volvió a /tienda/gracias/.
// Variables según la pasarela (las pone el dueño en Vercel):
//   PASARELA=wompi        WOMPI_EVENTS_SECRET   (Desarrolladores > Secretos > Eventos)
//   PASARELA=mercadopago  MP_WEBHOOK_SECRET     (Tus integraciones > Webhooks > clave secreta) y MP_ACCESS_TOKEN
//   PASARELA=stripe       STRIPE_WEBHOOK_SECRET (whsec_...)
//   AVISO_URL (opcional)  URL a la que se reenvía el pedido pagado (n8n, Make, un correo…)
// Antes de producción: confirma el formato de firma con la documentación vigente de tu pasarela.
const crypto = require('crypto')
const { crudo } = require('./_tienda')

const SECRETOS = { wompi: ['WOMPI_EVENTS_SECRET'], mercadopago: ['MP_WEBHOOK_SECRET', 'MP_ACCESS_TOKEN'], stripe: ['STRIPE_WEBHOOK_SECRET'] }
const iguales =(a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y) }
const sha256 = t => crypto.createHash('sha256').update(t).digest('hex')
const hmac = (k, t) => crypto.createHmac('sha256', k).update(t).digest('hex')
const valor = (obj, ruta) => ruta.split('.').reduce((o, k) => (o == null ? o : o[k]), obj)

async function wompi(texto) {
  const ev = JSON.parse(texto), s = ev.signature || {}
  const base = (s.properties || []).map(p => valor(ev.data, p)).join('') + ev.timestamp + process.env.WOMPI_EVENTS_SECRET
  if (!iguales(sha256(base), s.checksum)) return null
  const t = ev.data && ev.data.transaction
  return t && t.status === 'APPROVED' ? { referencia: t.reference, monto: t.amount_in_cents / 100, pasarela: 'wompi' } : { ignorado: t && t.status }
}

async function mercadopago(texto, req) {
  const [ts, v1] = ['ts', 'v1'].map(k => ((req.headers['x-signature'] || '').match(new RegExp(`${k}=([^,]+)`)) || [])[1])
  const url = new URL(req.url, 'https://x'), id = url.searchParams.get('data.id') || (JSON.parse(texto || '{}').data || {}).id
  const manifiesto = `id:${String(id).toLowerCase()};request-id:${req.headers['x-request-id']};ts:${ts};`
  if (!v1 || !iguales(hmac(process.env.MP_WEBHOOK_SECRET, manifiesto), v1)) return null
  // La notificación solo trae el id: el estado real se consulta a la API.
  const r = await fetch(`https://api.mercadopago.com/v1/payments/${encodeURIComponent(id)}`, { headers: { Authorization: `Bearer ${process.env.MP_ACCESS_TOKEN}` } })
  if (!r.ok) return { ignorado: 'no es un pago' }
  const p = await r.json()
  return p.status === 'approved' ? { referencia: p.external_reference, monto: p.transaction_amount, pasarela: 'mercadopago' } : { ignorado: p.status }
}

async function stripe(texto, req) {
  const partes = Object.fromEntries((req.headers['stripe-signature'] || '').split(',').map(x => x.split('=')))
  if (!partes.t || !partes.v1 || Math.abs(Date.now() / 1000 - Number(partes.t)) > 300) return null
  if (!iguales(hmac(process.env.STRIPE_WEBHOOK_SECRET, `${partes.t}.${texto}`), partes.v1)) return null
  const ev = JSON.parse(texto), o = ev.data && ev.data.object
  return ev.type === 'checkout.session.completed' && o.payment_status === 'paid'
    ? { referencia: o.client_reference_id, monto: o.amount_total, pasarela: 'stripe' } : { ignorado: ev.type }
}

module.exports = async (req, res) => {
  if (req.method !== 'POST') return res.status(405).end()
  try {
    const texto = await crudo(req)
    const fn = { wompi, mercadopago, stripe }[process.env.PASARELA]
    if (!fn) return res.status(500).json({ error: 'Falta PASARELA' })
    // Falla cerrado: sin el secreto de la pasarela no se verifica nada (una firma con "undefined" se podría falsificar).
    const faltan = SECRETOS[process.env.PASARELA].filter(v => !process.env[v])
    if (faltan.length) return res.status(500).json({ error: `Faltan variables: ${faltan.join(', ')}` })
    const pedido = await fn(texto, req)
    if (!pedido) return res.status(401).json({ error: 'Firma inválida' })
    if (pedido.referencia && process.env.AVISO_URL) {
      await fetch(process.env.AVISO_URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ tipo: 'pedido_pagado', ...pedido }) }).catch(() => undefined)
    }
    console.log('webhook', JSON.stringify(pedido))
    res.status(200).json({ ok: true })
  } catch (e) {
    res.status(400).json({ error: 'Evento no válido' })
  }
}
