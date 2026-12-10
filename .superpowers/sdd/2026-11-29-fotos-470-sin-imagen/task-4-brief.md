# Fuente B: fotos del mismo producto en tiendas y web (competencia)

Proyecto: /home/camilo/Escritorio/lumina health. Reglas base: lee `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/web-fotos-brief.md`. CAMBIOS que mandan sobre ese texto:
- Tu lista: `catalogo/competencia/lista_dropi_X.txt` (`CODIGO<TAB>nombre bodega<TAB>marca`). Marcas posibles también: Natural Freshly, Jaquin, Botanitas, 3Q, Funat, Mineralin, NT Labs, Natural Medy, Natural System(s), Fitocol, Healthy America, Naturfar, Biopronat, Lissia, Herbeats/N.H, Ledmar/Arawak/Sundark, Edervit, proteínas.
- **Cobertura completa:** cada código de tu lista lleva al menos 1 búsqueda y hasta 3 (p. ej. «<producto> <marca> <presentación>», «<producto> <presentación> droguería naturista», «<marca> <producto> precio»). No pares por una muestra aunque las primeras no den nada.
- Fuentes válidas: tiendas de la marca, droguerías y naturistas en línea, Falabella, Farmatodo, Locatel, Cruz Verde, La Rebaja, tiendas Shopify/Woo, distribuidores. Busca 3 tipos por código: **frente** (envase de frente, fondo blanco), **ángulo** (otro lado, reverso, etiqueta, tabla) y **póster** (pieza promocional real del producto). Guarda la URL DIRECTA de la imagen (abre la página con WebFetch y saca el `src` de las imágenes del producto).
- Si la página da 403/429, no tiene URL de imagen utilizable (sin extensión o protegida), o es Mercado Libre / Instagram / Facebook: no insistas; anota la página en `catalogo/competencia/pantallazo_X.json` = `{codigo: [url_pagina, ...]}` para que otro agente tome pantallazo.
- Salida: `catalogo/competencia/web_X.json` = `{codigo: [[url_imagen, url_pagina], ...]}` (hasta 8 por código). Escribe ambos archivos cada 10 códigos.
- Mismo producto exacto (marca, producto, línea, presentación, tono/sabor). Nada generado con IA. No resuelvas captchas. No uses subagentes. No toques otros archivos.
Devuelve solo: códigos con al menos una imagen, códigos con página para pantallazo, códigos sin nada.
