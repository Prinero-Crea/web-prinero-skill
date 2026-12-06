# Fotos reales del negocio · Master Web

Las mejores imágenes de una web de negocio son las reales: el producto, el local, el equipo, los trabajos hechos.
Master Web las adecúa y, si la persona quiere, las remasteriza con IA. La regla: **se mejora la foto, no se cambia la verdad.**

## Flujo
1. La persona pone sus fotos en `insumos/fotos/` (del celular sirve; mejor con luz de día y fondo despejado).
2. Elige por foto qué es y dónde va: producto (ficha de tienda), hero, sección, galería de trabajos, equipo.
3. `python <skill>/scripts/fotos.py insumos/fotos <web>/img --formato <ficha|hero|vertical|banner|original> [--foco x,y]`
   - Endereza, borra metadatos (GPS, teléfono, fecha), mejora niveles, blancos y nitidez, recorta y exporta WebP en 3 anchos.
   - Producto sobre fondo parejo: `--sin-fondo --fondo "#f4efe6" --formato ficha` (usa rembg con `isnet-general-use`;
     otro modelo con `MW_REMBG`). Funciona muy bien en productos sólidos (frascos, ropa, comida, cajas). Objetos con huecos
     finos (rayos de bici, rejas, pelo suelto) quedan mejor recortados con `images_remove_background` de Magnific y luego
     `fotos.py --sin-mejora`. Lotes grandes: córrelo en un equipo con GPU si lo tienes.
   - Deja `fotos.json` con lo que se le hizo a cada una y el `<img srcset>` listo.
4. Remasterizar con IA (opcional, con costo en créditos: estímalo antes):
   - Magnific (conector): `images_upscale` para más resolución, `images_relight` para luz de estudio,
     `images_remove_background` + `images_replace_background` para fondo limpio.
   - Higgsfield: video de órbita del producto para `/mw-giro360`.
   - Después de la IA vuelve a pasar la foto por `fotos.py --sin-mejora --ia "magnific: relight"` para recortar,
     exportar y dejarlo anotado.
   - Flujo probado (noviembre 2026): `creations_upload_image` (URL pública de la foto) → `images_remove_background` →
     descargar el PNG → `fotos.py <png> <web>/img --sin-mejora --fondo "#f4efe6" --formato ficha --ia "magnific: remove_background"`.
     Quitar el fondo fue gratis (0 créditos) en el plan Free; `images_relight` y `images_upscale` dependen del plan
     (en Free no están disponibles): consulta antes con `simulate_cost` y `account_balance`, y dile el costo a la persona.
   - Remasterizado completo probado: Higgsfield `media_import_url` → `upscale_image` 4k (2 créditos, consulta antes con
     `get_cost: true`) → Magnific `images_remove_background` sobre la foto ampliada → `fotos.py --sin-mejora --fondo ... --ia "..."`.
     Ampliar antes de recortar da bordes más limpios y saca detalle real (labrado, piñón, cadena) sin cambiar el producto.
   - La IA conserva el producto pero no inventa detalle que la foto no tiene: con fotos pequeñas o borrosas, mejor
     repetir la foto con el celular (luz de día, fondo despejado) que remasterizar.
5. `alt` real en cada `<img>`: lo que se ve, no "imagen de producto".

## Lo que sí se puede hacer
Mejorar luz, color, nitidez y resolución · quitar o cambiar el fondo por uno de estudio o del color de marca ·
recortar y enderezar · quitar polvo o reflejos · poner el producto en una escena neutra (mesa, pared) que no
diga que es el local.

## Lo que no se hace
- Cambiar el producto: color, forma, tamaño, etiqueta, ingredientes o acabados que no tiene.
- Agregar personas, clientes, empleados o un local que no existen, o hacer pasar una escena generada por el negocio real.
- Borrar defectos que el cliente va a recibir (una abolladura que sí trae el producto usado).
- Usar fotos de otros (proveedores, internet) sin permiso.
Si la foto remasterizada puede confundir al cliente sobre lo que recibe, se usa la original.
