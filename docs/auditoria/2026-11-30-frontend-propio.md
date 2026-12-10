# Auditoría del frontend propio (portada y catálogo)

Fecha: 30/11/2026. Alcance: `web/index.html` y `web/catalogo.html` servidos en `localhost:8080`. Método: mediciones con el navegador integrado (recursos, DOM, contraste calculado, tamaños táctiles, CLS) y lectura del código. Ventana de prueba: 1009 × 768 y 375 × 812.

No se corrió Lighthouse ni se probó en teléfono real, Safari o lector de pantalla. Los tiempos de carga son de localhost y no sirven como referencia de producción.

## En pocas líneas

1. **La base está sana**: 421 KB la portada, 618 KB el catálogo, cero saltos de diseño (CLS 0), consola limpia y sin desborde lateral.
2. **Lo más serio es el contraste del verde**: el verde de marca sobre fondo claro da 2,8 a 3,0 y el mínimo para texto es 4,5.
3. **La portada pide demasiado scroll**: mide 9.871 px y el 57% son tramos anclados (hero y galería).
4. **Todo el contenido lo pinta JavaScript**. Sin JS no hay productos ni hero. Shopify lo resuelve al pasar a Liquid, pero hoy es un riesgo para buscadores.
5. **Faltan piezas de tienda real**: carrito, favicon, datos para compartir en redes y páginas legales.

## Mediciones

| Medida | Portada | Catálogo |
|---|---|---|
| Peso transferido | 421 KB | 618 KB |
| Peticiones | 20 | no medido |
| Imágenes en la página / cargadas al inicio | 24 / 13 (219 KB) | 115 / 27 |
| Nodos del DOM | 386 | 1.237 |
| Alto total | 9.871 px (12,9 pantallas) | 19.626 px |
| Salto de diseño (CLS) | 0 | no medido |
| GSAP + ScrollTrigger | 41 KB | igual |
| Errores de consola | 0 | 0 |

Fotos: 115 archivos WebP, 2,2 MB en total, 19 KB de media, la mayor 52 KB.

## Hallazgos por prioridad

### Alta

| # | Hallazgo | Evidencia | Qué hacer |
|---|---|---|---|
| A1 | Verde de marca ilegible como texto | `#1fa971` sobre blanco 3,01 y sobre el fondo 2,81. Afecta el laboratorio de cada tarjeta (12 px) y las etiquetas manuscritas | Usar un verde más oscuro solo para texto (por ejemplo `#14774f`, que pasa de 4,5) y dejar el actual para fondos y adornos |
| A2 | Rojo sobre amarillo justo | 3,88 en la etiqueta manuscrita de la escena amarilla y del cierre. Pasa como texto grande, no como texto normal | Mantenerlo solo en tamaños grandes o bajar a un rojo más oscuro |
| A3 | Demasiado scroll anclado | Hero 2.304 px + galería 3.317 px de 9.871 px | Bajar el hero a 0,75 pantallas por escena y la galería a 6 u 8 productos o a 0,6 de recorrido |
| A4 | La pista de la galería no sigue al teclado | Con Tab el foco llega a tarjetas que están fuera de pantalla y la pista no se mueve | Al recibir foco una tarjeta, llevar el scroll a su posición |
| A5 | El contenido depende de JS | Hero, categorías, galería y catálogo se rellenan tras un `fetch` | Se resuelve con Liquid en Shopify. Si la web se publica antes, generar el HTML con el script de datos |
| A6 | Botón de carrito activo sin función | «Agregar al carrito» se puede pulsar y no hace nada | Conectarlo en Shopify o deshabilitarlo de verdad mientras tanto |

### Media

| # | Hallazgo | Evidencia | Qué hacer |
|---|---|---|---|
| M1 | Fotos más grandes de lo necesario | 640 px para miniaturas de 200 a 320 px; 7 sobredimensionadas en portada | Generar 320 y 640 y servirlas con `srcset` |
| M2 | La portada baja todo el catálogo | `productos.json` pesa 139 KB con descripciones y la portada usa unos 25 productos | Un JSON corto para la portada, o Liquid |
| M3 | Dos dominios externos bloquean el pintado | Google Fonts (3 familias) y jsDelivr (GSAP) | Alojar fuentes y GSAP en `assets/` y precargar Anton |
| M4 | La foto principal del hero llega tarde | La inserta el JS, así que el navegador no puede adelantarla | Escribir la primera escena en el HTML y precargar su imagen |
| M5 | Catálogo de una sola tirada | 115 tarjetas, 19.626 px de alto | Paginar o cargar de 24 en 24 |
| M6 | Búsqueda, laboratorio y orden no quedan en la URL | Solo `tipo` se lee de la dirección | Guardar los filtros en la URL para poder compartir y volver atrás |
| M7 | Sin favicon ni datos para redes ni buscadores | No hay `icon`, Open Graph, `canonical` ni datos estructurados de producto | Añadirlos; en Shopify salen del tema |
| M8 | Cálculos fijos al cargar | El origen del círculo de color y el corte de 820 px se leen una vez | Recalcular al girar el teléfono o cambiar el ancho |
| M9 | Áreas táctiles pequeñas | Enlaces del pie 22 px de alto y «Ver los 115 productos» 25 px (lo recomendado es 44) | Dar más relleno a esos enlaces |

### Baja

| # | Hallazgo | Qué hacer |
|---|---|---|
| B1 | El ajuste automático a cada escena (`snap`) puede sentirse como scroll secuestrado en trackpad | Probar en equipos reales y suavizar o quitar |
| B2 | El desenfoque del navbar y el modo de mezcla del contador cuestan en Android de gama baja | Medir en un teléfono real; tener un respaldo de fondo sólido |
| B3 | El título principal (`h1`) está oculto a la vista | Válido para lectores de pantalla; en Shopify conviene un `h1` visible |
| B4 | La ficha se anuncia como «Ficha del producto» sin el nombre | Enlazar el diálogo con su título |
| B5 | Las tres escenas del hero que no se ven al inicio cargan su foto de inmediato | Diferirlas |

## Lo que está bien

- Orden de encabezados correcto en las dos páginas.
- Todas las imágenes tienen texto alternativo o están marcadas como decorativas.
- El zoom del móvil está libre y el foco del teclado es visible.
- Con movimiento reducido el código no anima nada y las escenas quedan apiladas (revisado en código, no probado con el ajuste activado).
- Las imágenes del catálogo usan carga diferida (115 de 115).
- Al abrir la ficha el foco pasa al botón de cerrar.
- La marquesina se pausa cuando sale de pantalla.

## Contenido y negocio

- No hay páginas de envíos, devoluciones, contacto ni tratamiento de datos.
- El aviso legal del pie habla solo de suplementos; el catálogo también tiene fitoterapéuticos, cosméticos y alimentos. Conviene que quien lleve lo regulatorio confirme qué leyenda necesita cada tipo.
- Los datos son del export de Dropi del 28/11. Dos productos públicos quedaron fuera por no tener registro verificado.

## Orden sugerido

1. A1 y A2 (contraste): media hora, mejora inmediata.
2. A3 (acortar el scroll) y A4 (teclado en la galería).
3. M1, M3 y M4 (rendimiento de carga).
4. M5 y M6 (catálogo).
5. A5, A6 y M7 quedan para el paso a Shopify.

## Corregido el 30/11 (después de la auditoría)

| # | Antes | Después |
|---|---|---|
| A1 | Verde de texto 2,81 a 3,01 | `#14774f` solo para texto: 5,18 en etiquetas y 5,55 en tarjetas |
| A2 | Rojo sobre amarillo 3,88 | `#b01e15`: 4,78 en la escena amarilla y en el cierre |
| A3 | Portada de 9.871 px, hero 2.304 y galería 3.317 de scroll anclado | 7.813 px, hero 1.728 y galería 1.832 (8 productos) |
| A4 | La pista no seguía al foco | Al enfocar una tarjeta el scroll la trae a la vista. Probado con un evento de foco simulado, no con la tecla Tab real |
| A6 | Botón de carrito pulsable sin función | Deshabilitado de verdad hasta Shopify |
| M9 | Enlaces del pie y «Ver los 115» con poca área táctil | Más relleno vertical |

Segunda tanda, mismo día:

| # | Antes | Después |
|---|---|---|
| M1 | Fotos de 640 px en todas partes | Miniatura de 320 px con `srcset`; las fotos de la portada bajan de 219 KB a 65 KB |
| M5 | 115 tarjetas de una vez | 24 al inicio y botón «Ver 24 más» |
| M6 | Solo `tipo` en la URL | Búsqueda, laboratorio, tipo y orden quedan en la dirección |
| M7 | Sin favicon ni datos para redes | Favicon SVG y etiquetas Open Graph de texto. Falta `og:image`, que necesita la dirección pública |
| M8 | Punto de corte leído una vez | `gsap.matchMedia` rehace el hero y la galería al cruzar 820 px |
| B4 | Ficha anunciada sin nombre | El diálogo toma como nombre el título del producto |
| B5 | Las 4 fotos del hero con la misma prioridad | La primera con prioridad alta y las otras tres con baja |

M3 resuelto: GSAP 3.13.0 y las tres fuentes (solo el subconjunto latino) están en `web/assets/vendor/` y `web/assets/fonts/`; cero peticiones a otros dominios.

Queda pendiente: B1 y B2 (pruebas en equipos reales), y A5, M2 y M4, que se resuelven con Liquid en Shopify. La etiqueta de la ficha «Alimentos» da 4,26, que pasa como texto grande (24 px o más) pero no como texto normal.

## Limitaciones

- Sin Lighthouse ni Core Web Vitals reales.
- Sin pruebas en teléfono, Safari, Firefox ni lector de pantalla.
- El contraste se calculó para seis combinaciones de color, no para todas.
- El peso del catálogo se midió con la caché del navegador activa, así que puede estar subestimado.
