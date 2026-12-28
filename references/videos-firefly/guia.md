---
name: videos-firefly
description: Produce anuncios y videos cortos para Meta Ads, Reels, Facebook y TikTok: concepto, guion de venta, fotogramas de ChatGPT, clips de Adobe Firefly y edición final. También prepara prompts para UGC, demostraciones y videos cinematográficos.
---

# Videos con IA para anuncios: oferta → guion → fotos → Firefly → edición

Esta habilidad integra la parte de copy de `mw-copy`, el criterio visual de `mw-piezas`/ `mw-fotos` y la generación de video de Firefly. No requiere construir una web.

## 1. Brief y oferta

- Abre los enlaces de los servicios o productos y verifica las condiciones vigentes: público, beneficio real, precio, alcance, moneda, forma de pago y CTA. No inventes precios, ahorros, reseñas, resultados ni plazos.
- Distingue un precio único de un plan mensual; el precio de un combo debe indicar qué incluye, los límites y si tiene cobros recurrentes. No anuncies una propuesta de precio hasta que el usuario la apruebe.
- Para una campaña de varios servicios, usa una promesa central y UN CTA: por ejemplo, atraer con videos, presentar la oferta en una web y atender por mensajería. No intentes explicar todas las características en el anuncio.
- Si la oferta o una página aún no existe, omite su precio y dirige a una consulta, sin simular una compra o una funcionalidad ya publicada.

## 2. Concepto y copy

Antes de gastar créditos, propone 3 ideas breves (toma, qué se ve, qué se dice) y recomienda la más fuerte por objetivo. Si el usuario ya eligió el concepto, procede. Para anuncios de conversión, usa gancho visual y verbal en los primeros 2 s, una demostración concreta, beneficio y cierre. Escribe en español natural del público objetivo; evita lenguaje genérico. El titular en pantalla debe ser corto y legible. Un solo llamado a la acción verificable (por ejemplo, «Escríbenos»). El precio es opcional y solo si está confirmado.

- En anuncios de venta, prioriza un gancho de alto contraste tipo **vaca púrpura** en los primeros 2–3 segundos: una metáfora visual sorprendente y comprensible sin sonido. Después muestra una solución creíble con tomas realistas de producto o servicio, y termina con una oferta clara. Cuando convenga, combina una presentadora que habla a cámara con su misma voz en off sobre planos de apoyo. No presentes recreaciones como testimonios reales.
- Si hay precios individuales y un combo aprobado, se pueden mostrar ambos precios, su suma tachada y el precio final. No digas el ahorro salvo que el usuario lo pida; no inventes vigencias ni fechas.

## 3. Guion por tomas y fotogramas

- Para Meta Ads, propone por defecto 16–24 s en 9:16, 2–3 tomas de 8 s o clips más cortos cuando el modelo lo requiera; deja un segundo final legible para el CTA. Adapta duración y recorte a la colocación; verifica requisitos oficiales si el usuario pide una especificación exacta.
- Máximo aproximado de 3 palabras habladas por segundo; 8 s ≈ 24 palabras. Planifica voz, ambiente, textos y cortes antes de generar. Reserva margen para respirar y para que el CTA quede legible.
- **Audio y efectos integrados por defecto en cada concepto de Firefly:** pide voz hablada en español colombiano con identidad y timbre consistentes, música instrumental original y continua incluso bajo la voz, efectos sonoros sincronizados (notificaciones, whoosh, impactos suaves, ambiente) y efectos visuales/cámara descritos para esa toma. El objetivo es minimizar la edición posterior. Nunca recrees música protegida. Indica que se trata de niveles objetivo, no una garantía del generador: voz en primer plano, picos −6 a −3 dBFS; efectos −18 a −12 dBFS; fondo musical −25 a −20 dBFS. Ajusta según inteligibilidad, escucha el resultado y no atribuyas niveles a pistas aisladas si solo hay mezcla estéreo; limita la mezcla final a −1 dBTP como referencia. Si el modelo no admite audio, explica la limitación y acuerda el flujo.
- No pidas que el generador cree subtítulos, captions ni palabras karaoke. Los letreros gráficos de precios u oferta aprobados son distintos de subtítulos y se pueden integrar al plano si se mantiene legibilidad.
- Por toma: 1 foto inicial, 1 final derivada de la inicial, 1 concepto de Firefly. Consulta [prompts de fotos](prompts-fotos.md) y [formato de concepto](formato-concepto.md). Reutiliza una referencia del mismo personaje o producto al generar cada nueva imagen; no alteres el producto real.
- Prioriza fotos y clips reales cuando existan. Las recreaciones IA no son testimonios, clientas, resultados ni locales reales. Identifica recreaciones cuando puedan confundirse. No generes interfaces o logos ajenos dentro de fotogramas; usa interfaces genéricas y agrega texto y la marca propia durante la edición si hay autorización y activos válidos.
- Foto final casi igual a la inicial: una sola diferencia de acción, encuadre coherente y un solo movimiento de cámara por toma (dolly, paneo, órbita). Evita movimientos simultáneos o deformaciones.

## 4. Dos modos de producción

**Modo de entrega de prompts:** si el usuario va a producir, entrega bloques para copiar y pegar con el título fuera del bloque (herramienta, qué adjuntar, nombre de archivo). Una pieza por bloque.

**Modo generación asistida:** si el usuario pide que el asistente produzca o use el navegador en la nube, genera y revisa los fotogramas de ChatGPT; abre Adobe Firefly en el navegador indicado, verifica la sesión, usa la interfaz visible de generación y carga las imágenes mediante los controles soportados. Si se requiere inicio de sesión, solicita una intervención segura del usuario en esa pestaña; no pidas contraseña ni códigos, ni uses otros proveedores sin su consentimiento. No eludas restricciones de acceso o de la interfaz. Lee [guía Firefly](../firefly-chrome.md) y [modelos y créditos](modelos-y-creditos.md) como referencias históricas, y confirma en la interfaz actual que el modelo admite imágenes inicial y final, duración, proporción y coste. No asumas que una promoción sigue activa. Genera sin cargo adicional solo cuando la interfaz lo confirme y el usuario haya autorizado el trabajo; si consume créditos de pago, detente y solicita aprobación del coste antes de generar. Si no hay opción compatible, informa el bloqueo y entrega los fotogramas, guion y conceptos ya listos.

Verifica cada toma descargada: duración, relación de aspecto, continuidad de personaje/producto, movimiento, errores visibles y sonido. Reintenta solo si es necesario y bajo el mismo límite de coste. Cuando falle «No se puede cargar», consulta [errores](errores-firefly.md) y usa una alternativa soportada, no atajos de seguridad.

## 5. Edita y entrega

- Monta los clips con los efectos visuales, efectos sonoros, voz y música original ya generados, corrige solo lo necesario (continuidad, volumen, cortes, títulos y oferta). Evita texto o llamadas a la acción cerca de los bordes en formatos verticales; compón con zona segura para los controles de la plataforma. Entrega primero el montaje completo **sin subtítulos** para aprobación del usuario.
- **Solo después de que el usuario apruebe el montaje final, agrega subtítulos estilo karaoke sincronizados por palabra o grupos cortos con énfasis animado en la palabra activa.** No adelantes este paso: si el guion o el montaje cambia, vuelve a solicitar aprobación antes de subtitular. Mantén la zona segura y comprueba ortografía, sincronización y legibilidad. Entrega la versión final subtitulada como archivo separado.
- Entrega un MP4 H.264 con audio AAC si hay audio, 1080×1920 cuando las fuentes permitan una salida vertical de calidad. No apliques el límite de 2 MB ni el comando sin audio de videos de fondo web a un anuncio. Comprueba el video final con audio y sin audio, legibilidad de CTA, encuadre, coherencia y duración; no afirmes que generaste o probaste un clip si solo preparaste los prompts.
- Guarda `escenas.md` con el brief confirmado, guion por toma, prompts de fotogramas y concepto, notas de edición y versión. Si el entorno puede crear archivos, guarda los fotogramas y clips por toma y el MP4 final; entrega por el mecanismo de archivos del chat. No publiques la campaña ni cambies precios web sin instrucción explícita.

## Modelos y tipos de anuncio

Consulta [modelos y créditos](modelos-y-creditos.md) y [ejemplos de guion](ejemplos.md). Kling o Seedance suelen servir para movimiento; Veo para personas hablando, sujeto al modelo, coste y disponibilidad vigentes. Para voces externas, usa solo el proveedor elegido y accesible. Prioriza UGC demostrado, demostración de producto, contraste antes/después honesto o mini historia de un problema y su solución. Evita prometer resultados no verificados.
