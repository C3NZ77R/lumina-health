---
name: lumina-precios
description: Usar cuando hay que calcular, revisar o cambiar precios de Lumina Health (precio a dropshippers en Dropi, sugerido, precio web/Shopify), comparar contra la competencia o bodegas mayoristas, o entregar un Excel de precios para aprobación.
---

# Precios

## Regla vigente (dueño, 04/12/2026) — `scripts/precios_mayorista.py`

Objetivo: ser la bodega de naturales más barata de Dropi para maximizar despachos.
- Ganancia mínima **3.000** en todo, aunque quedemos más caros.
- **4.000 o 5.000** solo si seguimos bajo la otra bodega y el dropshipper aún vende bajo la tienda más barata al público (tras `FLETE`).
- La bolsa (**500**) sale de la ganancia; **no se suma** al precio. El embalaje de 3.800 quedó eliminado.
- Competencia: 1) otras bodegas en Dropi (`dropi_precios.csv`, dato real); 2) si no hay, tienda al público (`catalogo/auditoria/mercado.json`) × 0,55, marcado ESTIMADO.
- Cruces de mercado con tienda < 0,8× o > 4× el costo son otra presentación: se ignoran.

`scripts/precios.py` es la regla vieja (piso 3.000 + `EMBALAJE` 3.800 sumado) y escribe `catalogo/productos.csv`; no usarla para precios nuevos sin confirmar con el dueño.

## Flujo

1. Leer el listado actual de Dropi (ver `lumina-dropi-actualizar`). `precios_mayorista.py` tiene la ruta del listado escrita en el código (`productos_dropi('catalogo/auditoria/listado_20261204_final.jsonl')`): cambiarla al listado nuevo.
2. Competencia al día (opcional): `python3 scripts/mercado.py bajar` y `python3 scripts/mercado.py cruzar` (una petición cada 0,8 s; Mercado Libre, Farmatodo y Cruz Verde bloquean).
3. `python3 scripts/precios_mayorista.py` → `salida/precios_final_<fecha>/Lumina_Health_Precios_FINAL_<fecha>.xlsx` y `.pdf` (hojas Resumen, Precios por producto, Proyección y deuda, Alertas) + `dropi/SUBIR_*.xlsx` y `dropi/REVERTIR_*.xlsx`.
4. **Entregar el Excel y esperar aprobación** antes de tocar Dropi. Luego subir con Actualización Masiva.
5. Productos **nuevos** (aún no en Dropi): `python3 scripts/precios_nuevos.py <codigos.txt|CODIGOS> [--aplicar]` usa la misma regla (`precio_regla` de `precios_mayorista.py`). Sin `--aplicar` solo deja `salida/precios_nuevos_<fecha>/revision.csv`; con `--aplicar` respalda `catalogo/productos.csv` y cambia solo esos códigos, para que `excel_dropi.py` suba con la regla vigente. Para un producto nuevo el sugerido parte del factor del laboratorio (no hay sugerido anterior). Va después de `precios.py`, que lo pisa.
6. Productos sin costo de bodega: `python3 scripts/precio_estimado.py <precios_competencia.json>` → `salida/PRECIOS_ESTIMADOS.csv` (importa `PISO` y `EMBALAJE` de `precios.py`: regla vieja).

Notas: `precios_mayorista.py` siempre procesa el catálogo entero (`TANDAS = 4`, ~342 filas c/u); para cambiar solo algunos, filtrar sus Excel de salida. El costo lo lee de `catalogo/productos.csv`, así que tras una lista nueva de bodega hay que correr antes `precios.py` (solo para refrescar costos). `MAYORISTA_DE_TIENDA = 0.55` es un estimado marcado como shortcut: decirlo si pesa en la decisión.

## Precio web (Shopify / `web/`)

`scripts/web_catalogo.py`: mayor entre el sugerido y proveedor + `GANANCIA` (32.000), terminado en 900.

## Trampas de Excel

- xlsxwriter sin valor en caché sale en 0 en LibreOffice (el dueño usa Linux): pasar siempre `value` a `write_formula`.
- Verificar sin openpyxl: recalcular una copia con `recalc.py` del skill `anthropic-skills:xlsx` y comparar su CSV contra el original.
- Redondeos de la casa: `c900` (termina en 900), `arriba`/`abajo` a centenas.
