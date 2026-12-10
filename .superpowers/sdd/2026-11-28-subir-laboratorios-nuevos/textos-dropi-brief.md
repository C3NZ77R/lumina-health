# Poner nombre y descripción de la ficha en Dropi (Claude en Chrome)

Tu lista: `salida/nuevos/textos_X.json` = `[{codigo, id, nombre_actual, nombre, descripcion}]`. Registro: añade `CODIGO<TAB>ID<TAB>ok|error: motivo` a `salida/nuevos/textos_hechos.txt` tras cada producto. Salta los que ya estén ok ahí.

Herramientas: UNA llamada `ToolSearch` "select:mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__computer". Crea TU PROPIA pestaña con `tabs_create_mcp` y usa SOLO esa (otros agentes trabajan en otras pestañas del mismo grupo; no toques las suyas). La sesión de Dropi ya está abierta.

Por producto, en UN `browser_batch` (probado):
1. `navigate` a `https://app.dropi.co/dashboard/products/edit?id=<id>`; `computer wait` 5 s.
2. `javascript_tool` con este código (pon los valores con JSON.stringify en Python o con cuidado de comillas; usa `json.dumps` para armar el literal):
```
window._poner = async (actual, nombre, texto) => {
  const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const inp = [...document.querySelectorAll('input')].find(i => i.value === actual);
  if (!inp) return {error: 'no encuentro el nombre actual'};
  const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
  inp.focus(); set.call(inp, nombre); inp.dispatchEvent(new Event('input', {bubbles: true})); inp.dispatchEvent(new Event('change', {bubbles: true})); inp.blur();
  const ed = document.querySelector('.ProseMirror'); ed.focus();
  const r = document.createRange(); r.selectNodeContents(ed); const s = getSelection(); s.removeAllRanges(); s.addRange(r);
  document.execCommand('insertHTML', false, texto.split('\n').filter(Boolean).map(l => '<p>' + esc(l) + '</p>').join(''));
  await new Promise(r => setTimeout(r, 400)); ed.blur();
  return {nombre: inp.value === nombre, texto: ed.innerText.replace(/\s+/g,' ').trim() === texto.replace(/\s+/g,' ').trim()};
};
JSON.stringify(await window._poner(<nombre_actual>, <nombre>, <descripcion>))
```
   Si no devuelve `{"nombre":true,"texto":true}`, NO guardes: anota error y sigue.
3. `javascript_tool`: `[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Guardar').click()`; wait 2 s; `javascript_tool`: `const b=[...document.querySelectorAll('button')].filter(b=>b.textContent.trim()==='Guardar'); b[b.length-1].click()` (confirma el diálogo «¿Todo listo?»); wait 5 s.
4. Comprobación cada 10 productos: vuelve a abrir el último y confirma que el nombre nuevo está en la página.

Prohibido cambiar precio, stock, fotos, privacidad u otro campo; archivar o borrar. No uses subagentes. Si aparece la página de login, para y repórtalo.
Al final devuelve solo cuántos ok y cuántos error (con códigos).

IMPORTANTE (choque con el agente de fotos): otro agente está cambiando fotos en la misma página de edición. Si guardas un producto mientras él lo edita, uno pisa al otro. Por eso: si un código tuyo está en `salida/nuevos/fotos/trabajo.json` y NO aparece como ok en `salida/nuevos/fotos/hechos.txt`, déjalo para el final; antes de hacerlo vuelve a leer hechos.txt, y si sigue sin estar ok, espera (comprueba cada ~60 s, hasta 15 min) y si no, anótalo como error «pendiente de fotos». Al abrir cualquier producto que SÍ esté en hechos.txt, la página ya trae las fotos nuevas: no las toques.

REANUDACIÓN (tras caída de sesión): algunos productos pueden haber quedado guardados sin anotarse. Antes de editar uno, si el campo de nombre YA tiene el `nombre` nuevo y la descripción ya coincide con la ficha, anótalo ok sin volver a guardar. La página tarda: espera hasta 10 s a que aparezca el input con el nombre (reintenta la búsqueda cada segundo). Usa `browser_batch` de a 1–2 productos (más da timeout). Confirma el diálogo «¿Todo listo?» por JS (último botón «Guardar»), no por coordenadas.
