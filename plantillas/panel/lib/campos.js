// PLANTILLA: este es el campos.js de Prinero como ejemplo. Reescríbelo para cada web (ver references/panel-admin.md).
// Campos editables de la web de Prinero.
// Cada `key` corresponde a un data-edit="key" en public/index.html.
// Tipos:
//   text       una línea
//   textarea   varias líneas (Enter = salto de línea, **texto** = negrita)
//   marca      una línea donde **palabra** sale subrayada en dorado (titular de la portada)
//   list       un elemento por línea (cinta de servicios)
//   image      imagen subida (se guarda la URL)
//   whatsapp   número con indicativo (cambia todos los botones de WhatsApp)
//   instagram  usuario de Instagram sin @
//   items      lista de fichas; `cols` dice qué tiene cada ficha y `item` qué elementos de la página son fichas.
//              Cada columna: k (nombre), label, t (text, textarea, image, media, select), sel (selector dentro de la
//              ficha, opcional) y attr (atributo de donde se lee, opcional; si no hay, se lee el texto).

const servicios = n => [
  { key: `fam${n}_titulo`, label: `Grupo ${n} · nombre`, type: 'text', max: 70 },
  { key: `fam${n}_items`, label: `Grupo ${n} · servicios`, type: 'items', item: 'li', min: 1, maxItems: 14,
    help: 'Un servicio por ficha. La descripción es opcional.',
    cols: [
      { k: 'nombre', label: 'Servicio', t: 'text', sel: 'b', max: 60 },
      { k: 'detalle', label: 'Descripción corta (opcional)', t: 'text', sel: 'span', max: 90, optional: true },
    ] },
  { key: `fam${n}_enlace`, label: `Grupo ${n} · texto del enlace a WhatsApp`, type: 'text', max: 50 },
];

export const GROUPS = [
  { id: 'contacto', title: 'WhatsApp e Instagram', fields: [
    { key: 'whatsapp', label: 'Número de WhatsApp (con 57 delante)', type: 'whatsapp', help: 'Incluye el indicativo internacional. Cambia todos los botones de WhatsApp de la página.' },
    { key: 'instagram', label: 'Usuario de Instagram (sin @)', type: 'instagram' },
  ]},
  { id: 'portada', title: 'Portada', fields: [
    { key: 'hero_ante', label: 'Texto pequeño sobre el título', type: 'text', max: 60 },
    { key: 'hero_l1', label: 'Título · primera línea', type: 'text', max: 40 },
    { key: 'hero_l2', label: 'Título · segunda línea', type: 'marca', max: 50, help: 'La palabra entre asteriscos sale subrayada en dorado. Ejemplo: con **brillo** de verdad.' },
    { key: 'hero_lead', label: 'Descripción', type: 'textarea', max: 260 },
    { key: 'hero_nota', label: 'Texto bajo los botones', type: 'text', max: 110 },
    { key: 'hero_imagen', label: 'Foto del espejo redondo', type: 'image', help: 'Foto cuadrada de un trabajo real. Al bajar, el espejo también pasa por los "después".' },
    { key: 'sello', label: 'Sello de Google (junto a las estrellas)', type: 'text', max: 60, help: 'Usa solo datos reales de Google Maps. **texto** = negrita.' },
    { key: 'hero_pie', label: 'Etiqueta sobre la foto', type: 'text', max: 40 },
    { key: 'cinta', label: 'Cinta de servicios (uno por línea)', type: 'list', max: 900, help: 'Es la franja café que se mueve al bajar. Escribe un servicio por línea.' },
  ]},
  { id: 'resultados', title: 'Antes y después', fields: [
    { key: 'res_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'res_titulo', label: 'Título', type: 'text', max: 70 },
    { key: 'res_cta', label: 'Texto del botón', type: 'text', max: 40 },
    { key: 'pares', label: 'Parejas de antes y después', type: 'items', item: '.par-btn', min: 1, maxItems: 10,
      help: 'Fotos reales de la misma clienta. Se recortan en círculo: usa fotos cuadradas o con el cabello en el centro.',
      cols: [
        { k: 'titulo', label: 'Nombre del botón', t: 'text', attr: 'data-titulo', max: 30 },
        { k: 'antes', label: 'Foto de antes', t: 'image', attr: 'data-src-antes' },
        { k: 'despues', label: 'Foto de después', t: 'image', attr: 'data-src-despues' },
      ] },
  ]},
  { id: 'trabajos', title: 'Más trabajos (galería)', fields: [
    { key: 'trab_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'trab_titulo', label: 'Título', type: 'text', max: 70 },
    { key: 'obras', label: 'Fotos y videos', type: 'items', item: 'button.obra', min: 2, maxItems: 16,
      help: 'La primera foto sale grande. Los videos (MP4 vertical, sin sonido) salen en fichas altas.',
      cols: [
        { k: 'archivo', label: 'Foto o video', t: 'media', attr: 'data-src' },
        { k: 'tipo', label: 'Tipo', t: 'select', attr: 'data-tipo', options: [['foto', 'Foto'], ['video', 'Video']] },
        { k: 'etiqueta', label: 'Etiqueta (técnica, opcional)', t: 'text', sel: '.obra__etiqueta', max: 24, optional: true },
        { k: 'alt', label: 'Descripción para Google (opcional)', t: 'text', attr: 'data-alt', max: 90, optional: true },
      ] },
    { key: 'trab_frase', label: 'Frase de la ficha final', type: 'text', max: 40 },
    { key: 'trab_cta', label: 'Botón de la ficha final', type: 'text', max: 30 },
  ]},
  { id: 'consulta', title: 'Tu consulta', fields: [
    { key: 'con_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'con_titulo', label: 'Título', type: 'text', max: 70 },
    { key: 'con_texto', label: 'Texto bajo el título', type: 'textarea', max: 200 },
    { key: 'con_nota', label: 'Nota bajo los servicios sugeridos', type: 'textarea', max: 200 },
  ]},
  { id: 'opiniones', title: 'Opiniones', fields: [
    { key: 'op_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'op_nota', label: 'Nota en Google (ej. 5,0)', type: 'text', max: 4 },
    { key: 'op_texto', label: 'Texto bajo la nota', type: 'text', max: 120, help: 'Usa solo datos reales de Google Maps.' },
    { key: 'resenas', label: 'Reseñas', type: 'items', item: 'li.tarjeta-op', min: 1, maxItems: 20,
      help: 'Copia reseñas reales de Google tal como las escribió la clienta. Nunca inventes reseñas.',
      cols: [
        { k: 'texto', label: 'Reseña', t: 'textarea', sel: 'blockquote p', max: 400 },
        { k: 'autor', label: 'Nombre de la clienta', t: 'text', sel: '.tarjeta-op__autor', max: 60 },
      ] },
  ]},
  { id: 'servicios', title: 'Servicios', fields: [
    { key: 'srv_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'srv_titulo', label: 'Título', type: 'text', max: 80 },
    { key: 'srv_texto', label: 'Texto bajo el título', type: 'textarea', max: 260 },
    { key: 'srv_foto', label: 'Foto junto a los servicios (computador)', type: 'image' },
    ...servicios(1), ...servicios(2),
    { key: 'ilum_titulo', label: 'Grupo 3 · nombre', type: 'text', max: 70 },
    { key: 'ilum_frase', label: 'Grupo 3 · frase grande', type: 'text', max: 70 },
    { key: 'ilum_texto', label: 'Grupo 3 · texto', type: 'textarea', max: 320 },
    { key: 'ilum_enlace', label: 'Grupo 3 · texto del enlace a WhatsApp', type: 'text', max: 50 },
    ...servicios(4), ...servicios(5),
  ]},
  { id: 'equipo_prinero', title: 'Quién te atiende', fields: [
    { key: 'equipo_foto', label: 'Foto del equipo Prinero', type: 'image' },
    { key: 'equipo_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'equipo_titulo', label: 'Título', type: 'text', max: 60 },
    { key: 'equipo_firma', label: 'Nombre en letra de firma', type: 'text', max: 40 },
    { key: 'equipo_p1', label: 'Párrafo 1', type: 'textarea', max: 320 },
    { key: 'equipo_p2', label: 'Párrafo 2', type: 'textarea', max: 320 },
    { key: 'equipo_cta', label: 'Texto del botón', type: 'text', max: 40 },
  ]},
  { id: 'pasos', title: 'Así es tu cita', fields: [
    { key: 'pasos_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'pasos_titulo', label: 'Título', type: 'text', max: 80 },
    { key: 'pasos', label: 'Pasos', type: 'items', item: 'li.paso', min: 2, maxItems: 5,
      cols: [
        { k: 'titulo', label: 'Paso', t: 'text', sel: 'h3', max: 50 },
        { k: 'texto', label: 'Explicación', t: 'textarea', sel: 'p', max: 180 },
      ] },
    { key: 'pasos_cta', label: 'Texto del botón', type: 'text', max: 40 },
  ]},
  { id: 'salon', title: 'El salón', fields: [
    { key: 'salon_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'salon_titulo', label: 'Título', type: 'text', max: 70 },
    { key: 'salon_fotos', label: 'Fotos del salón', type: 'items', item: 'figure.salon__foto', min: 2, maxItems: 10,
      help: 'Fotos reales del salón, mejor en vertical.',
      cols: [
        { k: 'foto', label: 'Foto', t: 'image', sel: 'img', attr: 'src' },
        { k: 'alt', label: 'Descripción para Google y lectores de pantalla', t: 'text', sel: 'img', attr: 'alt', max: 140 },
      ] },
  ]},
  { id: 'preguntas', title: 'Preguntas frecuentes', fields: [
    { key: 'faq', label: 'Preguntas', type: 'items', item: 'details', min: 1, maxItems: 12,
      help: 'La primera frase de cada respuesta debe responder directo: así la citan Google y los asistentes de IA.',
      cols: [
        { k: 'pregunta', label: 'Pregunta', t: 'text', sel: 'h3', max: 120 },
        { k: 'respuesta', label: 'Respuesta', t: 'textarea', sel: 'p', max: 600 },
      ] },
  ]},
  { id: 'llegar', title: 'Cómo llegar', fields: [
    { key: 'lle_ante', label: 'Texto pequeño', type: 'text', max: 60 },
    { key: 'lle_titulo', label: 'Título', type: 'text', max: 70 },
    { key: 'llegar', label: 'Referencias para llegar', type: 'items', item: 'li', min: 1, maxItems: 5,
      cols: [
        { k: 'ico', label: 'Ícono (emoji)', t: 'text', sel: '.llegar__ico', max: 4 },
        { k: 'titulo', label: 'Referencia', t: 'text', sel: 'b', max: 80 },
        { k: 'detalle', label: 'Detalle (opcional)', t: 'text', sel: 'div span', max: 120, optional: true },
      ] },
    { key: 'lle_copiar', label: 'Dirección que se copia con el botón', type: 'text', max: 200 },
    { key: 'horario', label: 'Horario', type: 'text', max: 90, help: 'El aviso "Abierto ahora" usa lunes a sábado de 9 a. m. a 6 p. m. Si cambia el horario, avísale a Prinero Crea.' },
    { key: 'lema', label: 'Lema', type: 'text', max: 50 },
    { key: 'cta_final', label: 'Texto del botón final', type: 'text', max: 50 },
    { key: 'pie_texto', label: 'Texto del pie de página', type: 'text', max: 90 },
  ]},
  { id: 'seo', title: 'Google (SEO)', fields: [
    { key: 'seo_title', label: 'Título en Google (máx. 60 caracteres)', type: 'text', max: 70 },
    { key: 'seo_description', label: 'Descripción en Google (máx. 160 caracteres)', type: 'textarea', max: 170 },
  ]},
];

export const FIELDS = Object.fromEntries(GROUPS.flatMap(g => g.fields).map(f => [f.key, f]));
