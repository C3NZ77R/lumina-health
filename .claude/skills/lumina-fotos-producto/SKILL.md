---
name: lumina-fotos-producto
description: Usar cuando un producto de Lumina Health no tiene foto real (cartel gris «FOTO PENDIENTE»), hay que buscar o aprobar fotos candidatas, completar las 3 fotos que exige Dropi, dejar fotos sobre fondo blanco, quitar fondos, o reemplazar las fotos de un producto ya creado en Dropi.
---

# Fotos reales de producto

Solo fotos **reales** del producto exacto (misma presentación). Nada generado por IA como foto de catálogo; la IA es para estáticos de marketing (ver `lumina-estaticos-ia`).

## Dónde están

- `catalogo/imagenes/<CODIGO>/` — fotos de las fichas.
- `catalogo/fotos_dropi/<CODIGO>/1.jpg…` + `listas.json` — listas para Dropi (1000×1000 sobre blanco).
- `catalogo/fotos_por_id/<ID_DROPI>.jpg` — una foto por id de Dropi (collages, Shopify).

## Buscar fotos para los que no tienen

0. Qué códigos tienen cartel gris: `catalogo/auditoria/grises_<fecha>.txt` (el último es `grises_20261204_final.txt`), o releer el listado de Dropi.
1. `python3 scripts/candidatas_foto.py <codigos.txt> catalogo/auditoria/candidatas [urls.json]` → baja candidatas, descarta chicas o repetidas, arma una hoja cada 4 productos y escribe `indice.json`. La carpeta de salida **tiene que ser** `catalogo/auditoria/candidatas`, `candidatas_web` o `candidatas_web2`: son las únicas que lee el paso 3.
2. Revisión **visual** de las hojas (mirarlas, no confiar en el nombre del archivo). Escribir `catalogo/auditoria/fotos_aprobadas.json` = `{codigo: [n.º de foto en la hoja, ...]}`.
3. `python3 scripts/fotos_aprobadas.py [aprobadas.json] [listas_salida.json]` → `catalogo/fotos_dropi/<CODIGO>/` y `listas.json`. **Sobrescribe** `catalogo/fotos_dropi/listas.json` entero: si hay listas de tandas anteriores, pasar otro archivo de salida como 2.º argumento.
4. Si quedan con 1 o 2: `python3 scripts/completar_tres.py` (acercamientos de su propia foto, nada generado). Para tandas de Excel, `scripts/tres_fotos.py` hace lo mismo con wsrv.nl.
5. Lo que no tiene ninguna foto va a la jornada de fotos en bodega: `python3 scripts/fotos_bodega_pdf.py <registro.jsonl>`.

## Fondo blanco / recorte

- `python3 scripts/fotos_blanco.py LISTA.csv [SALIDA]` — JPEG 1600×1600, fondo #fff, producto al 82 %. `LISTA.csv`: `handle,codigo,id_dropi,origen[,modelo,revision,nota]`. Modelo `u2net` por defecto, `isnet-general-use` si recorta mal.
- `python3 scripts/recortar_fotos_giro.py <origen> <destino> [isnet]` — WebP con alfa para el hero.
- rembg corre en el `python3` del sistema. Procesar imágenes con **un solo** proceso a la vez (RAM).

## Reemplazar fotos en Dropi (producto ya creado)

En `/dashboard/products/edit?id=<ID>` → pestaña «Imagen del producto» (abrirla con JS buscando por texto; los ref cambian):
1. Borrar **primero** las tarjetas viejas (`data-cy="product-form-images-row-delete-<id>"`), esperando 2,5 s entre borrados (rápidos solo borra uno).
2. Subir las nuevas de una en una al file input.
3. Guardar una vez y confirmar.

Así la primera queda como imagen principal (`main`). Si se cambia una foto sin borrar todo, el producto queda sin `main` y sale gris en el listado: bajar la 1.ª foto, subirla otra vez, borrar la original y guardar.

Para muchas fotos: un `file_upload` a un input oculto propio y pasar cada archivo al input de Dropi con `DataTransfer` + evento `change`.
