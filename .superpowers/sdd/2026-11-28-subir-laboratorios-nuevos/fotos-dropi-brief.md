# Cambiar «FOTO PENDIENTE» por fotos reales en Dropi (Claude en Chrome)

Lista: `salida/nuevos/fotos/trabajo.json` = `[{codigo, id, archivos: [ruta1, ruta2, ruta3]}]` (78). Registro: añade una línea por producto a `salida/nuevos/fotos/hechos.txt`: `CODIGO<TAB>ID<TAB>ok|error: motivo`. Si un código ya está en hechos.txt como ok, sáltalo (permite reanudar).

Herramientas: carga en UNA llamada `ToolSearch` "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__find,mcp__claude-in-chrome__browser_batch". Llama `tabs_context_mcp` con createIfEmpty true y usa tu pestaña. La sesión de Dropi ya está abierta.

Por cada producto (procedimiento probado):
1. `navigate` a `https://app.dropi.co/dashboard/products/edit?id=<ID>`; espera 5 s. Comprueba con JS que el campo de nombre/SKU de la página corresponde al código (el SKU aparece en un textbox; si no coincide, error y sigue con el próximo).
2. Clic en la pestaña «Imagen del producto» (usa `find` "Imagen del producto tab" y clic por ref). Espera 2 s.
3. `find` "image file input" → ref del file-input (hidden). `file_upload` con UNA ruta por llamada: archivos[0], luego [1], luego [2] (mismo ref).
4. Define y llama 3 veces (con 1 s entre llamadas) esta función JS que borra una foto vieja (las nuevas son `data:`):
   `window._borrarVieja = () => { const p=[...document.querySelectorAll('[role=tabpanel]')].find(e=>/Imágenes del producto/.test(e.textContent)); const i=[...p.querySelectorAll('img')].find(i=>!i.src.startsWith('data:')); if(!i) return 'ninguna'; let c=i; while(c && !c.querySelector('button')) c=c.parentElement; c.querySelector('button').click(); return 'click'; }; window._borrarVieja()`
5. Comprueba con JS que en el panel quedan exactamente 3 imágenes y todas `data:`. Si no, NO guardes: anota error y sigue.
6. Clic en el botón «Guardar» de arriba (find "Guardar button"). Aparece «¿Todo listo?»: clic en el botón naranja «Guardar» del diálogo (find "Guardar button in dialog"). Espera 5 s; debe volver al listado de productos.
7. Anota ok en hechos.txt.

Prohibido: cambiar nombre, precio, stock, descripción, privacidad o cualquier otro campo; archivar o borrar productos; tocar productos que no estén en la lista. No uses subagentes. Usa `browser_batch` para encadenar pasos y ahorrar viajes. Si la sesión de Dropi se cae (página de login), para y repórtalo.
Al final devuelve: cuántos ok, cuántos error (con códigos).
