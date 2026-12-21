# Lumina Health

Bodega proveedora de naturales y suplementos en Dropi Colombia (ID de bodega **106996**) con tienda propia en Shopify. Este repo guarda los datos del catálogo, los scripts que generan precios, informes y piezas, el tema de la tienda y los entregables.

Casi todo el trabajo es de datos (CSV/JSON → Excel/PDF), de navegador (Dropi, Shopify, WhatsApp Web) y de imagen o video.

## Si eres una IA que llega a trabajar aquí

1. Lee primero [.claude/skills/lumina-mapa/SKILL.md](.claude/skills/lumina-mapa/SKILL.md). Es el mapa completo: fuentes de verdad, convenciones, límites del equipo y cómo trabaja el dueño.
2. Busca la tarea en la tabla de skills de abajo y lee esa skill antes de tocar nada. Son instrucciones en Markdown, sirven para cualquier agente aunque no sea Claude.
3. Antes de escribir un script nuevo, revisa `scripts/`. Cada uno explica su uso en el docstring (`head -20 scripts/X.py`).

## Estructura

| Carpeta | Qué hay |
|---|---|
| `catalogo/` | Datos maestros: `productos.csv`, `invima.csv`, fichas por código, imágenes, auditorías de mercado, respaldos |
| `productos_bodega.csv` | Lista de la bodega (código, descripción, costo). Separador `;` |
| `dropi_precios.csv` | Precios de la competencia en Dropi |
| `scripts/` | Python 3 y algo de Node: precios, INVIMA, PDFs, Excel, fotos, SEO |
| `shopify/` | Catálogo de la tienda (`productos_shopify.csv`), selección curada y tema en `shopify/tema/` |
| `web/`, `web-zenda/`, `index.html` | Prototipos estáticos de la web |
| `videos/` | Fuentes y finales. `videos/build/` no se versiona, se regenera |
| `docs/` | Auditorías (`docs/auditoria/`), marketing (`docs/marketing/`) y planes (`docs/superpowers/plans/`) |
| `salida/` | Entregables, uno por carpeta: `salida/<tema>_<AAAA-MM-DD>/` |
| `tests/` | Pruebas de los scripts |
| `.claude/skills/` | Las skills del proyecto (ver abajo) |

## Fuentes de verdad

El **código de bodega** (por ejemplo `HTY067`) es la llave que une todo. El prefijo es el laboratorio (`HTY` Healthy America, `SIS` Natural System, `FUN` Funat; la lista completa está en `LABS` de `scripts/invima.py`). En Shopify el código es el último tramo del Handle y el `Variant SKU`; el id de Dropi va en la etiqueta `dropi-<ID>`.

| Dato | Archivo |
|---|---|
| Costo de bodega | `productos_bodega.csv` |
| Precio, sugerido, estado, id Dropi | `catalogo/productos.csv` |
| Registro INVIMA | `catalogo/invima.csv` |
| Ficha del producto | `catalogo/fichas/<CODIGO>.json` + `catalogo/imagenes/<CODIGO>/` |
| Ya subidos a Dropi | `catalogo/subidos.txt` |
| Siempre privados en Dropi | `catalogo/privados.txt` |
| Catálogo Shopify | `shopify/productos_shopify.csv` |

La tabla completa, con qué script escribe cada archivo, está en `lumina-mapa`.

## Reglas que no se rompen

- Los scripts de análisis **solo leen** y escriben en `salida/`. Nunca tocan Dropi ni Shopify; subir es un paso aparte.
- Antes de pisar un CSV maestro: `python3 scripts/nuevos.py respaldar <archivo>`.
- Hay productos que se venden sin INVIMA. El registro se menciona solo en el producto que lo tiene verificado, con su número, y nunca se afirma de forma general (`lumina-invima-legal`).
- Los precios se validan con el dueño en un Excel de revisión antes de cambiarlos en Dropi (`lumina-precios`).
- Sin secretos en el repo: `.env` y logs están en `.gitignore`.

## Pruebas

```bash
uvx --with pillow --with xlsxwriter --with openpyxl pytest -q tests
```

## Skills por tarea

Cada una vive en `.claude/skills/<nombre>/SKILL.md`.

| Tarea | Skill |
|---|---|
| Ubicarse en el proyecto | `lumina-mapa` |
| Ficha nueva de un producto | `lumina-ficha-producto` |
| Registro INVIMA y reglas legales de textos | `lumina-invima-legal` |
| Subir productos nuevos a Dropi | `lumina-dropi-carga-masiva` |
| Cambiar precio, stock o privado en Dropi | `lumina-dropi-actualizar` |
| Calcular precios | `lumina-precios` |
| Fotos de producto | `lumina-fotos-producto` |
| Estáticos y pósters con IA | `lumina-estaticos-ia` |
| Tienda Shopify y tema | `lumina-shopify` |
| WhatsApp Web | `lumina-whatsapp-web` |
| Logo, colores y tipografía | `lumina-identidad` |
| Videos | `lumina-videos` |
| PDFs e informes | `lumina-informes` |
