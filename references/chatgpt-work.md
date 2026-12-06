# Fotos con ChatGPT Desktop (modo Work, en lote)

Avisa a la usuaria antes de empezar el lote. ChatGPT tiene control completo con computer use.

1. Abre ChatGPT Desktop y entra en modo **Work**.
2. **Selecciona proyecto** → la carpeta del cliente (así puede leer y escribir ahí; si no, no tiene permiso y
   entrega un .zip en Descargas).
3. En **un solo mensaje** dile:
   - qué archivos usar (rutas relativas a la carpeta),
   - qué hacer con cada uno,
   - dónde guardar (`insumos/chatgpt/` o `insumos/mejoradas/`), nombres y formato (PNG, tamaño).
4. Revisa el resultado: compara cada foto mejorada con la original (mismo cabello, color, personas).
   Si algo cambió, se descarta.

## Trucos
- Si el portapapeles cambia el texto del prompt, reenvía con "Ignora el mensaje anterior".
- Diálogo de guardar: clic en el nombre, Ctrl+A, Supr, escribe la ruta completa.
- Diálogo de abrir varios: escribe los nombres entre comillas en "Nombre de archivo".
- Si entrega un .zip: descomprímelo en una carpeta nueva revisando que las rutas no salgan de ella.

## Prompts tipo
- Mejorar: "Mejora nitidez, luz y resolución de cada foto sin cambiar el cabello, los colores, las caras ni el
  fondo. Exporta a 1024 px en PNG con el mismo nombre en `insumos/mejoradas/`."
- Cuadros para video: pide la pareja inicial/final con la misma composición y solo cambia lo que se anima
  (luz, vetas, etc.), 16:9.
