# Videos en Adobe Firefly controlando Chrome

## Requisitos
- Claude in Chrome activo **antes** de abrir la sesión de Claude (si se activa con la sesión abierta, las
  herramientas no cargan: cerrar y abrir Claude y Chrome). No hace falta abrir el panel lateral.
- La usuaria ya tiene la sesión de Adobe iniciada. Nunca escribas contraseñas.
- El navegador integrado de Claude NO sirve: no sube archivos locales. Computer use sobre Chrome es solo lectura.

## ⭐ Ruta buena: https://firefly.adobe.com/video-generate
En esta pantalla (la nueva, con barra inferior "Imagen / Video" y selector "modelo · 16:9 · 1080p"),
**Kling Video 2.5 Turbo acepta Primer fotograma + Último fotograma y es gratis a 1080p** (descubierto por la
usuaria). Úsala para todos los videos con efecto (vuelos tipo dron, cambios de escena, paseo con scroll).
- Selector de modelo: clic en "modelo · 16:9 · 1080p" → clic en el campo Modelo → la lista es un `SP-MENU-ITEM`
  cuyo texto es "Kling Video 2.5 Turbo" (búscalo recorriendo `shadowRoot` y haz `.click()` en el SP-MENU-ITEM).
- Hay 2-3 `input#file-input`: el del botón "Último fotograma" es el último de la lista (x más a la derecha).
  Sube primero el Primer fotograma con el puente; luego crea otro puente apuntando al último input.
- Prompt en el cuadro "Describe lo que deseas generar"; generar = flecha redonda a la derecha.
- Costo: si no hay indicador de créditos junto a la flecha y el contador "N/10000 créditos restantes" no baja, es gratis.
- Los videos quedan en la carpeta del proyecto de Firefly (arriba a la izquierda) y en la tira derecha.

## Modelos en la pantalla vieja /generate/video (revisado el 2026-12-05)
- Gratis = los que tienen el **cofre de regalo** ("Promoción ilimitada"): Firefly Video, Runway Gen-4.5,
  Ray3.14 y Kling 2.5 Turbo. **No usar Firefly Video** (a la usuaria no le gusta).
- Los videos SIEMPRE con **foto inicial y final** (si no, casi no se mueve y no se nota el efecto).
- En la interfaz de Firefly:
  - **Ray3.14**: Primer + Último. **Gratis solo a 720p**; a 1080p cobra 400 créditos. ← el que usamos.
  - Kling 2.5 Turbo: solo "Primer" (dice "Se requiere un primer fotograma"). Runway Gen-4.5: solo "Primer".
  - Kling 3.x / Seedance / Veo aceptan los dos, pero cobran créditos.
- **Kling con foto inicial y final** es, según la experiencia de la usuaria, el mejor modelo para vuelos tipo
  dron y cambios de escena o de cámara: ideal para el **paseo con scroll** (`references/paseo-scroll/`) y
  las transiciones entre secciones. Úsalo ahí; si en Firefly cobra, avisa el costo y pide OK. Ray3.14 (gratis,
  720p) sirve para fondos suaves (luz, vetas, brillo).
- Antes de pulsar Generar, lee el costo: botón `SP-ACTION-BUTTON[aria-label="Coste de generación"]`
  ("Utiliza N créditos"). Si existe, no generes sin OK; si no aparece, es gratis.

## Pasos
1. `tabs_context_mcp` → `navigate` a `https://firefly.adobe.com/generate/video`. Tarda ~10 s en cargar.
2. **Elegir modelo** (menú en Shadow DOM) con `javascript_tool`:
   ```js
   let f=null;(function w(r){r.querySelectorAll('*').forEach(e=>{if(e.shadowRoot)w(e.shadowRoot);
   if(!f&&e.tagName==='SP-MENU-ITEM'&&/Kling 2\.5/.test(e.textContent))f=e})})(document);f&&f.click();
   ```
3. **Subir el fotograma** (el `input[type=file]` está dentro de `FIREFLY-UPLOAD-NEW`, invisible para `find`):
   crea un input "puente" en la página, súbele el archivo con `file_upload` y pásalo al real:
   ```js
   const p=document.createElement('input');p.type='file';p.id='proxy-subida';
   p.setAttribute('aria-label','proxy subida');p.style.cssText='position:fixed;top:0;left:0;z-index:99999';
   document.body.appendChild(p);
   p.addEventListener('change',()=>{let real=null;(function w(r){r.querySelectorAll('*').forEach(e=>{
     if(e.shadowRoot)w(e.shadowRoot);if(e.tagName==='INPUT'&&e.type==='file')real=e})})(document);
     const dt=new DataTransfer();[...p.files].forEach(f=>dt.items.add(f));real.files=dt.files;
     real.dispatchEvent(new Event('change',{bubbles:true,composed:true}));},{once:true});
   ```
   Luego `find "proxy subida"` → `file_upload` con la ruta absoluta → borrar el puente.
4. **Prompt**: clic en el cuadro "Indicación" y `type` (en inglés, cámara fija, sin partículas ni destellos).
5. **Generar**: botón azul abajo a la derecha. La página se congela mientras genera: sondea cada ~20 s con un
   script corto que busque "Generando vídeo…" o un `<video>` nuevo. No uses capturas mientras genera.
   Con dos fotos hay dos `input#file-input` (0 = Primer, 1 = Último): crea dos puentes, uno por índice.
6. **Descargar**: botón "Descargar" arriba. Chrome abre "Guardar como" (no se puede controlar: pídele a la
   usuaria que pulse Guardar). Después muévelo de Descargas a `insumos/firefly/`.

## Comprimir para la web (scrub o fondo)
```
ffmpeg -i clip.mp4 -an -vf "scale=1920:-2" -c:v libx264 -preset slow -crf 28 -g 6 -keyint_min 6 -sc_threshold 0 -pix_fmt yuv420p -movflags +faststart salida.mp4
```
Meta: < 2 MB. Póster = primer cuadro en WebP.

## Varios videos a la vez y descarga (pantalla /video-generate)
- Se pueden poner varios en cola: tras pulsar generar, cambia las fotos con los inputs `replacement-upload`
  (el de x menor = Primer, el de x mayor = Último), cambia el prompt (Ctrl+A y escribir) y vuelve a generar.
  Probado con 3 a la vez, sin gastar créditos.
- Descargar: botones "Descargar" de cada tarjeta (recorriendo `shadowRoot`); Chrome los baja solos a Descargas con
  el inicio del prompt como nombre.
- Revisar cuadros con ffmpeg: `ffmpeg -i v.mp4 -vf "fps=1.2,scale=320:-2,tile=6x1" -frames:v 1 hoja.jpg`.

## Paseo con scroll en Cloudflare Pages
- Cloudflare Pages no responde a `Range` (devuelve 200 completo) y `python -m http.server` tampoco: el video no
  deja saltar. Solución en la web: bajar el video con `fetch` → `blob` → `URL.createObjectURL` y usar eso como `src`
  (ver el código de animación de tu proyecto). Unir tramos con
  `ffmpeg -i t1.mp4 -i t2.mp4 -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0,scale=1280:-2,format=yuv420p[v]" -map "[v]" -an -c:v libx264 -crf 30 -g 8 -keyint_min 8 -sc_threshold 0 -movflags +faststart paseo.mp4`.
- Para el paseo: fotos reales del local recortadas a 16:9; el final del tramo 1 es el inicio del tramo 2.
