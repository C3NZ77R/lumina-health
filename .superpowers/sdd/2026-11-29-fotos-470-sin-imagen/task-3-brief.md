# Fuente A: fotos del mismo producto publicadas por otros proveedores en Dropi

Proyecto: /home/camilo/Escritorio/lumina health. Herramienta: conector de Dropi `mcp__259547cc-65af-48a9-8f15-9863b1c26be2__list_products` (cárgala con ToolSearch "select:mcp__259547cc-65af-48a9-8f15-9863b1c26be2__list_products"). Solo lectura.

Tu lista: `catalogo/competencia/lista_dropi_X.txt` (`CODIGO<TAB>nombre de la bodega<TAB>marca`).
Por cada código, hasta 2 llamadas `list_products(search=<texto>, page_size=50)` SIN `supplier_id`:
1. Una palabra o frase distintiva del producto (p. ej. «Biotina», «Cloruro de magnesio», «Alcachofa»). El buscador busca el texto literal dentro del nombre.
2. Si no aparece, la marca (p. ej. «Lissia», «Jaquin», «Freshly»).
Descarta los resultados con `supplier_id: 1037502` (somos nosotros). Un resultado sirve SOLO si es el mismo producto: misma marca (o la marca aparece en el nombre), mismo producto/línea y misma presentación (ml, g, cápsulas, tono, sabor). Ante la duda, no lo tomes. De cada resultado que sirve guarda todas las urls de `gallery` (urlS3).

Salida: `catalogo/competencia/dropi_X.json` = `{codigo: [[url_imagen, "dropi:<id>:<nombre del producto>"], ...]}` (solo códigos con algo). Escríbelo cada 15 códigos para no perder avance. Cubre TODA tu lista; no pares por una muestra. No copies listados en tu respuesta. No uses subagentes. No toques otros archivos.
Devuelve solo: códigos con al menos una url y códigos sin nada.
