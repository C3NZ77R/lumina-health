# Plan de implementación: la portada después del hero

Fecha: 30/11/2026. Alcance: todo lo que va debajo del banner en `web/index.html`, más el pie compartido con el catálogo. Solo frontend, con el mismo contrato de clases para Shopify.

## 1. Problema

El hero tiene color, tipografía grande y movimiento. Lo que sigue es una fila de marcas, una rejilla y una banda de cifras, todo sobre fondo claro. El salto de energía se nota y la página se siente simple.

## 2. Objetivo

Que cada sección tenga un recurso propio de movimiento y un bloque de color, con la misma voz del hero (Anton + Yellowtail, verde, lima, amarillo), y que todas lleven al catálogo.

## 3. Secciones nuevas, en orden

| # | Sección | Qué se ve | Movimiento | Lleva a |
|---|---|---|---|---|
| 1 | Marcas | Dos filas gigantes de laboratorios sobre verde profundo, una en contorno y otra en amarillo | Las filas se deslizan en sentidos opuestos con el scroll | — |
| 2 | Categorías | Cuatro fichas de color: Suplementos, Fitoterapéuticos, Cosméticos, Alimentos, con su conteo real y un producto en disco blanco | Entran por tandas; al pasar el cursor el disco crece y gira | Catálogo filtrado por tipo |
| 3 | Galería | Diez productos en una pista horizontal | La sección se ancla y el scroll vertical mueve la pista de lado (pin + scrub) | Ficha de cada producto |
| 4 | Cifras y garantías | Banda oscura con tres cifras gigantes y tres tarjetas: foto real, registro INVIMA, precio final | Contadores, aros en parallax, tarjetas en cascada | — |
| 5 | Cierre | Bloque amarillo con titular enorme y seis productos flotando alrededor | Parallax a distinta velocidad por producto | Catálogo y fichas |
| 6 | Pie | Marca gigante en contorno, enlaces y aviso legal sobre negro verdoso | Entrada simple | Inicio y catálogo |

## 4. Reglas

- Todos los números salen de `productos.json` (hoy: 115 productos, 7 laboratorios, 70/22/17/6 por tipo). Nada inventado: sin testimonios, envíos ni promesas de salud.
- Solo se animan `transform`, `opacity` y `clip-path`.
- En móvil la galería no se ancla: se desliza con el dedo. Las categorías pasan a 2 columnas.
- Con `prefers-reduced-motion` todo queda visible y quieto.

## 5. Catálogo

Se añade el filtro «Tipo» y se lee `catalogo.html?tipo=…` para que las fichas de categoría abran el catálogo ya filtrado.

## 6. Criterios de aceptación

1. Las seis secciones aparecen en orden y sin huecos en blanco entre anclajes.
2. La galería recorre los diez productos y suelta el scroll al terminar.
3. Cada categoría abre el catálogo con su tipo aplicado y el conteo coincide.
4. Consola sin errores; sin desborde horizontal en 375 px.
5. El logo del navbar queda alineado en una sola línea base.

## 7. Paso a Shopify

| Sección | Archivo del tema |
|---|---|
| Marcas | `sections/marcas.liquid` (lista de proveedores con `shop.vendors`) |
| Categorías | `sections/categorias.liquid`, un bloque por colección |
| Galería | `sections/galeria.liquid` con una colección destacada |
| Cifras y garantías | `sections/cifras.liquid`, textos en el `schema` |
| Cierre | `sections/cierre.liquid`, productos elegidos en bloques |
| Pie | `sections/footer.liquid` |
