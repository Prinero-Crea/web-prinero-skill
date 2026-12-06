// Master Web · api/_tienda.js — lo común a todas las pasarelas.
// Regla de oro: el precio SIEMPRE se calcula aquí, con tienda/productos.json. Lo que mande el navegador es solo id y cantidad.
const fs = require('fs')
const path = require('path')

function productos() {
  const ruta = path.join(process.cwd(), 'tienda', 'productos.json')
  const lista = JSON.parse(fs.readFileSync(ruta, 'utf8'))
  return Object.fromEntries(lista.map(p => [p.id, p]))
}

/** Valida el carrito y devuelve líneas con precio del servidor. Lanza Error con mensaje para el cliente. */
function cotizar(body) {
  const P = productos()
  const items = Array.isArray(body && body.items) ? body.items : []
  if (!items.length || items.length > 50) throw new Error('Carrito vacío o demasiado grande')
  const lineas = items.map(it => {
    const p = P[String(it.id)]
    const cantidad = Math.floor(Number(it.cantidad))
    if (!p) throw new Error('Producto desconocido')
    if (typeof p.precio !== 'number') throw new Error(`${p.nombre}: precio por confirmar, pide por WhatsApp`)
    if (p.stock === 0) throw new Error(`${p.nombre}: agotado`)
    if (!(cantidad >= 1 && cantidad <= 99)) throw new Error('Cantidad inválida')
    const variante = typeof it.variante === 'string' ? it.variante.slice(0, 60) : ''
    if (variante && !(p.variantes || []).includes(variante)) throw new Error('Variante inválida')
    return { id: p.id, nombre: p.nombre + (variante ? ` (${variante})` : ''), precio: p.precio, cantidad }
  })
  const total = lineas.reduce((a, l) => a + l.precio * l.cantidad, 0)
  return { lineas, total, moneda: process.env.TIENDA_MONEDA || 'COP' }
}

function referencia() {
  return 'mw-' + Date.now().toString(36) + '-' + require('crypto').randomBytes(4).toString('hex')
}

function sitio(req) {
  return (process.env.SITIO_URL || `https://${req.headers.host}`).replace(/\/$/, '')
}

async function cuerpo(req) {
  if (req.body && typeof req.body === 'object') return req.body
  const trozos = []
  for await (const t of req) trozos.push(t)
  const crudo = Buffer.concat(trozos).toString('utf8')
  return crudo ? JSON.parse(crudo) : {}
}

/** Cuerpo crudo (para verificar firmas de webhooks). No toques req.body antes de llamarla. */
async function crudo(req) {
  const trozos = []
  for await (const t of req) trozos.push(t)
  return Buffer.concat(trozos).toString('utf8')
}

/** Falla cerrado: si falta una llave, no se crea ningún pago (nada de firmas con "undefined"). */
function exigir(nombres) {
  const faltan = nombres.filter(n => !process.env[n])
  if (faltan.length) { const e = new Error('Pago no configurado: faltan variables en Vercel'); e.faltan = faltan; throw e }
}

function soloPost(req, res) {
  if (req.method !== 'POST') { res.status(405).json({ error: 'Usa POST' }); return false }
  return true
}

module.exports = { cotizar, referencia, sitio, cuerpo, crudo, soloPost, exigir }
