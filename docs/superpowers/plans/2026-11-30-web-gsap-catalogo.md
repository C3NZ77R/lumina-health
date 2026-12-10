# Plan de implementación: hero con scroll animado (GSAP + ScrollTrigger) y catálogo

Fecha: 30/11/2026 · Versión 2 (reemplaza el hero de productos flotantes, rechazado por el dueño).
Alcance: solo frontend en `web/`, preparado para pasar a un tema de Shopify.

## 1. Objetivo

Un banner de pantalla completa que se queda anclado mientras el usuario baja. Con el scroll sale un producto, luego otro, y el fondo cambia de color en cada uno. Cada producto enlaza a su ficha en el catálogo, donde están todos los productos con precio comercial (ganancia mínima de 32.000 sobre el precio proveedor).

## 2. Enfoque técnico

HyperFrames trabaja con una sola línea de tiempo de GSAP en pausa que se recorre cuadro a cuadro. Aquí se usa ese mismo modelo: una línea de tiempo única, y ScrollTrigger la recorre con el scroll (`scrub`) mientras ancla el banner (`pin`). Así la animación es determinista: la misma posición de scroll da siempre el mismo cuadro, hacia adelante y hacia atrás.

| Pieza | Decisión |
|---|---|
| Motor | GSAP 3.13 + ScrollTrigger |
| Anclaje | `pin: true`, una pantalla de scroll por producto |
| Recorrido | `scrub: 0.8` con `snap` a cada escena |
| Cambio de color | Cada escena es una capa completa que se abre con `clip-path: circle()` desde el producto |
| Propiedades animadas | Solo `transform`, `opacity` y `clip-path` (sin layout) |
| Accesibilidad | Con `prefers-reduced-motion` las escenas se apilan como bloques normales, sin anclaje |
| Sin JS o sin CDN | Mismo respaldo: escenas apiladas y visibles |

## 3. Guion del hero

Cuatro escenas. Cada una tiene: palabra gigante de fondo, laboratorio, nombre, registro INVIMA, precio, botón al catálogo, producto sobre disco blanco con anillo punteado, sello de precio y cápsulas decorativas.

| Escena | Producto | Fondo | Acento |
|---|---|---|---|
| 1 | Omega 3 (Healthy America) | Verde profundo `#0b3d2e` | Amarillo `#ffd23f` |
| 2 | Alcachofa (Naturfar) | Verde lima `#d9f2a6` | Verde profundo |
| 3 | Sangre de Drago (Funat) | Amarillo `#ffd23f` | Rojo `#c8261c` |
| 4 | Red Krill (Healthy America) | Rojo `#b91c1c` | Blanco |

Coreografía de cada cambio (1 unidad de línea de tiempo, con 0,35 de pausa entre cambios):

| Momento | Qué pasa |
|---|---|
| 0,00 | El producto actual sube, se achica y gira; su texto sale hacia arriba |
| 0,00–1,00 | La capa siguiente se abre en círculo desde el producto y cubre la pantalla con su color |
| 0,10–1,00 | El producto nuevo entra desde abajo, de 45% a 100% de tamaño, girando |
| 0,40–0,95 | Entran en cascada laboratorio, nombre, datos, precio y botón |
| 0,70 | El sello de precio aparece con un rebote corto |
| Todo el recorrido | Anillo que gira, palabra de fondo que se desliza, cápsulas en parallax, barra de progreso y contador 01/04 |

Al cargar, la escena 1 tiene su propia entrada (sin scroll): texto en cascada y producto que aparece con escala.

## 4. Criterios de aceptación

1. El banner queda anclado y recorre las 4 escenas; al terminar, la página sigue normal.
2. El fondo cambia de color en cada escena.
3. Subir con el scroll deshace la animación sin saltos.
4. Producto y botón de cada escena llevan a `catalogo.html#SKU` y abren la ficha correcta.
5. Consola sin errores; sin desborde horizontal en 375 px.
6. Con movimiento reducido, todo el contenido es visible sin animación.
7. Todos los precios del catálogo dejan 32.000 o más de ganancia (lo comprueba el script).

## 5. Archivos

| Archivo | Cambio |
|---|---|
| `web/index.html` | Hero nuevo: `.hero-pin` con 4 `<article class="esc">` y el HUD |
| `web/assets/lumina.css` | Estilos de escena, disco, sello, cápsulas, HUD y respaldo apilado |
| `web/assets/lumina-motion.js` | Línea de tiempo del hero con pin, scrub y snap |
| `web/assets/lumina-catalogo.js` | Rellena cada escena con los datos del producto |
| `scripts/web_catalogo.py` | Sin cambios: genera `productos.json` y las fotos |

## 6. Paso a Shopify

| Prototipo | Tema |
|---|---|
| `.hero-pin` | `sections/hero-scroll.liquid`, un bloque por escena |
| `data-sku`, `data-titulo`, `--bg`, `--fg`, `--ac` de cada escena | Ajustes del bloque: producto, título corto y tres colores |
| Contenido que hoy rellena el JS | Liquid: `{{ block.settings.producto.title }}`, precio, imagen y URL |
| `lumina.css`, `lumina-motion.js` | `assets/` sin cambios |
| GSAP y ScrollTrigger por CDN | Copiar los `.min.js` a `assets/` |
| Catálogo y tarjeta | `main-collection.liquid` y `snippets/product-card.liquid` |

El JS de animación solo depende de las clases `.esc`, `.esc-txt`, `.esc-prod`, `.sello`, `.anillo`, `.deco` y `.esc-palabra`.

## 7. Orden de trabajo

1. HTML del hero y relleno de datos.
2. CSS de escenas y respaldo apilado.
3. Línea de tiempo con pin, scrub y snap.
4. Verificación en navegador de los 7 criterios.

## 8. Fuera de alcance

Carrito, pago, subida a Shopify y refresco del export de Dropi (los datos son del 28/11).
