---
name: lumina-informes
description: Usar cuando hay que entregar un PDF, Excel, collage o tablero de Lumina Health (catálogo para dropshippers o mayoristas, costos de bodega, fotos pendientes para la bodega, collages por nicho, propuestas de marca, tablero de mando), o rehacer uno de los que ya existen con datos nuevos.
---

# Informes y entregables

Antes de escribir un script nuevo, buscar el parecido aquí y copiar su enfoque (casi todos usan HTML → PDF o Pillow con las fuentes Anton + Inter de la tienda y los colores de `web/assets/lumina.css`).

| Entregable | Comando | Sale en |
|---|---|---|
| Tablero de mando (HTML de un archivo, sin CDN) | `python3 scripts/tablero.py` | `salida/tablero/index.html` |
| Catálogo Dropi con foto real, SKU, ID, precio | `python3 scripts/catalogo_pdf.py <registro.jsonl>` | `salida/catalogo_pdf/` + `~/Descargas` |
| Catálogo mayorista B2B (capilar + skincare) | `python3 scripts/catalogo_mayorista_pdf.py` | `salida/catalogo_aura_<fecha>/` |
| Costos de bodega por laboratorio | `python3 scripts/costos_pdf.py` | `salida/Costos_Lumina_Health_<fecha>.pdf` + `~/Descargas` |
| Fotos pendientes para la jornada en bodega | `python3 scripts/fotos_bodega_pdf.py <registro.jsonl>` | `salida/bodega_fotos_<fecha>/` + `~/Descargas` |
| Collages 1920×1080 por nicho (foto + ID + nombre) | `python3 scripts/collage_nichos.py [fotos_por_id] [salida]` | `salida/collages_nichos_<fecha>/` |
| Datos para decidir exclusivo (ecommerce) vs red | `python3 scripts/exclusivos_datos.py` | `salida/exclusivos_<fecha>/datos_parte{1,2,3}.csv` |
| Propuestas de marca / logos | `python3 scripts/marcas_pdf_v4.py` (última ronda) | `salida/marcas_2026-12-15/v4/` |
| Precios (Excel + PDF) | ver `lumina-precios` | `salida/precios_final_<fecha>/` |
| INVIMA (CSV + HTML) | `python3 scripts/invima.py export` | `salida/` |

`<registro.jsonl>` = listado de Dropi leído por un subagente (ver `lumina-dropi-actualizar`).

«Con datos de hoy» = refrescar primero las entradas, no solo correr el script: listado de Dropi nuevo para los que lo piden; para costos, `productos_bodega.csv` al día (`lumina-dropi-carga-masiva`, paso de lista nueva) y `salida/PRECIOS_ESTIMADOS.csv` (`precio_estimado.py`) para los marcados ≈.

## Reglas de los entregables

- Carpeta con fecha: `salida/<tema>_<AAAA-MM-DD>/`. Varios scripts tienen la fecha o la ruta de entrada fijas en el código (`exclusivos_datos.py`, `collage_nichos.py`, `catalogo_mayorista_pdf.py`, `precios_mayorista.py`): al rehacerlos, cambiar esas constantes en vez de pisar la carpeta vieja.
- Solo productos **con foto real** en catálogos para clientes; el cartel «FOTO PENDIENTE» no sale.
- Lo que va a terceros no lleva costos internos salvo que el pedido lo diga. Una versión que ya no se debe mandar (vieja, interna o con exclusivos del ecommerce) se renombra `NO_ENVIAR_…` en vez de borrarla.
- ZIP de más de ~100 MB para WhatsApp: partir en `_parte1`, `_parte2`.
- Revisar el PDF renderizado (abrir páginas con Read) antes de decir que está listo: tildes, cortes de texto y fotos que no cargaron.
- Tras cambiar `tablero.py`, `colecciones.py`, `vitrina.py` u otro con prueba: `uvx --with pillow --with xlsxwriter --with openpyxl pytest -q tests`.
