# Motion para web (sistema master-web)

Adaptado del kit de Master Motion (curvas, tiempos y tells de IA) a CSS. La base está lista en
`plantillas/base/motion.css` y `plantillas/base/revela.js`: cópialas a la carpeta de la web y úsalas.

## Las 6 reglas que no se negocian
1. **Un momento firma.** Un solo gesto de movimiento memorable, ligado al concepto. Lo demás entra
   discreto (revelado al hacer scroll) o se queda quieto. Si el concepto tiene una acción del visitante
   (marcar, elegir, firmar, armar), **la firma la dispara esa acción**, no el scroll; y tiene estado vacío.
2. **Solo `transform`, `opacity`, `filter` y `clip-path`.** Nunca `transition: all`, nunca animar
   `width`, `height`, `top`, `left` ni `margin`.
3. **Curvas con nombre** (`--mw-arrive`, `--mw-arrive-soft`, `--mw-arrive-gentle`, `--mw-leave`,
   `--mw-move`, `--mw-snap`, `--mw-overshoot`). Prohibidos los literales `ease`, `ease-in`, `ease-in-out`
   y `linear` (este último solo para loops o progreso real). Entradas con curva *-out*, salidas con *-in*.
4. **Duraciones por tamaño.** Micro 100-200 ms · botón o card 300-450 · línea 350-600 · titular
   500-800 · bloque grande 600-900. La salida dura el 60-75 % de la entrada. Nada pasa de 1 s salvo el
   momento firma.
5. **Stagger 50-110 ms**, total ≤ 600 ms. Si el desfase es igual o mayor que la duración, se ve en fila india.
6. **`prefers-reduced-motion`**: más suave, no roto. Con el movimiento apagado y sin JavaScript la
   página tiene que verse completa.

## Frecuencia: ¿se anima o no?
| El elemento se ve… | Movimiento |
|---|---|
| Una vez por visita (hero, titular) | Sí, aquí vive el momento firma |
| Al hacer scroll (secciones) | Revelado discreto (`data-revela`) **por bloque**: la cabecera de la sección o la lista, nunca cada párrafo (si todo entra igual, es AI-03) |
| Muchas veces (botones, menú) | Solo respuesta: `:active scale(0.97)`, hover con `(hover: hover)` |
| Siempre (texto de lectura) | Quieto |

## Presets disponibles en motion.css
| Clase / atributo | Qué hace | Cuándo |
|---|---|---|
| `data-revela` | Sube 24 px y aparece, con stagger automático entre hermanos | Secciones, tarjetas, listas |
| `.mw-mascara > span` | Cada línea del titular sube detrás de una máscara | Solo el h1, y solo si no compite con el momento firma |
| `.mw-marca` | Subrayado que se dibuja | Una palabra clave, una vez |
| `.mw-press` | Presión de botón a 0.97 | Todos los botones |
| `.mw-eleva` | Sube 3 px en hover (solo con puntero fino) | Tarjetas clicables |
| `.mw-giro` (giro360.js/css) | Objeto "como 3D": cuadros de un video de órbita que se giran arrastrando, siguiendo el puntero o con flechas; intro de una vuelta, vuelta al perfil en reposo y puntos sobre piezas | Producto protagonista (bici, zapato, máquina, plato) |

Para el momento firma propio (no es un preset): escríbelo en `firma.css`/`firma.js`, documenta en
DESIGN.md su curva, su duración y qué lo dispara, y respeta las 6 reglas.

## Tells de movimiento de IA (el crítico los busca)
- **AI-01** todo lineal · **AI-02** todo entra a la vez · **AI-03** fades uniformes en todo.
- **AI-04** misma duración en todo · **AI-05** salida simétrica a la entrada · **AI-06** `ease-in-out` por defecto.
- **AI-07** scale desde 0 · **AI-11** ritmo metronómico · **AI-12** "todo levita" (float infinito).
- **AI-20** degradado morado→azul · **AI-21** Inter/Roboto de display centrado · **AI-22** glassmorphism sin motivo.
- **AI-23** glow neón · **AI-24** `#000`/`#FFF` puros · **AI-26** tres cards idénticas con icono.
- **AI-27** el mismo `border-radius` en todo · **AI-30** partículas sin función.
- **AI-49** solo tarjetas de texto sobre el mismo fondo · **AI-50** todo abstracto, sin material real del negocio.
- **AI-51** dice lo que hace en vez de mostrarlo · **AI-52** un solo layout repetido.
- **AI-53** paleta "dark mode dev" por defecto · **AI-54** sin referencias visuales (con referente: mínimo 1 aprobada).

## Rúbrica del crítico (la usa el agente mw-critico)
Escala 1 a 5 (se permite media). Umbral fijado **antes** de criticar: **promedio ≥ 4,0 y ningún criterio < 3**.

| Criterio | Pregunta |
|---|---|
| Concepto | ¿Se entiende la idea en 5 s? ¿Sobrevive a cambiar el nombre por el de la competencia? (si sí: ≤ 2) |
| Mirada | ¿Hay un solo foco por pantalla y un camino claro hacia el botón de WhatsApp? |
| Oficio | Tipografía, espaciado, ritmo de secciones. Tope 3 si hay AI-01 o AI-02 confirmados |
| Movimiento | Momento firma claro, las 6 reglas cumplidas, reduced-motion correcto |
| Dirección de arte | Empieza en 5 y baja 1 por cada tell presente |

Tres vueltas sin pasar = el problema es el concepto o el material, no las curvas: vuelve a la fase 3.
