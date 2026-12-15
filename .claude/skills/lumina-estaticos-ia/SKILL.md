---
name: lumina-estaticos-ia
description: Usar cuando hay que generar estáticos, fotomontajes, pósters o logotipos con IA para Lumina Health (Google Flow / Nano Banana, Higgsfield), cuando el MCP de Flow no conecta, Flow da «No image appeared within 240s» o «Alcanzaste tu límite de uso», o las imágenes salen en 512 px.
---

# Estáticos y pósters con IA

Para marketing (WhatsApp, redes, pósters). Nunca como foto de catálogo. Siempre con la **foto real** del producto como referencia, y los textos de marca o legales se ponen después con Pillow, no dentro del prompt.

Dónde buscar la foto real, en orden: `catalogo/imagenes/<CODIGO>/`, `catalogo/fotos_dropi/<CODIGO>/`, `salida/fotos_v2/<CODIGO>_*`, `salida/fotos470/<CODIGO>_*`, `catalogo/fotos_por_id/<ID_DROPI>.jpg`. Revisar a ojo que no sea el cartel «FOTO PENDIENTE».

## Google Flow (principal, 0 créditos)

Herramienta: `~/srzGoogleFlowMCP` (Chrome propio con sesión de Google, CDP en el puerto 9333). Si el MCP `srz-google-flow-mcp` no conecta, la CLI hace lo mismo:

```bash
node ~/srzGoogleFlowMCP/src/cli.js upload FOTO.jpg --name CODIGO
node ~/srzGoogleFlowMCP/src/cli.js --prompt-file prompt.txt --aspect 3:4 --model pro --out DIR --json
node ~/srzGoogleFlowMCP/src/cli.js assets        # lo que hay en el proyecto
node ~/srzGoogleFlowMCP/src/cli.js project new   # proyecto nuevo
```

- En el prompt se referencia la foto subida como `@{CODIGO}`.
- `--model pro` = Nano Banana 3 (solo en 3:4, 1:1, 9:16, 16:9, 4:3; con 4:5, 2:3, 3:2 Flow usa 2.1). `--model 2` = Nano Banana 2.1: usarlo cuando `pro` da límite de uso.
- «No image appeared within 240s» suele ser el límite de uso: mirar la pantalla por CDP (playwright-core de `~/srzGoogleFlowMCP`).
- Con `--count 2` a veces baja un asset viejo como 2.ª imagen: **revisar cada salida a ojo**.
- Original a resolución completa: sufijo `=s0` en vez de `=s512-rw`.
- Si Flow estrena interfaz, un aviso de novedades tapa los clics (cerrar con «Comenzar»); los selectores están en `src/flow.js` (hay copias `.bak-*`).

## Scripts del proyecto

- `python3 scripts/estaticos_whatsapp.py salida/estaticos_whatsapp/productos.json [--solo BIO033] [--planos 1,5] [--modelo pro|2|lite]` — 5 planos por producto (estudio, uso, detalle, cenital, mano), en serie. **Reanudable: salta los planos que ya existen** en `salida/estaticos_whatsapp/<CODIGO>/`; para rehacer uno, mover el archivo viejo a `salida/estaticos_whatsapp/descartados/`.
- `node scripts/posters_lote.mjs <lista.json> <carpeta> [desde] [hasta]` — imagen base de cada póster (2K, ~20 s c/u), salta lo hecho, registro en `<carpeta>/lote.log`.
- `python3 scripts/posters_componer.py <lista.json> <carpeta>` — textos en Anton + Inter sobre `<carpeta>/base` → `<carpeta>/final`. Fuentes en `salida/posters_150/fuentes/`.
- Formato de `lista.json` de pósters (ejemplo completo en `salida/posters_150/lista.json`): `[{"handle", "img", "nombre", "marca", "linea", "beneficios": [3 datos de la etiqueta], "categoria_legal", "leyenda", "escena" (en inglés, para el prompt), "acento": "#ffd23f"}]`. `beneficios` y `leyenda` siguen `lumina-invima-legal`.
- Marcas/logos: `scripts/marcas_pdf_v4.py` (última ronda) arma el PDF desde `salida/marcas_2026-12-15/v4/final/`.

## Higgsfield (respaldo, cuesta créditos)

MCP `mcp higsfield`. `media_upload` (hasta 20; leer la respuesta del archivo con python, viene en orden) → `curl -X PUT` a cada `upload_url` → `media_confirm` → `generate_image_batch` con `model: gpt_image_2_6`, `medias: [{role: image_references, value: <media_id>}]`. Máximo 8 trabajos a la vez.

## Revisar antes de entregar

- La letra pequeña de la etiqueta (gramos, sabor) sale cambiada a veces: zoom a cada etiqueta; si está mal, regenerar el plano (pasar los textos en el prompt no lo arregla).
- Una sola toma por producto cuando el dueño pide «el mejor modelo».

## Límites del equipo

Flow, Brave y la app de Claude juntos llenan los 5,7 GB: generar de a un producto, en serie, y cerrar pestañas que no se usen.
