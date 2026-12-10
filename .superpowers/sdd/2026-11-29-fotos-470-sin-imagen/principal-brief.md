# Fijar la imagen principal en Dropi (productos con fotos pero sin miniatura)

Por qué: cada foto de Dropi tiene `main`. Cuando las fotos se cambian en la página de edición, ninguna queda `main` y el listado/catálogo muestra miniatura gris. Probado el 29/11 en EDV004 y EDV016: volver a subir la primera foto, borrar la original y guardar deja una principal.

Lista: `salida/auditoria_imagenes/principal_X.json` = `[[sku, id], ...]`. Registro: añade `SKU<TAB>ID<TAB>ok|error: motivo` a `salida/auditoria_imagenes/principal_hechos.txt` tras cada uno; salta los que ya estén ok.
Herramientas: UNA llamada ToolSearch "select:mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__file_upload,mcp__259547cc-65af-48a9-8f15-9863b1c26be2__list_products". Crea TU PROPIA pestaña (`tabs_create_mcp`) y usa solo esa.

Por producto:
1. `navigate` a `https://app.dropi.co/dashboard/products/edit?id=<id>`; espera 7 s. Abre la pestaña de imágenes con JS: `[...document.querySelectorAll('a,li,div,span')].filter(e=>e.children.length===0 && e.textContent.trim()==='Imagen del producto').forEach(e=>e.click())`; espera 2 s.
2. JS: lista las tarjetas `[...document.querySelectorAll('[data-cy^=product-form-images-row-]')].filter(e=>!/delete/.test(e.getAttribute('data-cy'))).map(c=>[c.getAttribute('data-cy').split('-').pop(), c.querySelector('img').src])`. Si alguna es la imagen gris «FOTO PENDIENTE» (archivo `img_..._N.png`) o hay menos de 1 tarjeta: anota error y sigue (esos van por otro camino).
3. Baja la PRIMERA tarjeta con Bash: `curl -s -o "/home/camilo/Escritorio/lumina health/salida/auditoria_imagenes/principal/<SKU>_p.<ext>" "<src>"` (ext = la del src).
4. `find` "image file input" → `file_upload` de ese archivo. Espera 2 s.
5. JS: borra la tarjeta original: `document.querySelector('[data-cy="product-form-images-row-delete-<idTarjeta>"]').click()`; espera 2,5 s. Comprueba que quedan tantas imágenes como había al inicio (una `data:` nueva + las demás). Si no, NO guardes: anota error.
6. JS: clic en «Guardar»; espera 2 s; clic en el último botón «Guardar» de la página (confirma «¿Todo listo?»); espera 6 s.
7. Cada 10 productos, comprueba uno con `list_products(supplier_id=1037502, search=<palabra del nombre>)`: debe traer `gallery[1]` con un jpg/png. Si no, para y repórtalo.
Prohibido tocar nombre, precio, stock, descripción o privacidad; archivar; borrar más de una foto. Si sale el login, para y avisa. No uses subagentes.
Al final devuelve solo cuántos ok y cuántos error (con SKU).
