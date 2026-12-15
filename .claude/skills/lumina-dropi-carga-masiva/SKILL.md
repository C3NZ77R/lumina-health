---
name: lumina-dropi-carga-masiva
description: Usar cuando hay que subir productos nuevos a Dropi (botón «Carga masiva»), integrar una lista nueva de la bodega, armar tandas de Excel, o cuando Dropi responde «Ningún producto fue guardado», duplica productos o no deja descargar el reporte de errores.
---

# Subir productos nuevos a Dropi (Carga masiva)

Panel: `app.dropi.co/dashboard/products` → botón «Carga masiva». Se hace en Brave con la extensión de Claude (`mcp__claude-in-chrome__*`), **un solo agente de navegador y una pestaña**.

## Antes del navegador (todo local)

1. Lista nueva de la bodega (si la hay): copiar los CSV del dueño a `catalogo/listas_nuevas/` (latin-1, encabezado de varias líneas, columnas `Código,Descripción,Unidades,ua,Precio`; contexto en `catalogo/listas_nuevas/CONTEXTO.md` y `BITACORA.md`).
   - `python3 scripts/listas_nuevas.py` → `catalogo/listas_nuevas/nuevos.csv` y `resumen.json` (incluye `precio_cambiado` de códigos que ya existen: esos van por Actualización Masiva, ver `lumina-dropi-actualizar`, no por carga).
   - `python3 scripts/nuevos.py integrar` (respalda y actualiza `productos_bodega.csv`), `python3 scripts/invima.py agregar`, `python3 scripts/invima.py check`.
   - `python3 scripts/precios.py` refresca costos en `catalogo/productos.csv`, pero deja precios con la regla vieja (piso 3.000 + `EMBALAJE` 3.800), que es lo que usa `excel_dropi.py`.
   - Precio con la regla vigente: `python3 scripts/precios_nuevos.py <codigos.txt|CODIGOS>` → `salida/precios_nuevos_<fecha>/revision.csv` para que el dueño apruebe; luego el mismo comando con `--aplicar` (respalda y cambia solo esos códigos en `productos.csv`). Correrlo **después** de `precios.py`, que lo pisa.
   - `catalogo/listas_nuevas/subir.txt` es la lista fija que leen `nuevos.py tandas` y `nuevos.py fotos`: reescribirla con los códigos de esta tanda.
   - Vía rápida sin fichas: `python3 scripts/nuevos.py tandas <registro.jsonl> [50]` → `salida/nuevos/N00_PRUEBA_3.xlsx`, `N01_*.xlsx`… todos **privados**, con «FOTO PENDIENTE» y ficha genérica. Después `nuevos.py verificar <registro.jsonl> <xlsx>…`.
2. Fichas completas (vía normal): ver `lumina-ficha-producto`.
3. Refrescar lo que ya está en Dropi (ver `lumina-dropi-actualizar` para leer el listado) y `python3 scripts/auditoria.py <registro.jsonl>` → `catalogo/auditoria/dropi.json`; `python3 scripts/sincronizar.py` quita de los archivos lo que ya existe.
4. Armar el Excel: `python3 scripts/excel_dropi.py <PREFIJO|CODIGOS> [--tanda 50] [--salida archivo.xlsx]`. Salta lo de `catalogo/subidos.txt`, pone privados según INVIMA y `catalogo/privados.txt`, y lista lo rechazado con motivo.
5. Si hay que quitar SKU de un Excel ya hecho: `python3 scripts/partir.py archivo.xlsx N [SKU...]`.

## Reglas reales de la carga

- **Atómica**: una fila mala cancela el archivo entero («Ningún producto fue guardado»). Por eso tandas de ~50.
- Descripción ≥ 200 caracteres; nombre ≤ 39; 3 fotos (enlaces wsrv.nl con `?query` sí sirven).
- SKU que ya existe en la cuenta → tumba el archivo.
- 50 filas con fotos ≈ 2,5 min.
- **Recargar la página antes de cada archivo** (una vez se procesó dos veces: 3 filas → 6 productos) y comprobar el total «Mostrando 10 de N» después.
- Con 4 pestañas de agentes a la vez se cerró la sesión de Dropi.

## Leer los errores (el reporte no se descarga)

Antes de «Procesar», en la página:

```js
const _json = Response.prototype.json;
Response.prototype.json = async function () {
  const d = await _json.call(this);
  if (d && d.data_error) window.__errores = d.data_error; // [{sku, error}]
  return d;
};
```

Luego leer `window.__errores`, corregir esas fichas y rearmar el Excel sin ellas.

## Después de cada archivo

- Añadir los SKU subidos a `catalogo/subidos.txt` (es lo que evita duplicados la próxima vez).
- Batches de navegador de más de ~150 s dan timeout: esperar en tramos y sondear el texto de la página.
- Archivar productos solo si el dueño lo pide con esas palabras.
