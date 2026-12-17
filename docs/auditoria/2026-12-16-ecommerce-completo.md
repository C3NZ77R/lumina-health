# Auditoría completa del ecommerce (16/12/2026)

Fuentes: tienda pública `tr3kn6-gr.myshopify.com` (HTML, sitemap, políticas), tema local `shopify/tema/`, `catalogo/invima.csv`, `salida/publicar_2026-12-04/RETENIDOS_por_ley.txt`, conector de Meta Ads y el repositorio git. No se entró al admin de Shopify (el conector pide login nuevo y eso está prohibido).

## Urgente: riesgo legal o de plata

| # | Hallazgo | Evidencia | Qué hacer |
|---|---|---|---|
| 1 | 38 productos retenidos por ley están a la venta al público | Cruce del sitemap con `RETENIDOS_por_ley.txt`: 26 de venta con fórmula, 6 con registro vencido, 4 medicamentos, 2 con advertencias erradas | Pasarlos a borrador en Shopify con un CSV `Handle, Title, Status` |
| 2 | 14 productos tipo medicamento en vivo | `catalogo/invima.csv`, columna `tipo` | Vender medicamentos en línea pide requisitos que una tienda de naturales no cumple. A borrador |
| 3 | 632 de 935 productos en vivo sin INVIMA verificado | `estado = sin_verificar`; 6 más figuran `sin` registro | No pautar ninguno. Verificar por laboratorio, empezando por los 32 de Juan |
| 4 | La ficha no muestra registro INVIMA ni leyenda legal | Ficha de BIO017: «INVIMA» no aparece, tampoco «no es un medicamento» | Agregar el registro y la leyenda por tipo en `main-product.liquid` |
| 5 | Faltan 4 de 5 políticas | 404 en reembolso, envíos, términos y contacto. Solo existe privacidad | La plantilla está en `docs/marketing/paginas_legales.md` con 35 campos `[FALTA]` |
| 6 | La tienda no dice quién vende | Sin razón social, NIT, dirección, correo ni teléfono en el pie | Lo exige la Ley 1480 para comercio electrónico (verificar con abogado). Depende de los datos de Camilo |
| 7 | La tienda en vivo se llama Zenda | `<title>Zenda</title>`, tema `zenda-tema` publicado | El nombre no se ha buscado en la SIC ni tiene dominio, y faltaba el visto bueno de Ossa |

## Importante: ventas y medición

| # | Hallazgo | Evidencia |
|---|---|---|
| 8 | No hay píxel ni analítica | Cero `fbq`, `gtag`, `ttq` en el HTML. La cuenta de Meta no tiene ningún dataset |
| 9 | La cuenta publicitaria no tiene medio de pago ni Business Manager | `has_payment_method: false`, `business_id` vacío. Sin Business Manager, si bloquean el perfil personal se pierde todo |
| 10 | Redes con nombres que no cuadran | Página de Facebook «Lumina house», Instagram `@lumina_hous3`, los guiones dicen `@luminahealth`, la tienda dice Zenda |
| 11 | La tienda no enlaza ninguna red | Cero enlaces a Instagram, Facebook, TikTok o WhatsApp en la portada |
| 12 | Sin dominio propio | El canónico es `tr3kn6-gr.myshopify.com` |
| 13 | Sin reseñas ni prueba social | La ficha no tiene reseñas ni datos de `aggregateRating` |
| 14 | Descripciones mínimas | BIO017: nombre, marca, presentación y «escríbenos por WhatsApp» |

## Protección del proyecto

| # | Hallazgo | Evidencia |
|---|---|---|
| 15 | El repositorio no tiene copia fuera del PC | `git remote -v` vacío. Si el disco muere se pierde todo |
| 16 | 302 rutas sin commit | `git status --short`. Último commit: 15/12 |
| 17 | El acceso a Shopify depende del iPhone de un amigo | Memoria del proyecto. Un solo punto de falla sobre la tienda |

## Lo que está bien

- HTTPS, HSTS y cabeceras contra incrustación, de fábrica en Shopify.
- `shopify theme check`: 47 archivos, 1 advertencia menor.
- Título, descripción, canónico, Open Graph, `lang="es"`, datos estructurados de Organization y Product.
- Las 23 imágenes de la portada tienen texto alternativo.
- No encontré secretos en el repositorio y `.env` está ignorado.
- 10 colecciones por necesidad con productos.

## No comprobado

- Checkout de punta a punta, medios de pago, impuestos y tarifas de envío.
- Ajustes del admin: usuarios, permisos, verificación en dos pasos, apps instaladas, correos de notificación.
- Si existen TikTok, YouTube, perfil de Google Business y WhatsApp Business.
- Disponibilidad del nombre Zenda en la SIC y en dominios.
- Rendimiento en celular (hay una auditoría del 30/11, anterior al tema actual).
- Stock real contra Dropi y flujo de despacho de los pedidos web.
- `/products.json` respondió con límite de peticiones; los conteos salen del sitemap (960 URLs, 935 con código de bodega).
