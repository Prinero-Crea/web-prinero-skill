# AEO · que los asistentes de IA respondan con tu web · Master Web

AEO (Answer Engine Optimization, también GEO) es preparar la web para que ChatGPT, Gemini, Perplexity, Claude, Copilot y
los resúmenes de IA de Google la entiendan, la citen y manden al cliente. No hay garantía de aparecer: se trata de que
la respuesta correcta esté en tu web, dicha de forma clara, verificable y fácil de extraer.

Herramienta: `scripts/seo.py <web> [--dominio https://... --aplicar]` revisa SEO y AEO juntos y escribe `llms.txt` y un
`robots.txt` que deja entrar a los rastreadores de IA.

## Lo que revisa seo.py (AEO)
- `llms.txt` en la raíz con el resumen del negocio y sus páginas.
- `robots.txt` que no bloquea a GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot ni Google-Extended (el dueño puede
  bloquearlos si quiere; es su decisión, no un descuido).
- Páginas de contenido con al menos un título en forma de pregunta (`¿Cuánto cuesta…?`, `¿Hacen domicilios?`).
- Respuesta directa: el primer párrafo después de cada pregunta responde en 50 palabras o menos.
- `FAQPage` en JSON-LD cuando la página tiene preguntas frecuentes (solo preguntas reales del negocio).
- Inicio con `LocalBusiness` u `Organization` completo: nombre, ciudad, teléfono, horario, `sameAs` de redes reales.

## Cómo escribir para respuestas
1. **Pregunta tal cual la hace el cliente** por WhatsApp o en Google, como título (h2 o h3).
2. **Primera frase = la respuesta.** Con el dato concreto: precio o rango, tiempo, zona, condición.
   "El ajuste de frenos cuesta $45.000 y sale el mismo día si llegas antes de las 2 p. m."
3. **Después, el detalle**: qué incluye, para quién no es, qué llevar.
4. **Datos en texto**, no solo en imágenes o PDF (los asistentes leen HTML).
5. **Entidad clara y consistente**: el mismo nombre, dirección y teléfono en la web, Google Business y redes.
6. **Fuentes y fechas** cuando hay cifras ("actualizado: noviembre 2026").
7. **Una página por pregunta importante** si da para más de 300 palabras (servicio, zona, comparación honesta).

## Preguntas que casi todo negocio debe responder
Precio o rango · cómo se pide o reserva · tiempos · zona de cobertura y envío · medios de pago · garantía, cambios y
devoluciones · horario y ubicación · qué lo hace distinto (con hechos, no adjetivos).
Sácalas de `insumos/` (chats de WhatsApp exportados, preguntas de Instagram) o pregúntale al dueño. Nunca las inventes.

## Medir
El dueño revisa en Search Console el tráfico de "AI Overviews" y en analítica las visitas que llegan desde chatgpt.com,
perplexity.ai o gemini.google.com (referencias). También sirve preguntarle a cada asistente por el negocio cada mes.
