# Subir a Dropi los laboratorios nuevos de la bodega — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Subir a Dropi los 278 productos con precio de las listas nuevas (Lissia, Herbeas, Ledmar, Edervit y proteínas), con texto fiel a la etiqueta, fotos reales y registro comprobado, y aplicar los cambios que las listas traen para laboratorios que ya están en Dropi.

**Architecture:** Los códigos nuevos entran a `productos_bodega.csv` y de ahí a `catalogo/productos.csv` (`precios.py`) y `catalogo/invima.csv` (`invima.py agregar`, por crear). Las fotos salen de catálogos de tiendas ya conocidos (`catalogos.py`, `candidatas_foto.py`) con revisión visual doble; las fichas las escriben agentes con `catalogo/BRIEF_FICHAS.md`. Un módulo nuevo, `scripts/nuevos.py`, arma las filas y las tandas, decide público o privado y verifica contra el listado de Dropi. Todo entra **privado**; se publica después con «Actualización Masiva», solo lo que pasa las reglas.

**Tech Stack:** Python 3.12 (biblioteca estándar + Pillow 12.3), `unittest`, conector de Dropi (solo lectura, `list_products`), Claude en Chrome sobre Brave para «Carga masiva» y «Actualización Masiva», agentes con revisión visual.

**Spec:** `catalogo/listas_nuevas/CONTEXTO.md`, `catalogo/listas_nuevas/resumen.json`, `catalogo/listas_nuevas/nuevos.csv`; reglas de Dropi en la memoria `dropi-carga-masiva`; errores previos en `docs/auditoria/2026-11-28-informe.md`; formato y reglas globales de `docs/superpowers/plans/2026-11-28-corregir-y-completar-catalogo.md`.

## Global Constraints

- `SKU` = código de bodega. `STOCK = 300`. `ID BODEGA = 106996`. `CATEGORIA = 'Salud'`. Proveedor `supplier_id 1037502`.
- Precio: `scripts/precios.py` (`PISO = 3000`, `EMBALAJE = 1700` ya sumado). Toda fila nueva cumple `nuestro_precio - precio_bodega >= 4700`.
- Los 14 sin precio no se suben con precio adivinado: EDV010, EDV011, HRB012, HRB015, HRB023, HRB036, LED007, LIS009, LIS014, LIS015, LIS073, PRO003, PRO004, PRO005. Su costo estimado está en `salida/PRECIOS_ESTIMADOS.csv` (`codigo;producto;costo_estimado;base_del_costo;precio_dropi;precio_sugerido;costo_maximo_para_ganar_3000;confianza`). Ese costo **nunca** se escribe en `precio_bodega`: solo sirve para preguntarle a la bodega. Entra al flujo cuando la bodega da el costo real (Tarea 1, paso 8).
- Nombre: máximo 39 caracteres (`excel_dropi.NOMBRE_MAX`), sacado de la etiqueta o del registro, sin perder cantidad, tono ni presentación. No se agrega nada que no diga el envase.
- Mínimo 3 imágenes por fila; cada enlace termina en `.jpg .jpeg .png .webp .gif` y no contiene comas.
- Descripción en Dropi: 200 a 2500 caracteres (Dropi rechaza el archivo entero por una de menos de 200). En la ficha: solo lo que dice la etiqueta o una fuente citada en `fuentes_descripcion`.
- Leyenda suplemento (exacta): `Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.`
- Leyenda medicamento (exacta): `Es un medicamento. No exceder su consumo. Leer indicaciones y contraindicaciones. Si los síntomas persisten, consultar al médico.`
- Cosméticos (`NSOC…`): línea `Notificación sanitaria INVIMA: <registro>`, sin leyenda, solo efectos cosméticos que diga el fabricante.
- Ningún número de registro en el texto salvo el de `catalogo/invima.csv` con estado `con`.
- Público solo si: registro `con` y vigente más de 60 días, no es medicamento (`INVIMA …M`, `PFM`, `PFT`, homeopático), no es de venta con fórmula, no está en `catalogo/privados.txt`, ficha revisada por dos agentes y 3 fotos reales distintas (ver D2). Todo lo demás, privado.
- Fotos: solo fotografías reales del mismo producto, marca, presentación y tono. **Prohibido generarlas o alterarlas con IA** (incluido Google Flow). Un acercamiento de la misma foto completa la carga, no cuenta como foto distinta.
- Sin foto real: privado con «FOTO PENDIENTE» (`pendientes_foto.FOTOS`) y el código va al pedido de fotos de la bodega.
- Consultas a tiendas: 0,8 s o más entre peticiones, una pasada por tienda; ante 429 se detiene esa tienda; nunca resolver captchas ni consultar buscadores con scripts.
- Carga masiva atómica: una fila mala tumba el archivo. Prueba de 3 filas antes de cada formato nuevo.
- La carpeta no es git. Antes de escribir `productos_bodega.csv`, `catalogo/productos.csv`, `catalogo/invima.csv` o `catalogo/propuestas.csv`: `python3 scripts/nuevos.py respaldar <archivo>` (copia en `catalogo/respaldos/`; antes de la Tarea 3, que lo crea, `cp` con sufijo de fecha). Cada tarea anota lo hecho en `catalogo/listas_nuevas/BITACORA.md`.
- Otra sesión trabaja en esta carpeta sobre los productos ya publicados: los archivos de esta tarea van en `salida/nuevos/` y `catalogo/listas_nuevas/`; no se tocan `salida/T*.xlsx`, `salida/P*.xlsx`, `salida/actualizacion/` ni `catalogo/lotes/lote_*.json`.
- No enviar correo ni datos personales del dueño a servicios externos. Sin dependencias nuevas. Pruebas: `python3 -m unittest discover -s tests -v` desde la raíz; los `assert` de módulo existentes deben seguir pasando.

## Qué existe y qué está por crear (comprobado contra el código el 28/11)

- **Datos que ya existen:** `salida/PRECIOS_ESTIMADOS.csv` (lo hizo otra sesión el 28/11; solo se lee).
- **Existe y se usa tal cual:** `precios.py` (CLI sin argumentos), `invima.py descargar|cruzar <archivo>|aplicar|check|export`, `catalogos.py bajar [lista.json]`, `candidatas_foto.py <lista.txt> <carpeta> [urls.json]`, `armar_tandas.revisar(r, p, inv, retenidos, formula)`, `tres_fotos.enlace(origen, caja=None)`, `tres_fotos.cajas(urls)`, `tres_fotos.acercamientos(caja)`, `pendientes_foto.FOTOS|nombre_corto|medidas`, `excel_dropi.xlsx|COLS|PROHIBIDAS|NOMBRE_MAX`, `actualizar_dropi.COLS|FORMULA`, `auditoria.productos_dropi|RECLAMOS`, `comprobar_dropi.py <registro.jsonl>`, `verificar_actualizacion.py <registro.jsonl>`.
- **Por crear:** `scripts/nuevos.py`, `scripts/marcas.py`, carpeta `tests/` y sus tres archivos, comando `invima.py agregar`, parámetro `prefijos` y opción `--prefijos` de `catalogos.bajar`, segundo argumento de `verificar_actualizacion.py`, `catalogo/formula.txt`, `catalogo/listas_nuevas/titulares.json`, `subir.txt`, `BITACORA.md`, carpeta `salida/nuevos/`.
- **No se usan aquí** (tocan archivos de la otra sesión o no sirven para estas filas): `armar_tandas.main` (reescribe `salida/T*.xlsx` y lee un `dropi.json` de 315 productos), `actualizar_dropi.main` (reescribe la privacidad de los 1092), `catalogos.cruzar` y `aplicar_lotes.py` (borran y leen `catalogo/lotes/lote_*.json`), `excel_dropi.fotos` (junta todos los enlaces de wsrv.nl en uno solo al quitar la consulta), `fotos_aprobadas.py` (lee índices de `catalogo/auditoria/` fijos).

## Review Focus

1. Descripción de bodega con `;` dentro (PRO003 `MEGA PLEX MASS X1;3 LB`): al integrar no debe partir la fila; se cambia `;` por `,` (Tarea 3).
2. Un código nuevo que ya existe en `productos_bodega.csv` o en Dropi: `integrar` se detiene sin escribir; `tandas` lo excluye (Tareas 3 y 9).
3. Proteína de marca no reconocida (PRO006 BURNER STACK): la marca queda vacía y el nombre sale sin marca; nunca «Proteínas» ni una marca adivinada (Tarea 3).
4. La misma foto aprobada para dos códigos (tintes Lissia de tonos distintos): ambos pasan a «FOTO PENDIENTE» (Tarea 9).
5. Listado de Dropi incompleto: `tandas` y `publicar` se niegan a correr si el listado trae menos productos de los esperados, para no duplicar ni publicar a ciegas (Tareas 9 y 11).

## Orden y responsables

| Tarea | Qué entrega | Quién | Cuándo |
|---|---|---|---|
| 0 | Respaldos, bitácora, coordinación con la otra sesión | Agente | Primero |
| 1 | Los 4 precios de 3Q que suben, en Dropi; FUN018, FUN042, FUN081–084 privados | Agente prepara y sube; dueño pregunta a la bodega | Hoy, antes que lo demás |
| 2 | Titulares INVIMA de cada laboratorio nuevo | Agente (solo lectura) | Antes de la 3 |
| 3 | 292 códigos integrados y 5 prefijos en todas las tablas, con prueba | Agente | — |
| 4 | Precios de los 278 | Agente | — |
| 5 | Registro sanitario de los 292 | Agente | En paralelo con 6–7 |
| 6 | Catálogos de tiendas y hojas de candidatas | Agente | — |
| 7 | Fotos aprobadas por dos revisores | Agentes | — |
| 8 | Fichas con texto revisado por dos agentes | Agentes | Tras 5 y 7 |
| 9 | Filas, tandas de 50 y prueba de 3 | Agente | Tras 8 |
| 10 | Carga masiva y verificación por archivo | Agente en Brave (sesión de Dropi del dueño) | Tras 9 |
| 11 | Publicación con Actualización Masiva | Agente | Tras 10 |
| 12 | Pedido de fotos a la bodega | Agente arma, dueño envía | Tras 10 |
| 13 | Cierre con números | Agente | Al final |

## Decisiones del dueño

- **D1 (Tarea 1, paso 6): bajar precios a partir de listas que pueden ser viejas.** 59 costos bajan (BIO 31, NMD 26, NTF014, FUN058). La lista de BIO es de abril de 2026. Recomendado: no tocar nada hasta que la bodega diga qué lista vale hoy. Si el costo baja y no lo cambiamos, solo ganamos más por venta; si lo bajamos con una lista vieja, podemos vender por debajo del piso. Mientras no responda, los 59 quedan como están.
- **D2 (Tarea 11): publicar con 1 o 2 fotos reales completadas con acercamientos.** Así se publicaron los productos de hoy. Recomendado: sí, siempre que la foto real muestre el frente con nombre, tamaño y tono legibles. Mientras no responda, esas filas quedan privadas.
- **D3 (Tarea 7): permiso para usar fotos de tiendas.** Recomendado: pedir a la bodega o a cada laboratorio su banco de imágenes oficial y, mientras tanto, usar primero las de la tienda oficial de la marca.
- **Preguntas para la bodega (Tarea 1):** si FUN018 y FUN042 ya solo vienen en X80; si FUN081 a FUN084 se descontinuaron; si 3QS009 cambió a envase plástico; y que confirme el costo de los 14 nuevos sin precio, partiendo de `salida/PRECIOS_ESTIMADOS.csv`. Ojo: ahí PRO005 (Nitro Tech 4 lb, 157.500) sale más barato que PRO004 (Nitro Tech 2 lb, 187.000, estimado a partir de otra marca); esas dos estimaciones no sirven para fijar precio.

---

### Task 0: Preparación

**Files:** Create: `catalogo/listas_nuevas/BITACORA.md`, `catalogo/listas_nuevas/subir.txt`.

- [ ] **Step 1:** Ver con `mcp__ccd_session_mgmt__list_sessions` `{"linked": true}` si la sesión del catálogo publicado está trabajando. Si está escribiendo `productos_bodega.csv`, `catalogo/productos.csv` o `catalogo/invima.csv`, esperar a que termine o pedirle por mensaje una ventana; nunca escribir los tres maestros a la vez que ella.
- [ ] **Step 2:** Copiar los tres maestros a `catalogo/respaldos/` con sufijo `.antes_nuevos_<AAAAmmdd-HHMM>`.
- [ ] **Step 3:** `subir.txt` = los 278 códigos de `nuevos.csv` con `precio_bodega > 0`, uno por línea. Comprobar `wc -l` = 278.
- [ ] **Step 4:** Anotar en la bitácora: hora, totales (`productos_bodega.csv` 1129 filas, Dropi 1092) y respaldos.

### Task 1: Cambios en laboratorios que ya están en Dropi

**Files:** Modify: `productos_bodega.csv` (4 filas), `catalogo/productos.csv` (vía `precios.py`). Create: `salida/nuevos/U_existentes.xlsx`, `salida/nuevos/filas_existentes.json`, `salida/nuevos/PREGUNTAS_BODEGA.txt`.

**Interfaces:**
- Consumes: `actualizar_dropi.COLS`, `excel_dropi.xlsx(ruta, filas)`, `verificar_actualizacion.py` con ruta de filas (Tarea 11, paso 1).

- [ ] **Step 1:** En `productos_bodega.csv` cambiar `precio_bodega` de 3QS043, 3QS046, 3QS047 y 3QS048 de 21000 a 24000 (respaldo antes).
- [ ] **Step 2:** `python3 scripts/precios.py`. Pasa si, frente al respaldo de `catalogo/productos.csv`, solo cambian esas 4 filas y quedan `nuestro_precio = 30700`, `precio_sugerido = 46600` (hoy 27200 / 42600; con costo 24000 la ganancia real caería a 1500 sin el ajuste).
- [ ] **Step 3:** Leer el listado completo de Dropi (procedimiento de la Tarea 10, paso 6) y tomar el `id` y `is_private` de los 4 de 3Q y de FUN018, FUN042, FUN081, FUN082, FUN083, FUN084.
- [ ] **Step 4:** Armar `U_existentes.xlsx` con `actualizar_dropi.COLS`: los 4 de 3Q con el precio nuevo y su privacidad actual sin cambio; los 6 de Funat con su precio actual y `PRODUCTO PRIVADO = SI`. Guardar las mismas filas en `filas_existentes.json` como `{"filas": [[id, "", 300, 106996, precio, sugerido, "SI"|"NO"], …]}`.
- [ ] **Step 5:** Subir por «Actualización Masiva» (Tarea 10, pasos 2–5) y verificar con `python3 scripts/verificar_actualizacion.py <registro.jsonl> salida/nuevos/filas_existentes.json`. Pasa con `TODO OK`.
- [ ] **Step 6:** Escribir `PREGUNTAS_BODEGA.txt` con las preguntas de la sección de decisiones, la lista de los 59 que bajan (de `resumen.json` → `precio_cambiado`, con lista y fecha) y, para los 14 nuevos sin precio, una línea por código con `producto`, `costo_estimado`, `confianza` y la pregunta «¿el costo es menor o igual a `costo_maximo_para_ganar_3000`?» (columnas de `salida/PRECIOS_ESTIMADOS.csv`; ese archivo trae también 36 referencias viejas sin precio, que no entran aquí). Los 59 no se tocan sin D1.
- [ ] **Step 7:** Cuando la bodega responda: FUN018/FUN042 en X80 → nombre, presentación, foto y texto nuevos en `/dashboard/products/edit?id=<ID>` (FUN042: confirmar que el registro `PFT2024-0002998` cubre X80; si no, queda privado) y `descripcion` nueva en `productos_bodega.csv`. FUN081–084 descontinuados → `CANTIDAD = 0` por Actualización Masiva. 3QS009 en plástico → cambiar las fotos si muestran hojalata. Los cambios de nombre que solo mueven espacios no requieren acción.
- [ ] **Step 8:** Cuando la bodega dé el costo real de alguno de los 14: escribirlo en `precio_bodega` de `productos_bodega.csv` (respaldo antes), agregar el código a `subir.txt`, correr `python3 scripts/precios.py` y llevarlo por las Tareas 5 a 11 en la tanda siguiente. Si el costo real supera `costo_maximo_para_ganar_3000`, el precio de Dropi sale más alto que el de `PRECIOS_ESTIMADOS.csv`: vale el que calcula `precios.py`.

### Task 2: Titulares INVIMA de los laboratorios nuevos

**Files:** Create: `catalogo/listas_nuevas/titulares.json` = `{prefijo: {"laboratorio": str, "trozos": [str], "evidencia": [{"titular", "grupo", "vigentes", "vencidos", "consulta"}], "nota": str}}`.

Método (no se inventa ningún titular): consultas a `https://www.datos.gov.co/resource/ui32-p9f2.json` con `$select=titular,grupo,estadoregistro,count(*) as n`, `$group=titular,grupo,estadoregistro`, una vez con `upper(titular) like '%<MARCA>%'`, otra con `upper(nombrerol) like '%<MARCA>%'` y otra con `upper(producto) like '%<MARCA>%'`. Un titular entra a `trozos` solo si (a) aparece en esas consultas con productos de la marca y (b) la etiqueta de al menos un producto de la lista (foto de tienda o de bodega) lo nombra como titular o fabricante. Los trozos van en mayúsculas, sin apóstrofes ni tildes (la consulta los rompe).

Lo que ya mostró una consulta del 28/11 (punto de partida, por confirmar con (b)):

| Prefijo | Titular hallado | Tipo esperado |
|---|---|---|
| LIS | LISSIA LABORATORIOS … PROPIEDAD DE CARLOS BUITRAGO BUITRAGO (y la forma invertida «CARLOS BUITRAGO BUITRAGO PROPIETARIO…»); unas 1.000 vigentes, 300 vencidas | Cosméticos `NSOC…`; ningún suplemento |
| HRB | HERBEATS PHARMACEUTICAL S.A.S (alimentos) y NATURAL'S HERBEAT'S de CESAR ANDRES HERNANDEZ MANRIQUE (cosméticos y alimentos, muchas vencidas) | Alimentos `RSA/NSA`, cosméticos, quizá suplementos `SD` |
| LED | Ningún titular se llama Ledmar. Los productos con LEDMAR o ARAWAK en el nombre son de LABORATORIOS PRONABELL S.A.S. (fitoterapéuticos, cosméticos y 2 suplementos; la mayoría vencidos). SUNDARK no aparece | Cremas Arawak y Sundark: cosméticos; jarabes y cápsulas: fitoterapéuticos o suplementos |
| EDV | EDERVIT SALUD Y NUTRICION S.A.S (26 cosméticos vigentes, 1 fitoterapéutico). Productos con EDERVIT en el nombre también figuran con JG PHARMA LAB S.A.S. y COMERCIALIZADORA BIOHEL (alimentos) | Los jarabes y polvos pueden estar a nombre del fabricante: confirmar en etiqueta |
| PRO | Sin consultar. Una consulta por marca: BI PRO, MEGA PLEX, NITRO TECH, 1UP, STACK, TRI CARBS, PANCAKE | Importados: alimentos `RSA/RSiA` o suplementos `SD`, a nombre del importador |

- [ ] **Step 1:** Correr las consultas (una a la vez, 1 s entre ellas) y llenar `evidencia`.
- [ ] **Step 2:** Confirmar (b) con fotos de etiqueta de las tiendas oficiales; lo que no se confirme queda en `nota` y no entra a `trozos`.
- [ ] **Step 3:** Pasa cuando cada prefijo tiene al menos un trozo confirmado, o una `nota` que explique por qué no (entonces todo ese prefijo queda `sin_verificar` y privado).

### Task 3: Integrar los códigos y dar de alta los prefijos

**Files:** Create: `scripts/nuevos.py`, `scripts/marcas.py`, `tests/test_prefijos.py`, `tests/test_marcas.py`, `tests/test_nuevos.py`. Modify: `scripts/precios.py:11-14` (`LABS`), `scripts/invima.py:30-44` (`LABS`) y `:113-125` (comando `agregar`, por crear), `scripts/catalogos.py:13-14` (`FALABELLA`), `:21-25` (`MARCAS`), `:81-85` (`marcas_en`), `scripts/pendientes_foto.py:10-12` (`MARCA`, `SIGLAS`) y `:26-39` (`nombre_corto`), `scripts/excel_dropi.py:61` (`MARCA`), `productos_bodega.csv`, `catalogo/invima.csv`.

**Interfaces:**
- Consumes: `catalogo/listas_nuevas/titulares.json` (Tarea 2).
- Produces:
  - `nuevos.respaldar(ruta: str) -> Path` y CLI `python3 scripts/nuevos.py respaldar <archivo>`.
  - `nuevos.integrar(bodega: list[dict], nuevos: list[dict]) -> list[dict]`: devuelve bodega + nuevos con columnas `codigo;descripcion;unidad;precio_bodega`, `;` cambiado por `,` en `descripcion`; `SystemExit` si un código nuevo ya está. CLI `nuevos.py integrar` (respalda y escribe `productos_bodega.csv`).
  - `marcas.marca(codigo: str, nombre: str) -> str`: LED y PRO por nombre; los demás, `pendientes_foto.MARCA[codigo[:3]]` (import dentro de la función).
  - `invima.py agregar`: añade al maestro una fila por código de `productos_bodega.csv` que falte, con los mismos valores que `cmd_init`; no toca las existentes.

Valores a dar de alta:

| Prefijo | `precios.LABS` | `invima.LABS` | `catalogos.MARCAS` | `FALABELLA` | `pendientes_foto.MARCA` |
|---|---|---|---|---|---|
| LIS | `('Lissia', 1.5)` | `('Lissia', trozos)` | `('lissia', ['lissia'])` | `'LISSIA'` | `'Lissia'` |
| HRB | `('Herbeas', 1.5)` | `('Herbeas', trozos)` | `('herbeats', ['herbeat', 'herbeas'])` | `'HERBEATS'` | `'Herbeats'` |
| LED | `('Ledmar', 1.5)` | `('Ledmar', trozos)` | `('ledmar', ['ledmar', 'arawak', 'sundark'])` | `'LEDMAR'` | `'Ledmar'` |
| EDV | `('Edervit', 1.5)` | `('Edervit', trozos)` | `('edervit', ['edervit'])` | `'EDERVIT'` | `'Edervit'` |
| PRO | `('Proteínas (varias marcas)', 1.5)` | `('Proteínas', trozos)` | `('bi pro', ['bipro', 'megaplex', 'nitrotech', '1up'])` | `'BI PRO'` | `''` (la marca sale de `marcas.marca`) |

`trozos` = los de `titulares.json`. `excel_dropi.MARCA` suma `Lissia|Herbeats|Ledmar|Arawak|Sundark|Edervit|Bi Pro|Mega Plex|Nitro Tech|1UP`. `SIGLAS` suma `N\.?H|LISSIA|LIS|HERBEATS|HERB|LEDMAR|EDERVIT`. En `marcas_en`, las formas de menos de 4 letras (`3q`, `1up`) se buscan como palabra entera. `marcas.POR_NOMBRE`: PRO → `BI PRO`→`Bi Pro`, `MEGA PLEX`→`Mega Plex`, `NITRO TECH`→`Nitro Tech`, `1UP`→`1UP`, resto `''`; LED → `ARAWAK|^ARA `→`Arawak`, `SUNDARK`→`Sundark`, resto `Ledmar`.

- [ ] **Step 1: Pruebas que fallan**

```python
# tests/test_prefijos.py
PREFIJOS = {r['codigo'][:3] for r in csv.DictReader(open('productos_bodega.csv', encoding='utf-8'), delimiter=';')}
def test_cada_prefijo_en_cada_tabla(self):
    for p in PREFIJOS | {'LIS', 'HRB', 'LED', 'EDV', 'PRO'}:
        for nombre, tabla in (('precios.LABS', precios.LABS), ('invima.LABS', invima.LABS), ('catalogos.MARCAS', catalogos.MARCAS),
                              ('catalogos.FALABELLA', catalogos.FALABELLA), ('pendientes_foto.MARCA', pendientes_foto.MARCA)):
            self.assertIn(p, tabla, f'{p} falta en {nombre}')
        self.assertTrue(invima.LABS[p][1] or TITULARES.get(p, {}).get('nota'), f'{p} sin trozos de titular ni nota')
# TITULARES = json de catalogo/listas_nuevas/titulares.json (Tarea 2)
def test_marca_en_expresion_de_excel(self):
    for p, ej in (('LIS', 'Lissia'), ('HRB', 'Herbeats'), ('LED', 'Arawak'), ('EDV', 'Edervit'), ('PRO', 'Mega Plex')):
        self.assertRegex(ej, '^' + excel_dropi.MARCA + '$', p)

# tests/test_marcas.py
def test_marca_por_nombre(self):
    self.assertEqual(marca('PRO010', '1UP WHEY X 2 LB'), '1UP')
    self.assertEqual(marca('PRO002', 'MEGA PLEX CREATIN X2 LB'), 'Mega Plex')
    self.assertEqual(marca('PRO006', 'BURNER STACK X 360GR'), '')
    self.assertEqual(marca('LED004', 'ARAWAK ANTIEDAD X12 SACHET'), 'Arawak')
    self.assertEqual(marca('LED014', 'CLORURO MAGNESIO LEDMAR X30 CAP'), 'Ledmar')
    self.assertEqual(marca('HTY001', 'ALIVE X60 SOF H.A'), 'H.America')
def test_marcas_en(self):
    self.assertEqual(catalogos.marcas_en('1UP Whey x 2 lb'), ['PRO'])
    self.assertEqual(catalogos.marcas_en('Shampoo Cebolla Lissia 425 ml'), ['LIS'])
    self.assertEqual(catalogos.marcas_en('Omega 3 x3qt'), [])
def test_nombre_corto_sin_marca_inventada(self):
    n = pendientes_foto.nombre_corto('PRO006', 'BURNER STACK X 360GR')
    self.assertLessEqual(len(n), 39); self.assertNotIn('Prote', n); self.assertIn('360', n)

# tests/test_nuevos.py
def test_integrar(self):
    b = [{'codigo': 'HTY001', 'descripcion': 'A', 'unidad': 'UNI', 'precio_bodega': '1'}]
    n = [{'codigo': 'PRO003', 'descripcion': 'MEGA PLEX MASS X1;3 LB', 'unidad': 'UNI', 'precio_bodega': '0', 'archivo': 'x', 'fecha_lista': 'y'}]
    out = integrar(b, n)
    self.assertEqual([r['codigo'] for r in out], ['HTY001', 'PRO003'])
    self.assertEqual(out[1]['descripcion'], 'MEGA PLEX MASS X1,3 LB'); self.assertNotIn('archivo', out[1])
    self.assertRaises(SystemExit, integrar, b, [b[0] | {'archivo': '', 'fecha_lista': ''}])
```

Cada archivo de prueba empieza con `sys.path.insert(0, 'scripts')`.

- [ ] **Step 2:** `python3 -m unittest discover -s tests -v` → fallan por módulos y claves inexistentes.
- [ ] **Step 3:** Implementar `marcas.py`, `nuevos.respaldar`, `nuevos.integrar`, `invima.py agregar` y las altas de la tabla; `nombre_corto` usa `marcas.marca(codigo, bodega)` en lugar de `MARCA[codigo[:3]]` y, con marca vacía, no agrega nada.
- [ ] **Step 4:** Pruebas en verde y `cd scripts && python3 -c "import excel_dropi, pendientes_foto, armar_tandas, catalogos, precios"` sin errores.
- [ ] **Step 5:** `python3 scripts/nuevos.py integrar` y luego `python3 scripts/invima.py agregar` (registrarlo en el diccionario `cmds` de `invima.py:393-394`). Pasa si `productos_bodega.csv` y `catalogo/invima.csv` tienen 1421 filas, `python3 scripts/invima.py check` dice OK y los 292 códigos de `nuevos.csv` están en ambos. **No** volver a correr `scripts/listas_nuevas.py`: reescribe `nuevos.csv` y `resumen.json`, que son la especificación de este plan.

### Task 4: Precios

**Files:** Modify: `catalogo/productos.csv` (vía `precios.py`).

- [ ] **Step 1:** Respaldar `catalogo/productos.csv` y correr `python3 scripts/precios.py`.
- [ ] **Step 2:** Comparar con el respaldo: las 1129 filas previas idénticas campo por campo (salvo las 4 de 3Q de la Tarea 1); 292 filas nuevas con `laboratorio` del prefijo y `estado = pendiente`.
- [ ] **Step 3:** Pasa si las 278 de `subir.txt` tienen `ganancia >= 4700`, las 14 sin precio tienen `regla_precio = sin_precio`, y ninguna fila nueva tiene precio sugerido menor que `nuestro_precio + 15000`. No hay competencia en `dropi_precios.csv` para estas marcas: todas salen `sin_competencia`.

### Task 5: Registro sanitario

**Files:** Modify: `catalogo/invima.csv`, `catalogo/propuestas.csv`, `catalogo/formula.txt` (por crear si no existe). Create: `catalogo/fuentes/invima_rs_nso_<fecha>.csv`.

Reglas de estado (las mismas del maestro actual):
- **con:** registro vigente o en trámite de renovación en datos.gov.co, titular en `invima.LABS[prefijo][1]`, y el producto coincide con nombre y variante (tono, sabor, línea). Suplementos y fitoterapéuticos exigen además la presentación (`presentacion_ok = si`). En cosméticos `NSOC` el dato abierto no trae tamaño: basta nombre y variante, y el tamaño se confirma en la foto de la etiqueta (Tarea 7).
- **sin_verificar:** no se encontró registro, hay más de un candidato, no se pudo confirmar presentación o variante, o el titular no es el de la marca. El candidato queda en `registro` y el motivo en `nota`.
- **sin:** el único registro del producto está vencido o cancelado.
- Medicamento (`INVIMA …M`, `PFM`, `PFT`, homeopático) y venta con fórmula: pueden quedar `con`, pero nunca se publican; los de fórmula van a `catalogo/formula.txt`.

- [ ] **Step 1:** `python3 scripts/invima.py descargar` (baja de nuevo los 18 laboratorios; el archivo del día no borra los anteriores).
- [ ] **Step 2:** Respaldar `catalogo/propuestas.csv` (lo reescribe `cruzar`) y correr `python3 scripts/invima.py cruzar catalogo/fuentes/invima_rs_nso_<fecha>.csv`. Revisar a mano `catalogo/propuestas.csv` solo para los 292 nuevos y marcar `aceptar` = `si`, `duda` o vacío con las reglas de arriba; las propuestas de códigos viejos se dejan vacías.
- [ ] **Step 3:** `python3 scripts/invima.py aplicar && python3 scripts/invima.py check`. Pasa con OK.
- [ ] **Step 4:** Registrar en la bitácora el conteo `con / sin / sin_verificar` por prefijo nuevo y cuántos `con` son medicamento.

### Task 6: Catálogos de tiendas y hojas de candidatas

**Files:** Modify: `scripts/catalogos.py:169-187` (`bajar(lista=None, prefijos=None)`) y `:284-287` (opción `--prefijos`, por crear; hoy el CLI solo pasa `sys.argv[2:3]`). Create: `catalogo/fuentes/tiendas_nuevos.json`, `catalogo/listas_nuevas/candidatas/` (hojas `NNN.jpg` + `indice.json`).

**Interfaces:**
- Produces: `catalogos.bajar(lista: str | None = None, prefijos: set[str] | None = None) -> None` (con `prefijos`, solo esas marcas en VTEX y Falabella); `catalogo/listas_nuevas/candidatas/indice.json` = `{"candidatas": {codigo: [{"url", "pagina"}]}, "hojas": [{"hoja", "codigos"}], "sin_candidatas": [codigo]}` (formato de `candidatas_foto.main`).

- [ ] **Step 1: Prueba:** con `bajar_fuente` simulado, `bajar(prefijos={'LIS'})` solo pide fuentes VTEX y Falabella de `LIS`.
- [ ] **Step 2:** Implementar y `python3 scripts/catalogos.py bajar --prefijos LIS,HRB,LED,EDV,PRO`.
- [ ] **Step 3:** Una búsqueda web por marca para hallar su tienda oficial; comprobar a mano si responde `/products.json` (shopify) o `/wp-json/wc/store/v1/products` (woo) y escribir `tiendas_nuevos.json` (`url_base`, `tipo`, `marca`), sin entradas `vtex`. `python3 scripts/catalogos.py bajar catalogo/fuentes/tiendas_nuevos.json`.
- [ ] **Step 4:** `python3 scripts/candidatas_foto.py catalogo/listas_nuevas/subir.txt catalogo/listas_nuevas/candidatas`.
- [ ] **Step 5:** Para `sin_candidatas`: lotes de 20 por laboratorio, hasta 2 búsquedas por referencia, enlaces a `catalogo/listas_nuevas/web_urls.json` (`{codigo: [[url, pagina], …]}`) y `python3 scripts/candidatas_foto.py <lista_web.txt> catalogo/listas_nuevas/candidatas_web catalogo/listas_nuevas/web_urls.json`. Anotar cuántos quedan sin ninguna candidata.

### Task 7: Revisión de fotos (dos revisores)

**Files:** Create: `catalogo/listas_nuevas/fotos_aprobadas.json` = `{codigo: [número de foto en su hoja, …]}` (mismo formato que `catalogo/auditoria/fotos_aprobadas.json`), `catalogo/listas_nuevas/fotos_revision2.json` = `{codigo: {"ok": [n], "fuera": [[n, motivo]]}}`.

- [ ] **Step 1:** Un agente por cada 10 hojas (máximo 8 a la vez) abre las hojas con la herramienta de lectura de imágenes. Aprueba una foto solo si se leen marca, nombre, presentación, contenido neto y, en tintes y sabores, el tono o sabor exacto del código. Fuera: logos, carteles de tienda, collages, otra presentación, imágenes redibujadas o con señales de IA, y las que no se leen.
- [ ] **Step 2:** Un segundo agente, sin ver los motivos del primero, revisa el 100 % de lo aprobado. Solo queda lo que aprueban los dos.
- [ ] **Step 3:** Quitar de `fotos_aprobadas.json` todo número rechazado en la segunda revisión. Registrar cuántos códigos quedan con 3+, 1–2 y 0 fotos.

### Task 8: Fichas

**Files:** Create: `catalogo/fichas/<CODIGO>.json` (solo los 278 nuevos), `catalogo/listas_nuevas/revision_textos.json` = `[{codigo, veredicto, evidencia, accion}]`. Append: `catalogo/nombres_dropi.txt`, `catalogo/privados.txt` (solo códigos nuevos).

- [ ] **Step 1:** Agentes en lotes de 15 por laboratorio, con `catalogo/BRIEF_FICHAS.md`, las páginas `pagina` de `indice.json`, las fotos aprobadas y la fila de `catalogo/invima.csv`. Para cosméticos usan la línea de notificación y solo efectos cosméticos del fabricante. Si no hay fuente con composición y modo de uso, `estado = sin_fuente` y nada inventado.
- [ ] **Step 2:** Nombre corto (39 o menos) en `nombres_dropi.txt`: el del envase o del registro. Si el nombre nombra una enfermedad o un efecto en el cuerpo (diabéticos, artritis, próstata, gastro, presión, tos, dolor, anticaída, crece pelo, anticelulitis, antiedad, despigmentante) y no coincide con el `producto` del registro `con`, el código va a `privados.txt` con el motivo.
- [ ] **Step 3:** Un segundo agente compara cada ficha con su fuente (ingredientes, cantidades, modo de uso, advertencias, registro). Busca promesas de salud con `excel_dropi.PROHIBIDAS` y `auditoria.RECLAMOS`. Lo que corrija se reescribe; lo que no se pueda comprobar pasa a `privados.txt`.
- [ ] **Step 4:** Pasa cuando cada código de `subir.txt` tiene ficha o `estado = sin_fuente`, y veredicto en `revision_textos.json`.

### Task 9: Filas y tandas

**Files:** Modify: `scripts/nuevos.py` (subcomandos `filas` y `tandas`), `tests/test_nuevos.py`. Create: `salida/nuevos/N00_PRUEBA_3.xlsx`, `salida/nuevos/N01_50.xlsx` …, `salida/nuevos/tandas.json`, `salida/nuevos/rechazadas.csv`.

**Interfaces:**
- Consumes: `armar_tandas.revisar(r, p, inv, retenidos, formula) -> list[str]`, `excel_dropi.xlsx`, `excel_dropi.COLS`, `excel_dropi.PROHIBIDAS`, `excel_dropi.es_privado`, `pendientes_foto.FOTOS`, `pendientes_foto.nombre_corto`, `pendientes_foto.medidas`, `tres_fotos.enlace`, `tres_fotos.cajas`, `tres_fotos.acercamientos`, `auditoria.productos_dropi`, `marcas.marca`.
- Produces:
  - `nuevos.imagenes(urls: list[str], cajas: dict) -> tuple[list[str], int]`: 3 enlaces `tres_fotos.enlace` (completa con acercamientos de la primera si hay menos de 3) y cuántas fotos reales distintas trae; sin urls, `(pendientes_foto.FOTOS, 0)`.
  - `nuevos.motivos_privado(codigo: str, inv: dict, ficha: dict, reales: int, retenidos: set, formula: set, hoy: str) -> list[str]`: vacío = se puede publicar.
  - `nuevos.fila(codigo, p, inv, ficha, imgs, nombre) -> list` (20 columnas, `PRIVADO = 'SI'` siempre).
  - CLI `nuevos.py tandas <listado_dropi.json> [filas_por_archivo=50]`: arma todo y escribe en `salida/nuevos/`. `tandas.json` = `{"archivos": [{"archivo", "skus"}], "motivos_privado": {codigo: [motivos]}, "reales": {codigo: n}, "rechazadas": [[codigo, [motivos]]]}`.

Reglas de `motivos_privado`: estado distinto de `con`; registro que empieza por `INVIMA`, `PFM`, `PFT`, `MH`, `MHS`, `MFT`, `MF` o tipo `medicamento`/`fitoterapeutico`; ficha `venta_bajo_formula`, `sin_fuente` o `ficha_corta`; código en `retenidos` (`catalogo/privados.txt`) o `formula` (`actualizar_dropi.FORMULA` ∪ `catalogo/formula.txt`); `vence` a menos de 60 días de `hoy`; `reales < 3` («menos de 3 fotos reales distintas», ver D2); descripción genérica; alguna palabra de `excel_dropi.PROHIBIDAS` en nombre o descripción (va privada y a revisión, no se descarta: «tratamiento capilar» es un tipo de cosmético).

Descripción: la de la ficha si `estado = ficha_lista`; si no, la genérica de `pendientes_foto` (nombre legible, `Marca: <marcas.marca>` solo si no está vacía, «Ficha en construcción…»), siempre de 200 caracteres o más. Una fila con registro `sin` entra privada: `nuevos` descarta el motivo `'INVIMA sin/vencido'` que devuelve `armar_tandas.revisar` (así se cargaron los 23 `sin` que ya están en Dropi) y exige los demás. Peso y medidas: de la ficha o `pendientes_foto.medidas`.

- [ ] **Step 1: Pruebas que fallan**

```python
def test_foto_compartida_entre_dos_codigos(self):
    aprob = {'LIS056': ['https://a/t.jpg'], 'LIS057': ['https://a/t.jpg']}
    self.assertEqual(compartidas(aprob), {'LIS056', 'LIS057'})   # ambos pasan a FOTO PENDIENTE
def test_imagenes(self):
    imgs, n = imagenes(['https://a/1.jpg'], {'https://a/1.jpg': (0, 0, 100, 100)})
    self.assertEqual((len(set(imgs)), n), (3, 1)); self.assertTrue(all(u.endswith('.jpg') and ',' not in u for u in imgs))
    self.assertEqual(imagenes([], {}), (FOTOS, 0))
def test_motivos_privado(self):
    con = {'estado': 'con', 'registro': 'NSOC12345-21CO', 'tipo': 'cosmetico', 'vence': '2030-01-01'}
    ok = {'estado': 'ficha_lista'}
    self.assertEqual(motivos_privado('LIS001', con, ok, 3, set(), set(), '2026-11-28'), [])
    for inv, reales in ((con | {'registro': 'PFT2024-0002998', 'tipo': 'fitoterapeutico'}, 3), (con | {'vence': '2027-01-10'}, 3),
                        (con | {'estado': 'sin_verificar'}, 3), (con, 2)):
        self.assertTrue(motivos_privado('LIS001', inv, ok, reales, set(), set(), '2026-11-28'))
def test_fila_valida(self):
    r = fila('PRO006', PRECIO, SIN_VERIFICAR, {}, FOTOS, 'Burner Stack x360gr')
    self.assertEqual((r[5], r[7], r[9], r[10], len(r)), ('SI', 'PRO006', 300, 106996, 20))
    self.assertGreaterEqual(len(r[3]), 200); self.assertNotIn('Prote', r[3])
    self.assertEqual(revisar(r, PRECIO, SIN_VERIFICAR, set(), set()), [])
def test_tandas_rechaza_listado_corto(self):
    self.assertRaises(SystemExit, cargar_listado, [{'sku': 'HTY001', 'id': '1', 'name': 'x'}] * 10, minimo=1092)
```

Funciones extra que exigen estas pruebas: `nuevos.compartidas(aprobadas: dict[str, list[str]]) -> set[str]` y `nuevos.cargar_listado(D: list[dict], minimo: int) -> dict[str, dict]` (sku → producto; `SystemExit` si `len(D) < minimo`).

- [ ] **Step 2:** Ver fallar. **Step 3:** Implementar. Las urls aprobadas salen de `indice.json` (`candidatas[codigo][n - 1]['url']`, de `candidatas` y `candidatas_web`); las cajas, de `tres_fotos.cajas(urls)` (usa la caché `catalogo/lotes/enlaces_vistos.json`: no correr a la vez que `tres_fotos.py` de la otra sesión).
- [ ] **Step 4:** Pruebas en verde.
- [ ] **Step 5:** Leer el listado de Dropi (Tarea 10, paso 6), guardarlo con `comprobar_dropi.py` y correr `python3 scripts/nuevos.py tandas catalogo/auditoria/dropi_<fecha>.json`. El listado mínimo es 1092. Pasa si: 278 códigos entre archivos y `rechazadas.csv`; ningún SKU ya en Dropi; ningún nombre repetido con Dropi ni entre filas; todas las filas `SI`; `revisar` sin motivos en cada fila. `N00_PRUEBA_3.xlsx` lleva un cosmético LIS con fotos reales, un PRO y un «FOTO PENDIENTE»; esos tres no se repiten en `N01…`.

### Task 10: Carga masiva y verificación

**Files:** Modify: `scripts/nuevos.py` (subcomando `verificar`). Create: `catalogo/listas_nuevas/cargas.csv` (`archivo;sku;resultado;detalle`), `salida/nuevos/errores/<archivo>.json`.

**Interfaces:**
- Produces: `nuevos.verificar(D: list[dict], filas: list[list]) -> list[tuple[str, str, str]]` (sku, resultado `ok|falta|repetido|distinto`, detalle) y CLI `nuevos.py verificar <registro.jsonl> <archivo.xlsx>` (sale con 1 si algo no es `ok`).

- [ ] **Step 1: Prueba:** listado con el SKU dos veces → `repetido`; sin el SKU → `falta`; precio o stock distinto, o `is_private = false` → `distinto`. Implementar y pasar.
- [ ] **Step 2:** El dueño deja abierta su sesión de Dropi en Brave. El agente carga con `ToolSearch` las herramientas de Claude en Chrome en una sola llamada (incluye `file_upload`) y abre `app.dropi.co/dashboard/products`.
- [ ] **Step 3:** Antes de «Procesar», en la página: guardar en `window._errores` el JSON de cada respuesta que traiga `data_error` (parche de `Response.prototype.json`, como en la memoria `dropi-carga-masiva`).
- [ ] **Step 4:** «Carga masiva» → subir el archivo → «Procesar». Esperar en tramos de menos de 150 s (50 filas con fotos ≈ 2,5 min).
- [ ] **Step 5:** Leer `window._errores` y guardarlo en `salida/nuevos/errores/<archivo>.json`. Con «Ningún producto fue guardado»: corregir cada `sku`/`error`, volver a la Tarea 9, paso 5, y subir el archivo nuevo. Nunca subir dos veces el mismo archivo sin pasar por el paso 6.
- [ ] **Step 6:** Releer el listado completo con `list_products` (`supplier_id 1037502`, `page_size 100`, `start_data` = número de página desde 1) hasta que lo leído iguale el total de la página («Mostrando 10 de N productos»). Con la transcripción `.jsonl` del agente que leyó (como `catalogo/auditoria/listado_actualizado.jsonl`): `python3 scripts/comprobar_dropi.py <registro.jsonl>` (escribe `catalogo/auditoria/dropi_<fecha>.json` y reescribe `salida/COMPROBACION_DROPI.csv`, que la otra sesión también usa: avisarle) y `python3 scripts/nuevos.py verificar <registro.jsonl> salida/nuevos/<archivo>.xlsx`.
- [ ] **Step 7:** Orden: `N00_PRUEBA_3` (si falla, se arregla el formato antes de seguir), luego `N01…` de a uno. Pasa cuando cada SKU del archivo está `ok` en `cargas.csv` o tiene un motivo en `rechazadas.csv`, y el total de Dropi sube exactamente en las filas aceptadas.

### Task 11: Publicación

**Files:** Modify: `scripts/verificar_actualizacion.py:9` (segundo argumento opcional con la ruta de `filas.json`; por omisión, la de hoy), `scripts/nuevos.py` (subcomando `publicar`). Create: `salida/nuevos/U_nuevos_NN.xlsx`, `salida/nuevos/filas_publicar.json`.

**Interfaces:**
- Consumes: `actualizar_dropi.COLS`, `tandas.json` → `motivos_privado`.
- Produces: CLI `nuevos.py publicar <registro.jsonl>`: una fila `[id, '', 300, 106996, nuestro_precio, precio_sugerido, 'NO']` por SKU nuevo que está en Dropi y no tiene motivos; `filas_publicar.json` = `{"filas": [...]}`.

- [ ] **Step 1: Prueba:** `verificar_actualizacion` con ruta de filas dada lee esa ruta; `publicar` no incluye SKU con motivos ni SKU ausentes del listado. Implementar y pasar.
- [ ] **Step 2:** Recalcular `motivos_privado` con el `invima.csv` del día (un registro pudo vencer) y correr `python3 scripts/nuevos.py publicar <registro.jsonl>`.
- [ ] **Step 3:** Subir `U_nuevos_*.xlsx` por «Actualización Masiva» (300 filas ≈ 4–5 min) y verificar con `python3 scripts/verificar_actualizacion.py <registro.jsonl> salida/nuevos/filas_publicar.json`. Pasa con `TODO OK`.
- [ ] **Step 4:** Abrir 5 publicados al azar en `/dashboard/products/edit?id=<ID>` y confirmar que se ven 3 fotos y el texto completo.

### Task 12: Pedido de fotos a la bodega

**Files:** Modify: `scripts/nuevos.py` (subcomando `pedir_fotos`). Create: `salida/nuevos/PEDIR_FOTOS_NUEVOS.xlsx`.

- [ ] **Step 1:** Columnas iguales a `salida/PEDIR_FOTOS_A_BODEGA.xlsx`: `CODIGO, PRODUCTO (BODEGA), LABORATORIO, ID DROPI, FOTO 1 FRENTE, FOTO 2 REGISTRO SANITARIO, FOTO 3 COMPOSICION`. Filas: los nuevos con `reales < 3`, primero los que ya tienen registro `con` (los que se podrían publicar), con su `ID DROPI` del listado.
- [ ] **Step 2:** Guía de toma (la del plan anterior, Tarea 12): fondo blanco, luz de día, texto legible, nombre `CODIGO_1.jpg`; en tintes, el número del tono en la foto 1.
- [ ] **Step 3:** El dueño la envía a la bodega. Las fotos que lleguen se suben a mano en la página de edición de cada producto (memoria `dropi-carga-masiva`) y se anotan en `catalogo/fotos_reales_subidas.txt`; luego se repite la Tarea 11 para esos códigos.

### Task 13: Cierre

- [ ] **Step 1:** `python3 -m unittest discover -s tests -v`, `python3 scripts/invima.py check` y un listado completo de Dropi con `comprobar_dropi.py`.
- [ ] **Step 2:** Resumen en `BITACORA.md` y un mensaje corto al dueño con los números y lo que sigue pendiente.

## Criterios de cierre

- `productos_bodega.csv`, `catalogo/productos.csv` y `catalogo/invima.csv` con 1421 filas; `invima.py check` OK; las pruebas en verde.
- Las 278 de `subir.txt` con `ganancia >= 4700`; los 4 de 3Q en Dropi a 30.700 (sugerido 46.600).
- Dropi pasa de 1092 a 1370 productos si entran todos (hasta 1384 si la bodega confirma el costo de los 14 sin precio); si entran menos, `1092 + ok en cargas.csv` = total de Dropi, y cada faltante tiene motivo en `rechazadas.csv`.
- Ningún nuevo público con registro distinto de `con`, medicamento, fórmula, «FOTO PENDIENTE» o motivo en `tandas.json`; cada público con ficha y fotos aprobadas por dos revisores.
- Cada nuevo con menos de 3 fotos reales está en `PEDIR_FOTOS_NUEVOS.xlsx`.
- FUN018, FUN042 y FUN081–084 privados hasta que la bodega responda; los 59 que bajan sin cambio hasta D1.
