# Conectar pagos · Master Web

Claude prepara el código y guía paso a paso. **Crear la cuenta, verificar la empresa y copiar las llaves lo hace el dueño**
en el panel de la pasarela y en Vercel. Claude nunca pide llaves secretas por el chat ni las escribe en archivos.

## Cuál elegir (Colombia y Latam)
| Pasarela | Bueno para | Cómo se conecta con Master Web |
|---|---|---|
| Wompi (Bancolombia) | Colombia: tarjeta, PSE, Nequi, Bancolombia | Links de pago (`--pago links`) o Web Checkout (`--pago wompi`) |
| Mercado Pago | Colombia, México, Argentina, Chile, Perú, Uruguay, Brasil | Links de pago o Checkout Pro (`--pago mercadopago`) |
| Bold, PayU, ePayco | Colombia | Links de pago desde su panel (`--pago links`) |
| Stripe | Empresas registradas en países donde Stripe opera | Checkout (`--pago stripe`) |
| Sin pasarela | Empezar hoy | `--pago whatsapp`: pedido armado por WhatsApp |

Si duda: empezar con `whatsapp` o `links` (sin código, sin servidor) y pasar a checkout cuando haya ventas.

## Herramienta: `scripts/pagos.py`
- `pagos.py guia <wompi|mercadopago|stripe|links|whatsapp>`: el paso a paso exacto para el dueño (qué cuenta abrir, qué llave
  copiar y dónde, qué variables poner en Vercel, URL del webhook y cómo probar).
- `pagos.py revisar <web>`: qué falta (funciones, `vercel.json`, variables en Vercel si el proyecto está enlazado).
- `pagos.py probar <web>`: prueba local sin cobrar, con llaves falsas: el monto sale del servidor, un precio falso del
  navegador no cambia nada, se rechazan productos sin precio o inventados, y el webhook acepta la firma válida y rechaza
  la falsa. Formatos verificados con la documentación oficial (Wompi: `SHA256(referencia + monto en centavos + moneda +
  secreto)` y checksum de eventos; Mercado Pago: `id:<data.id>;request-id:<x-request-id>;ts:<ts>;` con HMAC SHA256;
  Stripe: `HMAC_SHA256(t + "." + cuerpo)`), revisados en noviembre de 2026.

## Paso a paso del checkout (wompi, mercadopago o stripe)
1. Antes de tocar código, verifica la documentación vigente de la pasarela (Context7 o la web oficial): campos, URLs y
   formato de firma cambian. Las plantillas en `plantillas/tienda/pagos/` son el punto de partida, no la verdad.
2. `tienda.py construir ... --pago <pasarela>` copia `api/_tienda.js`, `api/checkout.js`, `api/webhook.js` y `vercel.json`.
3. El dueño crea la cuenta en modo pruebas y pone en Vercel → Settings → Environment Variables (Preview primero):
   - Wompi: `WOMPI_PUBLIC_KEY`, `WOMPI_INTEGRITY_SECRET`, `WOMPI_EVENTS_SECRET`
   - Mercado Pago: `MP_ACCESS_TOKEN`, `MP_WEBHOOK_SECRET`
   - Stripe: `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `TIENDA_MONEDA`
   - Todas: `PASARELA=<wompi|mercadopago|stripe>`, `SITIO_URL=https://...`, opcional `AVISO_URL` (n8n, Make) para avisar cada pedido pagado.
4. El dueño registra la URL del webhook en el panel: `https://<dominio>/api/webhook`.
4b. `python <skill>/scripts/pagos.py probar <web>` y `pagos.py revisar <web>` sin fallas antes de publicar.
5. Prueba en el preview con tarjetas de prueba de la pasarela: pago aprobado, rechazado y abandonado. Revisa los logs de
   la función en Vercel: el webhook debe decir `pedido_pagado` solo en el aprobado.
6. Solo entonces llaves de producción (las cambia el dueño) y `despliega.py --prod` con su "sí".

## Lo que hace cada archivo
- `api/_tienda.js`: carga `tienda/productos.json`, valida id, variante y cantidad, y calcula el total en el servidor.
- `api/checkout.js`: crea el pago en la pasarela y devuelve `{url}`; el carrito redirige ahí.
- `api/webhook.js`: verifica la firma (Wompi: checksum SHA-256 de las propiedades del evento; Mercado Pago: `x-signature`
  HMAC y consulta del pago; Stripe: `Stripe-Signature` HMAC con tolerancia de 5 minutos) y reenvía el pedido a `AVISO_URL`.

## Lo que no se hace
- Guardar datos de tarjetas en la web (lo hace la pasarela).
- Marcar un pedido como pagado sin webhook verificado.
- Publicar en producción con llaves de prueba o sin haber probado un pago rechazado.
