# Fuente C: fotos de la competencia con el navegador (Mercado Libre y páginas que bloquean)

Proyecto: /home/camilo/Escritorio/lumina health. Tu lista: `catalogo/competencia/lista_pant_X.txt` = `CODIGO<TAB>nombre bodega<TAB>marca<TAB>[páginas ya conocidas separadas por espacio]`.

Herramientas: UNA llamada ToolSearch "select:mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find". Crea TU PROPIA pestaña con `tabs_create_mcp` y usa solo esa (otros agentes usan otras; hay una con Dropi abierta: no la toques).

Por código (hasta 2 búsquedas):
1. Si trae páginas conocidas, ábrelas primero. Si no, `navigate` a `https://listado.mercadolibre.com.co/<producto marca presentación con guiones>`; espera 3 s; con `javascript_tool` lista las tarjetas: `JSON.stringify([...document.querySelectorAll('li.ui-search-layout__item, .poly-card')].slice(0,12).map(e=>({t:(e.querySelector('h2,h3,a.poly-component__title')||{}).textContent?.trim(), href:(e.querySelector('a')||{}).href?.split('#')[0]})))`.
2. Elige SOLO publicaciones del mismo producto: marca, producto/línea, presentación (ml, g, cápsulas, sobres), tono/sabor. Ante la duda, ninguna. Abre hasta 2 publicaciones que sirvan.
3. En la publicación, saca las fotos de la galería: `JSON.stringify([...new Set([...document.querySelectorAll('figure img, .ui-pdp-gallery img, img.ui-pdp-image')].map(i=>i.getAttribute('data-zoom')||i.src).filter(u=>/mlstatic/.test(u)))])`. Convierte cada url a la grande: reemplaza el prefijo `D_Q_NP_`/`D_NQ_NP_` por `D_NQ_NP_2X_` y el final `-?.webp`/`-?.jpg` por `-F.webp`. Guarda hasta 6 por código, incluido un póster promocional del producto si la publicación lo trae (sin precios encima).
4. Páginas que no dejan sacar la url (Cafam, Instagram, Facebook): agranda la foto y usa `computer` → `zoom` sobre la región de la foto con `save_to_disk: true`; copia el archivo guardado a `catalogo/competencia/pantallazos/<CODIGO>_<n>.png` con Bash y regístralo como `file:///home/camilo/Escritorio/lumina%20health/catalogo/competencia/pantallazos/<CODIGO>_<n>.png`. Solo la foto del producto, sin botones ni precio.
Si sale login, captcha o bloqueo: salta ese sitio. No resuelvas captchas. No compres, no escribas mensajes, no inicies sesión.

Salida: `catalogo/competencia/pant_X.json` = `{codigo: [[url_o_file, url_pagina], ...]}`. Escríbelo cada 10 códigos (Bash/python). Cubre TODA la lista. No uses subagentes. No toques otros archivos.
Devuelve solo: códigos con al menos una foto y códigos sin nada.
