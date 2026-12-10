# Subir las 3 fotos nuevas y dejar principal (Tarea 8)

Lista: `salida/fotos_v2/trabajo_X.json` = `[{codigo, id, archivos: [ruta1, ruta2, ruta3]}]` (1 = producto en fondo blanco, 2 = fotomontaje, 3 = póster). Registro: `salida/fotos_v2/hechos.txt` (`CODIGO<TAB>ID<TAB>ok|error: motivo`); salta los ok.
Herramientas: UNA llamada ToolSearch "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__file_upload,mcp__259547cc-65af-48a9-8f15-9863b1c26be2__list_products". `tabs_context_mcp` con createIfEmpty, luego `tabs_create_mcp`: usa SOLO tu pestaña y ciérrala con `tabs_close_mcp` al terminar (o si la dejas de usar). El dueño tiene poca RAM: NUNCA abras más de una pestaña; carga también `mcp__claude-in-chrome__tabs_close_mcp`.

Por producto (dos pasadas en la misma visita, probado el 28–29/11):
A. Cambiar fotos
 1. `navigate` a `https://app.dropi.co/dashboard/products/edit?id=<id>`; espera 7 s. Pestaña de imágenes por JS: `[...document.querySelectorAll('a,li,div,span')].filter(e=>e.children.length===0 && e.textContent.trim()==='Imagen del producto').forEach(e=>e.click())`; espera 2 s.
 2. Anota los ids de TODAS las tarjetas que hay antes de subir (normalmente las 3 de «FOTO PENDIENTE»; puede haber restos de una subida vieja o cortada). Todas esas se borran en el paso 4; solo quedan las 3 nuevas.
 3. `find` "image file input" → `file_upload` con UNA ruta por llamada: archivos[0], [1], [2].
 4. Borra TODAS las tarjetas anotadas en el paso 2, UNA a la vez con 2,5 s entre cada una: `document.querySelector('[data-cy="product-form-images-row-delete-<idTarjeta>"]').click()` (ids de las tarjetas viejas del paso 2).
 5. Comprueba que quedan exactamente 3 imágenes y todas `data:`. Si no, NO guardes: anota error.
 6. «Guardar» y confirma el diálogo con el último botón «Guardar» de la página (JS); espera 6 s.
B. Fijar principal (si no, sale sin miniatura)
 7. Vuelve a abrir la edición del mismo id y la pestaña de imágenes. Toma la primera tarjeta (id + src cloudfront), bájala con Bash: `curl -s -o "/home/camilo/Escritorio/lumina health/salida/fotos_v2/principal/<CODIGO>.<ext>" "<src>"`.
 8. `file_upload` de ese archivo; espera 2 s; borra la tarjeta original (data-cy delete con su id); espera 2,5 s; comprueba que quedan 3; Guardar + confirmar.
 9. Cada 5 productos: `list_products(supplier_id=1037502, search=<palabra del nombre>)` debe traer `gallery[1]` (no vacío). Si no, para y repórtalo.
Solo imágenes: prohibido tocar nombre, precio, stock, descripción, privacidad; archivar. Si sale el login, para y avisa. No uses subagentes.
Al final devuelve solo cuántos ok y error (con códigos).

## CORRECCIONES 30/11 (mandan sobre lo de arriba; probado en 12 productos)
- Dropi exige mínimo 3 imágenes al guardar.
- Pasada A: sube foto 2, foto 3 y otra vez foto 3 (3 s entre subidas; con 2 s se pierden), borra TODAS las tarjetas viejas (2,5 s entre cada una), guarda.
- Pasada B: reabre, sube foto 1, borra UNA de las dos copias de la foto 3 (la foto 2 se distingue porque es más pequeña), guarda. Lo último subido queda primero y es la principal → foto 1 primero.
- La referencia del file input cambia por producto: haz `find` "image file input" en cada uno.
- Si un guardado se queda en «Actualizando registro» más de 1 min, recarga y comprueba; tras 2 intentos, anota error y sigue.
