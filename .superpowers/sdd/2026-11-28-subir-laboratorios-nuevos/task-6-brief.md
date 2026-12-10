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

### Task 6: Catálogos de tiendas y hojas de candidatas

**Files:** Modify: `scripts/catalogos.py:169-187` (`bajar(lista=None, prefijos=None)`) y `:284-287` (opción `--prefijos`, por crear; hoy el CLI solo pasa `sys.argv[2:3]`). Create: `catalogo/fuentes/tiendas_nuevos.json`, `catalogo/listas_nuevas/candidatas/` (hojas `NNN.jpg` + `indice.json`).

**Interfaces:**
- Produces: `catalogos.bajar(lista: str | None = None, prefijos: set[str] | None = None) -> None` (con `prefijos`, solo esas marcas en VTEX y Falabella); `catalogo/listas_nuevas/candidatas/indice.json` = `{"candidatas": {codigo: [{"url", "pagina"}]}, "hojas": [{"hoja", "codigos"}], "sin_candidatas": [codigo]}` (formato de `candidatas_foto.main`).

- [ ] **Step 1: Prueba:** con `bajar_fuente` simulado, `bajar(prefijos={'LIS'})` solo pide fuentes VTEX y Falabella de `LIS`.
- [ ] **Step 2:** Implementar y `python3 scripts/catalogos.py bajar --prefijos LIS,HRB,LED,EDV,PRO`.
- [ ] **Step 3:** Una búsqueda web por marca para hallar su tienda oficial; comprobar a mano si responde `/products.json` (shopify) o `/wp-json/wc/store/v1/products` (woo) y escribir `tiendas_nuevos.json` (`url_base`, `tipo`, `marca`), sin entradas `vtex`. `python3 scripts/catalogos.py bajar catalogo/fuentes/tiendas_nuevos.json`.
- [ ] **Step 4:** `python3 scripts/candidatas_foto.py catalogo/listas_nuevas/subir.txt catalogo/listas_nuevas/candidatas`.
- [ ] **Step 5:** Para `sin_candidatas`: lotes de 20 por laboratorio, hasta 2 búsquedas por referencia, enlaces a `catalogo/listas_nuevas/web_urls.json` (`{codigo: [[url, pagina], …]}`) y `python3 scripts/candidatas_foto.py <lista_web.txt> catalogo/listas_nuevas/candidatas_web catalogo/listas_nuevas/web_urls.json`. Anotar cuántos quedan sin ninguna candidata.


## Contexto del controlador
- Proyecto /home/camilo/Escritorio/lumina health, no es git. Respalda `scripts/catalogos.py` antes de tocarlo: ya existe `catalogo/respaldos/catalogos.py.antes_nuevos_20261128-1936` (de la Tarea 3, que dio de alta LIS/HRB/LED/EDV/PRO en MARCAS y FALABELLA); haz otra copia `catalogo/respaldos/catalogos.py.antes_T6` con el estado actual.
- ESTA ENTREGA SON SOLO LOS PASOS 1 Y 2: la prueba (en `tests/test_catalogos.py`, empieza con `sys.path.insert(0, 'scripts')`, simula `bajar_fuente` con unittest.mock y no escribe `catalogo/fuentes/catalogos.json` real — simula también la escritura o redirige `SALIDA`/`FUENTES` a un directorio temporal), el parámetro `prefijos` de `bajar` y la opción `--prefijos LIS,HRB` del CLI. Con `prefijos`, solo se piden las fuentes VTEX y Falabella de esos prefijos (Shopify/Woo fijos de otros laboratorios NO se piden); sin `prefijos`, todo igual que hoy.
- Luego corre `python3 scripts/catalogos.py bajar --prefijos LIS,HRB,LED,EDV,PRO` (respeta el ritmo de la tienda que ya tenga el script; si una tienda da 429 se detiene esa). Ojo: `bajar` reescribe `catalogo/fuentes/catalogos.json` sumando lo previo (no borra) — respáldalo antes en `catalogo/respaldos/catalogos.json.antes_T6`.
- Pasos 3, 4 y 5 NO son tuyos (otro agente busca las tiendas oficiales).
- Suite completa en verde salvo `test_cada_prefijo_en_cada_tabla` (falla conocida: falta titulares.json).
- No uses subagentes. Reporte completo en `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-6-report.md` (incluye la salida por laboratorio de `bajar`: publicaciones y con 3+ fotos para LIS/HRB/LED/EDV/PRO). Devuelve solo estado, una línea de pruebas y los conteos por prefijo.
