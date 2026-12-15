# Auditoría profunda del frontend (14/12/2026)

Pregunta: qué hace que la web se vea sin terminar o «hecha con IA», y qué arreglar para que se vea profesional.

**Qué revisé.** La portada y el catálogo servidos en `localhost:8080` (la portada es la misma del tema de Shopify), a 1440 × 900 y 375 × 812, con mediciones en el navegador. Ficha de producto, carrito, colección y pie los revisé leyendo el código del tema (`shopify/tema/`) y el catálogo subido (`shopify/productos_shopify.csv`).

**Qué no pude ver.** La tienda en vivo: responde «Tienda no disponible» y el conector de Shopify no está autorizado. Por eso ficha, carrito y colección no los vi pintados. Tampoco probé en teléfono real ni corrí Lighthouse, y no miré las 1.350 fotos una por una.

## Veredicto

El diseño base es bueno y tiene personalidad: color pleno, tipografía grande, portada anclada. Eso se queda. Lo que la hace ver sin terminar es otra cosa: **contenido de bodega a la vista, una portada que no explica la tienda y remates sin pulir**. La animación ayuda poco si la ficha dice «en construcción».

## Crítico: se ve sin terminar

| # | Hallazgo | Evidencia | Qué hacer |
|---|---|---|---|
| C1 | **610 de 1.355 productos (45 %) muestran «Ficha en construcción»** | El texto público dice: «la foto, la composición, el modo de uso y las advertencias están pendientes de confirmar» y «Referencia … de la lista de la bodega» | Dejar esos 610 en borrador hasta tener ficha, o cambiar el texto por una descripción corta y neutra. Es lo que más daño hace |
| C2 | **725 nombres con jerga de bodega** | «Col x500ml 3Q», «Reguf x360ml 3q 3Q», «Spir x 500ml 3Q», «Omega 3 1200 mg H.America x 100 Sof» | Reescribir a nombre de vitrina: «Colágeno líquido 3Q 500 ml». Empezar por los 32 de Juan y los de portada |
| C3 | **La portada no dice qué es Lumina** | El título principal está oculto a la vista. La primera pantalla es un Omega 3 con precio. En 5 secciones no aparece cómo se compra, cuánto tarda el envío ni quién vende | Una frase visible en la primera pantalla y una franja con 3 datos: cómo se paga, envío y contacto |
| C4 | **Pie casi vacío** | Una frase legal y enlaces a Inicio y Catálogo. No hay WhatsApp, correo, razón social, redes ni medios de pago | Pie completo con contacto, datos de la empresa y políticas. Las páginas legales siguen como plantilla con campos `[FALTA]` |
| C5 | **Sin botón de WhatsApp** | No existe en ningún archivo del tema | Botón flotante y enlace en ficha y pie. En una tienda contraentrega es la principal señal de confianza |
| C6 | **Textos cortados o montados** | A 1440 px «ALCACHOFA» necesita 608 px y su columna mide 478: se mete debajo de la foto. «FITOTERAPÉUTICOS» se corta en su tarjeta. «OMEGA / 3» deja el 3 solo en una línea | Tamaño de título que se ajuste al ancho de la columna, y títulos cortos elegidos a mano |
| C7 | **En celular, el título de la galería queda pegado al borde** | Medido: la pista arranca desplazada 19 px y el título queda en x = 0 | Una línea de CSS: `scroll-padding-inline` en `.gal-pista` |

## Importante: se ve plantilla o «hecha con IA»

| # | Hallazgo | Evidencia | Qué hacer |
|---|---|---|---|
| I1 | Menú de «vidrio» flotante | Píldora con desenfoque: el recurso más repetido en webs generadas. Sobre cada color queda de un tono sucio distinto | Barra sólida (blanca o verde oscuro), sin desenfoque |
| I2 | Contador «01 / 04» con colores raros | Usa mezcla de color: sale rosado sobre verde y celeste sobre rojo. Además marca «02» cuando todavía se ve la escena 1 | Color fijo por escena, o quitarlo y dejar solo la barra |
| I3 | Tarjetas de la galería a distinta altura | Las pares bajan 28 px a propósito; se lee como desalineado | Alinearlas |
| I4 | Demasiado scroll anclado | 5.381 de los 7.483 px de la portada son los dos tramos anclados (portada y galería) | Dejar anclada solo la portada; la galería, una fila normal que se desliza |
| I5 | Todo entra con el mismo «aparecer y subir» | Títulos, enlaces y tarjetas usan la misma entrada al hacer scroll | Quitar las entradas sueltas. El movimiento se queda en la portada, que es donde luce |
| I6 | Los tres botones grandes llevan al mismo sitio | «Ver en el catálogo», «Ver los N productos» y «Catálogo completo» van al catálogo | Cada sección con su destino: producto, categoría, combos de Navidad |
| I7 | Títulos de sección genéricos | «Productos por tipo», «Productos de cada laboratorio», «Catálogo completo» | Títulos que vendan: «Lo más pedido», «Regalos de Navidad», «Para el cabello» |
| I8 | Fotos disparejas | Fondo gris en 3 de 115 fotos locales y 38 no son cuadradas: dentro del círculo blanco se ve el rectángulo (Bolden, el jarabe de «Fitoterapéuticos») | Recortar a fondo blanco y cuadrado, al menos los de portada, categorías y los 32 de Juan |
| I9 | No hay logo de verdad | El logo es una gota hecha con CSS más una letra manuscrita. El ícono de la pestaña es la misma gota | Logo en SVG y favicon propios |
| I10 | Todo redondo y tres tipos de letra | Píldoras, círculos y radios de 20, 24 y 28 px; la etiqueta manuscrita va girada 4° | Un solo radio para tarjetas y la manuscrita solo en el logo |
| I11 | Ficha con dos botones que compiten | «Agregar al carrito» (amarillo) y «Pedir y pagar al recibir» (oscuro) pesan igual. La cantidad es un campo de número suelto | Un botón principal y otro secundario; cantidad con − y + |
| I12 | Ficha en celular sin barra de compra | La foto queda limitada a 280 px y el botón de comprar se pierde al bajar a la descripción | Foto a todo el ancho y barra fija abajo con precio y botón |
| I13 | Carrito anticuado | Hay que pulsar «Actualizar cantidades». La × de quitar mide 38 px (lo recomendado es 44) | Que se actualice solo al cambiar la cantidad |
| I14 | Catálogo difícil de recorrer | 1.355 productos de 24 en 24: 57 toques en «Ver más». Solo se filtra por tipo, marca y orden | Filtros nativos de Shopify (precio, disponibilidad) y entrar por categoría, no por «todos» |
| I15 | Promesas escritas por defecto | «Envío gratis a toda Colombia» y «Pago contra entrega» salen en pie, ficha, carrito y colección. El documento de combos estima el flete en $18.000 | Confirmar que son ciertas antes de abrir |

## Menor y técnico

- Compartir la portada o una categoría por WhatsApp sale sin foto: solo las fichas de producto tienen imagen para compartir.
- La versión local (`web/`) dice «115 productos de 7 laboratorios». Si se muestra en una reunión, el dato está viejo frente a los 1.355 de Shopify.
- `web/assets/lumina.css` línea 97 tiene una regla rota (`{.}`). El tema de Shopify no la tiene.
- GSAP y ScrollTrigger (114 KB) se cargan en todas las páginas, también en carrito y ficha, donde casi no se usan.
- La portada local baja el catálogo entero (136 KB) para mostrar unos 25 productos. En Shopify no pasa.
- Las miniaturas de la ficha no marcan cuál está elegida.

## Lo que está bien

- Portada liviana: 543 KB y 21 peticiones. Consola sin errores.
- Sin desborde lateral a 375 px. Áreas táctiles de la portada correctas.
- Contraste de texto correcto en todo lo medido (lo único bajo es el texto hueco decorativo de las marcas).
- Fuentes y GSAP alojados en el propio sitio, sin terceros.
- Con «reducir movimiento» activado, las escenas quedan apiladas y nada se anima (revisado en código).
- El tema tiene enlace «Ir al contenido», datos estructurados de producto, dirección canónica y textos alternativos.

## Orden sugerido

1. **C1 y C2** (contenido): sacar de la vista las 610 fichas en construcción y renombrar lo que se va a empujar.
2. **C6 y C7** (cortes y bordes): son pocas líneas de CSS.
3. **C3, C4 y C5** (confianza): frase de portada, franja de compra, pie completo y WhatsApp. Necesita datos del negocio: número, razón social, tiempos de envío.
4. **I1 a I5** (quitar lo que se ve genérico): menú sólido, contador, galería alineada y sin anclar, sin entradas repetidas.
5. **I11 a I13** (ficha y carrito): hay que verlos pintados, y para eso la tienda tiene que estar abierta.
6. **I8 y I9** (fotos y logo): dependen de material nuevo.

## Corrección a lo dicho antes

En el resumen para la reunión puse que las fotos de la tienda se sirven desde los servidores de Dropi. No es así: el archivo de carga apunta a Dropi, pero Shopify copia las fotos a sus propios servidores al importar, y el tema las pide desde ahí. Ese riesgo no existe.

## Corregido el 14/12 (después de la auditoría)

Los cambios están en `web/assets/` y en `shopify/tema/assets/` (`lumina.css` y `lumina-motion.js`). El zip del tema se regeneró. **No se subió a Shopify.**

| # | Antes | Después |
|---|---|---|
| C6 | «ALCACHOFA» pedía 608 px en una columna de 478 | El título se mide contra su columna: 492 px en una de 555. «OMEGA 3» queda en una línea |
| C6 | «FITOTERAPÉUTICOS» cortado en su tarjeta | Cabe: 172 px en 204 (escritorio) y 114 en 135 (celular) |
| C7 | Título de la galería pegado al borde en celular (x = 0) | Queda con su margen (x = 18) |
| I1 | Menú de vidrio con desenfoque | Fondo blanco sólido, sin desenfoque |
| I2 | Contador con mezcla de color (rosado, celeste) y número adelantado | Toma el color de texto de cada escena y cambia cuando el color nuevo ya llegó a él |
| I3 | Tarjetas pares 28 px más abajo | Alineadas |
| I4 | Galería anclada: 2.456 px de scroll | Rejilla normal en escritorio; en celular se sigue deslizando con el dedo. La portada pasó de 7.483 a 6.369 px |
| I5 | Títulos y tarjetas entraban con «aparecer y subir» | Sin entradas; el movimiento queda en la portada y la marquesina |
| — | Regla rota `{.}` en `web/assets/lumina.css` | Quitada |

Comprobado en el navegador a 1440 × 900 y 375 × 812, sin errores de consola. Las transiciones de la portada en celular no se pudieron ver fluidas en el emulador (el panel estaba oculto y frena las animaciones); falta verlas en un teléfono.

## Segunda tanda, mismo día: confianza (C3, C4 y C5)

En `web/` y en `shopify/tema/`. El zip del tema se regeneró. **No se subió a Shopify.**

| # | Antes | Después |
|---|---|---|
| C3 | El título principal estaba oculto | La frase de la tienda se ve sobre la portada, bajo el menú, y toma el color de cada escena. En pantallas de menos de 700 px de alto queda solo para lectores, porque no cabe |
| C3 | Nada decía cómo se compra | Sección nueva «Franja de compra» después de la portada (`sections/confianza.liquid`), un dato por bloque. Arranca con dos: «Pagas cuando recibes» y «Envío a toda Colombia» |
| C4 | Pie con una frase y dos enlaces | Pie por columnas: marca, tienda (todas las colecciones), ayuda (políticas de Shopify) y contacto; abajo la leyenda legal y el año con la razón social |
| C5 | Sin WhatsApp | Botón flotante en todo el sitio, enlace en el pie y «Preguntar por WhatsApp» en la ficha, con el nombre del producto en el mensaje |

**Datos del negocio.** No hay ninguno en el proyecto, así que nada se inventó. En el editor de temas hay un grupo nuevo, «Contacto y empresa», con WhatsApp, mensaje inicial, correo, horario, razón social, NIT, ciudad y redes. Lo que quede vacío no se muestra: hoy no sale ni el botón de WhatsApp ni la columna de contacto.

**Por confirmar.** La franja y el pie repiten las promesas que el tema ya traía: pago contra entrega y envío incluido en el precio. Si alguna no es cierta, se cambia en el editor.

Comprobado en el navegador a 1440 × 900 y 375 × 812, sin errores de consola. El botón de WhatsApp se probó insertándolo a mano en la web local, porque no hay número. Lo del tema (ajustes, pie con colecciones y políticas, ficha) pasó `shopify theme check`, pero no se vio pintado: la tienda sigue cerrada.
