# Revisión de fotos de la competencia (Tarea 6) — con tipo

Proyecto: /home/camilo/Escritorio/lumina health. Reglas base (léelas): `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-7-brief.md` y sus aclaraciones `task-7-brief-rev2.md` (una sola línea por código en tintes; bálsamo ≠ acondicionador; misma cifra con otra unidad se acepta; abre en grande con curl+Read lo que no se lea).
Tus hojas e índice: en la carpeta que te indiquen (`hojas NNN.jpg` + `indice.json` con `candidatas[codigo][n-1] = {url, pagina}`).

Cada foto que apruebes lleva TIPO:
- `frente`: envase de frente, fondo blanco o liso.
- `angulo`: otro lado, reverso, etiqueta o tabla nutricional, o el producto en una foto real sin otra marca al lado.
- `poster`: pieza promocional REAL del producto (de la marca o de una tienda). Fuera si tiene cualquiera de estas: «cura», «trata», «tratamiento» como beneficio, «previene», «elimina», «combate», «crece», «anticaída», «adelgaza», «baja de peso», «quema grasa», «100%», «garantizado», «milagro», «sin efectos secundarios», promesas sobre enfermedades u órganos, o un número de registro sanitario.
Fuera además: interfaz de página (botones, precio, barra), marcas de agua o logos de tienda sobre el envase, collages con otros productos, otra presentación/tono/sabor, imágenes con señales de IA. Ante la duda, fuera.

Salida (solo ese archivo): `{codigo: {"frente": [n], "angulo": [n], "poster": [n], "fuera": [[n, motivo]]}}` con todos los códigos de tus hojas. No uses subagentes.
Devuelve solo: códigos revisados y cuántos quedan con 0, 1, 2 y 3+ fotos ok.
