# SEO en todas las páginas · Master Web

Objetivo: que Google y los asistentes de IA (ChatGPT, Gemini, Perplexity, Claude) entiendan cada página y la puedan
citar. No se promete posición: se deja la web sin excusas técnicas y con contenido que responde.

Herramientas: `scripts/seo.py <web>` (informe por página) y `seo.py <web> --dominio https://... --aplicar`
(sitemap.xml, robots.txt, llms.txt, canonical, og:url y og:image absolutas). `audita_web.py` revisa lo básico de
todas las páginas y frena con graves.

## Por página (lo revisa seo.py)
- **title** único, 30-65 caracteres: qué es + dónde o para quién + marca. "Ajuste de frenos en Medellín · Taller La Cadena".
- **meta description** única, 70-160: qué gana la persona y la acción ("Pide por WhatsApp", "Reserva hoy").
- **Un h1** con la palabra que la gente busca, dicha como la dice el cliente (no el nombre interno del servicio).
- **canonical** absoluto, **og:title/description/image** (la imagen con URL absoluta: así se ve en WhatsApp).
- **JSON-LD** según la página: `LocalBusiness` (inicio, con dirección, horario y teléfono reales), `Product` + `Offer`
  (fichas de la tienda, las pone tienda.py), `BreadcrumbList`, `FAQPage` solo con preguntas reales del negocio,
  `Service` para servicios. Nunca reseñas o calificaciones inventadas en el schema.
- **Imágenes**: alt que describe lo que se ve, width/height, WebP, `loading="lazy"` bajo el pliegue (fotos.py lo deja listo).
- **Enlaces internos**: cada página enlazada desde otra (sin huérfanas), con texto que dice a dónde va.
- **Contenido**: páginas de servicio o producto con al menos 120 palabras útiles: qué incluye, precio o rango, tiempo,
  para quién es y para quién no, preguntas frecuentes reales.

## SEO local (negocios con local o zona)
- Ciudad y barrio en title, h1 o primer párrafo del inicio y de cada servicio, como lo dice la gente ("en Laureles").
- `LocalBusiness` con `address`, `geo`, `openingHours`, `telephone` y `sameAs` (redes reales).
- Mismo nombre, dirección y teléfono que el perfil de Google Business (lo actualiza el dueño).
- Una página por servicio importante en vez de un solo bloque con todo.

## Para asistentes de IA (GEO/AEO)
- Respuestas directas arriba: la primera frase de cada sección responde la pregunta que la titula.
- Datos concretos y verificables (precio, tiempo, cobertura) en texto, no solo en imágenes.
- `llms.txt` en la raíz (lo escribe seo.py) con la lista de páginas y su resumen.
- FAQ con las preguntas que el negocio sí recibe por WhatsApp.

## Al publicar (fase 8)
1. `seo.py <web> --dominio https://dominio --aplicar` y vuelve a correr `audita_web.py`.
2. El dueño verifica el dominio en Google Search Console y envía `https://dominio/sitemap.xml`.
3. Nada de esto se hace con dominio de prueba: en previews, `robots` no importa porque Vercel ya los marca noindex.
