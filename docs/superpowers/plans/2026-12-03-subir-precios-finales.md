# Plan de implementación: precios finales en Dropi y auditoría posterior

> **Para agentes:** ejecutar tarea por tarea con superpowers:executing-plans. Los pasos usan casillas (`- [ ]`).

**Objetivo:** dejar los 1.353 precios de Dropi sin embalaje y tan abajo como el piso de 2% permite, y medir cómo quedamos.

**Cómo:** `scripts/auditoria_precios.py` ya calcula el precio final y arma 3 archivos de Actualización Masiva. Un agente de navegador los sube por Claude en Chrome (Brave), se relee el listado con el conector de Dropi y se vuelve a correr la auditoría sobre el listado nuevo.

**Antecedente:** `docs/superpowers/plans/2026-12-03-precios-bajo-mercado.md` (auditoría y secciones B a F, que siguen pendientes).

## Reglas globales

- Un solo agente de navegador, una sola pestaña.
- Solo cambian precio de venta y precio sugerido. Stock y público/privado se mandan como están hoy.
- No se publica ni se crea ningún producto.
- Bodega: 106996. Columnas: `ID DROPI, ID VARIACION (OPCIONAL), CANTIDAD, ID BODEGA, PRECIO DE VENTA, PRECIO SUGERIDO, PRODUCTO PRIVADO (SI,NO)`.
- Si Dropi pide contraseña o código, lo pone el dueño.

## Cómo queda cada precio

Para cada producto, en este orden:

1. **Sin embalaje:** precio de lista menos los 3.800.
2. **Tope de tiendas:** lo que deja al dropshipper vender 3% bajo la tienda más barata después de 15.000 de envío y margen.
3. **Tope de Dropi:** 100 pesos menos que la bodega de Dropi más barata con el mismo producto.
4. **Piso:** (costo + 3.800) / 0,98. Nunca se baja de ahí. Nunca se sube un precio.

Precio final = el menor de 1, 2 y 3, sin pasar del piso. El sugerido baja los mismos pesos que el precio.

| Resultado | Productos |
|---|---|
| Solo se quita el embalaje (sin dato de mercado o ya estaba bajo) | 687 |
| Ya estaba en el piso, no se mueve más | 299 |
| Baja hasta el piso de 2% (el mercado está más abajo todavía) | 370 |
| Queda bajo el mercado con margen | 12 |

Lo que deja esto, dicho sin maquillaje:

- Ganancia mediana por unidad: **600 pesos**. 1.117 productos con menos de 5%.
- Con dato de tiendas (674): 41 con sugerido bajo la más barata, 44 en el rango, 589 encima.
- Productos donde el dropshipper puede vender bajo la tienda más barata pagando envío: 53.
- Frente a otras bodegas de Dropi: 138 de 174 siguen más caros, porque nuestro piso queda por encima del precio de ellas.

## Archivos

- `salida/precios_2026-12-03/PRECIOS_FINAL_1_de_3_451.xlsx`, `_2_`, `_3_`: lo que se sube.
- `salida/precios_2026-12-03/filas_precios_final.json`: lo pedido, para verificar.
- `scripts/auditoria_precios.py`: regla `precio_final(costo, sin_emb, t, d_min)`.
- `scripts/verificar_actualizacion.py <listado.jsonl> <filas.json>`: compara Dropi contra lo pedido.

---

### Tarea 1: Visto bueno del dueño

- [ ] El dueño revisa `Ganancias_y_Auditoria_Precios_2026-12-03.xlsx`, hoja «Ganancia por producto», columnas «Precio nuevo», «Por qué queda ahí» y «GANANCIA NUEVA».
- [ ] Confirma que acepta 600 pesos de ganancia mediana, o pide otro piso (cambiar `MARGEN_MIN` y volver a correr el script).

### Tarea 2: Preparar el navegador

- [ ] El dueño abre Brave, entra a Dropi con su cuenta de proveedor y deja activa la extensión de Claude.
- [ ] El agente carga las herramientas de Claude en Chrome, lista pestañas y trabaja en la de Dropi.
- [ ] Va a Productos → Actualización Masiva y confirma que el formato de columnas sigue igual al de arriba.

**Listo cuando:** la pantalla de Actualización Masiva está abierta y el formato coincide.

### Tarea 3: Prueba con 3 filas

- [ ] Crear `salida/precios_2026-12-03/PRUEBA_3.xlsx` con las 3 primeras filas de la tanda 1 (`excel_dropi.xlsx`).
- [ ] Subirlo y esperar el mensaje de resultado.
- [ ] Abrir los 3 productos y comprobar precio, sugerido, stock y privado contra el archivo.

**Listo cuando:** los 3 coinciden. Si alguno falla, parar y revisar antes de seguir.

### Tarea 4: Subir las 3 tandas

Para cada archivo, en orden 1, 2, 3:

- [ ] Recargar la página.
- [ ] Subir el archivo. Cada tanda de 451 filas tarda unos 7 minutos; esperar en tramos de menos de 150 s.
- [ ] Leer el resultado. Si hay filas con error, guardarlas en `salida/precios_2026-12-03/errores_tanda_N.json` y seguir.
- [ ] Revisar que el total «Mostrando 10 de N» siga en 1.370.

**Listo cuando:** las 3 tandas terminaron y los errores, si hubo, están anotados.

### Tarea 5: Verificar contra Dropi

- [ ] Bajar el listado con el conector (`list_products`, páginas de 100) a `catalogo/auditoria/listado_<fecha>.jsonl` con `scripts/registro_agente.py`.
- [ ] Correr `python3 scripts/verificar_actualizacion.py catalogo/auditoria/listado_<fecha>.jsonl salida/precios_2026-12-03/filas_precios_final.json`.
- [ ] Esperado: `TODO OK`. Si hay diferencias, armar un archivo solo con esas filas y repetir la Tarea 4 con él.

**Listo cuando:** el verificador imprime `TODO OK`.

### Tarea 6: Auditoría posterior

- [ ] `python3 scripts/mercado.py bajar` y `python3 scripts/mercado.py cruzar` (refresca tiendas; hoy 6 dieron 429).
- [ ] `python3 scripts/auditoria_precios.py catalogo/auditoria/listado_<fecha>.jsonl` → `salida/precios_<fecha>/`.
- [ ] Revisar que la columna «Baja» quede en 0 en todos: es la prueba de que Dropi ya tiene los precios finales.
- [ ] Entregar al dueño el PDF y el Excel nuevos, con el antes y el después: ganancia mediana, encima / en rango / debajo del mercado, y más caros que otra bodega de Dropi.

**Listo cuando:** el dueño tiene el PDF y el Excel con fecha posterior a la subida.

## Qué puede salir mal

1. Dropi cambia el formato del Excel: se detecta en la Tarea 2.
2. Una tanda se corta a la mitad: la Tarea 5 dice exactamente cuáles filas faltan.
3. El stock cambia entre hoy y la subida (hay ventas): si pasan más de unas horas, bajar el listado otra vez y regenerar las tandas antes de subir.
4. La sesión de Dropi se cierra: el dueño vuelve a entrar y se retoma en la tanda pendiente.
5. Cruces falsos de mercado bajan un precio de más: el piso de 2% impide perder plata; los cruces se limpian en la Sección D del plan anterior.

## Después de esto

Bajar el embalaje y llegar al piso no alcanza para quedar bajo las tiendas en 589 productos. Lo que sí los mueve está en el plan anterior: Sección C (mayoristas, bajar el costo), Sección F (combos y privados) y Sección B (Mercado Libre, Farmatodo, Cruz Verde).
