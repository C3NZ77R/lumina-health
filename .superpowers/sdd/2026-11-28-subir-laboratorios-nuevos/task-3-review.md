# Revisión Tarea 3

Spec: OK. Calidad: Aprobada (sin cambios obligatorios).

Verificado de forma independiente:
- No regresión: nombre_corto de los 1129 códigos antiguos idéntico al script respaldado; marcas_en sobre esos nombres sin diferencias.
- productos_bodega.csv: 1421 códigos; las únicas diferencias en las 1129 filas viejas son los precios 3QS de la Tarea 1. invima.csv: 1421 códigos, `invima.py check` OK, los 292 de nuevos.csv están en ambos. BOM de invima.csv conservado.
- PRO003: `X1;3` pasa a `X1,3`, la fila no se parte. integrar con código repetido hace SystemExit antes de escribir. PRO006 -> marca '' y nombre «Burner Stack x 360gr», sin Proteínas.
- Ninguna marca (Arawak, Sundark, 1UP, Mega Plex, Nitro Tech, Bi Pro) se pierde en los 292 nombres nuevos. test_marcas y test_nuevos pasan.

Hallazgos (todos Minor):
- scripts/marcas.py:5 `BI PRO` sin límite de palabra podría coincidir con «BI PROTEIN»; no ocurre en los datos.
- scripts/marcas.py:325 import circular diferido; al correr `pendientes_foto.py` como script se carga el módulo dos veces. Inocuo hoy.
- scripts/pendientes_foto.py:~30 el bucle de recorte puede quitar una marca intermedia (Arawak) si el nombre fuera muy largo; sin casos reales.
- scripts/invima.py:51 invima.LABS con [] para los 5 prefijos hasta que exista titulares.json (ya resuelto por el controlador; test_cada_prefijo_en_cada_tabla falla solo por eso).
