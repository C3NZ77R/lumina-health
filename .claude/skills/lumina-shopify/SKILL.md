---
name: lumina-shopify
description: Usar cuando hay que tocar la tienda Shopify de Lumina Health (admin tr3kn6-gr) — subir o publicar el tema, editar secciones Liquid o CSS, importar o actualizar productos por CSV, colecciones, títulos de vitrina, pasar productos a borrador, o auditar la tienda en celular. También para cambios de diseño del hero o la web en web/.
---

# Tienda Shopify

- Admin: `https://admin.shopify.com/store/tr3kn6-gr` · tienda `tr3kn6-gr.myshopify.com` · plan Basic.
- **Nunca** iniciar sesión otra vez (Shopify CLI login, OAuth de conectores, accounts.shopify.com): la verificación va al iPhone de un amigo. Todo se hace con la sesión ya abierta en Brave + Claude in Chrome. Si una vía pide login, descartarla sin preguntar.
- La tienda deja **activos todos** los productos con foto real. No proponer pasar el catálogo a borrador.

## Archivos

- `shopify/tema/` — tema propio (layout, sections, snippets, templates, assets `lumina.css`, `lumina-tienda.css`, `lumina-motion.js`, GSAP + ScrollTrigger). `web/assets/` comparte `lumina.css` y `lumina-motion.js`: si cambias uno, revisa el otro.
- `shopify/productos_shopify.csv` — catálogo (Handle termina en el código de bodega; etiqueta `dropi-<ID>`; `Type` = nicho).
- `shopify/seleccion_juan_ecommerce.csv` — los 32 curados por Juan para el ecommerce (Miguel Ossa elige los de difusión por WhatsApp).

## Tema: validar, empaquetar, subir

```bash
cd shopify/tema && shopify theme check     # corre sin login
cd shopify/tema && rm -f ../lumina-health-tema.zip && zip -rq ../lumina-health-tema.zip .
```

Online Store corre en un iframe de otro origen: `find`, `read_page`, `javascript_tool` y `file_upload` no entran. Solo pantallazos + clic por coordenadas.
1. `wmctrl -l | awk '{print $1}' > /tmp/antes.txt`
2. Temas → Import → Upload zip file → clic en «Add file» (la pestaña del grupo de Claude tiene que estar **al frente** en Brave, si no el selector nativo no abre).
3. `python3 scripts/elegir_archivo_dialogo.py /ruta/al/zip /tmp/antes.txt` (escribe la ruta en el selector por X11).
4. «Upload file» → «…» → Preview (pestaña normal, ahí sí sirve JS) → Publish solo si se pidió publicar.

Cambio chico de un asset con alguien usando Brave: editor de código `/themes/<id>?key=assets%2Farchivo.css` acepta clic, Ctrl+End, texto y Ctrl+S en segundo plano.

## Productos por CSV

- Páginas nativas (Productos, Colecciones, Ajustes) usan shadow DOM: helper JS que recorra `shadowRoot` y clic por coordenadas.
- Products → Import con el mismo truco del selector nativo. Para cambiar solo estado: CSV con columnas `Handle, Title, Status` y «Overwrite» (no toca precio ni fotos).
- Colecciones por necesidad: `python3 scripts/colecciones.py` → `salida/colecciones_<fecha>/` (etiquetas `nec-…` para colecciones automáticas).
- Títulos y textos neutros: `python3 scripts/vitrina.py` (no inventa; lo dudoso va a la columna `duda`).
- Unir ambos: `python3 scripts/unir_importacion.py` → `shopify/productos_shopify_v2.csv`.
- Textos de producto: reglas de `lumina-invima-legal`.

## Auditar en celular sin redimensionar Brave

En una pestaña de la tienda: `fetch(ruta)` y pintar el HTML en un `<iframe srcdoc>` de 390 px con `<base href>`; las media queries responden al iframe y se mide con JS. Una pestaña abierta con Preview de un tema borrador conserva ese tema en los fetch.

## Diseño (lo que el dueño quiere)

- Dónde está el hero: `shopify/tema/sections/hero-scroll.liquid` (una escena por bloque; paleta por defecto en `tonos`, línea 2, y en su schema), colores de cada bloque en `shopify/tema/templates/index.json` (sección hero, ajustes `bg`, `fg`, `ac`, `acfg`), dibujo de la escena en `snippets/hero-escena.liquid`, animación en `assets/lumina-motion.js`. Si el cambio también vale para el prototipo, replicarlo en `web/`.
- Hero anclado con scroll (GSAP pin + scrub) que cambia de producto y de color. Fondos de color pleno, tipografía grande (Anton + Inter + Yellowtail). «Simple» = código simple, no diseño tímido. Rechazó con fuerza un hero sobrio con parallax suave.
- Prototipo local: `preview_start` con `web-lumina` (puerto 8080, sirve `web/`). `python3 scripts/web_catalogo.py` regenera `web/assets/productos.json`.
- Estado conocido: pago contra entrega, envío Estándar gratis, teléfono obligatorio en checkout.
