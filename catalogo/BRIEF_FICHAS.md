# Cómo hacer una ficha de producto (para agentes)

Proyecto: subir productos naturistas y suplementos a Dropi Colombia (cuenta proveedor «Lumina Health»). Por cada código que te asignen produces **una ficha** y **3 o más imágenes**. El riesgo principal es legal: una descripción que prometa algo que la etiqueta no dice, o una foto de otra presentación. Ante la duda, omite el dato; nunca lo inventes.

## Entradas

- Tu lista de códigos, con nombre de bodega y registro INVIMA ya verificado.
- `catalogo/invima.csv`: la columna `fuente` es una URL de datos.gov.co con el registro oficial (JSON). Léela: suele traer nombre exacto del producto, titular, tipo y a veces presentaciones.

## Salidas (solo estas; no toques ningún otro archivo)

- `catalogo/fichas/<CODIGO>.json`
- `catalogo/imagenes/<CODIGO>/1.jpg`, `2.jpg`, `3.jpg`… (jpg o png)

```json
{
  "codigo": "HTY067",
  "nombre": "Omega 3 1200 mg Healthy America x 100 Softgels",
  "presentacion": "Frasco x 100 softgels",
  "tipo": "suplemento",
  "registro": "SD2019-0001234",
  "descripcion": "texto final, ver plantilla",
  "fuentes_descripcion": ["https://…"],
  "imagenes": [{"archivo": "1.jpg", "url": "https://… (URL directa de la imagen)", "pagina": "https://… (página donde está)"}],
  "peso_kg": 0.25, "largo_cm": 7, "ancho_cm": 7, "alto_cm": 13,
  "estado": "ficha_lista",
  "nota": ""
}
```

`estado`: `ficha_lista` | `sin_imagenes` (menos de 3 válidas) | `sin_fuente` (no hay página confiable del producto exacto). En los dos últimos casos igual escribe el JSON con lo que tengas y explica en `nota`.

## Dónde buscar (en este orden)

1. Sitio oficial del laboratorio (Healthy America: healthyamerica.co y su tienda).
2. Falabella, Farmatodo, Éxito, Locatel, Cruz Verde, La Rebaja.
3. Droguerías naturistas y Mercado Libre solo para imágenes, nunca para beneficios.

## Imágenes

- Mínimo 3, de **la misma marca, producto y presentación exacta** (mismo número de cápsulas / ml / g). Si el código es x60, una foto del x120 no sirve.
- Ideal: frente del envase, etiqueta o tabla de información nutricional, y otra vista (caja, lateral, cápsulas).
- Sin marcas de agua, sin logos de otra tienda, sin banners de precio ni promociones.
- Lado menor ≥ 600 px. Descarga con `curl -L` a la carpeta del código y comprueba el tamaño real (`python3 -c "from PIL import Image; print(Image.open('x').size)"`). Una misma foto reescalada no cuenta dos veces.
- Guarda la URL directa y la página de origen de cada una.

## Descripción

Texto plano en español, sin emojis, sin mayúsculas sostenidas, 500–1.200 caracteres, con esta estructura (saltos de línea entre bloques):

1. Qué es: tipo de producto y forma (ej. «Suplemento dietario en cápsulas blandas»), marca.
2. Presentación y contenido.
3. Ingredientes y cantidad por porción, tal como salen en la etiqueta / tabla nutricional.
4. Modo de uso según la etiqueta.
5. Advertencias de la etiqueta (embarazo, lactancia, menores, alergias) si la fuente las trae.
6. `Registro sanitario INVIMA: <registro>`.
7. Leyenda final según `tipo`:
   - suplemento: «Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.»
   - cosmético (registro `NSOC…`): sin leyenda; la línea 6 dice «Notificación sanitaria INVIMA: <registro>». Solo efectos cosméticos que diga el fabricante (hidrata, limpia, perfuma); nada terapéutico.
   - alimento (registros `RSA-…`, `NSA-…`): sin leyenda; línea 6 «Registro sanitario INVIMA: <registro>». No atribuir efectos sobre la salud.
   - medicamento o fitoterapéutico (registros `INVIMA 20xxM-…`, `PFM…`, `PFT…`): «Es un medicamento. No exceder su consumo. Leer indicaciones y contraindicaciones. Si los síntomas persisten, consultar al médico.» Para estos, la única indicación permitida es la aprobada en el registro o la que diga el fabricante textualmente.

Prohibido: «cura», «trata», «previene», «elimina», «combate», «adelgaza», «baja de peso», «quema grasa», «100%», «garantizado», «milagroso», «sin efectos secundarios», «sin contraindicaciones», testimonios, comparaciones con otras marcas, y cualquier beneficio para la salud que no esté textual en la etiqueta, el registro o el sitio del fabricante. Para suplementos, si quieres mencionar para qué sirve, limítate a describir el nutriente («aporta vitamina D3») sin atribuir efectos sobre enfermedades.

Cada dato de ingredientes, dosis y uso debe venir de una URL listada en `fuentes_descripcion`. Si no encuentras la composición en una fuente confiable, no la pongas y dilo en `nota`.

## Peso y medidas (estimados, del envase empacado)

Frasco hasta 60 cápsulas: 0.15 kg, 6×6×11 cm · 90–120 cápsulas: 0.25 kg, 7×7×13 · caja blíster: 0.15 kg, 12×8×4 · líquido 240–500 ml: 0.6 kg, 8×8×20 · gotas/spray 30–60 ml: 0.12 kg, 4×4×11 · polvo 500–800 g: 0.9 kg, 13×13×18. Si la fuente trae el peso real, úsalo.

## Reglas de trabajo

- No resuelvas CAPTCHAs ni inicies sesión en ningún sitio. Si un sitio bloquea, usa otro.
- No edites `catalogo/productos.csv`, `catalogo/invima.csv`, scripts ni fichas de otros códigos.
- Al terminar, responde solo con una tabla: código · estado · n.º de imágenes · nota corta.
