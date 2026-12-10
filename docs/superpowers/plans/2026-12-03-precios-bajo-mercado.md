# Plan: precios por debajo del mercado en Dropi

Fecha: 03/12/2026. Datos: listado de Dropi de hoy (1.370 productos), costos de `catalogo/productos.csv`, 5.264 precios públicos de 44 tiendas (`catalogo/auditoria/mercado_ofertas.json`).

## Lo que encontró la auditoría

| Dato | Valor |
|---|---|
| Productos en Dropi | 1.370 (1.048 públicos, 322 privados) |
| Con embalaje de 1.700 en el precio | 771 |
| Con embalaje de 3.800 en el precio | 597 |
| Productos con precio de mercado encontrado | 674 |
| Sugerido por encima del mercado | 621 |
| Sugerido en el rango | 24 |
| Sugerido por debajo del más barato | 29 |
| Sin dato de mercado todavía | 694 |
| Más caros que otro proveedor de Dropi | 133 |

Tres cosas que mandan sobre todo lo demás:

1. **El costo de bodega está muy cerca del precio de vitrina.** Las tiendas venden, en la mediana, a 1,42 veces lo que nos cuesta a nosotros (la más barata, a 1,28). En 179 productos nuestro costo más el embalaje ya iguala o supera a la tienda más barata.
2. **El sugerido lleva 15.000 de flete y margen del dropshipper.** Con eso encima, solo 9 de los 621 productos caros se pueden bajar hasta quedar bajo el mercado sin perder. Sin ese flete, 448 de 675 quedarían por debajo del más barato.
3. **Quitar el embalaje deja la ganancia en casi nada.** Mediana de 800 pesos por unidad; 841 productos quedan con menos del 5%. En 661 el precio no baja los 3.800 completos porque caería en pérdida: ahí baja hasta dejar 2%.

Conclusión honesta: bajar el embalaje ayuda, pero el precio alto viene del costo de compra y del flete, y eso no lo arregla un Excel.

## Entregables ya hechos (`salida/precios_2026-12-03/`)

- `Ganancias_y_Auditoria_Precios_2026-12-03.xlsx`: ganancia por producto, auditoría contra mercado, productos sin dato.
- `Ganancia_por_producto_2026-12-03.pdf`: la misma ganancia, por laboratorio.
- `SIN_EMBALAJE_1_de_3_451.xlsx`, `_2_`, `_3_`: 1.353 filas en formato de Actualización Masiva. No se han subido.

Regla de las tandas: precio nuevo = precio de lista sin embalaje, con piso de (costo + 3.800) / 0,98. El sugerido baja lo mismo que el precio. Stock y público/privado quedan como están hoy.

---

## Sección A. Subir las 3 tandas sin embalaje

**Quién:** un agente con navegador (uno solo, una pestaña).
**Entrada:** los 3 archivos `SIN_EMBALAJE_*`.
**Pasos:**
1. Probar con 3 filas antes de la primera tanda.
2. Recargar la página antes de cada archivo. Cada tanda de 451 filas tarda unos 7 minutos; esperar en tramos de menos de 150 s.
3. Después de cada tanda, revisar el total «Mostrando 10 de N».
4. Al terminar, bajar el listado con el conector y correr `python3 scripts/verificar_actualizacion.py`.

**Listo cuando:** los 1.353 precios del listado coinciden con `filas_sin_embalaje.json`.
**Depende de:** el visto bueno del dueño a la ganancia que queda (ver Sección G).

## Sección B. Completar precios de mercado: Mercado Libre, Farmatodo, Cruz Verde

**Quién:** un agente con navegador. Estas tres bloquean las consultas por script.
**Entrada:** hoja «Sin dato de mercado» (694 productos) y luego los 674 restantes para segunda fuente.
**Pasos:**
1. Buscar cada producto por marca + nombre + presentación.
2. Guardar título, precio, vendedor y enlace en `catalogo/auditoria/mercado_navegador.json`, con el mismo formato de `mercado_ofertas.json`.
3. Anotar si el precio incluye envío gratis (en Mercado Libre cambia la comparación).
4. Lotes de 50 productos, con registro de avance para poder retomar.

**Listo cuando:** cada producto tiene al menos un precio o la nota «no se vende en estas tres».
**Tamaño:** unas 1.400 búsquedas por sitio. Es el trabajo más largo del plan.

## Sección C. Bodegas mayoristas y distribuidores

**Quién:** un agente de investigación web más una llamada del dueño.
**Objetivo:** conseguir costo menor, que es la palanca real.
**Pasos:**
1. Para los 18 laboratorios, buscar distribuidor mayorista directo y lista de precios (Healthy America, Natural Systems, Freshly, Jaquin y Funat primero: son 667 productos).
2. Comparar contra `productos_bodega.csv` y marcar dónde el mayorista da 15% o más de diferencia.
3. Entregar `salida/precios_2026-12-03/MAYORISTAS.xlsx` con contacto, mínimo de compra y precio.

**Listo cuando:** hay cotización o lista para los 5 laboratorios grandes.

## Sección D. Revisar los emparejamientos dudosos

**Quién:** un agente de lectura, sin navegador.
**Entrada:** hoja «Auditoría vs mercado», columna «Publicación comparada».
**Pasos:** revisar los cruces con una sola tienda (176) y los de sabores o variantes (jabones, colágenos). Marcar los falsos en `catalogo/auditoria/mercado_descartes.json` y volver a correr `python3 scripts/mercado.py cruzar`.
**Listo cuando:** ningún producto de la hoja compara presentaciones distintas.

## Sección E. Segunda ronda de precios: bajar a mercado

**Quién:** agente de datos (script) y luego el agente de navegador de la Sección A.
**Depende de:** B, C y D.
**Pasos:**
1. Con mercado completo y costos nuevos, calcular precio propuesto: 3% bajo el más barato, nunca bajo el piso de 2%.
2. Bajar el sugerido al nivel de mercado en los productos donde el dropshipper todavía gana.
3. Generar tandas `MERCADO_*` con el mismo script y subirlas como en A.

**Listo cuando:** la hoja de auditoría muestra «encima del mercado» solo en los productos marcados como no alcanzables.

## Sección F. Los que no se pueden salvar

**Quién:** agente de datos; la decisión es del dueño.
**Entrada:** los 179 productos donde costo + embalaje ya iguala a la tienda más barata, y los 133 más caros que otro proveedor de Dropi.
**Opciones por producto:** renegociar costo (C), armar combo de 2 o 3 unidades para repartir el flete, o pasarlo a privado.
**Listo cuando:** cada uno tiene una de las tres marcas en `salida/precios_2026-12-03/NO_COMPETITIVOS.xlsx`.

## Sección G. Decisiones del dueño

1. ¿Se suben las tandas sabiendo que la ganancia mediana queda en 800 pesos por unidad?
2. ¿El piso de 2% está bien, o prefiere un mínimo en pesos?
3. ¿Los 15.000 de flete y margen del dropshipper se pueden bajar en el sugerido?

## Cómo repetir todo

```
python3 scripts/mercado.py bajar      # 6 tiendas Shopify dieron 429 hoy: repetir otro día
python3 scripts/mercado.py cruzar
python3 scripts/auditoria_precios.py catalogo/auditoria/listado_<fecha>.jsonl
```

## Límites de esta auditoría

- No incluye Mercado Libre, Farmatodo ni Cruz Verde (Sección B).
- Compara nuestro sugerido, que lleva envío, contra precios de vitrina sin envío.
- Parte de los precios de tienda son promociones de temporada.
- La ganancia no descuenta comisiones de Dropi ni devoluciones.
