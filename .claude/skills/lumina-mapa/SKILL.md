---
name: lumina-mapa
description: Usar al empezar cualquier tarea en el proyecto Lumina Health (bodega de naturales y suplementos en Dropi + tienda Shopify) cuando no está claro dónde vive un dato, qué archivo es la fuente de verdad, qué script ya existe o qué límites tiene el equipo (RAM, navegador, permisos).
---

# Mapa del proyecto Lumina Health

Lumina Health es una bodega proveedora en Dropi Colombia (ID de bodega **106996**) que vende naturales y suplementos a dropshippers, y además tiene tienda propia en Shopify. Casi todo el trabajo es de datos (CSV/JSON → Excel/PDF), navegador (Dropi, Shopify, WhatsApp Web en Brave) e imagen/video.

## Fuentes de verdad (de dónde sale cada cosa)

| Dato | Archivo | Lo escribe |
|---|---|---|
| Lista de la bodega (código, descripción, costo) | `productos_bodega.csv` (`;`) | `scripts/nuevos.py integrar` |
| Precio, sugerido, estado, id Dropi por código | `catalogo/productos.csv` (`;`) | `scripts/precios.py` (regla vieja) y `scripts/precios_nuevos.py --aplicar` (regla vigente, solo códigos nuevos) |
| Registro INVIMA por código | `catalogo/invima.csv` (`;`, BOM) | `scripts/invima.py` |
| Ficha (descripción, fotos, medidas) | `catalogo/fichas/<CODIGO>.json` + `catalogo/imagenes/<CODIGO>/` | agentes, ver `lumina-ficha-producto` |
| Ya subidos a Dropi (no repetir) | `catalogo/subidos.txt` | a mano tras cada carga |
| Siempre privados en Dropi | `catalogo/privados.txt` | a mano |
| Nombre comercial en Dropi | `catalogo/nombres_dropi.txt` | — |
| Precios de la competencia | `catalogo/auditoria/mercado.json`, `dropi_precios.csv` | `scripts/mercado.py` |
| Catálogo de la tienda Shopify | `shopify/productos_shopify.csv` (`,`) | — |
| Selección curada del ecommerce (Juan) | `shopify/seleccion_juan_ecommerce.csv` | — |
| Tema Shopify | `shopify/tema/` (zip en `shopify/lumina-health-tema.zip`) | a mano |
| Web estática de prototipo | `web/` (servidor `web-lumina`, puerto 8080) | `scripts/web_catalogo.py` |

El código de bodega (ej. `HTY067`) es la llave entre todo: prefijo = laboratorio (`HTY` Healthy America, `SIS` Natural System, `FUN` Funat… lista en `LABS` de `scripts/invima.py`). En Shopify el código es el último tramo del Handle y el `Variant SKU`; el id de Dropi va en la etiqueta `dropi-<ID>`.

## Convenciones

- Todo entregable va a `salida/<tema>_<AAAA-MM-DD>/`; los PDF también se copian a `~/Descargas`.
- Scripts en `scripts/`, Python 3 del sistema. Cada uno documenta su uso en el docstring: léelo con `head -20 scripts/X.py` antes de escribir uno nuevo.
- Los scripts de análisis **solo leen** y escriben en `salida/`; nunca tocan Dropi ni Shopify. Subir es un paso aparte, en el navegador.
- Antes de pisar un CSV maestro: `python3 scripts/nuevos.py respaldar <archivo>` (copia a `catalogo/respaldos/`).
- Pruebas: `uvx --with pillow --with xlsxwriter --with openpyxl pytest -q tests` (pytest no está instalado en el sistema).
- Planes y auditorías anteriores: `docs/superpowers/plans/`, `docs/auditoria/`. Marketing: `docs/marketing/`.

## Límites del equipo (romperlos reinicia el PC)

- 5,7 GB de RAM. Con Brave abierto: **máximo 2 subagentes** en segundo plano y solo uno procesando imágenes.
- **Un solo agente de navegador a la vez**, una pestaña, cerrarla al terminar. Dos agentes terminaron en la misma pestaña.
- Brave tiene las sesiones (Dropi, Shopify, WhatsApp Web) y la extensión de Claude (`mcp__claude-in-chrome__*`). Si se reinicia el PC: `setsid nohup brave-browser <url>`; si la extensión queda desconectada solo el usuario la reconecta.
- Nunca pedir login nuevo en Shopify (la verificación va al iPhone de un amigo).

## Cómo trabaja el dueño

- Decide tú lo operativo, dilo en una línea y sigue. No terminar cada turno en pregunta.
- Sí se valida antes: precios (Excel de revisión antes de tocar Dropi), estilo de video (una muestra).
- INVIMA: hay productos que se venden sin él. Se menciona solo en el producto que lo tiene verificado y nunca de forma general.
- Dicta por voz: «giro» = hero, «GCApp» = GSAP, «Scroll Tiger» = ScrollTrigger, «Anthropic» a veces = Dropi, «Highfield/Haiku» = Higgsfield.

## Skills del proyecto

| Tarea | Skill |
|---|---|
| Ficha nueva de un producto | `lumina-ficha-producto` |
| Registro INVIMA y reglas legales de textos | `lumina-invima-legal` |
| Subir productos nuevos a Dropi (carga masiva) | `lumina-dropi-carga-masiva` |
| Cambiar precio/stock/privado en Dropi, leer el listado | `lumina-dropi-actualizar` |
| Calcular precios | `lumina-precios` |
| Fotos reales, fondo blanco, cambiar fotos en Dropi | `lumina-fotos-producto` |
| Estáticos y pósters con IA (Flow, Higgsfield) | `lumina-estaticos-ia` |
| Tienda Shopify, tema, importar CSV | `lumina-shopify` |
| Enviar o leer cosas por WhatsApp Web | `lumina-whatsapp-web` |
| Logo, colores y tipografía de la bodega (avisos, correos a Dropi) | `lumina-identidad` |
| Videos (UGC, bodega, IA) | `lumina-videos` |
| PDFs e informes (catálogos, costos, tablero) | `lumina-informes` |
