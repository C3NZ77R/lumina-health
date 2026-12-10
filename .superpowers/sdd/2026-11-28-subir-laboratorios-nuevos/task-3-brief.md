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


## Contexto del controlador (léelo después del texto de arriba)
- Proyecto en /home/camilo/Escritorio/lumina health. NO es git. Antes de modificar cualquier script o archivo, cópialo a `catalogo/respaldos/<nombre>.antes_nuevos_20261128-1936` (si ya existe esa copia, no la pises). `catalogo/respaldos/productos_bodega.csv.antes_nuevos_20261128-1936` e `invima.csv.antes_nuevos_…` ya existen (hechos en la Tarea 0).
- Ya se hizo la Tarea 1: `productos_bodega.csv` tiene 3QS043/046/047/048 a 24000 — no lo reviertas.
- `catalogo/listas_nuevas/titulares.json` (Tarea 2) lo está escribiendo otro agente AHORA. Si al terminar tu código ya existe, usa sus `trozos` en `invima.LABS`. Si no existe, deja `[]` para esos 5 prefijos; la prueba `test_cada_prefijo_en_cada_tabla` fallará solo por eso — repórtalo, el controlador lo completa. Todo lo demás debe quedar en verde.
- Los scripts los usa también otra sesión sobre los 1129 productos ya publicados: para los prefijos viejos nada debe cambiar. Prueba de no regresión obligatoria: guarda `pendientes_foto.nombre_corto(codigo, descripcion)` de los 1129 códigos de `productos_bodega.csv` ANTES de tocar nada y compáralo después: deben ser idénticos. Igual con `catalogos.marcas_en` sobre los nombres de `productos_bodega.csv`, salvo los casos que el brief cambia a propósito (palabra entera para formas de <4 letras) — lista las diferencias en el reporte.
- `invima.py agregar`: mira `cmd_init` para los valores por defecto de cada fila nueva; la fila nueva debe quedar con el mismo formato/codificación que el maestro (utf-8-sig, `;`).
- Paso 5: corre `nuevos.py integrar` y `invima.py agregar` tú mismo (es parte de la tarea). Verifica 1421 filas de datos en ambos, `invima.py check` OK y los 292 códigos de `nuevos.csv` en ambos. NO corras `scripts/listas_nuevas.py`, `precios.py` ni nada que escriba `catalogo/productos.csv` (eso es la Tarea 4).
- No toques `salida/T*`, `salida/P*`, `salida/actualizacion/`, `catalogo/lotes/lote_*`.
- No uses subagentes ni pidas revisión a otros agentes.
- Reporte completo en `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-3-report.md` (archivos tocados con su respaldo, salida de las pruebas, resultado de no regresión, conteos del paso 5). Devuelve solo: estado (DONE / DONE_WITH_CONCERNS / BLOCKED / NEEDS_CONTEXT), resumen de pruebas en una línea, dudas.
