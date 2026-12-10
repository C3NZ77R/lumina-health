# Texto para el póster de cada producto

Proyecto: /home/camilo/Escritorio/lumina health. Tu lote: `catalogo/competencia/poster/lote_X.json` (`codigo, bodega, laboratorio, invima, registro, paginas, ficha`).
Por código: lee la ficha si existe (`catalogo/fichas/<CODIGO>.json`, campo `descripcion`) y las `paginas` (WebFetch) de donde salió la foto. Si no alcanza, 1 búsqueda web del producto exacto.
Escribe `catalogo/competencia/poster/<CODIGO>.json`:
{"codigo", "titulo": nombre comercial del envase (≤ 32 caracteres), "subtitulo": presentación (ej. «Frasco x 60 cápsulas», «425 ml»), "puntos": [3 o 4 frases de ≤ 45 caracteres], "fuente": [urls], "estado": "ok" | "sin_fuente"}
Reglas de los puntos (es un póster de venta; riesgo legal si promete salud):
- Solo características que diga la etiqueta o la fuente: ingredientes principales, presentación, forma de uso, sabor/tono, «sin sal», «vegano», etc. En cosméticos, efectos cosméticos que diga el fabricante (limpia, hidrata, da brillo, suaviza).
- PROHIBIDO: cura, trata, tratamiento (como beneficio), previene, elimina, combate, alivia, mejora (de salud), fortalece (huesos/defensas), crece, anticaída, adelgaza, quema grasa, baja de peso, desintoxica, 100 %, garantizado, milagro, sin efectos secundarios, nombres de enfermedades u órganos, y números de registro (salvo `registro` si viene).
- Sin fuente confiable del producto exacto: `estado = sin_fuente` y puntos solo con datos del nombre de bodega (marca, presentación). Nada inventado.
Solo escribes esos JSON. No uses subagentes. No abras el navegador.
Devuelve solo cuántos ok y sin_fuente.
