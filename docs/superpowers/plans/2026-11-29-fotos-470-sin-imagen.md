# Fotos para los 470 productos sin imagen — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Que los 470 productos de Dropi que hoy solo tienen «FOTO PENDIENTE» queden con 3 imágenes del mismo producto: una de frente sobre fondo blanco, otra de otro ángulo o de la etiqueta, y un póster promocional. Todas salen de la competencia y de la web, y se ven como miniatura en Dropi.

**Architecture:** Agentes buscan candidatas en tres fuentes (otros proveedores en Dropi, tiendas y web, pantallazos con Claude en Chrome) y las dejan como URL (`https://` o `file://`) en un JSON por fuente. `candidatas_foto.py` arma las hojas. Dos revisores aprueban cada foto y le ponen tipo. Un módulo nuevo, `scripts/imagenes.py`, arma las 3 imágenes finales: completa con variantes de fondo de color, hechas sin IA, cuando faltan fotos distintas. Después se suben por la página de edición, con el procedimiento ya probado más el paso de imagen principal que se descubre en la Tarea 1.

**Tech Stack:** Python 3.12 (biblioteca estándar + Pillow), `unittest`, conector de Dropi `list_products` (solo lectura), WebSearch/WebFetch, Claude en Chrome sobre Brave (pantallazos y página de edición), agentes revisores.

**Spec:** `salida/auditoria_imagenes/AUDITORIA.md`, la lista `salida/auditoria_imagenes/sin_imagen.csv` y el pedido del dueño del 29/11: «no se piden fotos a la bodega; se buscan en la competencia; descarga o pantallazo recortado; si por derechos no se puede, la misma foto con el fondo cambiado a rojo, amarillo o verde; todos con foto, fotos variadas, del mismo producto que vendemos». Reglas de la memoria `dropi-carga-masiva`.

## Global Constraints

- Universo: los 470 códigos de `salida/auditoria_imagenes/sin_imagen.csv`. Su primera imagen en Dropi es el marcador, con MD5 `885e2b1d4fcf51b053a3968dac42b00a`.
- **No se piden fotos a la bodega.** No se usan `PEDIR_FOTOS_*.xlsx` ni `GUIA_FOTOS_BODEGA.txt`.
- **Mismo producto exacto:** misma marca, nombre y línea, mismo contenido neto (ml, g, cápsulas) y el tono o sabor exacto del código. Ante la duda, fuera. Si la misma cifra viene con otra unidad (260 ml frente a 260 g), es error de la lista y se acepta.
- **Prohibido generar o alterar imágenes con IA**: nada de quitar fondo con IA, ni rembg, ni Google Flow, ni upscalers. El cambio de fondo se hace solo con `imagenes.cambiar_fondo`: relleno por color desde los bordes y únicamente si el fondo es liso. El producto no se toca.
- Colores de fondo, exactos: `ROJO = (200, 30, 40)`, `AMARILLO = (245, 200, 40)`, `VERDE = (40, 150, 70)`.
- Salida: cada imagen en 1000×1000 JPG, calidad 90, con el nombre `CODIGO_1.jpg` (frente), `CODIGO_2.jpg` (ángulo o variante) y `CODIGO_3.jpg` (póster o variante), en `salida/fotos470/`.
- **Pósters:** solo imágenes promocionales reales de la marca o de la competencia, sin texto nuevo puesto por nosotros. Se rechaza el póster con cualquier palabra de `excel_dropi.PROHIBIDAS` o `auditoria.RECLAMOS`, con «cura», «trata», «previene», «crece», «anticaída», «adelgaza», «baja de peso», o con un número de registro sanitario que no sea el de `catalogo/invima.csv` con estado `con`.
- Sin logos de otra tienda tapando el producto, sin precios ni marcas de agua sobre el envase. Si la foto se recorta, se recorta solo al producto.
- **Riesgo que asume el dueño:** las fotos de la competencia tienen dueño. Cambiar el fondo baja el riesgo de que se reconozca la foto, pero no la vuelve nuestra. Se guarda la fuente de cada imagen en `catalogo/competencia/fuentes.csv` para poder quitarla si alguien la reclama.
- Consultas: 0,8 s o más entre peticiones a una misma tienda. Ante 403/429 se deja esa tienda; nunca se resuelven captchas. Mercado Libre y las redes, solo por pantallazo en Brave.
- Dropi: como mucho 3 pestañas de agentes a la vez (con 4 se cayó la sesión). Si aparece la página de login, se para y se avisa. En la página de edición solo se tocan las imágenes.
- Nada pasa a público en este plan. Siguen valiendo las reglas de publicación del plan del 28/11. Una variante de fondo de color o un póster no cuentan como foto real distinta.
- La carpeta no es git: antes de reescribir un archivo de `catalogo/`, `python3 scripts/nuevos.py respaldar <archivo>`. Cada tarea anota lo hecho en `salida/auditoria_imagenes/BITACORA.md`. Pruebas: `python3 -m unittest discover -s tests -v`.
- No se tocan `salida/T*`, `salida/P*`, `salida/actualizacion/` ni `catalogo/lotes/lote_*` (son de la otra sesión).

## Review Focus

1. Foto de fondo de color con el producto «comido»: un envase blanco sobre fondo blanco hace que el relleno entre en el envase. `cambiar_fondo` devuelve `None` si el relleno toca más del 60 % de la imagen o el centro (Tarea 2).
2. La misma foto aprobada para dos códigos (tonos o tamaños distintos): ninguno de los dos la usa (`nuevos.compartidas`, Tarea 6).
3. Producto subido sin imagen principal: la miniatura sigue gris aunque tenga 3 fotos. La Tarea 8 verifica con el conector que `gallery` no venga vacío (Tarea 1 da el paso).
4. Pantallazo con la interfaz de la página (botones, precio, barra): los revisores lo rechazan y `imagenes.tres` recorta a la caja del producto con `tres_fotos.contenido` (Tareas 5 y 7).
5. Póster con promesa de salud o con el registro de otro titular: se rechaza en la revisión (Tarea 6) y no hay ningún paso que lo deje pasar.

## Orden y responsables

| Tarea | Qué entrega | Quién |
|---|---|---|
| 0 | Respaldos, bitácora, ledger | Agente |
| 1 | Cómo deja Dropi una imagen principal (y arreglo de los 218 sin miniatura) | Agente en Brave |
| 2 | `scripts/imagenes.py` con pruebas | Agente |
| 3 | Fuente A: otros proveedores en Dropi | 5 agentes (conector, solo lectura) |
| 4 | Fuente B: tiendas y web | `candidatas_foto.py` + 4 agentes web |
| 5 | Fuente C: pantallazos (Mercado Libre, redes, tiendas que bloquean) | 2–3 agentes en Brave |
| 6 | Hojas y revisión doble con tipo de foto | Agentes revisores |
| 7 | Las 3 imágenes por código | Agente + revisión visual de una hoja de control |
| 8 | Subida a Dropi con imagen principal y verificación | ≤ 3 agentes en Brave |
| 9 | Cierre: lo que no tiene foto en ninguna parte, con lo intentado | Agente |

---

### Task 0: Preparación

**Files:** Create: `salida/auditoria_imagenes/BITACORA.md`, `catalogo/competencia/` (carpeta), `.superpowers/sdd/2026-11-29-fotos-470-sin-imagen/progress.md`.

- [ ] **Step 1:** `python3 scripts/nuevos.py respaldar catalogo/fuentes/catalogos.json`.
- [ ] **Step 2:** `cut -d';' -f1 salida/auditoria_imagenes/sin_imagen.csv | tail -n +2 > catalogo/competencia/codigos.txt` y comprobar `wc -l` = 470.
- [ ] **Step 3:** Anotar en la bitácora la hora, 470 códigos, 1370 activos y el respaldo.

### Task 1: Imagen principal en Dropi

Hoy 218 productos tienen fotos reales pero el conector devuelve `gallery[0]` y el listado de Dropi muestra miniatura gris. Por ejemplo, EDV004 (id 2365754) tiene 3 jpg y `gallery` vacío, y LIS024 (id 2365906) sí tiene `gallery`. Esto les pasaría también a los 470.

**Files:** Modify: `.superpowers/sdd/2026-11-29-fotos-470-sin-imagen/fotos-dropi-brief.md` (copia del brief del 28/11 con el paso nuevo). Memoria `dropi-carga-masiva`. Create: `salida/auditoria_imagenes/principal_hechos.txt`.

- [ ] **Step 1:** En Brave, abrir la edición de EDV004 y de LIS024 y comparar la pestaña «Imagen del producto»: orden, marca de principal y botones de cada tarjeta. Antes de «Guardar», registrar con un parche de `XMLHttpRequest.prototype.send` el cuerpo del guardado (sin cookies ni token) y comparar en qué se diferencia la imagen principal (campo `main`, `principal` u orden).
- [ ] **Step 2:** Probar el cambio mínimo que deja `gallery` lleno en EDV004: marcar la principal, reordenar o volver a subir la primera. Pasa si `list_products search="Full Mach"` devuelve `gallery[1]` con un jpg del producto.
- [ ] **Step 3:** Escribir el procedimiento como paso nuevo del brief de subida y en la memoria. Aplicarlo a los 218 (lista: los de `listado_20261129_final.jsonl` con `fotos` vacío). Anotar cada uno en `principal_hechos.txt`.
- [ ] **Step 4:** Pasa cuando una relectura completa con el conector da 0 productos con `gallery` vacío, sin contar los 470.

### Task 2: `scripts/imagenes.py`

**Files:** Create: `scripts/imagenes.py`, `tests/test_imagenes.py`.

**Interfaces:**
- Consumes: `nuevos.cuadrar(im, caja=None) -> Image` (1000×1000 sobre blanco), `tres_fotos.contenido(im) -> (x0, y0, x1, y1)`, `tres_fotos.acercamientos(caja) -> [(x, y, w, h), (x, y, w, h)]`, `aplicar_lotes.bajar(url) -> (url, bytes|None, Image|None)` (con `file://` también funciona).
- Produces:
  - `ROJO, AMARILLO, VERDE`: tuplas RGB (valores en Global Constraints).
  - `fondo_liso(im: Image) -> bool`: la franja del borde (3 % de cada lado) tiene desviación estándar ≤ 12 en cada canal.
  - `cambiar_fondo(im: Image, color: tuple) -> Image | None`: con `ImageDraw.floodfill`, rellena desde las 4 esquinas con tolerancia 24 sobre el color del borde y devuelve 1000×1000. Da `None` si no hay `fondo_liso`, si se rellena más del 60 % de los píxeles o si el píxel central cambia.
  - `tres(reales: list[Image], poster: Image | None) -> tuple[list[Image], list[str]]`: siempre 3 imágenes y la etiqueta de cada una (`real`, `poster`, `fondo_rojo`, `fondo_amarillo`, `fondo_verde`, `acercamiento`). Orden de relleno: 1) `cuadrar(reales[0])`, recortada a `contenido` si es pantallazo; 2) `reales[1]` si existe, si no `cambiar_fondo(reales[0], ROJO)`, y si da `None`, el primer acercamiento; 3) el `poster` si existe, si no `reales[2]`, si no `cambiar_fondo(reales[0], AMARILLO)`, luego `VERDE`, y por último el segundo acercamiento.
  - CLI `python3 scripts/imagenes.py armar <aprobadas.json> <salida_dir>`: con `aprobadas.json = {codigo: {"frente": [url], "angulo": [url], "poster": [url]}}` escribe `CODIGO_1..3.jpg` y `salida_dir/armadas.json = {codigo: {"archivos": [...], "tipos": [...], "reales": n}}`.

- [ ] **Step 1: Pruebas que fallan** (`tests/test_imagenes.py`, empieza con `sys.path.insert(0, 'scripts')`):

```python
def frasco(fondo=(255, 255, 255)):
    im = Image.new('RGB', (600, 800), fondo); ImageDraw.Draw(im).rectangle((200, 150, 400, 700), fill=(20, 60, 160)); return im
def test_fondo_liso(self):
    self.assertTrue(fondo_liso(frasco()))
    ruido = Image.effect_noise((600, 800), 80).convert('RGB'); self.assertFalse(fondo_liso(ruido))
def test_cambiar_fondo_no_toca_producto(self):
    r = cambiar_fondo(frasco(), ROJO)
    self.assertEqual(r.size, (1000, 1000)); self.assertEqual(r.getpixel((5, 5)), ROJO)
    self.assertEqual(r.getpixel((500, 500)), (20, 60, 160))
def test_cambiar_fondo_rechaza_envase_blanco(self):
    im = Image.new('RGB', (600, 800), 'white'); ImageDraw.Draw(im).rectangle((200, 150, 400, 700), outline=(250, 250, 250))
    self.assertIsNone(cambiar_fondo(im, VERDE))
def test_tres_con_una_real(self):
    fotos, tipos = tres([frasco()], None)
    self.assertEqual(len(fotos), 3); self.assertEqual(tipos, ['real', 'fondo_rojo', 'fondo_amarillo'])
    self.assertTrue(all(f.size == (1000, 1000) for f in fotos))
def test_tres_con_poster(self):
    _, tipos = tres([frasco(), frasco((240, 240, 240))], frasco((255, 230, 0)))
    self.assertEqual(tipos, ['real', 'real', 'poster'])
def test_tres_sin_fondo_liso(self):
    _, tipos = tres([Image.effect_noise((600, 800), 80).convert('RGB')], None)
    self.assertEqual(tipos, ['real', 'acercamiento', 'acercamiento'])
```

- [ ] **Step 2:** `python3 -m unittest tests.test_imagenes -v` → fallan (módulo inexistente).
- [ ] **Step 3:** Implementar las firmas de arriba.
- [ ] **Step 4:** Suite completa en verde.

### Task 3: Fuente A — otros proveedores en Dropi

El mismo producto suele estar publicado por otros proveedores, con fotos. El conector `list_products` sin `supplier_id` busca en todo el catálogo de Dropi y trae `gallery` (urlS3, descargable).

**Files:** Create: `catalogo/competencia/dropi_X.json` (uno por agente) = `{codigo: [[url_imagen, "dropi:<id>:<nombre>"], …]}`.

- [ ] **Step 1:** Partir `codigos.txt` en 5 listas de unas 94 (`catalogo/competencia/lista_dropi_X.txt`, con `CODIGO<TAB>nombre bodega<TAB>marca`, la marca desde `marcas.marca`).
- [ ] **Step 2:** 5 agentes (sonnet). Cada uno, por código, hace hasta 2 búsquedas `list_products(search=<palabra distintiva>, page_size=50)`: primero el nombre del producto (p. ej. «Biotina») y después la marca. Se excluyen los resultados con `supplier_id = 1037502`. Solo cuenta un resultado cuyo nombre coincida en producto y presentación, y de ahí guarda todas sus urls de `gallery`. No copia productos en la respuesta.
- [ ] **Step 3:** Anotar cuántos códigos tienen al menos una url.

### Task 4: Fuente B — tiendas y web

**Files:** Create: `catalogo/competencia/web_X.json` (mismo formato que `listas_nuevas/web_urls_*.json`).

- [ ] **Step 1:** `python3 scripts/candidatas_foto.py catalogo/competencia/codigos.txt catalogo/competencia/cand_tiendas` (cruza los 7.104 registros de `catalogos.json`). Anotar `sin_candidatas`.
- [ ] **Step 2:** Para los códigos sin nada en A ni en B1: 4 agentes web con el brief `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/web-fotos-brief.md`, con dos cambios. Hasta 3 búsquedas por código y **cobertura completa de la lista**: no vale parar por una muestra. Y deben anotar también los pósters promocionales que encuentren, en la misma lista de urls.
- [ ] **Step 3:** Las páginas que dan 403 o no tienen extensión de imagen se anotan en `catalogo/competencia/para_pantallazo.json = {codigo: [url_pagina, …]}` y pasan a la Tarea 5.

### Task 5: Fuente C — pantallazos en Brave

**Files:** Create: `catalogo/competencia/pantallazos/CODIGO_n.png`, `catalogo/competencia/pantallazos.json = {codigo: [["file:///…/CODIGO_n.png", url_pagina], …]}`.

- [ ] **Step 1:** Lista: `para_pantallazo.json` más los códigos que siguen sin ninguna candidata tras A y B. A estos se les busca en Mercado Libre (`listado.mercadolibre.com.co/<nombre>`), en la cuenta de Instagram o Facebook de la marca y en el buscador de imágenes, abiertos en Brave.
- [ ] **Step 2:** 2–3 agentes, cada uno en su propia pestaña. Abren la página, agrandan la foto del producto (clic en la galería) y la capturan con `computer` → `zoom` sobre la región de la foto y `save_to_disk: true`. Luego copian el archivo guardado a `pantallazos/CODIGO_n.png`. Hasta 4 capturas distintas por código, incluido un póster si lo hay. Si sale login, captcha o bloqueo: se salta.
- [ ] **Step 3:** Anotar cuántos códigos quedaron con al menos un pantallazo.

### Task 6: Hojas y revisión doble con tipo

**Files:** Create: `catalogo/competencia/todas.json` (unión de A, B y C con el formato `{codigo: [[url, pagina]]}`), `catalogo/competencia/hojas/` (salida de `candidatas_foto.py`), `catalogo/competencia/rev1_X.json`, `rev2_X.json`, `catalogo/competencia/aprobadas.json`, `catalogo/competencia/fuentes.csv` (`codigo;archivo;url;pagina;tipo`).

- [ ] **Step 1:** `python3 scripts/candidatas_foto.py catalogo/competencia/codigos.txt catalogo/competencia/hojas catalogo/competencia/todas.json` (ya pide 0,8 s por tienda y deja fuera las de menos de 500 px).
- [ ] **Step 2:** Primera revisión, un agente por cada 10 hojas (máximo 8). Usan las reglas `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-7-brief.md` y `task-7-brief-rev2.md`, más esto: cada foto aprobada lleva tipo `frente` (envase de frente, fondo blanco o liso), `angulo` (otro lado, reverso, etiqueta, tabla, o el producto en uso sin otra marca) o `poster` (pieza promocional real que pase la regla de pósters de Global Constraints). Formato: `{codigo: {"frente": [n], "angulo": [n], "poster": [n], "fuera": [[n, motivo]]}}`.
- [ ] **Step 3:** Segunda revisión a ciegas sobre el 100 % de lo aprobado. Solo queda lo que aprueban los dos, con el tipo del segundo revisor.
- [ ] **Step 4:** Quitar las fotos que `nuevos.compartidas` marca entre códigos distintos. Escribir `aprobadas.json` (urls, no números) y `fuentes.csv`. Anotar cuántos códigos quedan con 3+, 1–2 y 0 fotos aprobadas, y cuántos con póster.

### Task 7: Las 3 imágenes por código

**Files:** Create: `salida/fotos470/CODIGO_1..3.jpg`, `salida/fotos470/armadas.json`, `salida/fotos470/control_NN.jpg` (hojas de control de 12 códigos).

- [ ] **Step 1:** `python3 scripts/imagenes.py armar catalogo/competencia/aprobadas.json salida/fotos470`.
- [ ] **Step 2:** Armar hojas de control con las 3 imágenes de cada código (las de `candidatas_foto` sirven de modelo). Un agente revisa todas: producto entero y sin «comer» por el fondo, sin interfaz de página, sin precio ni marca de agua. Lo que falle se rehace con otra foto o queda con acercamiento (se anota).
- [ ] **Step 3:** Pasa si cada código de `aprobadas.json` con al menos una foto tiene exactamente 3 archivos 1000×1000.

### Task 8: Subida a Dropi y verificación

**Files:** Create: `salida/fotos470/trabajo_X.json` (`[{codigo, id, archivos}]`, los ids de `listado_20261129_final.jsonl`), `salida/fotos470/hechos.txt`.

- [ ] **Step 1:** Hasta 3 agentes, cada uno en su pestaña, con el brief de subida (procedimiento del 28/11 más el paso de imagen principal de la Tarea 1). Antes de guardar, comprueban que en el panel quedan exactamente 3 imágenes nuevas. El diálogo «¿Todo listo?» se confirma por JS.
- [ ] **Step 2:** Relectura completa con el conector, con un agente lector y `python3 scripts/registro_agente.py <agentId> catalogo/auditoria/listado_<fecha>.jsonl`. Volver a sacar el MD5 de la primera imagen de cada código subido. Pasa si ninguno da `885e2b1d4fcf51b053a3968dac42b00a`, ninguno trae `gallery` vacío, y precio, stock y privacidad son los mismos de antes.
- [ ] **Step 3:** Abrir 10 al azar en la página de edición y confirmar que las 3 fotos se ven y son del producto.

### Task 9: Cierre

**Files:** Create: `salida/auditoria_imagenes/SIN_FOTO_FINAL.csv` (`codigo;producto;laboratorio;fuentes_intentadas;motivo`).

- [ ] **Step 1:** Los códigos que siguen sin ninguna foto en las tres fuentes van a `SIN_FOTO_FINAL.csv`, con lo que se intentó.
- [ ] **Step 2:** Bitácora con números: subidos, con 3 reales, con variantes de fondo, con póster, sin foto. Memoria `dropi-carga-masiva` con lo nuevo (imagen principal, pantallazos).
- [ ] **Step 3:** Mensaje corto al dueño con esos números.

## Criterios de cierre

- Cada uno de los 470 está subido con 3 imágenes del mismo producto, con miniatura visible en Dropi, o aparece en `SIN_FOTO_FINAL.csv` con lo intentado.
- 0 productos con `gallery` vacío en el conector (los 218 de la Tarea 1 incluidos).
- Ninguna imagen generada o alterada con IA. Toda variante de fondo sale de `imagenes.cambiar_fondo` y queda anotada en `armadas.json`.
- `fuentes.csv` dice de dónde salió cada imagen.
- Precio, stock y privacidad sin cambios; pruebas en verde.
