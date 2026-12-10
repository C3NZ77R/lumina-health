# Buscar fotos reales en la web para productos sin candidatas (Tarea 6, paso 5)

Proyecto: /home/camilo/Escritorio/lumina health. Tu lista: `catalogo/listas_nuevas/web_X.txt` (`CODIGO<TAB>nombre de la bodega`). Marcas: LIS = Lissia (cosmética capilar), HRB = Herbeats / Natural's Herbeat's / N.H (naturistas: jarabes, polvos), LED = Ledmar (y Arawak, Sundark), EDV = Edervit, PRO = proteínas (Bi Pro, Mega Plex, Nitro Tech, 1UP…).

Por cada código: hasta 2 búsquedas web (WebSearch modo standard; p. ej. «<marca> <producto> <presentación>» y «<producto> <presentación> droguería»). Abre (WebFetch) las páginas de producto prometedoras y toma la URL DIRECTA de las imágenes del producto (jpg/png/webp, idealmente ≥ 600 px) que sean del MISMO producto, marca, presentación y tono/sabor. Hasta 6 imágenes por código. Prefiere tiendas oficiales y droguerías grandes; Mercado Libre solo si no hay otra. Nunca imágenes generadas o redibujadas, ni logos/banners.
No resuelvas captchas ni uses buscadores con scripts. Si una página da 403/429, déjala.

Salida: `catalogo/listas_nuevas/web_urls_X.json` = `{codigo: [[url_imagen, url_pagina], ...]}` (solo los códigos con algo encontrado). Escribe el archivo cada 10 códigos para no perder avance. No toques otros archivos. No uses subagentes.
Devuelve solo: cuántos códigos con al menos una imagen y cuántos sin nada.
