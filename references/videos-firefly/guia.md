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

## 6. Recorrido UGC de conversión (formato Santafé)

Usar este formato cuando se pida replicar el anuncio de Santafé Resort Premium. Referencia probada de estructura, no garantía de rendimiento. La presentadora aparece en el gancho y en el cierre; su voz continúa sobre el establecimiento y servicios reales. El dominio se pronuncia al final para que la visita al sitio no llegue a ciegas.

**Regla obligatoria del modelo y control de créditos (confirmada por Mario, 29 dic 2026):**
- Para el formato UGC de Santafé, Cattleya, Doctor Juan y sus réplicas, utilizar **Veo 3.1 Lite con audio nativo** para la modelo hablando, gancho, locución de servicios y cierre. No sustituirlo por Seedance, Firefly Speech ni otro modelo de voz por iniciativa propia. Si Veo falla, conservar lo hecho, corregir la configuración y consultar a Mario antes de un cambio de modelo; no gastar en pruebas de modelos alternativos sin autorización expresa.
- **Seedance se reserva para efectos visuales y transformaciones**, cuando la escena lo amerite; no se usa para narración/diálogo de este formato. Si las imágenes serán cubiertas por B-roll real, no generar una toma larga y cara únicamente para extraer la voz. Preferir clips Veo Lite de 4, 6 u 8 segundos con la locución nativa y montaje de B-roll real.
- Antes de pulsar Generar, comprobar en la interfaz: objetivo de la escena, modelo exacto, audio, duración, resolución, relación 9:16, fotogramas aprobados y coste total de la generación. Contrastar contra el prompt y el esquema ya probado de Santafé. No regenerar escenas aprobadas si solo hay que corregir el sonido o el montaje.
- Reutilizar los dos fotogramas originales de la toma y el prompt histórico; no cambiar modelo, identidad, escenario, ropa ni encuadre sin instrucción expresa. Voz enérgica, clara y natural de Medellín; misma dirección de timbre en las tomas, pronunciación de cada servicio y pequeñas pausas. Si no se puede garantizar continuidad auditiva, no afirmar que es idéntica.
- Para Cattleya: la modelo termina de decir «hermosa» antes de mover ambos brazos; whoosh/impacto al culminar el gesto. Al decir «Mira este spa» se corta inmediatamente a material auténtico de Rubí trabajando, no hablando a cámara. Dermapen se pronuncia der-ma-PÉN. Mostrar recursos reales identificados de fibrosis y seguimiento de tratamientos, no consultas genéricas ni fotos falsas.
- Cumplir el presupuesto explícito del encargo. Más créditos disponibles no justifica un gasto innecesario. Subtítulos karaoke solo después de aprobar el video final.
- **Duración según lógica de acción:** si el gancho hablado ocupa unos cuatro segundos y debe terminar antes de un gesto, generar en Veo Lite **6 segundos**, reservar los primeros ~4 para terminar la frase, una pausa breve, ~1 segundo para el gesto, efecto sincronizado y corte. No intentar meter el gesto después del diálogo dentro de cuatro segundos si la frase ya consume ese tiempo. Mantener los dos fotogramas originales y el guion literal.
- **B-roll de tratamientos:** revisar primero los videos e imágenes reales del repositorio y los archivos recién subidos a Drive por Mario. Usar las tomas reales que correspondan al servicio, preferiblemente identificando a Rubí trabajando cuando diga «Mira este spa». Si no hay video real claramente identificado, crear una ilustración fiel y animarla con **Kling Video 2.5 Turbo** (verificar promoción sin créditos). Evitar imágenes estáticas: pedir movimiento realista de manos y cámara; para registros clínicos fotográficos solo movimiento editorial, sin modificar anatomía ni resultados. Mantener encuadre completo de la zona tratada, sin recortar lo esencial ni sexualizar el procedimiento.

**Antes de generar, revisar y guardar en `escenas.md`:**
- Guion hablado aprobado, literalmente, separado de las instrucciones de cámara/edición. Si piden «guion completo», devolver solo las palabras que se van a decir. No abreviar, agregar ni reescribir por cuenta propia; si la duración no alcanza, acordar un ajuste antes de gastar.
- Primer fotograma con brazos abiertos y presentadora a suficiente distancia para avanzar natural hacia cámara; último con ambos brazos señalando el lugar, uno por arriba y otro por abajo, misma persona, ropa, fondo, luz y escala coherente. Un avance solo hacia delante, sin retrocesos ni desplazamiento lateral. Acabar la última palabra del gancho **antes** de señalar; impacto sonoro exactamente al completar el gesto. Corte inmediato al establecimiento real, mientras empieza «Mira este lugar/spa…». No prolongar la toma por decir la ubicación.
- Referencia histórica: Veo 3.1 Lite, 9:16, 720p: apertura 4 s, voz intermedia 8 s sobre el B-roll hasta 10 s y cierre 6 s (total de montaje 20 s). Verificar duración, audio y coste actual en interfaz; solicitar aprobación antes de cada generación que consume créditos. No regenerar a ciegas: revisar el clip y corregir la causa concreta.
- Priorizar video real a pantalla completa de cada servicio, cortado en cuanto la voz lo nombra; cuando falte material real, recreación ilustrativa fiel, imagen limpia sin marco ni texto incrustado. Animar en Kling únicamente si confirma el coste permitido; no presentar una recreación como caso real. Las etiquetas editoriales propias sí están permitidas y se agregan en edición.
- Cierre: misma persona y voz; mostrar pantalla de celular de tamaño realista, estable, al decir dominio y CTA. Usar captura de la página publicada, componerla en edición si la IA deforma el texto. Confirmar que el CTA se oye completo.
- La referencia histórica pidió no música en las tres tomas para mezclar una sola pista instrumental continua al final; para nuevas generaciones seguir el requisito de audio integrado de la sección 3 si el usuario quiere minimizar edición. Pedir música original instrumental de fondo, voz clara y predominante, efectos precisos; nunca música protegida. Evitar cantar o duplicar las voces. No confundir música con subtítulos: estos últimos únicamente después de aprobar el montaje final.
- Control previo a entregar: ver movimiento de principio a fin, escuchar pronunciación, fuerza y continuidad de voz, confirmar corte al terminar la palabra del gancho y efecto sincronizado, comprobar música de fondo audible sin tapar voz. Si el modelo no respeta el audio, no afirmar que lo hizo; ajustar antes de una nueva generación.

### Prompts de referencia originales (conservar textualmente; adaptar únicamente el contenido y la acción confirmados)

**Apertura**

```text
Travel UGC commercial, single continuous shot. Start exactly on the first approved image and end on the second. Same adult Colombian presenter, same location, outfit and face. She walks naturally a short distance on the dry poolside deck, smiles and gestures toward the pool; camera tracks backward gently at eye level, keeping her entire body and the real white apartment tower visible. Natural waves and soft water ripples, realistic sun, no deformation, no new buildings. She looks into camera and says exactly in friendly neutral Colombian Spanish: «¿Buscas un plan de fin de semana cerca de Medellín?» Natural pace, accurate lip synchronization, clear confident female voice. Subtle pool water ambience and a gentle transition whoosh at the end, no music, no overlay text, no captions.
```

**Locución intermedia**

```text
Same Colombian travel presenter and pool setting as approved reference frames, natural UGC. She introduces the place with a warm enthusiastic neutral Colombian Spanish voice and says exactly: «Mira este lugar en Santa Fe de Antioquia: cuatro piscinas, toboganes, parque acuático y un apartamento completo para cuatro personas.» Complete line, no extra words, crisp articulation, lively pace, natural short pauses. Direct to camera. Clear foreground speech, no music, no titles, no subtitles, no additional voices. This audio will continue over the real property footage.
```

**Cierre**

```text
A short authentic Colombian vacation UGC commercial. Start and end on the two exact approved reference photos. Same adult female presenter, same face and hair, same real resort pool at golden hour. She looks up from her smartphone, smiles, turns its screen facing the camera, and gently extends it closer to the lens while keeping her face and body visible. Screen rectangular and stable for later editing. Realistic hands and light, shimmering pool water, warm atmosphere, one continuous take. Native Colombian woman speaking everyday Medellín Spanish, lively and warm, with fluent English pronunciation of the brand Resort Premium. EXACT SPOKEN DIALOGUE (phonetic spelling for pronunciation): «Entra a Santafé rizórt prímiam punto com y reserva directo». The phonetic words rizórt prímiam mean the English brand Resort Premium: pronounce them like the native English words, ri-ZORT PREE-mee-um, IPA /rɪˈzɔːrt ˈpriːmiəm/. Voiced English Z in Resort (not S), English R and final T, stress ZORT; Premium starts PREE, unstressed mee-um. Do not speak these directions. Say the whole dialogue naturally without pausing or repeating, punto com as Spanish words. Accurate lips, no extra speech. Subtle pool ambience, soft chime on phone reveal, no music, no captions or text overlays.
```

## Modelos y tipos de anuncio

Consulta [modelos y créditos](modelos-y-creditos.md) y [ejemplos de guion](ejemplos.md). Kling o Seedance suelen servir para movimiento; Veo para personas hablando, sujeto al modelo, coste y disponibilidad vigentes. Para voces externas, usa solo el proveedor elegido y accesible. Prioriza UGC demostrado, demostración de producto, contraste antes/después honesto o mini historia de un problema y su solución. Evita prometer resultados no verificados.
