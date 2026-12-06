---
name: videos-firefly
description: Crea guiones de video publicitario cortos y cinematográficos y los deja listos para producir con fotos de ChatGPT y la habilidad de video de Adobe Firefly (Asistente de IA), en tomas de 8 segundos con foto inicial y foto final. Úsala SIEMPRE que el usuario pida un video para anuncios o redes (TikTok, Reels, Facebook), un guion de video, "prompts para las fotos", "el concepto para Firefly", un video UGC, un video de antes y después, un video cinematográfico, o quiera promocionar un servicio o producto con video hecho con IA, aunque no diga "skill" ni "Firefly".
---

# Videos con IA para anuncios: guion → fotos en ChatGPT → video en Firefly

El usuario produce él mismo los videos. Tu trabajo es entregarle **bloques para copiar y pegar**, nada más: un título que diga dónde va (herramienta · habilidad · qué adjuntar · cómo guardar) y debajo un único bloque de código. Sin explicaciones dentro de los bloques.

## Flujo (siempre en este orden)

1. **Opciones primero.** Antes de escribir prompts, propón 3 o 4 ideas de guion en una tabla corta (toma · qué se ve · qué se dice) y di cuál recomiendas y por qué. Espera a que el usuario elija. Si ya eligió o pidió todas, sigue.
2. **Guion por tomas de 8 s.** Videos de 8 a 32 s (1 a 4 tomas). Máximo ~25 palabras habladas por toma de 8 s (≈3 palabras por segundo). El gancho va en los 2 primeros segundos de la toma 1.
3. **Por cada toma: 2 fotos + 1 concepto.**
   - Foto inicial y foto final en ChatGPT (`references/prompts-fotos.md`).
   - Concepto para Firefly en el formato exacto de `references/formato-concepto.md`.
4. **Cómo unirlo.** Al final, unas líneas para la edición: textos en pantalla, transiciones, placa de cierre.
5. **Guarda el resultado** en un archivo `escenas.md` dentro de una carpeta por video, además de mostrarlo en el chat si el usuario lo pide ahí.

## Reglas que más importan

- **Simple y corto.** Nada de "película" larga ni pasos explicados. Un bloque por cosa.
- **Personaje consistente.** Describe al personaje igual en todas las tomas (en inglés en `Creator:`) y haz que cada foto nueva se genere adjuntando la anterior.
- **Foto final casi igual a la inicial:** "mantén exactamente… único cambio: …". Menos cambio = menos deformación = menos créditos perdidos.
- **Un solo movimiento de cámara por toma** (dolly in, dolly out, orbit, paneo, crash zoom). Varias acciones en una toma suelen dar error.
- **Sin marcas ni interfaces reales** en las fotos: nada de logo o diseño de WhatsApp, Instagram, Google, Nike… Usa "app de mensajes genérica", "botón verde que dice Escríbenos". Es la causa número uno del error "No se puede cargar".
- **Textos importantes al editar**, no dentro de la imagen de acción (precio, CTA, subtítulos).
- **Honestidad.** Personas generadas con IA no se presentan como clientes reales: agrega "Recreación" pequeño al editar. No inventes cifras, resultados ni testimonios reales. No pongas precios si el usuario no los quiere en ese video; si los pone, usa solo los que él dio.
- **Afirmaciones verdaderas.** Nunca "sin página no apareces en Google" (falso: existe Google Maps). Prefiere "te ves más profesional", "te escriben directo", "ven tus servicios".

## Modelos de video (ver `references/modelos-y-creditos.md`)
Seedance o Kling 4.0 para tomas de acción (fuego, salpicadura, cámara lenta); Kling normal para tomas tranquilas; Google Veo para personas. El sonido ambiente se deja activado (`generateAudio: true`); la voz narrada sale mejor con ElevenLabs.

## Si Firefly da "No se puede cargar · Error al procesar esta indicación"
Sigue `references/errores-firefly.md`.

## Tipos de video que funcionan (ver `references/ejemplos.md`)
UGC testimonio (la clienta muestra SU producto), antes y después con contraste de color frío→dorado, "3 errores" educativo, el celular como protagonista con voz en off, temporada/urgencia, "de una foto a un comercial", comida en cámara lenta, "tu negocio versión película".
