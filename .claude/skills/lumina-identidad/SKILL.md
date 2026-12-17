---
name: lumina-identidad
description: Usar antes de diseñar cualquier pieza que salga a nombre de Lumina Health como bodega de Dropi (avisos y pósters para dropshippers, correos a Dropi, comunicados, portadas, firmas). Trae el logo real, colores, tipografías y las reglas de composición que el dueño aprobó o rechazó.
---

# Identidad visual de Lumina Health (bodega de Dropi)

Esta es la marca de la **bodega** (ID 106996). No confundir con el verde oscuro + amarillo + Anton del catálogo PDF y la web vieja, ni con Zenda u otras marcas del ecommerce.

## Logo

Archivos en `assets/` de esta skill (salen del JPG que mandó el dueño el 16/12/2026; no hay vector):

| Archivo | Uso |
|---|---|
| `logo_original.jpg` | fuente, 1080 px, fondo blanco |
| `logo.png` | símbolo + nombre apilados (correos, portadas) |
| `simbolo.png` | solo la ventana en arco |
| `texto.png` | solo «LUMINA / HEALTH» |

- El logo va **siempre sobre blanco**, sin recolorear. No hay versión en negativo: el intento de invertirlo por píxeles quedó sucio. Sobre fondo azul, abrir una franja blanca arriba y poner ahí el logo.
- Encabezado horizontal: `simbolo.png` + `texto.png` lado a lado, alineados al centro.
- No redibujar la colina ni el arco como ilustración grande: el dueño lo rechazó («como hecho por un niño de 8 años»). Del logo solo se reutiliza la **estrella de 4 puntas** como acento:
  `<path d="M50 0C54 32 68 46 100 50 68 54 54 68 50 100 46 68 32 54 0 50 32 46 46 32 50 0Z"/>` (viewBox 0 0 100 100).

## Color

| Rol | Hex |
|---|---|
| Azul de marca (fondo principal, títulos sobre blanco) | `#2b78bc` |
| Azul profundo (paneles, pie del degradado, títulos de tarjeta) | `#1c5a97` / `#18508a` |
| Verde de marca (cintas, filetes, acentos; nunca texto largo) | `#2e9b5a` |
| Verde claro (solo del logo) | `#5aae7c` |
| Azul muy claro (rótulos sobre azul) | `#d4e6f5` / `#bcd8ef` |
| Texto sobre blanco | `#22364a` / `#2a4763` |
| Fondo | `#ffffff` |

Proporción: azul manda, blanco respira, verde es el 5–10 %. Sin amarillo, sin violeta.

## Tipografía

No se conocen los nombres de las fuentes del logo. Equivalentes instalados:

- **Títulos:** `Noto Serif Display` Bold, en minúsculas con mayúscula inicial, muy grande (170–200 px en un póster de 1080). La segunda línea o el matiz va en *itálica*. En correo: `Georgia, serif`.
- **Rótulos:** `Inter` 700 en mayúsculas con espaciado `.24em–.3em`, 14–17 px. Imita el «HEALTH» del logo.
- **Cuerpo:** `Inter` 400, 18–19 px en póster; `Arial` 15 px en correo.
- Inter está en `web/assets/fonts/inter-1.woff2` (cargar con `@font-face`, URL entre comillas por el espacio de la ruta).

## Póster cinematográfico (lo que el dueño pidió al final, 16/12/2026)

La versión gráfica de abajo todavía le pareció «pobre, muy guía». Lo que pidió: **póster de cine**. Receta (1080×1440, 3:4):

1. Fondo a sangre: foto real del motivo del logo, montaña verde al anochecer con una estrella sobre la cima y un camino. Está en `salida/correo_cierre_despachos_2026-12-16/fondo/fondo.jpg` (1752×2336, reutilizable) con su `prompt.txt`.
2. Degradado azul noche arriba (para el logo) y abajo (para el texto); viñeta suave. La montaña debe seguir viéndose.
3. Logo arriba al centro: `simbolo_recortado.png` (arco a color, fondo transparente) + `lumina_blanco.png` + «HEALTH» en Inter espaciada verde claro `#8fdcab`. Solo sobre foto oscura.
4. Título serif enorme abajo, segunda línea en itálica; fechas en una sola línea con la estrella de separador.
5. Una franja de «créditos» al pie con el resto (máximo dos líneas en mayúsculas espaciadas). Nada de tarjetas ni listas.

Flow se bloqueó ese día («actividad inusual») y devolvió una imagen vieja de otro proyecto: revisar siempre la salida a ojo. Respaldo: Higgsfield `generate_image` con `model: auto`, 3:4 (gasta créditos).

## Composición gráfica, sin foto (póster 1080×1350)

1. Franja blanca de ~210 px: logo horizontal a la izquierda, rótulo a la derecha.
2. Bloque azul a sangre con degradado suave hacia el azul profundo.
3. Titular serif enorme en blanco, dos líneas, la segunda en itálica; estrella blanca al lado.
4. Cinta verde inclinada (−2,2°) de lado a lado con el dato clave repetido.
5. Panel azul profundo con las fechas en números serif gigantes.
6. Tres tarjetas blancas con título serif azul y filete verde abajo.
7. Cierre en serif itálica.

Plantillas vivas: `salida/correo_cierre_despachos_2026-12-16/aviso_pausa_despachos.html` (póster) y `correo_dropi_cuerpo.html` (correo en tablas, logo como `cid:att0`).

## Lo que el dueño rechazó (no repetir)

- Correo sobrio en tabla usado como pieza para compartir: «una mierda».
- Paleta verde oscuro + amarillo para la bodega: no es su identidad.
- Arco gigante con colina y estrellitas, títulos en mayúsculas espaciadas pequeñas, tarjetas pálidas: «niño de 8 años».
- En general: nada tímido, nada de ilustración casera. Tipografía grande, contraste alto, pocos elementos.

## Antes de entregar

- Renderizar con `google-chrome --headless=new --screenshot` y **mirar la imagen**: texto que se sale, choques, márgenes parejos.
- Fechas y hechos solo los que dio el dueño; no inventar día de regreso ni correos de contacto.
- Para WhatsApp, ver `lumina-whatsapp-web` (adjuntar por pegado, no por el input de stickers).
