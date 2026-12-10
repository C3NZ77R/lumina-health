# SDD ledger — plan: docs/superpowers/plans/2026-11-28-subir-laboratorios-nuevos.md
Spec: catalogo/listas_nuevas/CONTEXTO.md, resumen.json, nuevos.csv (reachable).
Ruling: carpeta sin git — scripts sdd no corren; briefs a mano en este directorio, "review package" = diff contra respaldos en catalogo/respaldos/*.antes_nuevos_20261128-1936 — es lo que el dueño pidió (no git) — si falla, se pierde trazabilidad por commit, no datos.
Task 0: complete (respaldos 20261128-1936, subir.txt 278)

## Pre-flight
| Par / tarea | Produce → consume | Hallazgo / ruling |
|---|---|---|
| T1 ↔ T11 | `verificar_actualizacion.py` 2º arg (T11 paso 1) → T1 paso 5 | T1 lo necesita antes. Ruling: lo agrego en T1 (1 línea, por omisión igual que antes) — si falla, T11 solo lo verifica. |
| T2 → T3 | `titulares.json` → `invima.LABS` trozos + test_prefijos | orden correcto; T3 espera a T2. |
| T3 → T4/T5/T9 | prefijos en LABS, marcas.marca, nombre_corto | T3 toca scripts compartidos con la otra sesión: solo altas; `nombre_corto` para prefijos viejos debe dar lo mismo (pedir prueba de no-regresión). |
| T5 ↔ T7 | T5 «con» de NSOC exige tamaño confirmado en foto (T7) | se acepta; T5 marca con por nombre+variante, T8/T9 usa fotos. |
| T6 → T7 → T8 → T9 | indice.json, fotos_aprobadas.json, fichas | formatos dados; ok. |
| T9 | tests usan PRECIO, SIN_VERIFICAR sin definir | Ruling: el implementador define fixtures mínimos en el test. |
| T9/T10 | `comprobar_dropi.py` reescribe `salida/COMPROBACION_DROPI.csv` de la otra sesión | avisarle por nota compartida cuando se corra. |
| T10/T11 | Brave con sesión de Dropi | abierta el 28/11 (1092 productos). |
| T1 paso 3 | listado vía agente (transcripción jsonl) | igual que procedimiento existente. |
Ruling: T1 pasos 7-8 dependen de la bodega — quedan abiertos; T1 se cierra con pasos 1-6.
Task 1: complete (pasos 1-6; 7-8 esperan a la bodega). Verificación TODO OK.
Task 4: complete (controlador, 1 comando; criterios del plan verificados)
Task 3: complete (review clean: spec ✅ quality Approved; 4 Minor parked en task-3-review.md — BI PRO sin límite de palabra, import circular diferido, recorte podría quitar marca a mitad, LABS [] hasta T2). Ruling: arreglo «marca repetida» solo en 5 prefijos nuevos — no mover nombres publicados de 3Q — costo si mal: 38 nombres 3Q siguen con «3q … 3Q».
Task 6 (pasos 1-2): complete (review clean; 2 Important heredados de get/bajar — ritmo por hilo y 429 por fuente — parked: Ruling no se corrige ahora, no hubo 429 y las tiendas nuevas son 1 pasada c/u — si mal: una tienda VTEX podría bloquear). VÍA RÁPIDA pedida por la sesión madre 19:47: los 278 privados con marcador ya; registros/fichas/fotos después sobre productos en Dropi.
Task 2: complete (LIS y PRO-Bi Pro con trozo; HRB/LED/EDV nota → sin_verificar).
VÍA RÁPIDA: 278 cargados privados con marcador (N00–N06), verificados 275 ok + 3 duplicados de N00 (stock 0, archivar a mano). Ruling: verificación por conteo tras cada archivo + listado completo al final — costo si mal: un duplicado se detecta tarde.
Pendiente (dueño: «luego vemos las fotos»): T5, T6 paso 4-5, T7, T8, T11, T12, T13.
Ruling: misma cifra con unidad distinta (EDV027, LIS008) = error de lista de bodega; se acepta la foto y Dropi lleva la unidad del envase — si mal: privado igual.
Task 5: complete (agente + ajuste controlador: 7 filas a sin_verificar por regla «más de un candidato / nombre no coincide»). Nuevos con: 14 (LIS).
T7: complete (79 + 6 web, dos revisores). T8: complete (87 ficha_lista revisadas, 54 sin_fuente). T11 (vía Dropi): fotos 85/85, textos 87/87, 0 publicados (D2). T12: PEDIR_FOTOS_NUEVOS.xlsx. Duplicados archivados. Verificación final con listado 1370 ok. Pendiente: miniatura principal (gallery vacío) — investigar; D1/D2/bodega.
