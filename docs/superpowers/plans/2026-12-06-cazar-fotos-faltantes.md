# Cazar las fotos que faltan Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Que cada producto de Dropi con imagen gris quede con 3 fotos reales del mismo producto, o con una lista de dónde se buscó y no apareció.

**Architecture:** Primero se aprovecha lo que ya está en casa (fotos aprobadas sin subir y el archivo de Juan). Luego se busca por capas, de la fuente más confiable a la más ruidosa, y cada producto sale de la cola apenas tiene una foto aprobada. Todo queda en un solo registro por código y fuente, para no buscar dos veces en el mismo sitio.

**Tech Stack:** Python 3.12 + Pillow, `unittest`, scripts existentes (`catalogos.py`, `candidatas_foto.py`, `fotos_aprobadas.py`, `completar_tres.py`), WebSearch/WebFetch, Claude en Chrome sobre Brave, conectores de Dropi, Drive y Gmail.

**Spec:** pedido del dueño del 06/12/2026 («buscar en todo lugar que estén las fotos de los productos que faltan, en todos los rincones de internet»). Antecedentes: `2026-11-29-fotos-470-sin-imagen.md` y `docs/auditoria/2026-12-04-cierre.md`.

## Punto de partida (auditoría del 05/12, `salida/bodega_fotos_2026-12-05/auditoria.json`)

| Grupo | Códigos | Qué son |
|---|---|---|
| `por_subir` | 31 | Fotos aprobadas y guardadas en `salida/`; la auditoría los da sin subir (3 aparecen en algún `hechos.txt`) |
| `revisar` | 5 | Foto con duda |
| `duda_presentacion` | 4 | Foto de otro tamaño o presentación |
| `bodega` | 382 | Sin foto encontrada: HRB 62, LIS 42, FRE 40, BOT 28, LED 27, EDV 25, 3QS 24, JQN 22, NLB 19, NMD 18, FUN 17, SIS 15, MRL 10, FIT 9, HTY 8, PRO 8, NTF 6, BIO 2 |

Son 418 códigos únicos. No se ha vuelto a comprobar contra Dropi el 06/12.

Ya se buscó en unas 80 direcciones (tiendas de laboratorio, droguerías, Falabella, Mercado Libre). **Sin probar** según los registros revisados: el PowerPoint de Juan, Drive y Gmail, redes sociales de laboratorios y tiendas, copias antiguas en Wayback Machine, tiendas de otros países, búsqueda inversa por imagen y pedirlas al laboratorio.

## Global Constraints

- **Mismo producto exacto:** marca, nombre, línea, contenido neto, sabor o tono. Ante la duda, fuera.
- Fotos reales. Nada generado ni alterado con IA. Completar a 3 solo con acercamientos de una foto real.
- Sin precio, logo ni marca de agua de otra tienda sobre la imagen.
- Cada foto guarda su fuente en `catalogo/competencia/fuentes.csv` (`codigo;tipo;url;pagina`).
- Las fotos de terceros tienen dueño. El riesgo de usarlas lo decide el dueño; si alguien reclama, se quita por la fuente guardada.
- Ante captcha, 403 o 429 se deja el sitio. 0,8 s mínimo entre peticiones al mismo dominio.
- Descargar el archivo de Juan, leer chats, o enviar mensajes a laboratorios requiere el sí del dueño.
- Máximo 2 agentes en segundo plano y 1 en el navegador (5,7 GB de RAM).
- En Dropi solo se tocan imágenes, y siempre queda una principal.

## Review Focus

1. Misma foto asignada a dos tamaños o tonos: ninguno la usa.
2. Envase con diseño viejo: se marca y no se usa si el nuevo cambió el nombre o el contenido.
3. Foto de caja sin el frasco, o muestrario de color en tintes: no cuenta como foto del producto.
4. Un agente repite un sitio ya descartado: el registro lo impide.
5. Producto subido sin imagen principal: la miniatura sigue gris.

---

### Task 1: Universo real y registro de búsqueda

**Files:** Create: `scripts/cazar.py`, `tests/test_cazar.py`, `catalogo/competencia/busqueda.csv`, `catalogo/competencia/cola.txt`

**Interfaces:** Produces:
- `anotar(codigo: str, fuente: str, resultado: str, url: str = '') -> None` agrega fila `codigo;fuente;resultado;url;fecha`; `resultado` es `candidata`, `nada` o `bloqueado`.
- `pendientes(fuente: str) -> list[str]`: códigos de `cola.txt` sin foto aprobada y sin fila para esa fuente.
- `coincide(titulo: str, nombre_bodega: str) -> bool`: usa `catalogos.cantidades` y `catalogos.compatibles`.

- [ ] **Step 1:** Escribir pruebas: `coincide('Aceite de Romero Lissia 55 ml', 'ACEITE ROMERO LISSIA X115ML') is False`; igual con 115 ml es `True`; tras `anotar('HRB001','web','nada')`, `'HRB001' not in pendientes('web')`.
- [ ] **Step 2:** `python3 -m unittest tests.test_cazar -v`. Expected: FAIL.
- [ ] **Step 3:** Implementar las tres funciones. Repetir pruebas. Expected: PASS.
- [ ] **Step 4:** Releer Dropi completo con el conector (`start_data` es el número de página, `page_size` 100) y marcar los que tengan imagen gris o `gallery` vacío. Escribir `cola.txt`. Expected: número cercano a 418; anotar la diferencia.

### Task 2: Subir lo que ya está encontrado

**Interfaces:** Consumes: `cola.txt`; códigos `por_subir`, `revisar`, `duda_presentacion`.

- [x] **Step 1:** Cruzar los 31 `por_subir` con `cola.txt`; subir solo los que sigan grises.
- [x] **Step 2:** Mirar cada foto antes de subirla y subirla por la página de edición (procedimiento en la memoria `dropi-carga-masiva`).
- [x] **Step 3:** Verificar con el conector que `gallery` no venga vacío. (06/12: 27 subidos y 4 ya tenían; conector revocado, miniatura principal verificada en el listado web.)
- [ ] **Step 4:** Revisar los 9 de duda en una hoja; aprobar o devolver a la cola.

### Task 3: El PowerPoint de Juan (pidió subir imágenes de 264 productos)

- [ ] **Step 1:** Pedir permiso para descargarlo (unos 70 MB, grupo Logística Lumina Health) a una carpeta vacía del scratchpad.
- [ ] **Step 2:** Abrirlo con `python3 -I` y `zipfile`: sacar `ppt/media/*` y, por diapositiva, el texto y las imágenes que referencia (`ppt/slides/_rels`). Expected: `indice.json` `{diapositiva: {texto, imagenes}}`.
- [ ] **Step 3:** Cruzar cada texto con `cola.txt` usando `coincide`; lo que no cruce solo, a hoja de revisión.
- [ ] **Step 4:** Revisar calidad (mínimo 500 px de lado) y origen: descartar las generadas o con marca de otra tienda.

### Task 4: Rincones propios del negocio

- [ ] **Step 1:** Disco: buscar imágenes y PDF con nombres de producto o laboratorio en `~/Descargas`, `~/Escritorio`, `~/Imágenes`.
- [ ] **Step 2:** Drive (conector, solo lectura): catálogos, listas de precios con foto, carpetas de laboratorios.
- [ ] **Step 3:** Gmail (conector, solo lectura): adjuntos de laboratorios y de la bodega.
- [ ] **Step 4:** WhatsApp, con permiso y solo los chats que el dueño nombre: catálogos y fotos que hayan mandado bodega, Juan u Ossa.
- [ ] **Step 5:** `anotar` cada código buscado.

### Task 5: El fabricante, por todos sus canales

Un bloque por laboratorio, en orden de faltantes (HRB, LIS, FRE, BOT, LED, EDV, 3QS, JQN, NLB, NMD, FUN, SIS, MRL, FIT, HTY, PRO, NTF, BIO).

- [ ] **Step 1:** Web oficial completa: `/wp-json/wc/store/v1/products`, `/products.json`, `/sitemap.xml`, y PDF de catálogo (`site:dominio filetype:pdf`).
- [ ] **Step 2:** Wayback Machine del mismo dominio (sirve para webs caídas, como Edervit en renovación).
- [ ] **Step 3:** Instagram, Facebook, TikTok, YouTube y catálogo de WhatsApp Business del laboratorio, mirando en Brave.
- [ ] **Step 4:** Distribuidores autorizados que la marca mencione.
- [ ] **Step 5:** Anotar contacto del laboratorio para la Task 9.

### Task 6: Tiendas y mercados, en Colombia y afuera

- [ ] **Step 1:** Droguerías y naturistas nuevas, que no estén ya en `catalogo/fuentes`; descubrirlas buscando `"<marca>" naturista tienda` por ciudad (Bogotá, Medellín, Cali, Pasto, Barranquilla, Bucaramanga, Pereira, Cúcuta).
- [ ] **Step 2:** Agregarlas a un JSON como `tiendas_nuevos.json` y correr `python3 scripts/catalogos.py bajar <lista.json>`.
- [ ] **Step 3:** Mercado Libre Colombia, Falabella, Éxito, Rappi, Shopee, TikTok Shop, por pantalla en Brave y producto por producto.
- [ ] **Step 4:** Los mismos nombres en Ecuador, Perú, México y Estados Unidos (Mercado Libre, Amazon, eBay), exigiendo la misma etiqueta.
- [ ] **Step 5:** Catálogo general de Dropi visto desde la web como dropshipper, si la cuenta lo permite (el conector solo muestra lo nuestro).

### Task 7: Buscadores y búsqueda inversa

- [ ] **Step 1:** Por código pendiente, cuatro consultas: nombre exacto entre comillas; nombre sin abreviaturas; marca + ingrediente + contenido; variantes de escritura (HERBEATS/HERBEAS).
- [ ] **Step 2:** En Google Imágenes, Bing, DuckDuckGo, Yandex y Pinterest. Dejar de buscar un código apenas haya candidata válida.
- [ ] **Step 3:** Búsqueda inversa con Google Lens cuando exista una foto pequeña o borrosa, para hallar la grande.
- [ ] **Step 4:** Si la etiqueta o la lista trae código de barras, buscar el número.
- [ ] **Step 5:** `anotar` el resultado de cada buscador.

### Task 8: Revisión, armado y subida (después de cada tanda de 40 códigos)

**Interfaces:** Consumes: candidatas anotadas. Produces: `catalogo/fotos_dropi/<CODIGO>/1.jpg…3.jpg`.

- [ ] **Step 1:** `python3 scripts/candidatas_foto.py <codigos.txt> <salida> <urls.json>` para armar las hojas.
- [ ] **Step 2:** Dos revisiones independientes; entra solo lo que ambas aprueben.
- [ ] **Step 3:** `python3 scripts/fotos_aprobadas.py` y `python3 scripts/completar_tres.py`.
- [ ] **Step 4:** Subir a Dropi y verificar principal con el conector.
- [ ] **Step 5:** Poner las mismas fotos en Shopify y actualizar `fuentes.csv`.

### Task 9: Lo que no está en internet

- [ ] **Step 1:** Excel por laboratorio con los códigos que quedaron y las fuentes ya probadas.
- [ ] **Step 2:** Redactar el mensaje para pedir el banco de fotos a cada laboratorio; lo envía el dueño o se envía con su sí.
- [ ] **Step 3:** Regenerar el PDF de bodega (`python3 scripts/fotos_bodega_pdf.py <registro.jsonl>`) solo con el resto, para una jornada de fotos con el celular.
- [ ] **Step 4:** Informe final: cuántos quedaron con foto, de qué fuente, y cuántos no.

---

## Orden recomendado

Tasks 1, 2 y 3 primero: usan material que ya existe. Después 4, 5, 6 y 7, y la 8 va corriendo por tandas. La 9 cierra; el mensaje a los laboratorios conviene mandarlo desde el día 1 porque tardan en responder.
