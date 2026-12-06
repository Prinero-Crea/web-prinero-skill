# Conversión (CRO) · Master Web

Objetivo: que la persona que llega haga la acción principal del negocio (escribir, reservar, comprar) con la menor
fricción posible. `audita_web.py` revisa lo medible; el crítico revisa lo demás con estas reglas.

## Lo que revisa la auditoría
- Hay una acción principal y aparece arriba (en el primer 35 % de la página).
- Los enlaces de WhatsApp llevan mensaje prellenado (`?text=`) que dice de qué página viene el cliente.
- Ningún botón dice "Enviar", "Más información", "Click aquí" o "Leer más": el botón dice lo que pasa ("Pedir mi torta").
- Formularios de 5 campos o menos.
- Tiendas con políticas de envíos, cambios y privacidad.

## Reglas por página
1. **Una acción principal** por página; las demás se ven como secundarias (botón con borde o enlace).
2. **Arriba y repetida**: en el primer pantallazo y al final; en celular, botón fijo abajo en fichas de producto y servicios.
3. **Qué pasa después del clic**, junto al botón: "Te respondemos en menos de 1 hora", "Recoges mañana", "Pagas al recibir"
   (solo si es verdad).
4. **Precio o rango visible** cuando se puede publicar; si no, el botón dice "Preguntar precio".
5. **Objeciones respondidas** cerca del botón: envío, garantía, tiempo, medios de pago. Con datos reales del dueño.
6. **Prueba real**: testimonios con nombre y permiso, fotos de trabajos propios, cifras con fuente. Si no hay, no se
   inventa: se usa el proceso o el oficio como prueba.
7. **Formularios**: pide solo lo necesario para responder; teléfono antes que correo en Latam; nada de crear cuenta para comprar.
8. **Velocidad**: hero liviano (≤ 200 KB), fuentes con `font-display: swap`, imágenes en WebP con medidas.
9. **Confianza en la tienda**: medios de pago visibles, políticas en el pie y antes de pagar, datos del vendedor.

## Medición (la configura el dueño)
- Eventos mínimos: clic en WhatsApp, clic en llamar, agregar al carrito, inicio de pago, compra (webhook).
- Google Analytics 4 o el píxel de Meta los pone el dueño con sus cuentas; Claude deja los `data-evento` en los botones
  y la guía de dónde pegar el código. Sin cookies de terceros sin aviso (Ley 1581).
- Pruebas A/B solo con tráfico suficiente (cientos de visitas por variante); antes, mejor arreglar lo evidente.
