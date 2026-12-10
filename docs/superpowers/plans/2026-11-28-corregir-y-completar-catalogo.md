# Corregir y completar el catálogo en Dropi — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dejar sin errores conocidos lo publicado en Dropi y subir las referencias restantes con textos fieles a la etiqueta y fotos reales.

**Architecture:** Los scripts de `scripts/` se mantienen; se les antepone una sola compuerta de validación (`compuerta.py`), una sola fuente de «qué está publicado» (`dropi.py`) y escrituras con respaldo (`estado.py`). Las fotos salen en este orden: fichas ya guardadas, candidatas ya descargadas, búsqueda web, bodega. Dropi se modifica a mano o por carga masiva; el conector solo lee.

**Tech Stack:** Python 3.12 (biblioteca estándar + Pillow 12), `unittest`, git, conector de Dropi (lectura), agentes con revisión visual.

**Spec:** `docs/auditoria/2026-11-28-informe.md` (evidencia en `catalogo/auditoria/`).

## Global Constraints

- `SKU` = código de bodega. `STOCK = 300`. `ID BODEGA = 106996`. `CATEGORIA = 'Salud'`.
- Ganancia mínima: `nuestro_precio - precio_bodega >= 3000`.
- Nombre: máximo 39 caracteres, sin perder cantidad ni presentación.
- Mínimo 3 imágenes por fila; cada enlace termina en `.jpg .jpeg .png .webp .gif` y no contiene comas.
- Descripción: 300 a 2500 caracteres (150 si `ficha_corta`); solo lo que dice la etiqueta o una fuente citada.
- Leyenda suplemento (exacta): `Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.`
- Leyenda medicamento (exacta): `Es un medicamento. No exceder su consumo. Leer indicaciones y contraindicaciones. Si los síntomas persisten, consultar al médico.`
- Ningún número de registro en el texto salvo el de `catalogo/invima.csv` con estado `con`.
- Privado: estado distinto de `con`, código en `catalogo/privados.txt`, medicamento `INVIMA …M`, venta con fórmula, registro vencido o «FOTO PENDIENTE».
- NLB040 no se sube nunca. Los códigos terminados en `B` no se suben sin el código real.
- Imágenes de producto: solo fotografías reales de la misma referencia y presentación. Prohibido generarlas o alterarlas con IA. Un acercamiento de la misma foto sirve para completar la carga, pero la ficha queda anotada como pendiente de fotos.
- Consultas a tiendas: 0,8 s o más entre peticiones, una pasada por tienda; ante 429 se detiene esa tienda hasta otro día; nunca resolver captchas ni consultar buscadores con scripts.
- No enviar correo ni datos personales del dueño a servicios externos.
- Sin dependencias nuevas. Pruebas: `python3 -m unittest discover -s tests -v`; los `assert` de módulo existentes deben seguir pasando.

## Review Focus

1. Listado de Dropi a medias o viejo: ningún generador escribe nada (Tarea 4).
2. Red caída o disco lleno al regenerar: los archivos por subir quedan como estaban (Tarea 5).
3. Precio escrito `12.500`: se rechaza, no se lee como 12 (Tarea 5).
4. Promesa de salud conjugada o en el nombre: la fila no sale (Tarea 2).
5. La misma foto en dos códigos o foto con nombre de código inexistente: se rechaza (Tarea 9).

## Orden y tamaño

| Tarea | Qué entrega | Quién | Cuándo |
|---|---|---|---|
| 0 | Dropi corregido en lo urgente | Dueño | Hoy |
| 1–5 | Programas que no publican errores ni pierden datos | Agente | Antes de la siguiente carga |
| 6–7 | Registros y textos revisados | Agente + etiqueta física | Antes de publicar como público |
| 8 | 36 referencias con fotos ya guardadas | Agente | Primera ronda de fotos |
| 9 | Ingreso de fotos de bodega | Agente | Antes de pedir fotos |
| 10 | 335 referencias con candidatas | Agente | Segunda ronda |
| 11 | 169 referencias buscadas en la web (cerca de 1,5 millones de tokens, estimado) | Agente | Tercera ronda |
| 12 | Fotos de bodega para el resto | Bodega | En paralelo desde la ronda 1 |
| 13 | Cargas y verificación | Agente prepara, dueño sube | Tras cada ronda |
| 14 | Referencias nuevas (hasta 3.000) | Bodega entrega, agente procesa | Cuando lleguen las listas |

## Decisiones del dueño

- **D1 (antes de la Tarea 9, paso 5):** dónde se alojan las fotos propias: (a) subirlas a mano en cada producto de Dropi, o (b) un almacenamiento propio con enlace público. Recomendado: (b) desde 30 productos en adelante. Publicar imágenes en un servicio externo requiere su visto bueno.
- **D2 (Tarea 6):** qué hacer con registros sin foto de etiqueta. Recomendado: dejarlos privados.
- **D3 (Tarea 7):** un asesor regulatorio confirma cómo publicar indicaciones de fitoterapéuticos. Hasta entonces, esos productos van privados.

---

### Task 0: Correcciones urgentes en Dropi (manual)

**Files:** leer `salida/CORREGIR_EN_DROPI.html`, `salida/fotos_reemplazo/LEEME.txt`.

- [ ] **Step 1:** Poner privados HTY045 y FUN032.
- [ ] **Step 2:** Comparar sus textos nuevos con el envase, pegarlos y volver a publicar solo si coinciden.
- [ ] **Step 3:** Corregir NTF002, FUN054, SIS016, FRE032 y FRE203 (FRE203: si la caja dice `NSOC55815-13CO`, dejar privado).
- [ ] **Step 4:** Pedir constancia de renovación de SIS016 (vence 2026-12-22), FUN026 (2026-12-16) y SIS092 (2027-01-19); sin constancia, privados antes de esa fecha.
- [ ] **Step 5:** Poner SKU y stock 300 a los productos ID 2359297 y 2359288; revisar si 2359297 repite HTY056.
- [ ] **Step 6:** Corregir los 10 textos restantes y las fotos de los 15 públicos señalados; luego las de los privados.
- [ ] **Step 7:** Pedir al agente que relea Dropi. Pasa si los dos productos manuales muestran SKU y HTY045 contiene «hipotiroidismo».

### Task 1: Respaldo y control de versiones

**Files:** Create: `.gitignore`, `scripts/estado.py`, `tests/test_estado.py`. Modify: `scripts/auditoria.py:36-38`.

**Interfaces:**
- Produces: `estado.guardar(ruta: str | Path, datos: str | bytes) -> None` (copia previa en `catalogo/respaldos/<nombre>.<AAAAmmdd-HHMMSS-ffffff>`, escritura a temporal en la misma carpeta y `os.replace`; `str` se escribe en UTF-8).

- [ ] **Step 1:** `.gitignore` con `catalogo/imagenes/`, `catalogo/respaldos/`, `catalogo/fuentes/catalogos*.json`, `videos/`, `__pycache__/`.
- [ ] **Step 2:** `git init && git add -A && git commit -m "chore: estado auditado del catálogo"`.
- [ ] **Step 3: Prueba que falla**

```python
def test_guardar_respalda_y_no_trunca_si_falla(self):
    estado.guardar(self.f, 'uno'); estado.guardar(self.f, 'dos')
    self.assertEqual(self.f.read_text(), 'dos')
    self.assertEqual([p.read_text() for p in self.respaldos()], ['uno'])
    with mock.patch('os.replace', side_effect=OSError):
        self.assertRaises(OSError, estado.guardar, self.f, 'tres')
    self.assertEqual(self.f.read_text(), 'dos')
```

- [ ] **Step 4:** Implementar `guardar`. La carpeta de respaldos se resuelve contra la raíz del proyecto y se puede cambiar con el atributo `estado.RESPALDOS` en las pruebas.
- [ ] **Step 5:** Mover la autocomprobación de `auditoria.py` bajo `__main__` usando `tempfile.NamedTemporaryFile`.
- [ ] **Step 6:** Pruebas en verde y `git commit -m "feat: escrituras con respaldo"`.

### Task 2: Filtro de promesas de salud y de registros ajenos

**Files:** Create: `scripts/reglas.py`, `tests/test_reglas.py`. Modify: `scripts/excel_dropi.py:23-25,30-55`.

**Interfaces:**
- Consumes: `invima.FORMATOS`.
- Produces: `reglas.reclamos(texto: str, registro: str, indicacion: str = '') -> list[str]`; `reglas.registros_ajenos(texto: str, inv: dict) -> list[str]`.

Reglas: los verbos de curar, tratar, prevenir, aliviar, eliminar, combatir, adelgazar y quemar grasa (con sus conjugaciones y derivados como `antiartrítico`) nunca pasan. Los nombres de enfermedades solo pasan en frases que empiezan por `Contraindicaciones`, `Advertencias`, `Precaución`, `Interacciones`, `Hipersensibilidad`, `No debe` o `No consumir`. `indicacion` es el texto literal de la etiqueta, guardado en el campo `indicacion_aprobada` de la ficha junto con `indicacion_foto`; se descuenta antes de revisar solo si el registro empieza por `PFM` o `PFT`.

- [ ] **Step 1: Pruebas que fallan**

```python
def test_promesas(self):
    for t in ('Estas hierbas curan y tratan la diabetes.', 'Previenen el cáncer y eliminan toxinas.',
              'Adelgazante que quemagrasa.', 'Alivia la artritis, controla la hipertensión.', 'Artrisan Antiartritico Blist x20'):
        self.assertTrue(reclamos(t, 'SD2021-0004574'), t)

def test_textos_legitimos(self):
    for t in (LEY_SD, LEY_MEDICAMENTO, 'Consumir antes de la fecha indicada.', 'Contraindicaciones: hipertensión y ansiedad.',
              'No debe ingerirse en casos de hipotiroidismo.', 'Cúrcuma en polvo.'):
        self.assertEqual(reclamos(t, 'SD2021-0004574'), [], t)

def test_indicacion_aprobada(self):
    ind = 'Coadyuvante en el tratamiento del estreñimiento crónico.'
    self.assertEqual(reclamos(ind, 'PFT2023-0002931', ind), [])
    self.assertTrue(reclamos(ind, 'SD2021-0004574', ind))
    self.assertTrue(reclamos(ind + ' Cura la diabetes.', 'PFT2023-0002931', ind))

def test_registro_sin_palabra_invima(self):
    sin = {'estado': 'sin_verificar', 'registro': ''}
    for t in ('Notificación sanitaria NSOC40268-25CO.', 'Reg. San. SD2021-0004574.', 'RSA-0012345-2020'):
        self.assertTrue(registros_ajenos(t, sin), t)
    self.assertEqual(registros_ajenos('INVIMA: SD2021-0004574', {'estado': 'con', 'registro': 'SD2021-0004574'}), [])
```

- [ ] **Step 2:** `python3 -m unittest tests.test_reglas -v` → falla por módulo inexistente.
- [ ] **Step 3:** Implementar ambas funciones y reemplazar el bucle de `PROHIBIDAS` en `errores()` por `reclamos(descripcion)` + `reclamos(nombre)`. Se conservan `100%`, `garantizado`, `milagro`, `sin efectos secundarios`, `sin contraindicaciones`.
- [ ] **Step 4:** Un nombre de bodega rechazado se publica con un nombre neutro escrito en `catalogo/nombres_dropi.txt`.
- [ ] **Step 5:** Pruebas y `python3 -c "import excel_dropi"` en `scripts/` sin errores. Commit `feat: filtro de promesas de salud`.

### Task 3: Una sola compuerta para toda fila

**Files:** Create: `scripts/compuerta.py`, `tests/test_compuerta.py`, `catalogo/formula.txt` (HTY043 HTY044 SIS029 SIS081 SIS121 FUN068 NTF021, uno por línea). Modify: `scripts/excel_dropi.py:92-93`, `scripts/pendientes_foto.py:84-105`, `scripts/tres_fotos.py:75-105`, `scripts/sincronizar.py:13-22`, `scripts/aplicar_lotes.py:57-66`.

**Interfaces:**
- Consumes: Tarea 2; `excel_dropi.es_privado`; `aplicar_lotes.descripcion`.
- Produces: `compuerta.revisar(fila: list, p: dict, inv: dict, retenidos: set[str], formula: set[str], ficha: dict, hoy: str) -> tuple[list, list[str]]`. Devuelve la fila de 20 columnas con precio, sugerido, stock, privacidad y leyendas recalculados, y los motivos que impiden subirla.

- [ ] **Step 1: Pruebas** con una fila válida `_fila` y estos casos: registro vencido → columna 5 `'SI'`; código en `formula` → `'SI'`; `dummyimage` en columna 15 → `'SI'`; precio viejo en columna 1 → reemplazado por `p['nuestro_precio']`; descripción genérica con registro `SD…` → termina en la leyenda de suplemento; con `PFM…` → contiene la leyenda de medicamento; dos enlaces iguales → motivo `menos de 3 imágenes`; promesa de salud → motivo.
- [ ] **Step 2:** Correr y ver fallar.
- [ ] **Step 3:** Implementar `revisar`; en `aplicar_lotes.descripcion` cambiar `sanitario` por `sanitaria` cuando el registro empieza por `NS`.
- [ ] **Step 4:** Los cuatro generadores pasan cada fila por `revisar` antes de escribir; las filas con motivos van a `salida/rechazadas.csv` (`codigo;archivo;motivos`).
- [ ] **Step 5:** Generar a una carpeta temporal y comprobar que ninguna fila con registro `con` queda sin leyenda. Commit `feat: compuerta única`.

### Task 4: Dropi como única fuente de «qué está publicado»

**Files:** Create: `scripts/dropi.py`, `tests/test_dropi.py`. Modify: `scripts/pendientes_foto.py:61-70`, `scripts/excel_dropi.py:170`, `scripts/sincronizar.py:32-38`.

**Interfaces:**
- Produces: `dropi.publicados(ruta: str = 'catalogo/auditoria/dropi.json', max_horas: float = 12) -> dict[str, dict]`; `dropi.cubiertos() -> set[str]` (publicados ∪ `subidos.txt` ∪ SKU de `salida/TANDA_*.xlsx`). Ambas lanzan `SystemExit` si el listado supera `max_horas` o no contiene todos los códigos de `subidos.txt`.

- [ ] **Step 1: Pruebas:** listado vacío → `SystemExit`; listado con fecha de hace 13 horas → `SystemExit`; listado completo → códigos esperados; `cubiertos()` incluye un SKU que solo está en un archivo TANDA.
- [ ] **Step 2:** Implementar y usar en los tres generadores. `pendientes_foto.py` deja de excluir sus propios archivos `TANDA_11` sin avisar: si existen, se niega a correr sin `--reemplazar`.
- [ ] **Step 3:** Procedimiento de refresco (queda como docstring de `dropi.py`): un agente llama `list_products` (supplier_id 1037502, page_size 100, start_data 0) con varios `search` («HTY», «Cáps», «Funat», «N.Systems», «Freshly», «Sof», «ml», «mg», «Polvo», «N.», «H.») porque el desplazamiento mayor a 100 devuelve vacío; luego `python3 scripts/auditoria.py <registro del agente>`. Pasa cuando los ID únicos igualan el total que reporta Dropi; si faltan, se anotan sus nombres a mano.
- [ ] **Step 4:** Pruebas y commit `feat: fuente única de publicados`.

### Task 5: Cerrar las pérdidas de datos

**Files:** Modify: `scripts/tres_fotos.py:55-112`, `scripts/aplicar_lotes.py:75-101`, `scripts/catalogos.py:275-279`, `scripts/precios.py:55-72`, `scripts/invima.py:62-67,271-294`, `scripts/pendientes_foto.py:98-108`. Test: `tests/test_datos.py`.

**Interfaces:**
- Consumes: `estado.guardar`.
- Produces: `precios.entero(valor: str) -> int`; `tres_fotos.regenerar(filas, fotos_vivas) -> tuple[list, list]` (buenas, descartadas), sin efectos en disco.

- [ ] **Step 1: Pruebas**

```python
def test_precio_con_separador(self):
    for v in ('12.500', '12,500', '12', 'x'):
        self.assertRaises(ValueError, precios.entero, v)
    self.assertEqual((precios.entero('12500'), precios.entero('0'), precios.entero('')), (12500, 0, 0))
```

Además: `tres_fotos` con descargas fallidas simuladas en más del 5 % → `SystemExit` y la carpeta queda idéntica (comparar nombres y bytes); `precios.py` con una columna extra → la conserva y no vacía el archivo; `invima aplicar` sobre una fila `con` con propuesta `duda` → sigue `con` sin `--forzar`; `aplicar_lotes` con un `revisado` cuyo URL de candidato no coincide con el lote → no escribe ficha.

- [ ] **Step 2:** `tres_fotos`: escribir primero las salidas con sufijo de fecha, luego mover originales; descartadas a `salida/TANDA_descartados_<fecha>.xlsx`.
- [ ] **Step 3:** `revisado_NN.json` guarda por producto `urls: [url elegida…]`; `aplicar_lotes` resuelve candidatos por URL. `cruzar` archiva `lote_*` y `revisado_*` en `catalogo/lotes/rondaN/` antes de escribir.
- [ ] **Step 4:** `precios`, `invima.escribir` y `aplicar_lotes` escriben con `estado.guardar`; `csv.DictWriter(..., extrasaction='ignore')` conservando columnas desconocidas.
- [ ] **Step 5:** `pendientes_foto` valida todo en memoria (con `if`, no `assert`) y solo entonces escribe.
- [ ] **Step 6:** Pruebas y commit `fix: escrituras seguras`.

### Task 6: Limpiar la tabla INVIMA

**Files:** Modify: `scripts/invima.py:80-101,163-206`, `catalogo/invima.csv`, `catalogo/privados.txt`. Test: `tests/test_invima.py`.

**Interfaces:**
- Produces: columna `condicion_venta` en `catalogo/fuentes/invima_rs_nso_<fecha>.csv`; `invima.unir(filas: list[dict]) -> dict` que junta todas las presentaciones y marcas de un expediente separadas por ` / `.

- [ ] **Step 1: Prueba:** `unir` con dos filas (frasco, blíster) del mismo expediente contiene ambas; `check` reporta una fila `con` nivel `marca` o `tienda` cuya fuente sea solo datos.gov.co.
- [ ] **Step 2:** Implementar, usar `unir` en lugar de `setdefault`, traer `condicion_venta` y correr `python3 scripts/invima.py descargar`.
- [ ] **Step 3:** Pasar a `sin_verificar` NMD015, FRE022, FRE019, FRE090 y las 24 filas `marca` sin página; quitar de sus fichas el número.
- [ ] **Step 4:** Reevaluar los motivos de presentación o marca de `privados.txt` (empezar por HTY017, HTY065, FRE065, FRE101, FRE186, FUN044).
- [ ] **Step 5:** Hoja `salida/CONFIRMAR_EN_ETIQUETA.csv` (`codigo;registro_tabla;motivo`) con las 10 dudosas (HTY115, BOT012, NLB004, NLB032, FUN069, FRE143, FRE165, FIT002, FIT011, NTF012) y las filas `con` retenidas; la bodega fotografía la cara del registro.
- [ ] **Step 6:** Agregar a `catalogo/formula.txt` todo código `con` cuya `condicion_venta` contenga «FORMULA».
- [ ] **Step 7:** `python3 scripts/invima.py check && python3 scripts/invima.py export`; avisar al dueño qué publicados cambiaron de estado. Commit.

### Task 7: Revisar los textos que faltan

**Files:** Modify: `catalogo/auditoria/descripciones_publicas.json`, fichas afectadas. Reusa `scripts/entregables.py`.

- [ ] **Step 1:** Lista de trabajo: las 61 públicas con código sin revisar más las 10 públicas por subir.
- [ ] **Step 2:** Flujo de agentes: lotes de 15, un revisor (etiqueta contra texto: ingredientes, cantidades, modo de uso, advertencias, registro) y un segundo agente que intenta refutar cada «corregir». Salida con las claves `codigo, veredicto, gravedad, evidencia, accion, texto_nuevo`.
- [ ] **Step 3:** Todo `texto_nuevo` pasa `compuerta.revisar`; lo que no tenga foto de etiqueta legible queda `confirmar_envase` y privado.
- [ ] **Step 4:** Volver a generar la página de correcciones. Copiar los textos aprobados a las fichas (incluidos los 17 de esta auditoría).
- [ ] **Step 5:** Pasa cuando cada pública tiene veredicto registrado.

### Task 8: Usar las fotos que ya están en las fichas (36)

**Files:** Modify: `scripts/pendientes_foto.py:81-83`. Test: `tests/test_fotos_ficha.py`.

**Interfaces:**
- Produces: `catalogo/lotes/fotos_aprobadas.json` = `{codigo: [url, …]}` revisadas a ojo; `pendientes_foto.imagenes(codigo: str, aprobadas: dict) -> list[str]` (hasta 3 aprobadas; completa con marcador solo si hay menos).

- [ ] **Step 1: Prueba:** con 3 aprobadas no aparece `dummyimage`; con 1, una real y dos marcadores distintos y la fila queda privada; sin entrada, tres marcadores.
- [ ] **Step 2:** Hojas de contacto de los códigos con `como_conseguir_la_foto` que empieza por `1` en `salida/SIN_FOTO.csv`; un agente aprueba foto por foto leyendo contenido neto y presentación.
- [ ] **Step 3:** Implementar y regenerar. Para JQN064, NTF007, NTF019 y SIS017 (ya publicados) añadirlos a la página de correcciones con sus enlaces.
- [ ] **Step 4:** Comprobar que Dropi acepte los WebP de `tienda.sistemanatural.com` (llegan como `text/plain`) con una prueba de 3 filas; si falla, servirlos por el intermediario de `tres_fotos.enlace`. Commit.

### Task 9: Recibir fotos de bodega

**Files:** Create: `scripts/fotos_bodega.py`, `tests/test_fotos_bodega.py`, carpeta `fotos_bodega/`.

**Interfaces:**
- Consumes: `aplicar_lotes.huella`.
- Produces: `fotos_bodega.ingerir(origen: Path, destino: Path, codigos: set[str]) -> tuple[dict[str, list[Path]], list[tuple[str, str]]]` (aceptadas por código; rechazadas con motivo). Nombre de entrada `CODIGO_N.jpg|png`; salida JPG 1000×1000 sobre blanco, sin recortar el producto.

- [ ] **Step 1: Pruebas** con imágenes creadas en la prueba: código inexistente → rechazada; lado menor a 600 px → rechazada; la misma imagen en dos códigos → ambas rechazadas; imagen 1200×800 → salida 1000×1000 con bandas blancas.
- [ ] **Step 2:** Ver fallar. **Step 3:** Implementar. **Step 4:** Pruebas en verde.
- [ ] **Step 5:** Según D1, producir `salida/fotos_listas/<CODIGO>/` (subida a mano) o subir al almacenamiento elegido y escribir los enlaces en `fotos_aprobadas.json`.
- [ ] **Step 6:** Commit `feat: ingreso de fotos de bodega`.

### Task 10: Revisar las candidatas ya descargadas (274 + 61)

**Files:** usa `scripts/catalogos.py`, `scripts/aplicar_lotes.py`.

- [ ] **Step 1:** `python3 scripts/catalogos.py cruzar 45 1` (tras la Tarea 5, que archiva los lotes anteriores).
- [ ] **Step 2:** Flujo con un revisor por lote y máximo 8 a la vez. Aprueba solo si la etiqueta visible muestra marca, nombre, presentación y contenido de la referencia; un título de tienda sin tamaño no basta. Excluye logos, carteles, collages e imágenes redibujadas.
- [ ] **Step 3:** `python3 scripts/aplicar_lotes.py`, luego un segundo agente revisa al azar el 20 % de lo aprobado; si hay más de 1 error en 20, se repite la revisión del lote.
- [ ] **Step 4:** Pasar lo aprobado a `fotos_aprobadas.json` y regenerar `SIN_FOTO.csv`. Registrar cuántas referencias quedaron con 3, 1–2 y 0 fotos.

### Task 11: Buscar en la web lo que quede (169 al corte)

- [ ] **Step 1:** Lotes de 20 ordenados por laboratorio; hasta 2 búsquedas `extended` por referencia.
- [ ] **Step 2:** Fuentes nuevas que respondieron: farmawebonline.com, baripharma.com, nutrinaturalcenter.com, viavida.com.co, distribucioneselite.com, farmaexpress.com, tudrogueriavirtual.com. Reintentar con pausa larga otro día: giravital.com, dopavita.com, naturalstores.com.co, tiendanaturistacolombia.com, saludsemillas.com.co.
- [ ] **Step 3:** Añadir las fuentes a un JSON de tiendas, bajarlas con `catalogos.py bajar <lista>` y volver a la Tarea 10 con esos códigos.
- [ ] **Step 4:** Antes de usar fotos de terceros, el dueño confirma que tiene permiso del laboratorio o distribuidor.

### Task 12: Pedir fotos reales a la bodega y a los laboratorios

**Files:** Create: `salida/PEDIDO_FOTOS_<laboratorio>.xlsx` desde `SIN_FOTO.csv` (columnas: código, producto, foto 1 ✓, foto 2 ✓, foto 3 ✓).

- [ ] **Step 1:** Primero pedir a cada laboratorio su banco de imágenes oficial; NT Labs, 3Q y Botanitas son los de peor cobertura en la web.
- [ ] **Step 2:** Guía de toma, tres fotos por referencia: (1) frente completo, (2) cara con registro sanitario y vencimiento, (3) cara con composición. Fondo blanco, luz de día sin flash, celular horizontal a la altura del producto, texto legible al ampliar, nombre `CODIGO_1.jpg`.
- [ ] **Step 3:** Priorizar: publicados con foto mala o pendiente, luego públicos posibles (estado `con`), luego el resto.
- [ ] **Step 4:** Cada entrega pasa por la Tarea 9. La foto 2 se usa además para confirmar el registro (Tarea 6, paso 5).

### Task 13: Cargar y verificar

- [ ] **Step 1:** Refrescar el listado (Tarea 4, paso 3) y correr `python3 scripts/sincronizar.py`.
- [ ] **Step 2:** Antes de la carga, regenerar los archivos desde los datos actuales; ningún `.xlsx` puede ser más viejo que `invima.csv`, `privados.txt` o `productos.csv`.
- [ ] **Step 3:** Orden: `*_PRUEBA_3`, archivos con 3 fotos reales de 50 en 50, rezagados. Los de «FOTO PENDIENTE» (475) se suben solo si el dueño los quiere en Dropi como privados; la alternativa recomendada es esperar sus fotos.
- [ ] **Step 4:** El dueño permite ventanas emergentes en app.dropi.co y guarda el reporte de errores en `salida/errores/`.
- [ ] **Step 5:** Tras cada archivo: refrescar, sincronizar y anotar en `salida/errores/resumen.csv` los códigos del archivo que no aparecieron, con el motivo del reporte.
- [ ] **Step 6:** Revisar «No aprobados» en el panel. Pasa cuando cada código del archivo está en Dropi o en `resumen.csv`.

### Task 14: Datos que faltan y referencias nuevas

- [ ] **Step 1:** Pedir a la bodega: precio de las 36 referencias sin precio; códigos reales de FRE173B y FRE174B; confirmación de excluir NLB040; condición de venta de las de fórmula.
- [ ] **Step 2:** Pedir las listas de las cerca de 1.870 referencias restantes con `codigo;descripcion;unidad;precio_bodega`.
- [ ] **Step 3:** Por cada laboratorio nuevo, agregar su prefijo en `precios.LABS`, `invima.LABS`, `catalogos.MARCAS`, `catalogos.FALABELLA` y `pendientes_foto.MARCA`; una prueba recorre `productos_bodega.csv` y falla si un prefijo falta en alguno.
- [ ] **Step 4:** Flujo por tanda de 300: `precios.py` → `invima.py descargar/cruzar` → Tarea 10 → Tarea 11 → Tarea 13.

## Criterios de cierre

- `python3 scripts/auditoria.py <registro>` sin públicos indebidos, sin duplicados, sin precio bajo el piso y con stock 300 en todos.
- Cada producto público tiene texto revisado contra etiqueta, registro confirmado, vigente y 3 fotos reales distintas.
- `salida/rechazadas.csv` y `salida/errores/resumen.csv` explican cada referencia que no está en Dropi.
