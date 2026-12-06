---
name: paseo-scroll-firefly
description: Monta una landing con un "paseo" de video que avanza con el scroll y videos de 5 segundos incrustados en cada sección, hechos de imagen a video con Adobe Firefly (Kling 2.5 Turbo) en lugar de Higgsfield. Úsala cuando el usuario pida una landing inmersiva, un recorrido con scroll, videos incrustados en la web, transiciones entre fotos, o adaptar el método de midudev (mcp-higgsfield-landing) o de scroll-world a Firefly, Kling u otra herramienta manual.
---

# Paseo con scroll, adaptado a Firefly y Kling 2.5 Turbo

Método de midudev (repo `mcp-higgsfield-landing`) y de `scroll-world`, sin Higgsfield ni
línea de comandos de pago: el usuario genera las fotos y los clips a mano en Adobe Firefly
y tú montas la página. Los archivos originales están en `references/` como consulta.

## La idea en una línea

Foto N como primer fotograma, foto N+1 como último, un clip de 5 s que las une. La web no
reproduce el video: fija su `currentTime` según el scroll. Las secciones de más abajo
llevan clips cortos en bucle que solo se reproducen cuando están en pantalla.

## Flujo

1. **Guion de paradas.** 3 a 6 paradas para el paseo de portada (cada una con su titular)
   y un clip en bucle por sección. Enséñale la lista al usuario antes de escribir prompts.
2. **Fotos.** 16:9, mínimo 1920 px de ancho. Una foto por parada. La foto final de un
   tramo es la inicial del siguiente: así los empalmes no saltan. Sin texto, logos ni
   interfaces reales dentro de la imagen.
3. **Clips en Firefly.** Modelo Kling 2.5 Turbo, 5 s, 16:9, 1080p, sin audio. Fotograma
   inicial y final adjuntos. Un solo movimiento de cámara por clip (dolly, arco, grúa).
   Si el modo solo acepta fotograma inicial, usa el último fotograma real del clip
   anterior como inicio del siguiente.
4. **Bucles de sección.** Foto final casi idéntica a la inicial ("único cambio: …"). El
   póster de la web es la foto inicial, así el reinicio del bucle se disimula con un
   fundido.
5. **Codificar para scrub** (si hay ffmpeg). Un fotograma clave cada 6 y color BT.709:

   ```sh
   ffmpeg -i clip.mp4 -an -vf "scale=1920:-2" -c:v libx264 -preset slow -crf 28 \
     -g 6 -keyint_min 6 -sc_threshold 0 -pix_fmt yuv420p \
     -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 -color_range tv \
     -movflags +faststart+write_colr salida.mp4
   ```

   Sin esto el scrub va a saltos y cada clip pesa más de 15 MB.
6. **Montaje.** HTML y JS sin framework. Reglas que no se saltan:
   - Póster debajo de cada video; el video entra cuando ya tiene datos.
   - Cargar los clips por cercanía al scroll, no todos a la vez.
   - `prefers-reduced-motion` y ahorro de datos: solo pósters.
   - iOS: `play()` y `pause()` una vez al cargar para que pinte los fotogramas buscados.
   - Móvil: recorte vertical del 16:9 con `object-position` por parada.
   - Los videos de bucle se pausan fuera de pantalla.

## Honestidad

Personas generadas con IA llevan la etiqueta "Imagen ilustrativa" o "Recreación". Ningún
dato del negocio se inventa: lo no confirmado queda como pendiente.

## Referencias

- Motor de scrub: no incluido; implementar uno propio o usar una dependencia con licencia verificada.
