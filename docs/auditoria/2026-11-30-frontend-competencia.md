# Auditoría frontend de las webs de la competencia y referencias de Behance

Fecha: 30/11/2026. Alcance: 5 tiendas de la competencia medidas con sondeo del navegador (Farmawell, Misnaturales, Lissia, Hebevital, Funat), más referencias de Behance del nicho. Método: lectura del DOM y de los scripts cargados en la página de inicio de cada tienda. No hubo sondeo de rendimiento (Lighthouse) ni de movimiento en distintos dispositivos.

## En pocas líneas

1. **Ninguna tienda competidora usa GSAP, ScrollTrigger ni Lenis.** Las animaciones que tienen salen de Elementor, WooCommerce o Revolution Slider, o son CSS simple. Hay espacio para diferenciarnos con un scroll cinematográfico.
2. **Todas son WordPress**, Farmawell con WooCommerce, Elementor y Revolution Slider. Farmawell es la más pesada: 11.250 px de alto, Google Tag Manager, píxel de Facebook y Connectif cargados en la portada.
3. **Farmawell bloquea el zoom del móvil** (`maximum-scale=1.0, user-scalable=0`). Es un problema de accesibilidad que no debemos copiar.
4. **Highfield no existe como librería de animación.** La búsqueda no devolvió nada con ese nombre. Si te referías a HyperFrames, que usa GSAP, las recomendaciones de abajo siguen valiendo. Si era otra cosa, dime el nombre o el enlace.
5. En Behance hay pocos proyectos del nicho farmacéutico o de suplementos con parallax y GSAP. El más cercano verificado es WAM (salud, GSAP ScrollTrigger y parallax de imágenes).

## 1. Medición por tienda (portada)

| Tienda | Plataforma | Librerías de animación detectadas | Viewport | Imágenes con lazy load | Observaciones |
|---|---|---|---|---|---|
| Farmawell | WordPress + WooCommerce + Elementor + Revolution Slider | Ninguna global (solo Revolution Slider y Swiper de Elementor). 379 reglas `@keyframes`/CSS de animación | Bloquea zoom (`user-scalable=0`) | 93 de 116 | Más peso: GTM, Facebook Pixel, Connectif. Altura 11.250 px |
| Misnaturales | WordPress | Ninguna | Estándar (zoom permitido) | 68 de 81 | Altura 8.576 px |
| Lissia | WordPress | Ninguna | Estándar | 16 de 23 | Portada corta (3.338 px) y sobria |
| Hebevital | WordPress | Ninguna | Estándar | 220 de 233 | Muchas imágenes, carga diferida bien aplicada |
| Funat | WordPress + Elementor | Swiper de Elementor (carrusel) | Estándar | 53 de 60 | Altura 11.795 px |

Lectura rápida:

- Ninguna usa scroll-driven animations ni parallax propio: el movimiento que hay son carruseles y entradas de Elementor.
- El punto débil común es el peso de la portada y el tamaño de las imágenes. Eso deja espacio para ganar con una portada más ligera y animaciones bien hechas.
- No medí `prefers-reduced-motion` en todas. Solo confirmé que Misnaturales no lo activa en el navegador de prueba. Queda pendiente.

## 2. Referencias de Behance (nicho y parallax)

Verificadas (texto leído en la página):

- **WAM Website Upgrade 3.0** (Justin Benoit, mayo 2023). Sitio médico con GSAP y ScrollTrigger: elementos que entran y salen al hacer scroll, parallax de imágenes y patrón de fondo con desplazamiento. Es la referencia más cercana a lo que pides. https://www.behance.net/gallery/170909395/WAM-Website-Upgrade-30-Fully-Animated-Site?locale=en_US

Vistas en el listado de Behance, sin abrir sus páginas (no sé si usan GSAP ni parallax):

- **Nutravision. Website, branding and packaging redesign** (nutrición). Buena referencia de tienda de suplementos.
- **Kapsule** (cápsulas/salud) y **Online Pharmacy UI/UX & Brand**.
- **Medical Website Design for Medrx Infusion Pharmacy** y **Designed Cells** (biotecnología, Corea), con muchas visualizaciones.
- **Lumeria - Beauty Landing Page | Parallax Animation** (cosmética con parallax).
- **The High Meadows, Parallax Landing Page for a Retreat** (naturaleza, parallax).

Búsquedas que conviene repetir en Behance: «supplement landing GSAP», «healthcare ScrollTrigger», «herbal brand website parallax».

## 3. Qué recomiendo para nuestra web

1. **GSAP + ScrollTrigger** para las entradas y el parallax. Es la combinación que usa WAM, la que conoce HyperFrames y la que nos deja un control fino sin dependencias pesadas.
2. **Entradas discretas**: fade y desplazamiento corto de 16 a 24 px, duración 0,6–0,9 s, con un escalonado de 60–80 ms entre elementos. Nada de rebotes en una tienda de salud.
3. **Parallax solo en imágenes de fondo y en elementos decorativos**. Nunca en el texto de precio ni en el botón de compra.
4. **Respetar `prefers-reduced-motion`**: sin animaciones de entrada ni parallax para quien lo pida.
5. **No bloquear el zoom** y mantener el contraste de los textos.
6. **Portada ligera**: imágenes en WebP o AVIF, carga diferida fuera del primer pantallazo y sin más de 2 o 3 scripts de terceros al inicio.
7. **Probar el rendimiento** con Lighthouse antes de publicar. La competencia no fija un listón alto, así que es fácil superarla.

## Limitaciones

- Solo cinco tiendas y solo la portada. No revisé páginas de producto ni el carrito.
- No medí Core Web Vitals ni rendimiento real con Lighthouse.
- No verifiqué en Behance el código ni el rendimiento de los proyectos, solo su descripción y etiquetas.
- «Highfield» no se encontró como librería; la recomendación se basa en GSAP porque es el estándar para este tipo de animación.
