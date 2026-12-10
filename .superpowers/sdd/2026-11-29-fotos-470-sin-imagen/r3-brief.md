# Tercera ronda: fotos reales del mismo producto en tiendas que aún no revisamos (SIN navegador)

Proyecto: /home/camilo/Escritorio/lumina health. Tu lista: `catalogo/competencia/lista_r3_X.txt` (`CODIGO<TAB>nombre bodega<TAB>marca`). Salida: `catalogo/competencia/r3_X.json` = `{codigo: [[url_imagen, url_pagina], ...]}`; escríbela cada 10 códigos. Avance: `catalogo/competencia/r3_X_hechos.txt` (un código por línea; salta los hechos).
Herramientas: WebSearch (modo standard) y WebFetch, más `curl -s -m 20 -A 'Mozilla/5.0'` para JSON de tiendas. NO uses el navegador (Claude en Chrome) ni abras pestañas: el PC del dueño tiene poca RAM.

Ya se revisaron (no repitas): Locatel, La Rebaja, Falabella, Farmatodo, Cafam, Carulla, lissia.com.co, funat.co, naturistaacosta, vidanut, biobazar, molinatural, armonianaturaldietshop, muscletech.com.co, Droguería San Jorge, Mercado Libre.
Prueba ahora: Cruz Verde, Droguerías Pasteur, Olímpica, Colsubsidio, Droguería Alemana, Drogas La Economía, Éxito (si deja), Rappi (catálogo web), tiendas naturistas en línea (Shopify/WooCommerce) que aparezcan al buscar, páginas oficiales y distribuidores de cada marca, Linio, Amazon.
Por código: 1–2 búsquedas («<producto> <marca> <presentación>», «<producto> <marca> naturista»). Abre la página del producto y saca la URL DIRECTA de sus imágenes (jpg/png/webp, idealmente ≥ 500 px). En tiendas Shopify prueba `<base>/products/<handle>.json`; en WooCommerce `<base>/wp-json/wc/store/v1/products?search=<palabra>`. 0,8 s o más entre peticiones a una misma tienda; ante 403/429 deja esa tienda.
Mismo producto exacto: marca, producto/línea, presentación (ml, g, cápsulas), tono/sabor. Ante la duda, no lo tomes. Nada generado con IA. No resuelvas captchas. No uses subagentes. No toques otros archivos.
Cubre TODA tu lista. Devuelve solo: códigos con al menos una foto y códigos sin nada.
