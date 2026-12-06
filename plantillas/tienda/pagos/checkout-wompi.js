// Master Web · api/checkout.js para Wompi (Colombia) — Web Checkout con firma de integridad.
// Variables de entorno (las pone el dueño en Vercel, nunca en el código):
//   WOMPI_PUBLIC_KEY        llave pública (pub_test_... en pruebas, pub_prod_... en producción)
//   WOMPI_INTEGRITY_SECRET  secreto de integridad (Desarrolladores > Secretos para integración técnica)
//   SITIO_URL               https://tudominio.com (a dónde vuelve el cliente)
// Antes de producción: verifica parámetros con la documentación vigente de Wompi y prueba en sandbox.
const crypto = require('crypto')
const { cotizar, referencia, sitio, cuerpo, soloPost, exigir } = require('./_tienda')

module.exports = async (req, res) => {
  if (!soloPost(req, res)) return
  try {
    exigir(['WOMPI_PUBLIC_KEY', 'WOMPI_INTEGRITY_SECRET'])
    const { total, moneda } = cotizar(await cuerpo(req))
    if (moneda !== 'COP') throw new Error('Wompi cobra en COP')
    const centavos = Math.round(total * 100)
    const ref = referencia()
    const firma = crypto.createHash('sha256')
      .update(`${ref}${centavos}${moneda}${process.env.WOMPI_INTEGRITY_SECRET}`).digest('hex')
    const q = new URLSearchParams({
      'public-key': process.env.WOMPI_PUBLIC_KEY,
      currency: moneda,
      'amount-in-cents': String(centavos),
      reference: ref,
      'signature:integrity': firma,
      'redirect-url': `${sitio(req)}/tienda/gracias/`,
    })
    res.status(200).json({ url: `https://checkout.wompi.co/p/?${q.toString()}`, referencia: ref })
  } catch (e) {
    res.status(e.faltan ? 500 : 400).json({ error: e.message })
  }
}
