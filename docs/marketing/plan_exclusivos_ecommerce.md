# Exclusivos del ecommerce y catálogo para dropshippers

Empezó el 14 dic 2026 con los audios de Ossa en el grupo y se cerró el 15 dic. No hubo reunión: todo se hizo en esta sesión.

## La idea

Antes de soltar el catálogo por nicho a los dropshippers, sacamos los productos con más potencial y los dejamos solo para nuestra tienda Shopify. El resto va a la red.

Por qué: si un dropshipper vende el producto, nos quedan unos 3.000 por venta. Si lo vendemos nosotros en Shopify, nos quedan unos 33.000 brutos (precio de tienda menos costo, antes de pauta y devoluciones). En los 70 exclusivos el promedio es de 35.400.

## Lo que quedó hecho

1. **ZIP viejo frenado.** El catálogo del 14 dic y la primera versión para la red, que tenía 23 exclusivos sacados sin internet, están en `salida/NO_ENVIAR_catalogo_2026-12-14/`. No se mandan.
2. **Investigación web de los 1.355 productos, uno por uno.** Se hizo en 7 rondas con 9 agentes, y cada producto tuvo su propia búsqueda con su nombre: precios en Farmatodo, Falabella, Éxito, Mercado Libre, Rappi y Addi; tiendas y landings; señales de pauta; TikTok; demanda. Las reglas están en `salida/investigacion_web_2026-12-14/INSTRUCCIONES.md`. Cada lote quedó en su `resultado_N.csv`, y todo junto con margen, INVIMA y foto en `consolidado.csv`.
   Resultado: 70 EXCLUSIVO, 192 DUDA y 1.093 RED.
   Regla para EXCLUSIVO: precio de tienda menor o igual a 1,5 veces el mínimo del mercado, demanda alta o media, y que se pueda pautar en Meta.
3. **Lista final: 70 exclusivos** en `shopify/exclusivos.csv`, con precio frente al mercado, demanda, cuántas URLs se encontraron y su confianza. Hay 47 de confianza alta (3 tiendas o más y precio visto) y 23 de confianza media. La primera lista de 23, la que se armó sin internet, quedó guardada en `shopify/exclusivos_v1_sin_web.csv`.
4. **Catálogo nuevo para la red** sin los 70: `salida/catalogo_red_2026-12-14/` (65 hojas, 1.064 con foto y 221 sin foto, 1.285 en total) y los ZIP `salida/Catalogo_Lumina_RED_2026-12-14.zip`, `_parte1.zip` y `_parte2.zip`. `scripts/collage_nichos.py` siempre salta los IDs de `shopify/exclusivos.csv`.

## Los 70 exclusivos

Healthy America y Natural Systems son la mitad de la lista. Son las marcas que de verdad están en las grandes cadenas con un precio parecido al nuestro.

| Tema | Productos |
|---|---|
| Magnesio | Citrato Magnesio Limón Funat, Citrato Magnesio 3Q 1 L, Magnesium 400 N.Systems, Super Magnesium 400 H.America |
| Colágeno y piel | Colágeno Marino 3Q 1 kg, Colágeno Líquido 3Q 1 L, Colagmin Funat, Colágeno Pept 1500 H.America, Collagen Biotin H.America, Collagen Plus Vit C MNS, Collagen Vit C N.Systems, Vit E 1000 Selenio H.America x100 y x50, Vit E 400 Selenio H.America, Vit E Selenio Biopronat |
| Gym y proteína | Bi Pro Caja x18, Bi Pro Classic Piña Colada y Vainilla 3 lb, Bi Pro Mass Vainilla 3 lb, Bioprofit Whey Isolate, Crea Stack 600 g, Mega Plex Creatin 2 lb y 10 lb, Creatina NT Labs 300 g |
| Articulaciones | Glucosamina+Condroitina N.Systems x30 y Freshly x15, Wellflex x120 H.America |
| Energía y cerebro | Brainy, Neuro Serine Elite, Energyton x100 y x60, Ginkgo Biloba 60 mg MNS, Ginseng+Ginkgo N.Systems, Korean Ginseng 820, Gotu Kola, Maca+C N.Systems, MacaSource Funat |
| Digestión e hígado | Bwell Probiotics, Enterophylus x30 y x60, Enzymax, Milk Thistle, Sylbin+ |
| Corazón y antioxidantes | CoQ10 200 N.Systems y H.America, Triple Omega 369 x120 y x60, Red Krill, Resveratrol Complex, NAD+ Resveratrol NT Labs, Antioxiplus |
| Defensas | Defense H.America, Colostrum 1000 N.Systems, Gomitas Orégano NT Labs, Lisina N.Systems, Mieltertos Bombonera x25 |
| Mujer, hombre y embarazo | Evening Primrose, P-Natal DHA, Saw Palmetto, Mega Cranberry, Neo Veins |
| Vitaminas y sueño | Duovit D3 K2, Methyl B12 2000, Mitrum Vit x120, VI Formula Lutein, Melatonina 10 mg+B6 N.Systems, Capell, FactorVit Advance |
| Té | Matcha Funat 100 g, Matcha Freshly Lulo |

## Qué pasó con los 23 de la primera lista

La web solo confirmó 3: Citrato de Magnesio Funat, Bwell Probiotics y Colágeno Pept 1500. Las gomitas NT Labs, los productos Jaquin y Mineralin, la Crema Collagen Elastin, el Face Lift y el Renew Hair no aparecen en ninguna tienda en Colombia: sin demanda visible, quedaron en la red. El Bisglicinato Funat, la Melatonina Sublingual, el Whitone y el Digestar quedaron en duda.

## Alertas del INVIMA que salieron en la investigación

- Alerta 304-2025: bisglicinato de magnesio sin registro sanitario. Afecta al Bisglicinato Funat y a otro bisglicinato del lote 7.
- Alerta 30-2026: Hepanat Funat falsificado.
- Alerta 171-2023: Vascusur fraudulento, sin registro.
- Occus Luteína de H.America: el registro venció en 2019.

Ninguno de esos está entre los exclusivos, pero tampoco conviene mandarlos a la red sin revisar.

## Dropi

No se toca. Los exclusivos siguen públicos en Dropi (decisión de Miguel).

## Pendiente

- **INVIMA (revisado el 15 dic contra el dato abierto de datos.gov.co):** 27 exclusivos con registro vigente, 3 sin registro y 40 sin verificar. Cada uno tiene su nota en `shopify/exclusivos.csv` (columnas `invima`, `registro` y `nota_invima`), y la tabla maestra `catalogo/invima.csv` quedó al día.
  - **No pautar:** la Glucosamina Freshly x15 (registro vencido desde 2023), el Resveratrol Complex (vencido desde 2021) y el Saw Palmetto (vencido desde 2022).
  - **Revisar el empaque:** la Melatonina 10 mg+B6, porque en el INVIMA solo está la de 3 mg y como medicamento. El Gotu Kola de Healthy America, porque el único registro vigente es el de Natural Systems. La Bombonera de Mieltertos, porque la marca tiene registro pero esa presentación no está confirmada.
  - **Los 40 sin verificar** no aparecen en el dato abierto ni a nombre de otro titular: Bi Pro, Mega Plex, Crea Stack, Energyton, Enzymax, Capell, 3Q y otros. Ya pasó lo mismo en la revisión del 28 de noviembre. La forma de confirmarlos es mirar el número impreso en la etiqueta del producto en bodega o buscarlo uno por uno en consultaregistro.invima.gov.co.
- En Shopify hay 9 exclusivos en borrador: Glucosamina Freshly x15, Crea Stack, Mega Plex 2 lb y 10 lb, NAD+ Resveratrol, Resveratrol Complex, Colágeno Líquido 3Q, Bi Pro Caja x18 y Gomitas Orégano NT Labs.
- Los 23 de confianza media se apoyan en un producto parecido (otra presentación u otra marca) o en una sola tienda. Hay que darles una mirada antes de pautarlos.
- El buscador casi no indexa marcas colombianas pequeñas (Jaquin, Herbeats, Ledmar, Mineralin, Edervit, Natural Medy, Lissia). Que salgan RED significa que no hubo evidencia de demanda, no que se haya demostrado que no venden.
