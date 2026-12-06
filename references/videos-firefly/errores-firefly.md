# Error "No se puede cargar · Error al procesar esta indicación"

Casi siempre es el **filtro de contenido** de Firefly bloqueando algo del texto o de una foto adjunta. No dice qué. Repetir o abrir chat nuevo no sirve.

## Causas más comunes (en orden)
1. **Marcas o interfaces reales en las fotos**: chat de WhatsApp con su diseño, logos, botones con marca, carteles de marcas, tenis con logo. → Rehacer la foto con "app genérica / botón verde 'Escríbenos' / sin logos ni marcas registradas".
2. **Toma demasiado compleja**: pasar de una cara a un primer plano extremo del celular, zoom de golpe + temblor + varias acciones. → Un solo movimiento continuo.
3. **Nombres de archivo en el texto** (`Frame inicial: e3-inicial.png`). → Escribir "la primera foto adjunta / la segunda foto adjunta".
4. **Modelo que no acepta foto final.** → Probar solo con foto inicial o cambiar de modelo.
5. **Menores de edad** en cualquier foto: bloqueo general. No usarlos.

## Prueba rápida para encontrar la causa
1. Generar solo con la foto inicial (sin final). Si funciona → la culpa es la foto final.
2. Generar el concepto sin fotos. Si funciona → la culpa son las fotos; si falla → el texto.
3. Simplificar el texto: quitar efectos (destello de lente, grano, temblor, "cejas levantadas"), dejar un movimiento.

## Plan B
Generar la toma solo con la foto inicial y hacer el cambio a la foto final al editar, con un corte rápido o un zoom en la app de edición.
