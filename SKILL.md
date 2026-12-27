---
name: web-prinero-skill
description: Flujo completo y propio de Prinero Crea para hacer la web de un negocio cliente de principio a fin. Incluye componentes de Master Web (fases, agentes, scripts de auditoría, SEO, AEO y CRO, plantillas de movimiento), la guía de efectos por sección con sus prompts, fotos con ChatGPT Desktop en modo Work (lotes), videos con Adobe Firefly en modelos gratis (foto inicial y final) controlando Chrome, y publicación en GitHub + Cloudflare Pages (nunca Vercel). Úsala SIEMPRE que la usuaria pida "hazme la web de <negocio>", "empecemos con <cliente>", recomendar efectos para las secciones, fondos o secuencias en video, mejorar fotos de un cliente o publicar una web, aunque no nombre la habilidad.
---

# Web Prinero Skill · de la carpeta del cliente a la web publicada

Habla SIEMPRE en español simple. `<skill>` = esta carpeta. Consulta los recursos incluidos y sus límites en README.md:

| Necesitas | Archivo |
|---|---|
| Fases detalladas de Master Web (0 a 8, 3 pausas, reglas) | `references/master-web-fases.md`, `references/guia-master-web.md` |
| **Recomendar un efecto + prompt por sección** | `references/efectos-web.md` y `references/estilos.md` |
| Prompts listos (crear web, onboarding, /goal, /loop, estilos, videos, publicar) | `references/prompts-prinero.md` |
| Concepto, anti-genérico, movimiento | `references/conceptos.md`, `anti-generico.md`, `motion.md` |
| Onboarding y ficha del negocio | `references/onboarding.md`, `plantillas/ficha-negocio.md` |
| SEO, AEO (asistentes de IA), CRO | `references/seo.md`, `aeo.md`, `cro.md` |
| Fotos reales del negocio | `references/fotos.md` + `scripts/fotos.py` |
| Fotos con ChatGPT Desktop (Work, lote) | `references/chatgpt-work.md` |
| **Videos con Firefly controlando Chrome** | `references/firefly-chrome.md` |
| **Anuncios Meta Ads y video completo (copy, guion, fotogramas, Firefly y edición)** | `references/videos-firefly/SKILL.md` → `references/videos-firefly/guia.md` |
| Paseo de video con scroll | `references/paseo-scroll/` |
| Tienda y pagos | `references/tienda.md`, `references/pagos.md`, `plantillas/tienda/` |
| Publicar en GitHub + Cloudflare | `references/publicar.md` |
| **Panel para que el cliente edite su web** | `references/panel-admin.md` + `plantillas/panel/` + `scripts/usuarios_panel.py` |
| **Dominio: dónde comprar barato y conectarlo** | `references/dominios.md` |
| Ejemplo ficticio | `ejemplo/prinero/` |
| Agentes (constructor, crítico, motion, SEO…) | `agentes/mw-*.md` |
| Plantillas de movimiento | `plantillas/base/` (motion.css, revela.js, antes-despues, giro360) |

Scripts: `python <skill>/scripts/<script>.py` (onboarding, nuevo_brief, arma_equipo, fotos, piezas, seo,
audita_web, capturas, estado). **No uses `despliega.py`** (es para Vercel): publica con `references/publicar.md`.

Las plantillas de pagos heredadas requieren Vercel; no desplegarlas en Cloudflare sin adaptación y pruebas. El motor externo de scroll no está incluido.

## Regla de oro
Si cambias el nombre del negocio por el de la competencia y la página sigue funcionando, es genérica: rehaz el concepto.

## Flujo
1. **Material del cliente:** `FOTOS/`, maqueta, Instagram(s), ficha de Google.
   - Instagram sin sesión: portadas `og:image` (640 px). Videos solo a 344 px.
   - Google Search pone CAPTCHA → usa Google Maps `/maps/search/<negocio>` (dirección, horario, reseñas).
   - Nunca inventes place_id, código postal, reseñas, cifras ni precios. Lo que falte → `[POR CONFIRMAR]`.
2. **Onboarding en un solo mensaje** (pausa 1). Lo que la usuaria no sepa lo decides tú y lo anotas.
3. **Concepto + DESIGN.md** (pausa 2): "La web es ___ y el momento firma es ___". Paleta del Brand Kit de Canva
   si hay; si no, de las fotos y la maqueta.
4. **Efectos:** lee `references/efectos-web.md` y propón un efecto + prompt por sección (uno solo es el momento
   firma), con los prompts de ChatGPT o Firefly para las piezas.
5. **Fotos:** reales primero. Baja calidad → ChatGPT Work las mejora sin cambiar cabello, colores ni personas
   (compara). Cuadros para video: pareja inicial/final en lote. Lo generado nunca se hace pasar por clientas,
   equipo o local.
6. **Videos:** siempre con **foto inicial y final** para que se note el efecto (un video casi quieto no sirve).
   Firefly → `insumos/firefly/` → ffmpeg (< 2 MB) → `web/video/`. La web funciona sin video (póster).
7. **Construcción, auditoría y crítico:** `seo.py`, `audita_web.py` (0 graves), `capturas.py` 375/768/1280,
   agente `mw-critico` distinto del constructor (promedio ≥ 4). Máximo 3 vueltas.
8. **Publicar** (pausa 3, OK explícito): GitHub + Cloudflare Pages.
9. **Panel del cliente** (si lo pide o va a cambiar textos y fotos): `references/panel-admin.md`. La web pasa a `public/`.
10. **Dominio:** recomienda dónde comprar (`references/dominios.md`), comprueba con RDAP que la compra terminó, crea la zona
    y entrega los 2 nameservers. Con candado, activa la redirección desde `.pages.dev`.

## Velocidad en el navegador
- Lee con texto y botones (`get_page_text`, `find`, `read_page`) o un script corto; captura solo si no encuentras algo.
- Junta pasos en `browser_batch`. Ningún script de más de ~30 s (límite 45 s): sondea con llamadas cortas.
- Páginas con Shadow DOM (Firefly): recorre `shadowRoot` con `javascript_tool`.

## Reglas que no se rompen
No inventar reseñas, precios ni fotos de clientas · no publicar ni enviar sin OK · contraseñas y pagos los hace
la usuaria (las temporales del panel van a `insumos/`, nunca al chat ni al repo) · revisar el costo en créditos antes de generar (solo modelos gratis salvo OK) · no eludir bloqueos de seguridad.
