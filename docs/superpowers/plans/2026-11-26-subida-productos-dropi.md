# Subida de productos a Dropi (cuenta proveedor) — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Subir a la cuenta proveedor de Dropi cada producto con mínimo 3 imágenes correctas, una descripción exacta y un precio que deje $3.000 o más de ganancia.

**Architecture:** Un archivo maestro `catalogo/productos.csv` (una fila por código) y una carpeta de imágenes por código. Cada producto pasa por cuatro puertas en orden: INVIMA → ficha (descripción + imágenes) → precio → subida. Nada se sube si no pasó las cuatro. Se trabaja por laboratorio, con un piloto de 10 productos antes de escalar.

**Tech Stack:** Python 3 (librería estándar), CSV con `;`, navegador, y el conector de Dropi o su carga masiva (se decide en Task 1).

**Spec:** pedido del usuario del 26/11/2026 (este chat) + `docs/superpowers/plans/2026-11-26-tabla-invima.md`, que se ejecuta primero.

## Global Constraints

- **Stock:** 300 en todos los productos (decisión del usuario, 26/11). Bodega 106996 Lumina Health. Carga por Excel («Carga masiva»), con `scripts/excel_dropi.py`.

- **Imágenes:** mínimo 3 por producto, de la **misma marca, producto y presentación** (mismo gramaje / número de cápsulas). Sin marcas de agua ni logos de otra tienda. Lado menor ≥ 600 px. Si no hay 3 que cumplan, el producto no se sube.
- **Descripción:** solo lo que dice la etiqueta, el registro INVIMA o el sitio del laboratorio. Cada dato lleva su fuente en el maestro. Prohibido: «cura», «trata», «previene», «elimina», «baja de peso», «100% efectivo», «sin efectos secundarios», testimonios, y cualquier beneficio que no esté en la fuente.
- **Suplementos dietarios:** la descripción termina con «Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.»
- **Precio:** `nuestro_precio − precio_bodega ≥ 3000` en todos los productos, sin excepción.
- **NLB040** no se sube (alerta INVIMA 4-2026).
- **Sin INVIMA / sin verificar:** no se suben hasta que el usuario lo decida (Task 1).
- Nada se publica en Dropi sin que el usuario apruebe ese lote.

## Review Focus

1. Imagen de la presentación equivocada (x60 en vez de x120, 700 g en vez de 800 g): el nombre del archivo y la fuente deben decir la presentación; se revisa a ojo en el piloto.
2. Descripción copiada de un competidor que promete de más: cada frase de beneficio debe tener fuente `etiqueta`, `invima` o `marca`; fuente `tienda` no vale para beneficios.
3. Competencia en Dropi más barata que `bodega + 3000`: el precio queda en `bodega + 3000` y la fila se marca `mas_caro_que_dropi` para que el usuario decida si la sube.
4. Producto sin precio en bodega (36 referencias): no se sube; va a la lista de pendientes.
5. Subida a medias (se cae la conexión en el producto 40 de 100): cada fila guarda su `id_dropi`; reintentar no duplica.

---

## Estructura de archivos

- Create: `catalogo/productos.csv` — `codigo;nombre;laboratorio;presentacion;precio_bodega;nuestro_precio;ganancia;precio_sugerido;regla_precio;descripcion;fuentes_descripcion;n_imagenes;estado_invima;estado;id_dropi;nota`
  - `estado`: `pendiente` → `ficha_lista` → `aprobado` → `subido` | `descartado`
- Create: `catalogo/imagenes/<CODIGO>/1.jpg, 2.jpg, 3.jpg…` + `fuentes.txt` (una URL por imagen).
- Create: `scripts/precios.py`, `scripts/validar.py`, `scripts/subir.py`.
- Create: `salida/revision_<LAB>.html` — galería por laboratorio para que el usuario apruebe.

### Task 1: Decisiones y vía de subida (antes de tocar nada)

- [ ] **Step 1:** El usuario conecta el conector de Dropi a la cuenta proveedor nueva. Hoy no hay conector de Dropi activo en esta sesión; hasta que aparezca no se puede saber qué permite.
- [ ] **Step 2:** Listar lo que ofrece el conector (crear producto, subir imagen, categorías, bodega, stock). Si no crea productos, revisar si el panel de proveedor tiene carga masiva por Excel; última opción, crear en el panel con el navegador.
- [ ] **Step 3:** Anotar aquí la vía elegida y los campos obligatorios de Dropi (categoría, bodega, stock, peso, medidas, tipo de producto). Agregar al maestro las columnas que falten.
- [ ] **Step 4:** Preguntar al usuario: (a) ¿se suben los «sin INVIMA»?; (b) ¿qué stock y bodega se declara?; (c) ¿se suben los que quedan más caros que la competencia en Dropi?; (d) ¿de dónde salen las otras ~1.900 referencias?

### Task 2: Regla de precio

**Files:** Create `scripts/precios.py`

**Interfaces — Produces:** `python3 scripts/precios.py` lee `productos_bodega.csv` y `dropi_precios.csv` y escribe `nuestro_precio`, `ganancia`, `precio_sugerido`, `regla_precio` en el maestro.

Regla (redondeo a $100 hacia arriba):
- `piso = bodega + 3000`
- Con competencia en Dropi: `objetivo = min(precio_proveedor) × 0,97`. Si `objetivo ≥ piso` → `objetivo`, regla `bajo_competencia`. Si no → `piso`, regla `mas_caro_que_dropi`.
- Sin competencia: `max(bodega × 1,20 redondeado a $500, piso)`, regla `sin_competencia`.
- `precio_sugerido`: igual que hoy en `index.html`.

- [ ] **Step 1:** Escribir los asserts primero: bodega 10.000 sin competencia → 13.000 (no 12.000); bodega 50.000 sin competencia → 60.000; bodega 20.000 con Dropi a 21.000 → 23.000 y `mas_caro_que_dropi`; bodega 20.000 con Dropi a 30.000 → 29.100; bodega 0 → sin precio.
- [ ] **Step 2:** Implementar y correr. Esperado al final: `0 productos con ganancia < 3000`. (Hoy, con la regla vieja, son 229 de 1.093.)
- [ ] **Step 3:** Actualizar `index.html` para que use el mismo piso de $3.000 (cambiar el control «Margen mínimo %» por «Ganancia mínima $»).

### Task 3: Validador de fichas

**Files:** Create `scripts/validar.py`

**Interfaces — Produces:** `python3 scripts/validar.py [LAB]` → por cada fila `ficha_lista` falla si: hay menos de 3 imágenes o alguna con lado menor < 600 px; falta `fuentes.txt` o tiene menos URLs que imágenes; la descripción contiene una palabra prohibida; es suplemento y no termina con la leyenda; `ganancia < 3000`; `estado_invima` no permite subir; `fuentes_descripcion` está vacío.

- [ ] **Step 1:** Armar 6 fichas malas de prueba (una por regla) y ver que falla en las 6.
- [ ] **Step 2:** Implementar hasta que las 6 fallen por la razón correcta y una ficha buena pase.

### Task 4: Piloto de 10 productos

- [ ] **Step 1:** Elegir 10 productos con INVIMA confirmado, de 3 laboratorios distintos, mezclando cápsulas, jarabe y polvo.
- [ ] **Step 2:** Por producto: buscar la ficha en el sitio del laboratorio y luego en Falabella / Farmatodo / Éxito / Locatel. Guardar 3 o más imágenes (frente, etiqueta o tabla nutricional, y otra vista) y sus URLs.
- [ ] **Step 3:** Escribir la descripción con esta plantilla: qué es (tipo de producto y forma) · presentación y contenido · ingredientes y cantidad por porción · modo de uso según etiqueta · advertencias de la etiqueta · registro INVIMA · leyenda obligatoria.
- [ ] **Step 4:** `python3 scripts/validar.py`. Generar `salida/revision_piloto.html`.
- [ ] **Step 5:** El usuario revisa los 10. Ajustar la plantilla con sus correcciones **antes** de escalar.
- [ ] **Step 6:** Subir los 10 a Dropi por la vía de Task 1 y guardar cada `id_dropi`. Confirmar en el panel que se ven bien. Medir cuánto tardó cada uno.

### Task 5: Producción por laboratorio

Orden: empezar por los que ya tienen sitio oficial con buenas fichas (NMD, BOT, NLB, FUN, MRL, NTF), luego HTY, SIS, JQN, FIT, BIO, 3QS y al final FRE (254).

- [ ] **Step 1 (por laboratorio):** Fichas de todos los productos que pasaron INVIMA, en tandas de ~25, con varios agentes en paralelo si el usuario lo autoriza.
- [ ] **Step 2 (por laboratorio):** `validar.py LAB` en verde. Los que no consigan 3 imágenes válidas van a `salida/sin_imagenes.csv` para pedirlas a la bodega.
- [ ] **Step 3 (por laboratorio):** Generar `salida/revision_LAB.html`; el usuario aprueba (o corrige) y las filas pasan a `aprobado`.
- [ ] **Step 4 (por laboratorio):** `python3 scripts/subir.py LAB` sube solo `aprobado` sin `id_dropi`, guarda el `id_dropi` fila por fila y se puede reanudar.
- [ ] **Step 5 (por laboratorio):** Revisar 5 productos al azar en el panel de Dropi.

### Task 6: Cierre

- [ ] **Step 1:** Reporte final: subidos, descartados y por qué, pendientes de la bodega (sin precio, sin imágenes, sin INVIMA).
- [ ] **Step 2:** Repetir Tasks 2–5 con las listas de las ~1.900 referencias restantes cuando el usuario las pase.

## Riesgos que el usuario debe conocer

- **Imágenes de la competencia:** las fotos de otra tienda son de esa tienda. Lo más seguro es usar las del laboratorio (son las del fabricante del producto que vendes) y, mejor aún, pedirle a la bodega el banco de imágenes. Las de competidores quedan como último recurso y nunca con marca de agua.
- **Productos sin INVIMA:** una descripción cuidadosa no arregla que el producto no tenga registro. Ahí el riesgo es venderlo, no cómo se describe.
- **Volumen:** son ~1.100 fichas ahora y ~3.000 en total; a mano serían semanas. El piloto dirá el tiempo real por producto.
