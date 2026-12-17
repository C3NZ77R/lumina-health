# SEO de producto, Zenda — 16/12/2026

Generado con `python3 scripts/seo_productos.py <sitemap_productos.xml>`. Nada se subió a la tienda.

## Diagnóstico (959 productos publicados, según el sitemap de hoy)

| Punto | Cifra |
|---|---|
| Con título SEO propio | 959 |
| Título SEO termina en «\| Lumina Health» (la tienda se llama Zenda) | 857 |
| Título SEO cortado a media palabra («\| Lumina Hea», «\| L»…) | 102 |
| Títulos SEO repetidos / descripciones repetidas | 4 / 4 (dos pares de productos con el mismo nombre) |
| Descripción SEO de menos de 120 caracteres | 935 (casi todas: «Nombre. Pago contra entrega y envío gratis…») |
| Nombres de vitrina de más de 60 caracteres | 38 |
| Nombres en mayúsculas sostenidas o con código de bodega | 0 |

## Lo generado

- 889 productos listos en `seo_productos_import.csv` (Handle, Title, SEO Title, SEO Description).
- Título: nombre de vitrina + « | Comprar en Colombia» (333), « | Precio Colombia» (138), « | Colombia» (246) o sin sufijo (172), según quepa en 60.
- Descripción: 8 redacciones que rotan, todas entre 120 y 155, con nombre, categoría, pago contra entrega y envío gratis.
- 38 retenidos por ley fuera (`retenidos_excluidos.txt`).
- 32 con duda fuera de la importación (columna `duda` de `seo_revision.csv`): 27 con nombre que no cabe en 60 sin perder la presentación, 3 cuyo nombre trae palabra prohibida (Tratamiento Keratina, dos «Ansiedad» de Mineralin), 2 posibles duplicados (jabón de coco FRE113/FRE192, hierba de San Juan MRL050/MRL057). Además quedan marcados 14 de tipo medicamento y 6 con INVIMA «sin» (casi todos ya son retenidos).
- Asserts: pasan los 7 (únicos, largos, palabras prohibidas, sin retenidos, handles existentes).

## Cómo subirlo

Productos → Import → `seo_productos_import.csv` con «Overwrite». Solo trae Handle, Title y los dos campos SEO; el Title es el mismo que ya está publicado.

## 20 URLs para pedir indexación a mano (selección de Juan, en su orden)

Sin datos de volumen de búsqueda: el orden es el de la lista de Juan, no el de la demanda.

1. /products/chancapiedra-fitocol-x60-capsulas-fit021
2. /products/agresividad-x20ml-spray-jaquin-jqn002
3. /products/vit-e-400-selenio-h-america-x-60-sof-hty100
4. /products/bisgly-magnesio-polvo-300-g-jaquin-jqn101
5. /products/rescate-mineralin-x-60-capsulas-mrl062
6. /products/psyllium-papaya-linaza-3q-1000-ml-3qs041
7. /products/smb-magnesio-nad-glutation-150g-jaquin-jqn097
8. /products/esencia-floral-rescate-funat-25-ml-fun060
9. /products/max-for-men-h-america-x-60-tab-hty052
10. /products/fosforo-omega-3-3q-liq-1000-ml-3qs034
11. /products/esencia-floral-echinacea-funat-25-ml-fun078
12. /products/aceite-almendras-y-semillas-uva-115-ml-lis001
13. /products/fucus-mineralin-gotas-30-ml-mrl032
14. /products/disnehome-spray-30-ml-jaquin-jqn019
15. /products/crema-collagen-elastin-n-systems-8-oz-sis020
16. /products/valeriana-gotas-funat-x-60-ml-fun038
17. /products/ansias-gotas-x20ml-botanitas-bot021
18. /products/gomitas-probioticos-funat-x45-fun053
19. /products/shark-cartilage-h-america-x-100-cap-hty080
20. /products/kamadeva-h-america-x-30-cap-hty050

De los 32 de Juan: 31 publicados, 29 importables. Fuera: Creatina 3000 mg (no está publicada), Face Lift y Radiant Skin x30 (nombre largo). Ojo con la 16: la skill legal dice que Valeriana Funat es medicamento aunque el maestro INVIMA no la marca así.

## Lo que frena y no se arregla con texto (por impacto)

1. **Dominio propio.** Un `.myshopify.com` casi no posiciona frente a tiendas con marca. Falta: que el dueño compre el dominio.
2. **Texto de ficha.** 289 de 959 fichas tienen menos de 300 caracteres de texto (según el CSV v2). Google no pone primero una página casi vacía. Falta: foto de etiqueta por producto para escribir composición y modo de uso sin inventar.
3. **INVIMA verificado.** 632 publicados siguen `sin_verificar`: no se puede escribir de ellos más que el nombre. Falta: leer el registro en el frasco.
4. **Reseñas.** Cero reseñas, cero estrellas en el resultado. Falta: app de reseñas y pedirlas tras cada entrega.
5. **Enlaces entrantes.** Nadie enlaza la tienda. Falta: redes definidas (Instagram, TikTok, Facebook) con el enlace, perfil de Google Business.
6. **Velocidad.** Sin medir en esta pasada.

## No comprobado

- Las 20 fichas en vivo: la tienda respondió 403 («Verifying your connection») a curl, así que el diagnóstico sale del CSV `productos_shopify_v2.csv`. Solo una ficha (BIO017) se había comparado antes y coincidía con ese CSV.
- Que Shopify acepte el CSV de 4 columnas tal cual: no se importó.
- Demanda real de búsqueda por producto.
