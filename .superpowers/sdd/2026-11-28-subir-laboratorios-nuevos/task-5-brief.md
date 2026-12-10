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


## Contexto del controlador
- Proyecto /home/camilo/Escritorio/lumina health (no es git). Respaldo antes de escribir: `python3 scripts/nuevos.py respaldar <archivo>` para `catalogo/invima.csv` y `catalogo/propuestas.csv`.
- Titulares ya cargados en `scripts/invima.py` LABS: LIS → ["LISSIA LABORATORIOS"]; PRO → ["NUTRAMERICAN PHARMA"] (válido SOLO para los Bi Pro: PRO001, 008, 009, 013–017, 020); HRB, LED, EDV → [] (sin titular confirmado: todo ese prefijo queda `sin_verificar`, con candidato y motivo en `nota` si lo hay). Detalle y evidencia en `catalogo/listas_nuevas/titulares.json` y `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-2-report.md`.
- Los 278 ya están en Dropi PRIVADOS. Esta tarea solo llena el registro; no toca Dropi.
- Lissia son cosméticos NSOC: basta nombre + variante (tono/línea); el tamaño se confirma con la foto. Los tintes tienen un registro por línea/tono: compara el tono.
- Solo marca `aceptar` en propuestas de los 292 códigos nuevos (LIS/HRB/LED/EDV/PRO); las de códigos viejos quedan vacías.
- Si `invima.py descargar` no baja nada para HRB/LED/EDV (trozos vacíos), está bien: quedan `sin_verificar`.
- No uses subagentes. Reporte completo en `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-5-report.md` con el conteo con/sin/sin_verificar por prefijo nuevo y cuántos `con` son medicamento. Devuelve solo estado, ese conteo y dudas.
