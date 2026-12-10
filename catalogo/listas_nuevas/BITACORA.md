# Bitácora — subir laboratorios nuevos (plan 2026-11-28)

## Tarea 0 — Preparación (28/11 19:36)
- Ninguna otra sesión de esta carpeta estaba corriendo.
- Totales: `productos_bodega.csv` 1129 filas, `catalogo/productos.csv` 1129, `catalogo/invima.csv` 1129; Dropi 1092 (767 públicos).
- Respaldos en `catalogo/respaldos/`: `productos_bodega.csv`, `productos.csv`, `invima.csv`, `propuestas.csv` con sufijo `.antes_nuevos_20261128-1936`.
- `catalogo/listas_nuevas/subir.txt`: 278 códigos (los de `nuevos.csv` con precio).
- Creada `salida/nuevos/`.

## Tarea 1 — Laboratorios que ya están en Dropi (28/11 19:41)
- `productos_bodega.csv`: 3QS043, 3QS046, 3QS047, 3QS048 costo 21.000 → 24.000. `precios.py`: solo esas 4 filas cambian en `catalogo/productos.csv` → 30.700 / sugerido 46.600.
- Listado de Dropi leído completo (1092, transcripción en `catalogo/listas_nuevas/listado_20261128.jsonl`).
- `salida/nuevos/U_existentes.xlsx` (10 filas: 4 de 3Q con precio nuevo, siguen públicos; FUN018, FUN042, FUN081–084 privados, mismo precio) subido por Actualización Masiva → «Éxito».
- Verificación: `verificar_actualizacion.py listado_20261128_tras_T1.jsonl salida/nuevos/filas_existentes.json` → TODO OK. Dropi: 1092 productos, 763 públicos (antes 767; FUN018/FUN042 ya eran privados).
- `scripts/verificar_actualizacion.py` acepta 2º argumento con la ruta de filas (antes fijo; por omisión igual).
- `salida/nuevos/PREGUNTAS_BODEGA.txt` listo para que el dueño lo mande: FUN018/042 en X80, FUN081–084, 3QS009 plástico, 59 costos que bajan (no se tocan, D1), costo de los 14 sin precio.
- Pendiente de la bodega: pasos 7 y 8 del plan.

## Tarea 3 (28/11): prefijos nuevos e integración de 292 códigos
- LIS, HRB, LED, EDV, PRO dados de alta en `precios.LABS`, `invima.LABS` (trozos `[]` a la espera de `titulares.json`), `catalogos.MARCAS`/`FALABELLA`, `pendientes_foto.MARCA`, `excel_dropi.MARCA`. Nuevos: `scripts/marcas.py`, `scripts/nuevos.py`, `invima.py agregar`, `tests/`.
- `nuevos.py integrar` -> `productos_bodega.csv` 1421 filas; `invima.py agregar` -> `catalogo/invima.csv` 1421 filas (`invima.py check` OK). Respaldos en `catalogo/respaldos/*.20261128-194231` y `*.antes_nuevos_20261128-1936`.

## Tarea 3 — Integración (28/11 19:43) — en revisión
- Altas de LIS, HRB, LED, EDV, PRO en `precios.py`, `invima.py`, `catalogos.py`, `pendientes_foto.py`, `excel_dropi.py`. Nuevos: `scripts/nuevos.py` (respaldar, integrar), `scripts/marcas.py`, `tests/` (7 pruebas).
- `productos_bodega.csv` e `invima.csv`: 1421 filas; `invima.py check` OK. Nombres de los 1129 viejos sin ningún cambio.
- Corregido: el nombre corto repetía la marca en 32 productos nuevos («Bi Pro … Bi Pro»); ahora no (solo en los 5 prefijos nuevos, para no mover nombres ya publicados de 3Q).
- Falta: trozos de titular INVIMA (espera a la Tarea 2).

## Tarea 4 — Precios (28/11 19:44)
- Respaldo `catalogo/respaldos/productos.csv.20261128-194359`; `precios.py` → 1421 filas.
- Las 1129 previas idénticas salvo los 4 de 3Q (Tarea 1). 292 nuevas, `estado = pendiente`, laboratorio del prefijo.
- Las 278 de `subir.txt`: todas con ganancia ≥ 4.700 y sugerido ≥ precio + 15.000; todas `sin_competencia`. Las 14 sin precio: `sin_precio`.

## Tarea 2 — Titulares (28/11)
- `titulares.json`: LIS → «LISSIA LABORATORIOS» (confirmado en etiqueta); PRO → «NUTRAMERICAN PHARMA» (solo Bi Pro). HRB, LED, EDV sin confirmar en etiqueta → todo ese prefijo `sin_verificar` y privado. Puestos en `invima.LABS`.

## Tarea 6 (parcial) — Catálogos
- `catalogos.bajar --prefijos` creado y revisado. Tiendas: `catalogo/fuentes/tiendas_nuevos.json` (7 Woo; lissia.com.co oficial). Publicaciones: LIS 197 (81 con 3+ fotos), PRO 40, LED 12, EDV 10, HRB 0.
- Hojas de candidatas: detenido a pedido del dueño («luego vemos las fotos»).

## Vía rápida — Carga masiva (28/11 19:47–20:15, pedida por el dueño)
- `nuevos.py tandas` (+ `verificar`): los 278 de `subir.txt`, TODOS privados, imagen «FOTO PENDIENTE», ficha genérica (≥249 caracteres, marca de `marcas.marca`, sin registro ni promesas). 0 rechazadas. 8 llevan la palabra «tratamiento» en el nombre (de la etiqueta) → marcadas para revisar antes de publicar.
- Subidos: N00_PRUEBA_3, N01–N05 (50 c/u), N06 (25). Dropi: 1092 → 1373.
- La prueba N00 se procesó DOS veces (Dropi): LIS001, PRO001, HRB001 duplicados. Copias 2365746, 2365748, 2365750 puestas en stock 0 y privadas (`U_duplicados.xlsx`). **El dueño debe archivarlas a mano** (el navegador no deja archivar). Desde N01 se recargó la página antes de cada archivo y no se repitió.
- Verificación contra el listado completo (`listado_20261128_tras_carga.jsonl`, 1373 leídos): 275 ok, 3 repetidos (los de arriba). Detalle en `catalogo/listas_nuevas/cargas.csv`.
- Ninguno público. Falta: registros (Tarea 5), fotos reales (6–7), fichas (8), publicación (11), pedido de fotos (12).
- Dueño dice que deberían ser ~3 mil: las listas recibidas suman 1421 códigos; faltan listas de la bodega.

## Errores de la lista de la bodega (unidad)
- EDV027: la bodega dice «500ML»; el envase (Kmastron en polvo) dice 500 g.
- LIS008: la bodega dice «260ML»; el pote dice 260 g.
- Regla: nombre y descripción en Dropi llevan la unidad del envase (g), no la de la bodega. Se corrige al poner la ficha (Tarea 8 / `nombres_dropi.txt`) y por la página de edición.

## Tarea 5: Registro sanitario (2026-11-28)
- `invima.py descargar` -> `catalogo/fuentes/invima_rs_nso_2026-11-28.csv`; `cruzar`; `aplicar`; `check` OK (1421 filas: 327 con · 26 sin · 1068 sin_verificar). Respaldos en `catalogo/respaldos/` (invima.csv y propuestas.csv, 20261128-205443).
- Conteo por prefijo nuevo (con / sin / sin_verificar): LIS 18 / 3 / 111 · HRB 0 / 0 / 66 · LED 0 / 0 / 43 · EDV 0 / 0 / 31 · PRO 0 / 0 / 20. Total nuevos 292: 18 / 3 / 271.
- `con` que son medicamento: 0 (todos cosméticos NSOC). `catalogo/formula.txt`: no se creó, ninguno es de fórmula.
- LIS `con`: nombre y variante coinciden con un único registro vigente; el tamaño se confirma con la foto (Tarea 7). LIS `sin`: LIS031, LIS128, LIS130 (único registro con ese nombre y variante, vencido). 23 LIS quedan con candidato en `registro` y el motivo en `nota` (varios registros posibles o variante sin confirmar).
- HRB/LED/EDV: sin titular confirmado (LABS vacío), todo `sin_verificar`. PRO: ningún Bi Pro con registro coincidente; PRO007 y PRO019 no son Bi Pro.

## Tarea 5 — ajuste del controlador (28/11 21:01)
- Por prudencia pasan a `sin_verificar` (respaldo `invima.csv.20261128-210113`): LIS031, LIS128, LIS130 (estaban `sin`, pero hay registros genéricos vigentes sin descartar) y LIS001, LIS010, LIS098, LIS109 (estaban `con`, pero el nombre en el INVIMA no coincide con el de la bodega).
- Nuevos: LIS 14 con / 0 sin / 118 sin_verificar; HRB, LED, EDV, PRO todo sin_verificar. Maestro: 323 con · 23 sin · 1075 sin_verificar · OK.

## Tareas 6–8 y 11–12 — fotos, fichas y textos (28/11 noche)
- Candidatas: 141 códigos con fotos de tienda (36 hojas), 137 sin ninguna (62 HRB). Búsqueda web extra (4 agentes): casi nada para HRB/LED/EDV (solo LED031, sin extensión). Edervit.com en renovación.
- Fotos aprobadas por DOS revisores: 79 códigos (65 con 1 foto real, 14 con 2; ninguno con 3). PRO014 fuera (contenido tapado). Tintes: no se mezclan cajas de líneas distintas.
- Archivos: `salida/nuevos/fotos/CODIGO_n.jpg` (foto real + acercamientos). Cambiadas en Dropi: 62 de 79 (`salida/nuevos/fotos/hechos.txt`).
- Fichas: 141 escritas; tras 2.ª revisión: 87 `ficha_lista`, 54 `sin_fuente`. 8 con promesa en el nombre → `catalogo/privados.txt`. Nombres nuevos en `catalogo/nombres_dropi.txt`.
- Nombre y descripción puestos en Dropi: 23 de 87 (`salida/nuevos/textos_hechos.txt`). Por verificar: LIS091, LED025, LIS052, LIS054, LIS056, LIS057, LIS063–066.
- La sesión de Dropi en Brave se cerró a mitad del trabajo (página de login): falta que el dueño entre otra vez.
- Publicación (Tarea 11): 0. Ningún nuevo tiene 3 fotos reales distintas (D2 sin respuesta) → todos privados.
- Tarea 12: `salida/nuevos/PEDIR_FOTOS_NUEVOS.xlsx` (278, primero los 13 con registro) + `GUIA_FOTOS_BODEGA.txt`.

## Cierre de la noche (29/11 madrugada)
- Sesión de Dropi recuperada (el dueño volvió a entrar).
- Fotos reales puestas en Dropi: 85 productos (79 de tiendas + 6 de búsqueda web: LIS063, LIS079, LIS080, LIS087, PRO006, PRO015), todos con 1–2 fotos reales + acercamientos. Criterio estricto: fuera PRO014 (contenido tapado), LIS074 y LIS125 (bodega «tratamiento», envase «mascarilla»).
- Nombre y descripción revisados (2 agentes) puestos en Dropi: 87 de 87.
- 3 copias de la prueba ARCHIVADAS desde el navegador (2365746, 2365748, 2365750). Activos: 1370.
- Verificación con listado completo (`listado_20261129_final.jsonl`): 275 de N01–N06 ok (precio, stock 300, privado); 0 nuevos públicos; ningún cambio de precio/stock en lo nuestro. 16 viejos pasaron a públicos por `salida/actualizacion/U06_publicar_web.xlsx` de la OTRA sesión (20:13), no por este trabajo. Públicos totales: 779.
- Ojo: en el listado de Dropi y en el conector muchas fotos nuevas no salen como miniatura (gallery vacío) aunque el producto tiene las 3 en su página. Igual pasaba con 122 públicos viejos. Revisar cómo marca Dropi la imagen principal antes de publicar.
- Publicados nuevos: 0 (ninguno tiene 3 fotos reales distintas; D2 sin respuesta).
- `scripts/registro_agente.py`: arma el .jsonl del listado a partir de la transcripción del agente lector (incluye respuestas grandes guardadas aparte).
