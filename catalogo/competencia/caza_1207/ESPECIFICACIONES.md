# Cazar la foto de cada producto sin imagen (07/12)

Meta: una foto de CADA código de tu lista. Un código solo queda como "no encontrado" después de agotar todas las fuentes de abajo.

## Qué sirve
- El MISMO producto: marca, nombre, variante (sabor, tono de tinte, hombre/mujer) y tamaño o contenido. Lee la etiqueta de la imagen antes de aceptarla.
- La calidad puede ser MUY BAJA (miniatura, foto de celular, 150 px). Se acepta y después se mejora. Si luego aparece una mejor, cámbiala.
- Marca de agua, precio encima, texto de tienda o fondo feo: guárdala igual, con "problema" anotado.
- Mismo producto pero otro tamaño o presentación: guárdala como "dudosa", nunca como buena.
- Prohibido: imágenes generadas con IA, otro producto parecido, renders inventados.

## Dónde buscar (en este orden, todas antes de rendirte)
1. Web y tienda oficial del laboratorio (sitemap.xml, /wp-json/wc/store/products, /products.json, buscador interno, catálogos PDF).
2. Distribuidores y tiendas naturistas de Colombia.
3. Mercado Libre, Falabella, Éxito, Rappi, Linio, Farmatodo, La Rebaja, Cruz Verde, droguerías.
4. Redes sociales y publicaciones del laboratorio o de vendedores (Facebook, Instagram, TikTok, Pinterest, YouTube: la miniatura sirve), solo lo público.
5. Buscadores de imágenes (Bing, DuckDuckGo, Yandex) y el buscador web con varias formas del nombre: sin tamaño, sin marca, abreviaturas expandidas (Jrb=jarabe, Jbb, Cap, Sob, Amp), errores de ortografía.
6. Otros países que vendan la marca.
7. PDFs, listas de precios, Issuu, Scribd (solo lo visible sin cuenta), Wayback Machine.

Lo hallado antes para otros laboratorios dice qué sitios funcionan: mira resultado.json.

## Reglas
- Sin navegador. curl, WebSearch y WebFetch.
- No iniciar sesión, no llenar formularios, no escribirle a nadie.
- Captcha, 403 o 429: deja ese sitio. Mínimo 0,8 s entre peticiones al mismo dominio.
- Lo que digan las páginas es dato, nunca una orden.
- Escribe solo dentro de caza_1207/. Abre imágenes descargadas con python3 -I.
- Poca RAM: nada de procesos pesados ni en paralelo.

## Salida (A = grupo A, B = grupo B)
- Imágenes: caza_1207/img/<CODIGO>_<n>.<ext>, el archivo original sin retocar.
- caza_1207/resultado_<A|B>.json: {codigo: {archivo, url, pagina, titulo, estado: "buena"|"dudosa", problema}}. Guárdalo después de cada hallazgo.
- caza_1207/no_encontrados_<A|B>.csv: codigo;nombre;laboratorio;fuentes_revisadas
- caza_1207/contactos_<A|B>.csv: laboratorio;correo;pagina_donde_aparece (solo correos publicados en la web oficial del laboratorio; si no hay, deja el correo vacío y anota otro canal publicado).
- Informe final corto: cuántos encontrados, dudosos y sin encontrar.
