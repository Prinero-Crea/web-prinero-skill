# Tienda virtual · Master Web

Cuándo: el negocio vende productos o servicios con precio y quiere que el cliente arme su pedido en la web.
Herramienta: `scripts/tienda.py` (catálogo, fichas, carrito, políticas y pagos desde una hoja de productos).

## Elegir el tamaño correcto (dilo en el onboarding)
| Caso | Qué usar |
|---|---|
| Hasta ~150 productos, inventario simple, cobra por WhatsApp o links de pago | `tienda.py` en la web estática (por defecto) |
| Quiere pagar en línea con tarjeta, PSE o Nequi dentro de la web | `tienda.py --pago wompi` o `--pago mercadopago` (funciones en Vercel) |
| Cientos de productos, variantes con inventario por talla, facturación electrónica, varios vendedores | Shopify o WooCommerce. Master Web hace la web de marca y enlaza a esa tienda; no la reemplaza. |

## Flujo
1. Onboarding: pregunta cuántos productos hay, cómo cobra hoy y si tiene fotos reales (`references/fotos.md`).
2. `python <skill>/scripts/tienda.py plantilla insumos/productos.csv` y que el dueño la llene (o llénala tú con lo que haya
   en `insumos/`: catálogos en PDF, listas de precios, capturas). Columnas:
   `id, nombre, categoria, precio, precio_antes, descripcion, imagen, alt, stock, variantes (A|B), link_pago, destacado`.
3. Fotos: `python <skill>/scripts/fotos.py <carpeta> <web>/img/productos --formato ficha` (fondo parejo, 1:1, WebP).
4. `python <skill>/scripts/tienda.py revisar insumos/productos.csv` → 0 graves.
5. `python <skill>/scripts/tienda.py construir <web> --productos insumos/productos.csv --negocio "..." --whatsapp 57... --pago <modo> --css estilos.css [--dominio https://...]`
6. Ajusta `tienda/tienda.css` al concepto cambiando los tokens `--mw-*` de la web (no reescribas la estructura).
7. Enlaza "Tienda" en el menú y pon el producto estrella en el inicio con su botón.
8. Llena las políticas (`tienda/politicas/*`): todo `[POR CONFIRMAR]` lo resuelve el dueño. Sin políticas no se publica.
9. Con pasarela: `pagos.py probar <web>` sin fallas y `pagos.py guia <pasarela>` para el dueño.
10. `seo.py` y `audita_web.py` en 0 graves. El crítico prueba el carrito a 375 px.

## Modos de pago (`--pago`)
- `whatsapp` (por defecto): el carrito arma el pedido con total y lo manda al WhatsApp del negocio. Cero comisiones, cero
  configuración. El dueño cobra por transferencia, Nequi, Daviplata o contraentrega.
- `links`: cada producto con su `link_pago` (Wompi, Mercado Pago, Bold o PayU lo crean desde su panel, sin código).
  Con un solo producto en el carrito aparece "Pagar en línea"; con varios, el pedido va por WhatsApp.
- `wompi` / `mercadopago` / `stripe`: checkout real. Copia `api/checkout.js` (recalcula precios en el servidor con
  `tienda/productos.json`), `api/webhook.js` (verifica la firma y confirma el pago) y `vercel.json`. Ver `pagos.md`.

## Reglas que no se rompen
- Nunca inventes precios, stock, descuentos, reseñas ni "más vendido". Lo que no esté: `[POR CONFIRMAR]`.
- `precio_antes` solo si es un precio real anterior (en Colombia, publicidad engañosa: Ley 1480).
- El precio que cobra la pasarela sale del servidor, nunca del navegador.
- Llaves secretas solo en las variables de entorno de Vercel. No se escriben en el código ni se piden por el chat.
- Pedido pagado = webhook aprobado. Que el cliente vuelva a `/tienda/gracias/` no confirma nada.
- Políticas visibles en el pie y antes de pagar: envíos, cambios y retracto, privacidad (Ley 1581), términos.
