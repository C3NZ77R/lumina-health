---
name: lumina-dropi-actualizar
description: Usar cuando hay que leer el listado completo de productos de Lumina Health en Dropi, cambiar precio, sugerido, stock o público/privado de muchos productos («Actualización Masiva»), verificar que una actualización quedó aplicada, o editar nombre y descripción de un producto ya creado.
---

# Leer y actualizar productos en Dropi

## 1. Leer el listado completo (base de casi todos los scripts)

Los scripts de auditoría, precios y PDF reciben un `<registro.jsonl>`: la transcripción del subagente que leyó Dropi.

1. Lanzar **un subagente** que llame al conector Dropi `list_products` con `page_size` 100 y `get_stock: true` (sin él no viene `stock`, y `verificar_actualizacion.py` y `precios_mayorista.py` lo leen). El esquema actual dice que `start_data` es cursor (0, 100, 200…) y que una página puede traer menos de 100: seguir hasta una página vacía. El 28/11 se comportó como número de página (1, 2, 3…): comprobar que la 2.ª página no repite ids de la 1.ª y usar la forma que funcione. Los archivados no salen salvo `archive: true`. Sin `supplier_id` igual devuelve solo nuestro catálogo.
2. Al terminar: `python3 scripts/registro_agente.py <agentId> catalogo/auditoria/listado_<AAAAMMDD>.jsonl` (junta la transcripción con las respuestas grandes que el arnés guardó aparte).
3. Ese `.jsonl` se pasa a `auditoria.py`, `comprobar_dropi.py`, `auditoria_precios.py`, `catalogo_pdf.py`, `verificar_actualizacion.py`, etc. `auditoria.productos_dropi(ruta)` lo parsea.

El conector a veces pierde el token a mitad; el total también sale en la web («Mostrando 10 de N productos»).

## 2. Actualización Masiva (precio, sugerido, stock, privado)

Columnas: `ID DROPI, ID VARIACION (OPCIONAL), CANTIDAD, ID BODEGA, PRECIO DE VENTA, PRECIO SUGERIDO, PRODUCTO PRIVADO (SI,NO)`. Acepta `.xlsx`.

- **Precios con la regla vigente**: usar los `SUBIR_*.xlsx` que deja `scripts/precios_mayorista.py` en `salida/precios_final_<fecha>/dropi/` (trae también `REVERTIR_*.xlsx` y `filas_subida.json`). Ese script procesa todo el catálogo en 4 tandas; para un subconjunto, filtrar las filas de esos Excel por ID antes de subir (y el `filas_subida.json` igual).
- `scripts/actualizar_dropi.py <listado.json> [filas]` es otra herramienta: espera un JSON con lista de dicts (`id`, `sku`, `sale_price`, `suggested_price`), **no** el `.jsonl`; toma el precio de `catalogo/productos.csv` (regla vieja), pone `STOCK = 300` fijo y no genera REVERTIR. Sirve para stock/público/privado, no para precios nuevos.
- Antes de subir precios: Excel de revisión aprobado por el dueño y un archivo REVERTIR con los valores de antes (si el script no lo da, armarlo desde el listado).
- En el diálogo comprobar que diga «Update Products» (los ref de «Carga masiva» y «Actualización Masiva» se intercambian al recargar: buscarlos con `find` cada vez).
- Prueba de 3 filas primero (~10 s). ~340 filas tardan 8–9 min sin indicador y el aviso «Éxito / Subida Completada» se cierra solo. Antes de «Procesar»:

```js
window.__avisos = [];
new MutationObserver(() => {
  const t = document.body.innerText;
  if (/Éxito|Subida Completada|Error/.test(t)) window.__avisos.push(t.slice(0, 300));
}).observe(document.body, {childList: true, subtree: true});
```

  y sondear `window.__avisos` cada ~80 s (un `browser_batch` de más de 2 min da timeout).
- Verificar: releer el listado (paso 1) y `python3 scripts/verificar_actualizacion.py <registro.jsonl> <filas.json>`. Pasar siempre el `filas.json` de esta corrida (para precios: `salida/precios_final_<fecha>/dropi/filas_subida.json`); sin argumento compara contra `salida/actualizacion/filas.json`, que es de otra corrida.

## 3. Editar un producto ya creado

`/dashboard/products/edit?id=<ID>`:
- Nombre: el input con el valor actual.
- Descripción: editor ProseMirror. Seleccionar su contenido y `document.execCommand('insertHTML', false, '<p>línea</p>…')`.
- Guardar → confirmar «¿Todo listo?» (último botón Guardar).
- Fotos: ver `lumina-fotos-producto`.
- Leer muchos productos sin recargar: navegar la SPA con `history.pushState` + `PopStateEvent` pasando por `/dashboard/products` entre uno y otro, leer `.ProseMirror`; ~7 s por producto, bucle en segundo plano.
