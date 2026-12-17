# Plan tras auditar las sesiones del 14 al 16 de diciembre

Fuente: transcripciones de las sesiones, `git status`, `salida/` y `docs/marketing/plan_exclusivos_ecommerce.md`.

## Qué quedó colgado

| # | Pendiente | De dónde sale | Estado |
|---|---|---|---|
| 1 | Plantilla web con la identidad de Zenda | Pedido del 15/12 a las 3:05 p.m., sin respuesta | Sin empezar |
| 2 | Tema con sección de confianza, pie y WhatsApp | Sesión del 14/12 | Hecho en local, sin subir. En vivo sigue `lumina-movil-v1` |
| 3 | Borrador `lumina-proyectos-1214` en Shopify | Sesión del 14/12 | Tiene el enlace «Vende con Lumina» que da 404; corregido solo en local |
| 4 | Datos de contacto del tema | Sesión del 14/12 | Vacíos: WhatsApp, razón social, NIT, correo. Sin ellos no sale el botón de WhatsApp |
| 5 | 9 exclusivos en borrador en Shopify | Plan de exclusivos | Sin tocar |
| 6 | INVIMA de exclusivos | Plan de exclusivos | 27 vigentes, 3 vencidos (no pautar), 40 sin verificar |
| 7 | Zenda: nombre en la SIC y dominio, logo vectorizado | Sesiones de marca | Sin hacer. Falta el veredicto de Ossa al PDF del 16/12 |
| 8 | Trabajo sin commit | `git status` | 6 archivos modificados y unas 20 rutas nuevas (Zenda, exclusivos, scripts) |

## Orden

1. **Commit del árbol.** Dejar a salvo lo de Zenda y exclusivos antes de tocar la web.
2. **Web Zenda, una muestra primero.** Copiar `web/` a `web-zenda/` y cambiar solo la capa de marca: esmeralda `#12A36B`, azul noche, crema, el logo y la banda del «camino» de `salida/marcas_2026-12-16/zenda_estudio/assets/`. Primero la portada; si gusta, catálogo y ficha. No se toca `web/` ni la tienda en vivo.
3. **Pasar la muestra al tema.** Mismo cambio en una copia de `shopify/tema/`, zip nuevo, subir como borrador sin publicar.
4. **Exclusivos.** Activar de los 9 borradores solo los que tengan INVIMA vigente en `shopify/exclusivos.csv`. Los 3 vencidos quedan fuera de pauta.
5. **Subir el tema corregido** cuando estén los datos de contacto.

## Lo que depende de personas

- Camilo: número de WhatsApp de la tienda, razón social, NIT y correo.
- Ossa: si Zenda queda como marca. Si dice que no, el paso 2 se rehace con la marca que elija; por eso va en carpeta aparte.
- Bodega: mirar la etiqueta de los 40 sin verificar (`salida/exclusivos_2026-12-14/invima_revisar_en_bodega.csv` trae 43).

## No comprobado en esta auditoría

- El estado actual de la tienda en Shopify (plan, contraseña, tema en vivo): no entré al admin.
- Si el ZIP del catálogo para la red ya se mandó a los dropshippers.
- En qué va el plan UGC de 30 días.
