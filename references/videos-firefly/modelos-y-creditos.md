# Qué modelo usar en Firefly y cómo ahorrar créditos

| Tipo de toma | Modelo | Por qué |
|---|---|---|
| Acción y cámara lenta (fuego, salpicadura, queso, pelo volando) | Seedance o Kling 4.0 | Es donde más se nota la calidad; gastan más créditos |
| Tranquilas (celular, producto girando lento) | Kling normal | Movimiento simple, se ve igual y cuesta menos |
| Persona hablando | Google Veo | Buena imagen; si la voz no convence, voz en ElevenLabs |

## Ahorro
- Primero un borrador en calidad baja o modo rápido; la versión final en alta solo cuando el movimiento quedó bien.
- Tomas de acción de 5–6 s en vez de 8.
- Foto final muy parecida a la inicial: menos repeticiones.
- Revisar el historial de generaciones antes de repetir (a veces el video sí se generó).
- Los intentos que fallan con error se devuelven al saldo.

## Sonido
- Dejar `generateAudio: true` para el sonido ambiente (fuego, máquina, salpicadura, música). El usuario confirmó que no se cobra aparte.
- Voz narrada: mejor con ElevenLabs, en una sola grabación con una frase por toma.

## Algunos modelos no aceptan foto final
Los modelos Ray (Luma) pueden aceptar solo foto inicial ("too many reference items"). Kling, Seedance y Veo aceptan inicial y final.
