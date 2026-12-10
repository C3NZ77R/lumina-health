# Tarea 5: Registro sanitario - reporte

Estado: DONE (check OK, 13 pruebas OK, `invima.py test` OK).

Conteo de los 292 nuevos (con / sin / sin_verificar):
- LIS 18 / 3 / 111
- HRB 0 / 0 / 66
- LED 0 / 0 / 43
- EDV 0 / 0 / 31
- PRO 0 / 0 / 20
- Total 18 / 3 / 271. `con` que son medicamento: 0.

Maestro completo: 1421 filas, 327 con, 26 sin, 1068 sin_verificar.

Pasos: descarga 2026-11-28 (`catalogo/fuentes/invima_rs_nso_2026-11-28.csv`), respaldos 20261128-205443, `cruzar` (solo LIS y PRO generaron candidatos; HRB/LED/EDV no tienen titular), 46 propuestas marcadas (21 `si`, 25 `duda`), `aplicar`, `check`. Todos los demás nuevos quedaron `sin_verificar` con motivo en `nota`. Las propuestas de códigos viejos quedaron vacías.

Criterio: `si` solo con un único registro vigente que coincide en nombre, tipo y variante (LIS001, 005, 006, 007, 010, 013, 014, 029, 030, 033, 034, 075, 098, 108, 109, 110, 115, 129). `sin`: LIS031, LIS128, LIS130 (único registro con ese nombre y variante, vencido). `duda` (candidato en `registro`, nota con el motivo): 23 LIS con varios registros posibles o variante sin confirmar.

Dudas para el controlador:
1. LIS031 (vence 2026-06-13), LIS128/130 (2025-09-17) quedaron `sin` por vencidos; hay registros genéricos «SHAMPOO» vigentes sin variante que no se pudieron descartar. Pasarlos a sin_verificar si se prefiere ser más conservador.
2. LIS001, LIS109, LIS010, LIS098: el nombre INVIMA es más largo que el de la bodega (ej. «aceite de almendras y semillas de uva», «La Bomba»); aceptados como `con`, confirmar en la foto de la etiqueta (Tarea 7).
3. PRO007 y PRO019 no son Bi Pro; los candidatos son alimentos genéricos con muchas variedades, no se aceptó ninguno.
4. `catalogo/formula.txt` no se creó (ningún nuevo es de fórmula).
5. Bitácora actualizada en `catalogo/listas_nuevas/BITACORA.md`.
