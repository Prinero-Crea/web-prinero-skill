# Formato del concepto para Firefly (habilidad /influencer-style-video o generación de video)

Este es el formato que Firefly entiende bien. Respétalo línea por línea.

```
Concepto: [nombre corto de la toma]
Formato: Talking head · 8 segundos · vertical 9:16 · español colombiano

Escena: [lugar y luz]. [Qué pasa desde la foto inicial hasta la foto final, con UN solo movimiento de cámara]. [Tono: ni vendiendo ni nervioso / cálido y cercano].

Guión aprobado (N palabras): "[texto exacto que se dice]"

Creator: [personaje en inglés: edad, oficio, pelo, ropa, expresión]
Background: [fondo en inglés: lugar, objetos, luz]

Frame inicial: la primera foto adjunta
Frame final: la segunda foto adjunta
Aprobación del frame: ajustes si es necesario
Confirmación del guión: último chequeo antes de generar el video
Video: 8s, quality: [modelo/resolución acordada], generateAudio: true
Audio: [Voz exacta y español del público objetivo; música instrumental original continua; ambiente y efectos sonoros sincronizados; picos orientativos voz −6 a −3 dBFS, efectos −18 a −12 dBFS, fondo −25 a −20 dBFS. Sin canciones reconocibles ni canto salvo encargo permitido.]
Efectos visuales: [acción, transición, movimiento único de cámara y efecto concreto].
Edición: sin subtítulos generados; los letreros de oferta aprobados son independientes; subtítulos karaoke solo después de que Mario apruebe el video montado.
```

## Variantes
- **Sin presentador (producto o celular):** `Formato: Plano de producto con voz en off · 8 segundos · …` y en lugar de `Creator:` usa `Voice: Colombian narrator, warm and confident, early 30s.`
- **Voz que se pondrá en ElevenLabs:** escribe `Guión aprobado (voz en off, se pone en ElevenLabs): "…"` y en `generateAudio` pide solo sonido ambiente, sin voz.
- **Duración menor:** tomas de acción de 5–6 s retienen más y gastan menos. Ajusta `Formato:` y `Video:`.
- **Varias escenas en una toma:** solo si el usuario lo pide; describe el cambio en `Escena:` y usa `Frame inicial` / `Frame final`.

## Palabras por toma
≈3 palabras por segundo: 8 s → máx. ~24 palabras; 5 s → ~15. Indica siempre el número entre paréntesis.

## Cuando la habilidad /influencer-style-video está recién cargada
Primero pide: foto del producto + qué hace, para quién es y qué le gusta a la gente. Responde eso en un bloque corto; luego propone conceptos y ahí se pega el concepto completo.
