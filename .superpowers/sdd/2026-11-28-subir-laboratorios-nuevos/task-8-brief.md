# Fichas de los productos nuevos (Tarea 8) — vía rápida

Proyecto: /home/camilo/Escritorio/lumina health. Lee `catalogo/BRIEF_FICHAS.md` (formato y plantilla de descripción) y aplica ESTOS cambios:
- Las IMÁGENES NO son tuyas: otro equipo las revisa aparte. Deja `"imagenes": []` y no descargues fotos a `catalogo/imagenes/`. `estado` = `ficha_lista` si el texto está completo con fuente, o `sin_fuente`; nunca `sin_imagenes`.
- Fuente: las `paginas` de tu lote (tienda oficial o tienda que vende ese producto exacto); puedes abrirlas con WebFetch o curl. Una búsqueda web extra por producto como máximo. Sin la presentación exacta (mismo ml/g/tono/sabor), no hay fuente.
- Registro: SOLO si `invima.estado == "con"` va la línea `Notificación sanitaria INVIMA: <registro>` (cosméticos NSOC) o `Registro sanitario INVIMA: <registro>`. Si no es `con`, NINGÚN número de registro en el texto, ni siquiera el que muestre la tienda.
- Lissia = cosméticos: solo efectos cosméticos que diga el fabricante (limpia, hidrata, da brillo, suaviza, perfuma, nutre el cabello como cosmético). Prohibido: «crece», «anticaída», «trata», «cura», «previene», «elimina», «combate», «tratamiento» como beneficio, «100%», «garantizado», «milagro», «sin efectos secundarios». Si el NOMBRE del producto trae esas palabras (p. ej. «Tratamiento Biosil Anticaída»), el texto puede nombrar el producto tal cual, pero no prometer el efecto; anota `"privado": "nombre con promesa: <palabra>"` en la ficha.
- Proteínas/polvos (PRO, EDV, LED): si no hay registro `con`, sin leyenda de suplemento ni número; solo ingredientes/tabla, modo de uso y advertencias de la etiqueta. Nada de «gana masa», «quema grasa», «adelgaza».
- `nombre` ≤ 39 caracteres: el del envase, sin perder cantidad ni tono/sabor. Si la bodega trae la unidad mal (dice ml y el envase g), usa la del envase y dilo en `nota`.
- Escribe `catalogo/fichas/<CODIGO>.json` por cada código del lote. No toques otros archivos (ni `nombres_dropi.txt` ni `privados.txt`: el controlador los arma de tus fichas). No uses subagentes.
Devuelve solo: cuántas `ficha_lista`, cuántas `sin_fuente`, y códigos con `privado`.
