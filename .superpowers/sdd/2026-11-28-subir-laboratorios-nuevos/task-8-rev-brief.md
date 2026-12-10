# Revisión de textos de fichas (Tarea 8, paso 3) — segundo revisor

Proyecto: /home/camilo/Escritorio/lumina health. Revisas fichas escritas por otro agente: `catalogo/fichas/<CODIGO>.json`. Tu lista de códigos: `catalogo/listas_nuevas/revtexto_X.json`.
Contexto de cada código (nombre de bodega, INVIMA, páginas): `catalogo/listas_nuevas/fichas_lote_*.json`. Reglas de escritura: `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-8-brief.md` y `catalogo/BRIEF_FICHAS.md`.

Por cada ficha:
1. Abre su(s) `fuentes_descripcion` (WebFetch o curl) y compara: producto y presentación exactos (ml/g, tono, sabor, línea), ingredientes, cantidades, modo de uso, advertencias. Todo dato del texto debe estar en la fuente.
2. Busca promesas: `excel_dropi.PROHIBIDAS` (en `scripts/excel_dropi.py`) y `auditoria.RECLAMOS` (`scripts/auditoria.py`), más «crece», «anticaída», «antiedad» como efecto. Cosméticos: solo efectos cosméticos.
3. Registro: solo si `catalogo/invima.csv` dice `estado = con` para ese código, y debe ser ese número. Ningún otro número.
4. Reglas fijas del controlador: un «acondicionador» NO es fuente de un código «bálsamo» (→ `sin_fuente`); unidad distinta solo vale si la cifra es la misma (260 g ↔ 260 ml) y entonces el nombre y texto usan la unidad del envase/fuente; si la cifra difiere → `sin_fuente`. Una variante del nombre de bodega que no aparece en la fuente (p. ej. «Dior») → `sin_fuente`.
5. Si puedes corregirlo con la fuente, REESCRIBE la ficha (mismo formato). Si no se puede comprobar, pon `estado = sin_fuente` y el motivo en `nota`. Si el nombre trae promesa, deja/añade `"privado": "nombre con promesa: <palabra>"`.
Salida: además de reescribir fichas, escribe `catalogo/listas_nuevas/revision_textos_X.json` = `[{"codigo", "veredicto": "ok"|"corregida"|"sin_fuente", "evidencia": "…", "accion": "…"}]`. No toques otros archivos. No uses subagentes.
Devuelve solo los conteos por veredicto.
