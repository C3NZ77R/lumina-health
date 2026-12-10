# Segunda pasada en Mercado Libre: abrir cada publicación y sacar su galería

Proyecto: /home/camilo/Escritorio/lumina health. Lista: `catalogo/competencia/lista_ml2.txt` (`CODIGO<TAB>nombre bodega<TAB>marca`). Salida: `catalogo/competencia/ml2.json` = `{codigo: [[url_imagen, url_publicacion], ...]}` (escríbelo cada 10 códigos). Avance: `catalogo/competencia/ml2_hechos.txt` (un código por línea al terminarlo; salta los ya hechos).
Herramientas: UNA ToolSearch "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__tabs_close_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch". `tabs_context_mcp` createIfEmpty + `tabs_create_mcp`: UNA sola pestaña para todo el trabajo (el dueño tiene poca RAM). Ciérrala con `tabs_close_mcp` al terminar o si te detienes.

Por código (hasta 2 búsquedas):
1. `navigate` a `https://listado.mercadolibre.com.co/<producto-marca-presentación>`; espera 3 s; lista tarjetas (título + href) con JS.
2. Si una tarjeta es el MISMO producto (marca, producto/línea, presentación, tono/sabor), `navigate` a su publicación; espera 3 s; saca la galería: `JSON.stringify([...new Set([...document.querySelectorAll('figure img, .ui-pdp-gallery img, img.ui-pdp-image')].map(i=>i.getAttribute('data-zoom')||i.src).filter(u=>/mlstatic/.test(u)))])` y pasa cada url a la grande (`D_NQ_NP_2X_…-F.webp`). Hasta 6 por código, incluidas fotos de otro ángulo, de la etiqueta o un póster promocional del producto (sin precios encima).
3. Si no hay coincidencia, segunda búsqueda con otras palabras (sin la presentación, o con la marca primero). Si tampoco, siguiente código.
Ante la duda, no lo tomes. No inicies sesión, no compres, no escribas mensajes, no resuelvas captchas; si ML pide login o captcha, para y repórtalo.
No uses subagentes. Devuelve solo: códigos con fotos y códigos sin nada.
