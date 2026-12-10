# Auditoría de frontend para móviles (iOS y Android)

Fecha: 30/11/2026. Alcance: `web/index.html` y `web/catalogo.html` en `localhost:8080`, con foco en teléfonos.

## Cómo se midió

| Herramienta | Qué cubrió |
|---|---|
| Lighthouse 4 corridas (móvil y escritorio, dos páginas) | Rendimiento con red y CPU limitadas, accesibilidad, buenas prácticas, SEO |
| Chrome con emulación de dispositivo (Playwright) en iPhone SE 320×568, iPhone 15 393×659, Pixel 7 412×839 y Galaxy S8 360×740 | Toque real, scroll anclado, áreas táctiles, tamaños de letra, desbordes, capturas de 9 pantallas por equipo |
| axe-core en las dos páginas | Accesibilidad automática |
| Emulación de movimiento reducido | Que todo el contenido se vea sin animación |
| CPU frenada 6× | Fluidez del hero en un Android de gama media |
| Lectura del código | Compatibilidad con Safari de iOS |

**Límite importante:** no hay WebKit instalado en este equipo, así que **iOS no se probó con el motor de Safari**. Los iPhone se emularon en Chrome con su tamaño, densidad y toque. Lo de iOS que aparece abajo sale de leer el código contra las tablas de compatibilidad, y está marcado como «por código». Hace falta un iPhone real para cerrarlo.

## Veredicto

La web se ve bien en un Pixel o un iPhone 15 y pasa las pruebas automáticas de accesibilidad. En móvil tiene **cinco fallos que afectan la venta**: el banner se devuelve con arrastres cortos, el catálogo salta al cargar, la barra de filtros tapa media pantalla, en pantallas pequeñas el producto se corta y el precio de la ficha queda escondido. Ninguno es difícil de arreglar.

## Notas de Lighthouse

| Página | Modo | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
|---|---|---|---|---|---|
| Portada | Móvil | **78** | 100 | 100 | 100 |
| Portada | Escritorio | 99 | 100 | 100 | 100 |
| Catálogo | Móvil | **78** | 100 | 100 | 100 |
| Catálogo | Escritorio | **75** | 100 | 100 | 100 |

| Métrica en móvil | Portada | Catálogo | Meta |
|---|---|---|---|
| Pintado del elemento mayor (LCP) | **4,0 s** | 2,5 s | 2,5 s o menos |
| Tiempo de bloqueo (TBT) | **380 ms** | 100 ms | 200 ms o menos |
| Salto de diseño (CLS) | 0 | **0,41** | 0,1 o menos |
| Tiempo hasta interactiva | 4,2 s | 3,8 s | — |
| Trabajo del hilo principal | 4,7 s | 2,5 s | — |

Lighthouse también pide compresión de texto (ahorro de 207 KB) y caché largo. Eso es del servidor de pruebas de Python, no de la web: Shopify lo da resuelto.

## Hallazgos críticos (afectan la venta en móvil)

### C1. El banner se devuelve con arrastres cortos del dedo

Medido en Pixel 7: un arrastre de 200 px mueve la página 185 px y, al soltar, el ajuste automático la devuelve a 0. Se repitió tres veces de tres. Con arrastres de 400 px o más avanza bien de escena en escena.

Causa: el ajuste busca la escena más cercana y con un arrastre corto la más cercana es la que ya estaba. En el teléfono se siente como si la página no dejara bajar.

Arreglo: ajuste direccional (cualquier arrastre hacia abajo lleva a la escena siguiente) o quitar el ajuste en pantallas táctiles.

### C2. El catálogo salta al cargar (CLS 0,41)

Lighthouse lo atribuye a `.cat-lista`. La página pinta primero el título y el pie, y cuando llegan los productos empuja todo. En el catálogo el elemento más grande que se pinta primero es **la marca del pie**, no un producto.

Arreglo: reservar el alto de la rejilla antes de pintar (tarjetas vacías del mismo tamaño) o escribir las primeras tarjetas en el HTML.

### C3. La barra de filtros ocupa entre el 37% y el 55% de la pantalla y se queda pegada

| Equipo | Alto de la barra | Parte de la pantalla |
|---|---|---|
| iPhone SE | 313 px | 55% |
| iPhone 15 | 313 px | 47% |
| Galaxy S8 | 313 px | 42% |
| Pixel 7 | 313 px | 37% |

Al bajar por el catálogo la barra sigue fija, así que en un iPhone SE queda menos de media pantalla para ver productos. Además su margen negativo **tapa el texto de introducción** («Precio final por unidad…» sale cortado en todas las capturas).

En el iPhone SE no se ve ningún producto en la primera pantalla: la primera tarjeta empieza en el píxel 672 de 568.

Arreglo: en móvil dejar fijo solo el buscador y un botón «Filtrar» que abra tipo, orden y laboratorio en un panel inferior.

### C4. En pantallas pequeñas el producto del banner se corta

| Equipo | Fin del producto | Alto de pantalla | Resultado |
|---|---|---|---|
| iPhone SE | 628 px | 568 px | Cortado 60 px, y el contador «01/04» queda encima |
| Galaxy S8 | 655 px | 740 px | Cabe, a 8 px del contador |
| iPhone 15 | 592 px | 659 px | Cabe |
| Pixel 7 | 693 px | 839 px | Cabe, con 170 px vacíos arriba |

En el iPhone SE, además, el logo choca con el botón «Inicio» del navbar y la palabra HEALTH queda tapada.

Arreglo: en pantallas bajas reducir el título y el texto, ocultar el sello de precio (el precio ya sale al lado del botón) y dimensionar el disco por el alto disponible.

### C5. En la ficha del producto, precio y botón quedan fuera de la vista

En los cuatro equipos la franja con precio y botón no se ve al abrir la ficha: hay que desplazarse dentro del cuadro para encontrarla. La foto ocupa la mitad superior.

Arreglo: foto más baja en móvil y franja de precio fija al borde inferior del cuadro.

## Hallazgos importantes

| # | Hallazgo | Evidencia | Arreglo |
|---|---|---|---|
| I1 | La portada tarda 4,0 s en pintar lo principal en móvil | LCP 4,0 s. El elemento es la palabra gigante de fondo, que la escribe el JS tras bajar el JSON | Escribir la primera escena en el HTML (en Shopify lo hace Liquid) |
| I2 | El hero va a unos 20 cuadros por segundo en un Android medio | CPU 6× más lenta: 48 ms por cuadro de mediana, 62 ms en el peor 5%, 18 de 63 cuadros por encima de 50 ms | En móvil cambiar el círculo de `clip-path` a pantalla completa por un fundido u opacidad, y quitar el desenfoque del navbar mientras el banner está anclado |
| I3 | GSAP cuesta 1,8 s de CPU al arrancar en móvil | Lighthouse: `gsap.min.js` 1.847 ms y `lumina-catalogo.js` 1.061 ms con CPU limitada | Crear las animaciones de las secciones bajas cuando se acerquen a la pantalla, no todas al cargar |
| I4 | Los filtros no se guardan en la URL en iOS 16 o anterior (por código) | Se usa `URLSearchParams.size`, que Safari admite desde la versión 17 | Comprobar con `toString()` en vez de `size` |
| I5 | La barra de filtros puede quedar transparente en iOS anterior a 16.2 (por código) | Su fondo usa `color-mix()` sin color de respaldo | Añadir antes un fondo sólido |
| I6 | El banner puede dar saltos en iOS cuando la barra de direcciones aparece o se esconde (por código) | El largo del anclaje se calcula con el alto de la ventana, que en Safari cambia al desplazarse | `ScrollTrigger.config({ ignoreMobileResize: true })` |
| I7 | El desplazamiento suave del CSS choca con el ajuste del banner (por código) | `html{scroll-behavior:smooth}` junto con `snap`; GSAP recomienda no combinarlos | Quitar el desplazamiento suave del CSS |
| I8 | Los efectos al pasar el cursor se quedan pegados al tocar | Tarjetas y fichas usan `:hover` sin condición; en táctil la tarjeta queda levantada tras el toque | Envolver los `:hover` en `@media (hover: hover)` |
| I9 | La galería no avisa que se desliza | En móvil se ve el título y un borde de la primera tarjeta, sin barra ni indicio | Mostrar una tarjeta y media y puntos de avance |
| I10 | El fondo se mueve detrás de la ficha abierta (por código) | El cuadro no corta el encadenamiento del scroll | `overscroll-behavior: contain` en el cuadro |

## Áreas táctiles y letra

El mínimo recomendado es 44 px (Apple) o 48 px (Android).

| Elemento | Tamaño medido | Estado |
|---|---|---|
| Enlaces del navbar | 60×38 y 85×38 | Bajo |
| Logo (enlace a inicio) | 131×17 | Muy bajo |
| Botones de laboratorio | 35 px de alto | Bajo |
| Botón de cerrar la ficha | 40×40 | Bajo |
| «Inicio» del pie | 36×46 | Angosto |
| Buscador y selectores | 16 px de letra | Bien: iOS no hace zoom al enfocar |

Letra menor de 13 px: «Precio» en el sello (11 px) y el laboratorio en las tarjetas (12 px).

El título «Fitoterapéuticos» se sale de su ficha en pantallas de 320 y 360 px.

## Accesibilidad

| Prueba | Resultado |
|---|---|
| Lighthouse | 100 en las cuatro corridas |
| axe en el catálogo | 0 fallos |
| axe en la portada | 1 moderado: dos secciones con el mismo nombre («Productos destacados» en el banner y en la galería) |
| Nombre accesible del producto del banner | El texto visible «Precio $ 86.900» no está en el nombre del enlace |
| Movimiento reducido | Bien: 0 animaciones, las 4 escenas apiladas y visibles, marquesina quieta |
| Desborde horizontal | 0 px en los cuatro equipos y las dos páginas |
| Errores de consola | 0 |

## Lo que falta para sentirse app en el teléfono

- Sin `theme-color`: la barra del navegador en Android y la de estado en iOS no toman el color de la marca.
- Sin icono para pantalla de inicio (`apple-touch-icon`) ni manifiesto.
- El contador del banner queda a 22 px del borde inferior, sin margen para la barra de inicio del iPhone (`env(safe-area-inset-bottom)`).
- La portada mide entre 7,5 y 9,6 pantallas en móvil, y el banner solo pide 2,25 pantallas de scroll.
- El precio aparece dos veces en cada escena del banner (junto al botón y en el sello).

## Lo que está bien

- Cero desborde lateral de 320 a 412 px.
- El scroll táctil funciona en las dos páginas y la galería se desliza con el dedo.
- Los campos de texto no disparan el zoom de iOS.
- El zoom con dos dedos está libre.
- Fotos en dos tamaños y con carga diferida.
- Ninguna petición a otros dominios.
- Con movimiento reducido no se pierde contenido.

## Revisión de código independiente

La hizo un segundo agente que solo leyó el código, sin ver mis conclusiones. «Confirmado» es lo que comprobé después por mi cuenta; «por código» es lo que se deduce del código y falta ver en un equipo.

### Fallos que se suman a los críticos

| # | Hallazgo | Estado | Arreglo |
|---|---|---|---|
| R1 | El botón «Ver más» nunca se oculta. El estilo `.btn` le gana al atributo `hidden`, y con pocos resultados muestra un número negativo («Ver -20 más» al filtrar Botanitas) | Confirmado: no hay regla `[hidden]` en el CSS | `[hidden]{display:none!important}` |
| R2 | Mientras llega el JSON, las 4 escenas del banner están apiladas sin recorte y se ve la última (Red Krill, rojo) antes de saltar a la primera. Si el aviso de «listo» se dispara antes de que cargue el archivo de animación, el banner queda fijo en la escena 4 | Por código | Recortar las escenas 2 a 4 desde el CSS y dejar una marca de «listo» que el archivo de animación consulte al arrancar |
| R3 | Dos registros INVIMA publicados vencen pronto y el script no mira la fecha: Centella Asiática N.Systems (22/12/2026) y Citrulina Arginina N.Systems (19/01/2027). Cuatro productos no tienen fecha | Confirmado en `invima.csv` | Excluir vencidos en el script y avisar con 60 días |
| R4 | El script de datos puede dejar la tienda vacía: si el export cambia el formato de «privado», escribe una lista vacía y luego falla | Por código | Abortar si no hay productos y escribir a un archivo temporal |

### Importantes

| # | Hallazgo | Estado |
|---|---|---|
| R5 | En el banner hay 3 enlaces de producto invisibles que el teclado sí alcanza (el recorte no los saca del orden de foco) | Por código |
| R6 | El botón Atrás queda muerto tras cerrar una ficha: cada ficha abierta y cerrada deja una entrada duplicada en el historial. En móvil, donde Atrás es un gesto, se nota más | Por código |
| R7 | Las tarjetas tienen transición CSS sobre la misma propiedad que mueve GSAP, así que su entrada se ve gomosa | Por código |
| R8 | El título del catálogo parpadea: se pinta, se oculta al llegar los datos y vuelve a entrar | Por código |
| R9 | En la ficha móvil el botón de cerrar se va con el scroll en descripciones largas | Por código; coincide con C5 |
| R10 | Al girar una tableta se acumulan escuchas viejos, y un contador puede quedar en un número intermedio | Por código |
| R11 | Si falla la carga del JSON no hay mensaje: banner vacío y catálogo en blanco | Por código |
| R12 | Un producto sin foto saldría con imagen rota; hoy no hay ninguno | Confirmado: 0 de 115 sin foto |
| R13 | `catalogo.html#constructor` o un `%` suelto en la dirección lanza un error | Por código |

### Dato de negocio que salió de la revisión

El precio sugerido solo manda en **10 de 115** productos (confirmado). En los otros 105 la regla de +32.000 deja la web **por encima del precio sugerido** que les das a los dropshippers en Dropi. Es coherente con lo que pediste, pero significa que tu propia tienda es más cara que la referencia que publicas para quienes revenden.

### Lo que la revisión encontró bien

- No hay inyección: ningún valor de la dirección llega al HTML sin escapar.
- La línea de tiempo del banner no tiene animaciones en conflicto.
- La marquesina hace el bucle sin corte.
- Los datos actuales están limpios: sin duplicados, sin campos vacíos, las 230 fotos existen y todos los precios terminan en 900.

## Plan de arreglo por orden de impacto

Antes de la tabla: R1 (5 minutos) y R3 (decidir qué hacer con los dos registros por vencer) van primero.

| Orden | Qué | Esfuerzo | Efecto |
|---|---|---|---|
| 1 | C1: ajuste direccional del banner | 10 minutos | El banner deja de devolverse |
| 2 | C3: filtros plegables en móvil | 1 a 2 horas | Se ven productos en la primera pantalla |
| 3 | C2: reservar alto de la rejilla | 30 minutos | CLS de 0,41 a cerca de 0 |
| 4 | C4 y C5: banner y ficha en pantallas bajas | 1 hora | Nada cortado en iPhone SE |
| 5 | I4 a I8 e I10: compatibilidad con iOS y toque | 30 minutos | Seis líneas de código |
| 6 | Áreas táctiles, letra mínima, `theme-color`, margen seguro | 30 minutos | Pulido |
| 7 | I2 e I3: aligerar el banner en Android | 2 horas | De unos 20 a unos 40 cuadros por segundo o más |
| 8 | I1: primera escena en el HTML | Con Shopify | LCP por debajo de 2,5 s |

## Corregido el 30/11 y vuelto a medir

| # | Antes | Después |
|---|---|---|
| C1 | Un arrastre de 200 px devolvía el banner a la escena 1 | En táctil ya no hay ajuste automático: la página se queda donde la deja el dedo (185, 370 y 555 px tras tres arrastres). En escritorio el ajuste sigue |
| C2 | CLS del catálogo 0,41 | 0,027 |
| C3 | Barra de filtros de 313 px, fija, tapando el 37% al 55% de la pantalla | 177 px y deja de estar fija en móvil. El texto de introducción ya no sale cortado |
| C4 | Producto cortado 60 px en iPhone SE, logo encima de «Inicio» | Producto termina en 477 px y el contador empieza en 491. Logo y botones ya no chocan |
| C5 | Precio y botón de la ficha fuera de la vista en los 4 equipos | Visibles al abrir en los 4. Botón de cerrar de 44 px que acompaña el scroll |
| R1 | «Ver más» nunca se ocultaba | Se oculta |
| R2 | Las 4 escenas apiladas sin recorte antes de arrancar | Las escenas 2 a 4 nacen recortadas desde el CSS, y la animación arranca aunque los datos lleguen primero |
| R3 | El script no miraba la fecha del registro | Excluye vencidos o vacíos y avisa con 60 días. Hoy avisa de SIS016 (22/12/2026) y SIS092 (19/01/2027) |
| R4 | Un export raro podía vaciar la tienda | El script se detiene sin tocar `productos.json` |
| I4 a I7, I10 | Riesgos de iOS por código | Corregidos por código: filtros en la URL sin `size`, fondo sólido de respaldo, `ignoreMobileResize`, sin desplazamiento suave en CSS, scroll contenido en la ficha |
| Táctil | Navbar 38 px, botones de laboratorio 35 px, cerrar 40 px, «Fitoterapéuticos» desbordado | Todos en 44 px o más; sin desbordes en 320 y 360 px. Queda el logo con 43 px de alto |
| Accesibilidad | Dos secciones con el mismo nombre; enlace del producto con nombre distinto al texto | Corregidos. axe marca ahora el contraste del contador «01/04», que es decorativo y usa modo de mezcla |

Lighthouse móvil después (dos corridas iguales): portada **82** (antes 78), catálogo **86-87** (antes 78). Bloqueo de la portada de 380 a 270 ms.

Una corrida intermedia dio 53 en el catálogo con 8,5 s de bloqueo. Fue carga del equipo: las dos siguientes, sin cambiar código, dieron 86 y 87.

**Lo que empeoró:** el pintado principal del catálogo pasó de 2,5 s a 4,0 s. Al reservar el alto de la rejilla, el elemento más grande ya no es el pie sino las tarjetas, que llegan cuando termina el JSON. Es una medida más honesta de lo que ve el usuario, y se arregla igual que I1: con las primeras tarjetas escritas en el HTML.

**Sigue pendiente:** I1 (pintado principal en 4,0 s en las dos páginas), I2 e I3 (fluidez y arranque en Android), I8 (efectos de cursor pegados al tocar), I9 (pista de que la galería se desliza), R5 a R8 y R10 a R13, y que en el iPhone SE la primera tarjeta del catálogo empieza en 592 de 568 px.

## Lo que esta auditoría no cubre

- Safari real de iOS, Samsung Internet y Firefox para Android.
- Lector de pantalla (VoiceOver, TalkBack).
- Redes reales: Lighthouse simula 4G lento, no una red colombiana concreta.
- Teclado físico en móvil y modo oscuro.
- Carrito y pago, que no existen todavía.
