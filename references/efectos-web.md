# Efectos para webs: prompts recomendados por sección

Base: la guía de Master Web, adaptada a mis herramientas:
- Imágenes: ChatGPT. Videos: Adobe Firefly. Claude me da el prompt y yo genero el archivo y lo pongo en `insumos/`. Nunca Higgsfield ni Magnific.
- Publicar: GitHub + Cloudflare. Nunca Vercel.

Cómo usar este archivo: al planear cada web, recomiéndame **un efecto por sección**, con **uno solo como "momento firma"** y el resto discretos. Por cada sección dame:
1. el efecto que recomiendas y por qué encaja con el negocio,
2. el prompt de abajo, ya rellenado,
3. los prompts de ChatGPT o Firefly para las piezas que tenga que generar yo.

Siempre: versión simple en celular y respeto a "movimiento reducido".

---

## Hero (primera pantalla)

### Producto que se gira con el mouse (momento firma)
```
Quiero que <producto> sea el protagonista del hero y se pueda girar con el mouse como si fuera 3D. Dame el prompt de ChatGPT para una foto de perfil sobre fondo de estudio y el prompt de Firefly para convertirla en un video de órbita de 360° (la foto inicial y la final iguales). Cuando te pase el video en insumos/, úsalo con el visor giro360, con puntos sobre las partes importantes.
```

### Video de fondo en el hero
```
Dame el prompt de Firefly para un video de 5-8 s en loop para el fondo del hero, sin texto ni personas reconocibles. Cuando te lo pase, comprímelo a menos de 2 MB, con póster y un velo para que el texto tenga contraste ≥ 4.5:1. Con movimiento reducido, solo el póster.
```

### Parallax de capas suave
```
Haz el hero con 3 capas (fondo, medio, frente). Dame los prompts de ChatGPT para generar cada capa por separado con fondo transparente. Que se desplacen a 0.2×, 0.5× y 1× del scroll, sin pasar de 40 px de diferencia. Con movimiento reducido, quietas.
```

### Titular con máscara y palabra subrayada (discreto)
```
El titular del hero entra con la máscara (.mw-mascara) y la palabra "<palabra>" se subraya sola (.mw-marca). Nada más se mueve en el hero.
```

## Producto o servicio

### Secuencia al hacer scroll (estilo página de producto)
```
Haz una sección donde, al bajar, <producto> se arme / gire / se use paso a paso. Dame el prompt de Firefly para el video de la secuencia (5-8 s, con foto inicial y foto final de ChatGPT). Cuando te lo pase, conviértelo en cuadros con piezas.py giro y usa giro360 con data-scroll="true" dentro de un .mw-secuencia de 300vh, con 3 textos cortos en los momentos clave.
```

### Vista explotada del producto
```
Haz una vista explotada de <producto>. Dame los prompts de ChatGPT para la imagen armado y la imagen con las piezas separadas en el mismo ángulo, y el prompt de Firefly para un video corto de una a otra (primer cuadro = armado, último = explotado). Úsalo como secuencia al hacer scroll, con etiquetas en cada pieza.
```

## Galería, trabajos o catálogo

### Galería horizontal al hacer scroll
```
Convierte la sección <sección> en una galería horizontal que avanza al bajar (contenedor de 300vh con carril sticky y translateX según el scroll). En celular y con movimiento reducido, carrusel normal con scroll-snap.
```

## Resultados o testimonios

### Antes y después
```
Agrega una sección "antes y después" con el comparador deslizable (antes-despues.js). Usa mis fotos reales de insumos/; si no tengo, deja el espacio marcado [POR CONFIRMAR] y no generes fotos falsas de trabajos.
```

### Otros efectos discretos
Contador de cifras reales, cinta de servicios, transición entre páginas y botones magnéticos. Sus prompts están en `references/estilos.md` de la skill master-web.

## Estilos
```
Usa el estilo <número o nombre> del catálogo de Master Web (references/estilos.md), adaptado a mi negocio. Antes de construir, muéstrame en 3 líneas cómo lo vas a aplicar (paleta, tipografías y momento firma).
```
```
Propón 3 estilos distintos del catálogo para mi negocio y, para cada uno, dame el prompt de ChatGPT para una imagen de cómo se vería el hero. Espera a que yo elija antes de construir.
```
Catálogo: 1 producto oscuro de estudio · 2 editorial de revista · 3 lujo minimal · 4 artesanal / material · 5 popular latino / rótulo · 6 retícula suiza · 7 brutalista · 8 collage / zine · 9 cinematográfico · 10 claro y preciso (SaaS).

## Pulir y terminar
```
/goal la web pasa audita_web.py con 0 graves, el crítico independiente da promedio ≥ 4 sin criterios < 3 y la web está subida a GitHub con el enlace de Cloudflare verificado
```
```
/loop corre mw-critico sobre la web; si no pasa, pásale sus 5 peores momentos a mw-constructor (o a mw-motion si es movimiento) y repite. Para al pasar o a la 3.ª vuelta.
```

## Publicar (solo cuando el dueño aprueba)
```
El dueño aprobó publicar. Corre la auditoría otra vez y, si está en 0 graves, sube los cambios a GitHub para que Cloudflare los publique, y verifica el enlace final.
```
