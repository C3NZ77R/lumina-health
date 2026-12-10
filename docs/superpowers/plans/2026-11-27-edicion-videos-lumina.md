# Edición de 3 videos Lumina Health: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Entregar 3 videos verticales (Reels, TikTok, estados) con subtítulos, textos animados, datos de clientes difuminados y cierre con los números de atención y el ID de bodega.

**Architecture:** `armar.py` toma un JSON por video, corta y limpia con ffmpeg (`base.mp4`) y llena una sola plantilla HyperFrames con textos y tiempos. HyperFrames dibuja la imagen y ffmpeg le pega el audio de `base.mp4`. `verificar.py` comprueba datos, cortes y salida.

**Tech Stack:** Python 3, ffmpeg 6.1.1, HyperFrames 0.8.223 (`npx --offline`), GSAP 3.15.0, faster-whisper `small` local.

**Spec:** pedido del usuario del 27/11/2026, resumido abajo.

## Contexto

Lumina Health es una bodega proveedora en Dropi. Los originales son los 3 videos más recientes de `~/Descargas`:

| Slug | Archivo (`WhatsApp Video 2026-11-27 at …`) | Original | Contenido | Final |
|---|---|---|---|---|
| `v3-anuncio` | `2.52.24 PM.mp4` | 25,2 s, 480×640 | Abren como proveedores, +3.500 referencias, pide mostrar número e ID | 27,24 s |
| `v1-bodega` | `2.50.21 PM.mp4` | 29,3 s, 576×768 | Recorrido, equipo, 38 pedidos | 28,32 s |
| `v2-empaque` | `2.51.45 PM.mp4` | 45,7 s, 576×768 | Empaque de pedido mayorista (Binergy) | 45,40 s |

Orden de publicación recomendado: anuncio, bodega, empaque.

Hallazgos que condicionan la edición:
- V1, 12,8–14,65 s: cajas con nombre, ciudad y datos de envío de clientes.
- V1, 18,9–25,35 s: pantalla de Dropi con números de orden. Los productos visibles son "Ramo de Luces", no productos naturales.
- Los tres tienen frecuencia de cuadros irregular (WhatsApp) y audio bajo (cerca de −20 LUFS).
- V3 dice "aquí en pantalla encontrarás nuestro número y nuestro ID" en 20,86 s.

## Global Constraints

- Números, en este orden: `315 244 3105`, `314 843 7455`, `300 446 8536`. ID de bodega Dropi: `106996`.
- Rótulo: `LUMINA HEALTH`. Lema: `Bodega proveedora en Dropi`. No hay logo: se usa texto.
- Salida: 1080×1920, 30 fps constantes, H.264 yuv420p, AAC 48 kHz, −14 ±1 LUFS, pico real ≤ −1 dBTP.
- Lienzo: franja superior `y 0–240`, video 1080×1440 en `y 240–1680` (sin recortar la imagen), franja inferior vacía (la tapa la interfaz de la app).
- Texto legible solo dentro de `x 90–990`, `y 130–1500`. Subtítulos en `x 130–950`, centrados en `y 1400`.
- Colores: fondo `#0B3D2E`, acento `#1FA971`, texto `#FFFFFF`, resaltado `#FFD23F`. Fuente `Inter` 800/900 (ya está en la caché de HyperFrames).
- Todo local: sin subir archivos, sin generación paga, sin descargas.
- Los textos en pantalla no agregan afirmaciones de salud ni promesas que no se digan en el audio.
- Sin música ni efectos incrustados; la música se pone en la app desde su biblioteca comercial.
- Los originales de `~/Descargas` no se modifican.
- Equipo de 5,7 GB de RAM: un render a la vez, `--workers 1 --low-memory-mode`.
- La carpeta no es un repositorio git: no hay pasos de commit.

## Review Focus

1. Un solo cuadro con datos de un cliente legible → ninguno en las ventanas de difuminado (Task 1, paso 6).
2. Un dígito errado en números o ID → falla `verificar.py datos` y se lee el cierre renderizado (Task 1 y 2).
3. Texto tapado por la interfaz de TikTok/Reels → todo dentro del área segura (Task 2, paso 4).
4. Audio corrido respecto a los labios → base a 30 fps constantes y diferencia audio/video < 0,05 s (Task 1, paso 5).
5. Subtítulo con una palabra mal entendida → los tramos dudosos van ocultos (Task 1, prueba de `agrupar`).

## Archivos

Todo bajo `videos/`:

| Ruta | Responsabilidad |
|---|---|
| `fuente/<slug>.mp4` | Copia del original |
| `datos/marca.json` | `{"nombre","lema","id","numeros":[…]}` |
| `datos/<slug>.json` | Cortes, difuminados, textos |
| `datos/<slug>.words.json` | Transcripción por palabra (ya generada) |
| `armar.py` | Tiempos, subtítulos, `base.mp4`, HTML, render |
| `plantilla/index.html`, `plantilla/gsap.min.js` | Diseño y animación comunes |
| `verificar.py` | Comprobaciones con `assert` |
| `build/<slug>/` | Generados |
| `final/<slug>.mp4`, `final/<slug>-portada.jpg` | Entrega |

---

### Task 1: Datos, cortes, difuminado y audio

**Files:**
- Create: `videos/datos/marca.json`, `videos/datos/{v1-bodega,v2-empaque,v3-anuncio}.json`, `videos/armar.py`, `videos/verificar.py`, `videos/fuente/*.mp4`

**Interfaces:**
- Produces:
  - `retime(t: float, keep: list[list[float]]) -> float | None`: segundo del original → segundo del final; `None` si ese instante se cortó.
  - `agrupar(words: list[dict], cfg: dict) -> list[dict]`: devuelve `[{"de","a","palabras":[{"t","de","a"}]}]` en tiempo final. Aplica `correcciones` (por segundo de inicio; `""` borra) y `ocultar` (palabras que empiezan en `[de, a)`). Máximo 3 palabras y 18 caracteres por grupo; corta tras puntuación, pausa > 0,4 s o corte.
  - `base(cfg: dict) -> Path`: crea `build/<slug>/base.mp4`.
  - CLI: `python3 videos/armar.py <slug> [--solo-base]`.

- [ ] **Step 1: Copiar los originales y escribir los datos**

Copiar a `videos/fuente/` según la tabla del contexto. Todos los tiempos son segundos del original.

`datos/marca.json`:

```json
{"nombre":"LUMINA HEALTH","lema":"Bodega proveedora en Dropi","id":"106996",
 "numeros":["315 244 3105","314 843 7455","300 446 8536"]}
```

`datos/v3-anuncio.json`:

```json
{"slug":"v3-anuncio","keep":[[1.55,7.30],[7.70,25.19]],"cola":4.0,"difuminar":[],
 "gancho":{"texto":"YA SOMOS PROVEEDORES EN DROPI","de":1.55,"a":5.20},
 "beats":[
  {"tipo":"chip","texto":"Laboratorio nacional","de":9.72,"a":12.50},
  {"tipo":"chip","texto":"Productos importados","de":12.54,"a":14.40},
  {"tipo":"contador","hasta":3500,"prefijo":"+","etiqueta":"REFERENCIAS","de":14.54,"tope":16.32,"a":17.60},
  {"tipo":"contacto","de":20.86,"a":25.19}],
 "correcciones":{"15.52":"3.500","15.84":"","24.22":"de"},"ocultar":[]}
```

`datos/v1-bodega.json` (`caja` = `[x,y,ancho,alto]` en fracción del video; `null` = cuadro completo):

```json
{"slug":"v1-bodega","keep":[[3.80,14.65],[15.30,25.35],[25.85,29.27]],"cola":4.0,
 "difuminar":[
  {"de":12.80,"a":14.65,"caja":[0.0,0.0,1.0,0.38]},
  {"de":12.80,"a":14.65,"caja":[0.64,0.38,0.36,0.47]},
  {"de":18.90,"a":25.35,"caja":null}],
 "gancho":{"texto":"38 PEDIDOS Y APENAS ES LA MAÑANA","de":3.80,"a":7.00},
 "beats":[
  {"tipo":"chip","texto":"Productos naturales","de":7.84,"a":9.14},
  {"tipo":"contador","hasta":38,"prefijo":"","etiqueta":"PEDIDOS HOY","de":21.68,"tope":23.08,"a":25.35},
  {"tipo":"sticker","texto":"¡A despachar!","de":27.34,"a":29.27}],
 "correcciones":{},"ocultar":[[21.68,22.68]]}
```

`datos/v2-empaque.json`:

```json
{"slug":"v2-empaque","keep":[[1.55,7.60],[9.20,25.95],[27.10,45.70]],"cola":4.0,"difuminar":[],
 "gancho":{"texto":"ASÍ EMPACAMOS UN PEDIDO MAYORISTA","de":1.55,"a":5.00},
 "beats":[
  {"tipo":"paso","num":1,"texto":"Alistamos el pedido","de":9.20,"a":11.70},
  {"tipo":"chip","texto":"Mejores precios","de":17.24,"a":18.60},
  {"tipo":"chip","texto":"Entrega rápida","de":23.54,"a":24.98},
  {"tipo":"paso","num":2,"texto":"Sellamos la caja","de":35.30,"a":41.50}],
 "correcciones":{"5.54":"Binergy","39.42":"bodega,"},"ocultar":[[27.30,27.75],[31.80,34.80]]}
```

- [ ] **Step 2: Escribir las pruebas en `verificar.py datos`**

```python
assert [n.replace(" ", "") for n in marca["numeros"]] == ["3152443105","3148437455","3004468536"]
assert marca["id"] == "106996"

k = [[1.55,7.30],[7.70,25.19]]
assert retime(1.55,k) == 0 and retime(7.50,k) is None
assert abs(retime(7.70,k) - 5.75) < 1e-6 and abs(retime(25.19,k) - 23.24) < 1e-6

# por cada video:
assert not [(b,w) for seg in cfg["keep"] for b in seg for w in words if w["start"] < b < w["end"]]
grupos = agrupar(words, cfg)
textos = [p["t"] for g in grupos for p in g["palabras"]]
assert all(len(g["palabras"]) <= 3 for g in grupos)
assert all(len(g["palabras"]) == 1 or len(" ".join(p["t"] for p in g["palabras"])) <= 18 for g in grupos)
assert "" not in textos and "Vinergy" not in textos and "Ali." not in textos
# solo v3:
assert "3.500" in textos and ".500" not in textos
```

Duración esperada por video (`sum(keep) + cola`): v1 28,32; v2 45,40; v3 27,24.

- [ ] **Step 3: Correr y ver que falla**

Run: `python3 videos/verificar.py datos` → Expected: error al importar `retime` de `armar`.

- [ ] **Step 4: Implementar `retime`, `agrupar` y `base`**

Orden del filtro de video: `fps=30` → `scale=1080:1440:flags=lanczos` → `unsharp=5:5:0.5` → `eq=contrast=1.05:saturation=1.08` → difuminados (`gblur=sigma=18`; las cajas con `split/crop/gblur/overlay`; todos con `enable=between(t,de,a)`) → `trim`+`concat` según `keep`. Difuminar antes de cortar permite usar los tiempos del original.
Audio: `atrim` por tramo con `afade` de 20 ms en cada borde → `concat` → `highpass=f=80,afftdn=nr=10` → `loudnorm=I=-14:TP=-1.5:LRA=11` en dos pasadas → 48 kHz.
Codificación: `libx264 -crf 17 -g 30 -keyint_min 30 -pix_fmt yuv420p`.

Run: `python3 videos/verificar.py datos` → Expected: `OK`.

- [ ] **Step 5: Generar las tres bases y comprobar sincronía**

Run: `python3 videos/armar.py <slug> --solo-base` por cada slug.
Expected con `ffprobe`: 1080×1440, `30/1`, duración = `sum(keep)` ±0,1 s, audio y video difieren < 0,05 s.

- [ ] **Step 6: Revisar la privacidad cuadro por cuadro en V1**

Sacar de `base.mp4` hojas de contacto a 10 fps de los tramos del original 6,5–8,5, 12,5–15,8 y 18,5–26,2 (convertidos con `retime`) y mirarlas a tamaño completo.
Expected: ningún nombre, dirección, ciudad, teléfono ni número de orden legible. Si algo se lee, ajustar `caja`, `de` o `a` y repetir este paso.

---

### Task 2: Plantilla y primer video terminado (`v3-anuncio`)

**Files:**
- Create: `videos/plantilla/index.html`, `videos/plantilla/gsap.min.js` (copia de `~/.hermes/hermes-agent/node_modules/gsap/dist/gsap.min.js`)
- Modify: `videos/armar.py`, `videos/verificar.py`

**Interfaces:**
- Consumes: `retime`, `agrupar`, `base`, `marca.json`.
- Produces:
  - `pagina(cfg: dict, marca: dict) -> Path`: copia la plantilla a `build/<slug>/` y reemplaza `{{DURACION}}`, `{{DURACION_VIDEO}}` y `/*DATOS*/` con `window.DATOS = {duracion, marca, gancho, beats, subtitulos}` en tiempo final.
  - `render(slug: str) -> Path`: `npx --offline hyperframes@0.8.223 render build/<slug> -o build/<slug>/imagen.mp4 --fps 30 --workers 1 --low-memory-mode --quality delivery`; luego `ffmpeg` une el video de `imagen.mp4` con el audio de `base.mp4` (`-af apad -shortest`) en `final/<slug>.mp4` y saca la portada del segundo 1,0.

- [ ] **Step 1: Agregar `verificar.py salida <slug>`**

```python
assert (w, h, fps, vcodec, pix) == (1080, 1920, "30/1", "h264", "yuv420p")
assert (acodec, rate) == ("aac", "48000")
assert abs(dur - (sum(b - a for a, b in cfg["keep"]) + cfg["cola"])) < 0.1
assert -15 <= lufs <= -13 and pico <= -1.0
html = (build / "index.html").read_text()
assert marca["id"] in html and all(n in html for n in marca["numeros"])
# retranscribir el audio final: la primera y la última palabra visible siguen ahí
assert norm(visibles[0]) in oido and norm(visibles[-1]) in oido
```

Run: `uv run --offline --no-project --with faster-whisper python videos/verificar.py salida v3-anuncio` → Expected: FAIL, no existe el final. A faster-whisper hay que pasarle el audio como arreglo numpy `float32` a 16 kHz (su lector de archivos falla con la versión instalada de `av`).

- [ ] **Step 2: Construir la plantilla**

Seguir el contrato de la skill `hyperframes-core` (raíz con `data-composition-id`, línea de tiempo GSAP pausada en `window.__timelines`, `<video muted>` sin elemento de audio). El DOM sale de `window.DATOS`.

| Elemento | Posición | Comportamiento |
|---|---|---|
| Franja de marca | `y 130–230` | Fija: `LUMINA HEALTH` y píldora `Dropi · ID 106996` |
| `gancho` | `y 300–520` | 90 px, blanco sobre acento, entra en 0,3 s |
| `chip`, `paso` | `y 300–420` | Entra desde la izquierda; `paso` lleva número en círculo |
| `contador` | centro, `y 800–1100` | Sube de 0 a `hasta` entre `de` y `tope`, formato `es-CO` |
| `sticker` | `y 900` | Rebote, 110 px, `#FFD23F` |
| `contacto` | panel `y 820–1500` | ID y los 3 números; oculta subtítulos mientras está |
| Subtítulos | `y 1400` | 64 px, contorno negro, palabra actual en `#FFD23F` |
| Cierre (`cola`) | pantalla completa | Marca, lema, `ID DE BODEGA` + `106996` (200 px), `ATENCIÓN` + 3 números (84 px), `Búscanos en Dropi y escríbenos`. Entra en ≤ 0,5 s y queda quieto |

- [ ] **Step 3: Lint y render del anuncio**

Run: `npx --offline hyperframes@0.8.223 lint videos/build/v3-anuncio` → Expected: 0 errores.
Run: `python3 videos/armar.py v3-anuncio` y el `verificar.py salida v3-anuncio` del paso 1 → Expected: `OK`.
Si el render se queda sin memoria: cerrar navegador y otras apps y repetir.

- [ ] **Step 4: Mirar el resultado**

Hoja de contacto a 2 fps de todo el video y un cuadro a tamaño completo del panel de contacto y del cierre.
Expected: números e ID iguales a Global Constraints leídos dígito por dígito; nada fuera del área segura; ningún texto sobre otro; sin cuadros negros.

---

### Task 3: Videos de bodega y empaque, y entrega

**Files:**
- Modify (solo si la revisión lo pide): `videos/datos/{v1-bodega,v2-empaque}.json`, `videos/plantilla/index.html`
- Create: `videos/VERIFICACION.md`

**Interfaces:**
- Consumes: `python3 videos/armar.py <slug>` y `verificar.py salida <slug>`.

- [ ] **Step 1: Renderizar y verificar `v1-bodega`** → Expected: `OK`.
- [ ] **Step 2: Repetir sobre el final de V1 la revisión de privacidad de Task 1, paso 6** → Expected: nada legible.
- [ ] **Step 3: Renderizar y verificar `v2-empaque`** → Expected: `OK`.
- [ ] **Step 4: Mirar ambos como en Task 2, paso 4.** En V2 comprobar que "Alistamos" y "Sellamos" coinciden con lo que se ve.
- [ ] **Step 5: Si cambió la plantilla, volver a renderizar y verificar los tres.**
- [ ] **Step 6: Escribir `VERIFICACION.md`**: rutas finales, resultado de cada comprobación, tramos de subtítulo ocultos y lo no verificado (escucha humana de los cortes y vista en un celular).

---

## Mejoras que dependen de ti (no bloquean)

| Si entregas | Cambia |
|---|---|
| Videos originales del celular (enviados como documento) | Imagen mucho más nítida. Si la duración cambia, se vuelve a transcribir y a ajustar tiempos |
| Logo de Lumina Health | Reemplaza el rótulo de texto |
| Lo que se dice en V2 a los 27,3 s y 31,8–34,8 s, y en V1 a los 21,7 s | Se muestran esos subtítulos |
| Confirmación de que los 3 números tienen WhatsApp | El cierre dice "WhatsApp" en vez de "Atención" |

## Fuera de alcance

Música, efectos de sonido, mejora de imagen con IA (paga y exige subir el video), versiones horizontales o cuadradas y publicación en redes.
