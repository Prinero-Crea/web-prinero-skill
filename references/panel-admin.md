# Panel de administración para el cliente (Cloudflare Pages + D1 + KV)

Le permite al cliente cambiar los textos, las fotos, los videos y las listas de su web sin tocar código, en
`https://<dominio>/administra`. La página llega ya armada desde el servidor con HTMLRewriter, así que no
parpadea y Google la lee completa. Plantilla en `plantillas/panel/`. Ejemplo real y completo en
`plantillas/panel/`. Adapta el panel a cada proyecto.

## Estructura del repositorio con panel
```
public/            ← la web (index.html, css, js, img, video) + public/administra/ + public/_headers
functions/         ← _middleware.js (arma la página), api/[[path]].js (API), media/[id].js (archivos subidos)
lib/               ← campos.js (qué se puede editar), render.js (cómo se pinta), seguridad.js (claves y sesiones)
db/schema.sql      ← tablas users, sessions, content, media, login_attempts
```
Si la web ya existía en la raíz, muévela a `public/` con `git mv` y cambia la ruta en `.claude/launch.json`.

## 1. Marcar la página
Cada parte editable lleva `data-edit="clave"`, y esa clave debe existir en `lib/campos.js`.
- **Texto** (`text`, `textarea`): va en el mismo elemento. Si el elemento tiene más cosas adentro (ícono, aviso de
  "abierto", svg), envuelve solo el texto en `<span data-edit="...">`. En el texto, `**negrita**` y Enter = salto de línea.
- **Titular con palabra subrayada** (`marca`): `**brillo**` → `<em class="mw-marca">`.
- **Atributo** (dirección que copia un botón, meta description): `data-edit-attr="data-dir"` o `"content"`.
- **Imagen** (`image`): en el `<img>`. Al cambiarla se quitan `srcset` y `sizes`.
- **Lista simple** (`list`): un elemento por línea (cinta de servicios). Se repite para el deslizamiento.
- **Fichas** (`items`): en el contenedor. `item` es el selector de cada ficha y `cols` lo que tiene cada una
  (`t`: text, textarea, image, media (foto o video), select; `sel`: dónde está dentro de la ficha; `attr`: de qué
  atributo se lee). El panel lee los valores originales con esto, y `render.js` tiene una función por clave en
  `ITEMS` que vuelve a pintar las fichas con el mismo HTML. **Si cambias el HTML de una ficha, cambia también su
  función en `ITEMS`.**
- **WhatsApp**: `<body data-wa="57...">`. Al cambiar el número se actualizan todos los `wa.me`, el texto visible con
  `data-wa-texto` y los scripts que leen `document.body.dataset.wa`.
- **SEO**: `<title data-edit="seo_title">` y `<meta name="description" data-edit="seo_description" data-edit-attr="content">`.
- **Preguntas frecuentes**: el `<script type="application/ld+json" id="faq-ld">` se vuelve a generar con las fichas.
- Script para marcar: hazlo con Python y `assert t.count(viejo) == 1` en cada reemplazo.
- Comprueba que cada clave de `campos.js` tenga su marca y que no haya marcas repetidas ni sin campo.

## 2. Que los scripts de la página lean lo editable
Nunca armes rutas a mano en JS (por ejemplo `'img/resultados/' + nombre + '-antes.webp'`). Lee los atributos que
pinta el servidor (`data-src-antes`, `data-src-despues`, `data-alt`, `data-wa`). Si la cantidad de fichas puede
cambiar, la retícula no puede depender de posiciones fijas: render pone `bento--libre` y el CSS acomoda la galería solo.

## 3. Adaptar la plantilla
- `functions/_middleware.js`: `PRINCIPAL` (dominio) y `TU-PROYECTO.pages.dev`. `REDIRIGIR_PAGES_DEV = false`
  hasta que el dominio abra con candado.
- `lib/seguridad.js`: nombre de la cookie con el nombre del cliente.
- `public/administra/index.html` y `admin.css`: título, nombre del negocio (`.marca-panel`) y colores de la marca
  en `:root` (`--blue` = color principal, `--deep` = fondo oscuro, `--bg` = fondo claro).
- Sin reseñas que escriban los visitantes: las reseñas reales de Google son una lista de fichas más.
- Rutas permitidas para archivos (API): `/media/<id>` (subidos) o `img/…` y `video/…` (propios de la web).
- En el panel, las rutas propias se ven con `/` delante (función `ver()`), porque el panel vive en `/administra/`.
- Agrega `Disallow: /administra` en robots.txt. El panel tiene un solo `<h1>`, si no la auditoría marca grave.

## 4. Cloudflare (con el conector, `execute`)
1. `POST /accounts/{id}/d1/database {name:'<cliente>-db'}` y `POST /accounts/{id}/storage/kv/namespaces {title:'<cliente>-media'}`
   (busca antes por nombre para no duplicar).
2. Corre `db/schema.sql` con `POST /accounts/{id}/d1/database/{uuid}/query {sql}`.
3. Usuarios: `python <skill>/scripts/usuarios_panel.py <carpeta>/insumos editor:"Equipo Prinero" prinero:"Prinero Crea"`.
   Guarda las contraseñas temporales en `insumos/accesos-panel-PRIVADO.txt`, **fuera del repo** e imprime solo el
   SQL con sal y hash. Corre ese SQL en D1. Nunca escribas las contraseñas en el chat, y no entres al panel
   en producción con ellas.
4. Proyecto de Pages: `PATCH /accounts/{id}/pages/projects/<proyecto>` con
   `build_config.destination_dir = 'public'` y en `deployment_configs.production` y `preview`:
   `d1_databases: {DB: {id}}`, `kv_namespaces: {MEDIA: {namespace_id}}`. No hace falta `wrangler.toml`.
5. Sube a GitHub. Espera el despliegue y, si falla con "unable to submit build job", haz
   `POST .../deployments/{id}/retry`.

## 5. Verificar sin tocar lo que ve el público
- `/` da 200, `/administra/` da 200, `/api/me` da 401 y un login falso responde "Usuario o contraseña incorrectos".
- Prueba de que funciona: guarda en `content` una ficha **idéntica** a la original (por ejemplo `pasos`), revisa con
  `curl` que la página la pinte y bórrala (`updated_by = 'prueba'`).
- En local (sin Functions), comprueba con un script en el navegador que cada campo `items` lee sus fichas sin vacíos.
- `?original=1` devuelve la página sin cambios: el panel la usa para "Volver al original".
