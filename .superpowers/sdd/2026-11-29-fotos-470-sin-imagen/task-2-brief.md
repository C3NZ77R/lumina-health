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

## Contexto del controlador
- Proyecto /home/camilo/Escritorio/lumina health (no es git). Solo creas `scripts/imagenes.py` y `tests/test_imagenes.py`; no modificas otros archivos.
- Importa lo existente tal cual: `from nuevos import cuadrar`, `from tres_fotos import contenido, acercamientos`, `from aplicar_lotes import bajar`. Mira sus firmas en esos archivos.
- La parte de recortar «a contenido si es pantallazo»: aplica `contenido` a toda `reales[0]` siempre antes de cuadrar (en fondos lisos no cambia nada).
- Para `armar`: lee urls con `bajar`; las `file://` también. Solo biblioteca estándar + Pillow.
- Prueba primero (que fallen), luego código; suite completa en verde (`python3 -m unittest discover -s tests -v`).
- No uses subagentes. Reporte en `.superpowers/sdd/2026-11-29-fotos-470-sin-imagen/task-2-report.md`; devuelve solo estado y una línea de pruebas.
