# Segunda revisión de fotos (Tarea 7, paso 2) — a ciegas

Otro revisor ya aprobó algunas fotos. Tú NO sabes por qué; revisas de cero cada foto aprobada y solo queda lo que tú también apruebas.
Las reglas son las de `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-7-brief.md` (léelas), MÁS estas aclaraciones:
- UNA SOLA LÍNEA por código. En tintes Lissia: los códigos «TINTES LISSIA x-y» son el tinte normal; «TINTE SIN AMONIACO/AMONIANCO x-y» es otra línea. Una caja «sin amoníaco» NO vale para un código de tinte normal, ni al revés. Si el nombre no dice la línea y las fotos muestran cajas de dos líneas distintas (p. ej. roja Biotina y roja Keratina), fuera las de la línea que no se pueda asegurar; ante la duda, fuera.
- El nombre del envase debe ser el del código: «Bálsamo» solo si el envase dice bálsamo (o el mismo nombre comercial); un «acondicionador» no vale por un «bálsamo».
- Misma cifra con unidad distinta (bodega «260ML», envase «260 g») se acepta: es error de la lista.
- Abre en grande (curl a /tmp/claude-1000/fotos_rev2/ y Read) toda foto donde la miniatura no deje leer contenido neto o tono. No confíes en el nombre del archivo de la URL.

Entrada: tu archivo `catalogo/listas_nuevas/candidatas/para_rev2_X.json` = `{codigo: {"hoja": "NNN.jpg", "fotos": [n, ...]}}`. Mira cada foto n de ese código en su hoja (`catalogo/listas_nuevas/candidatas/<hoja>`; la url está en `indice.json` → `candidatas[codigo][n-1]`).
Salida: `catalogo/listas_nuevas/candidatas/rev2_X.json` = `{codigo: {"ok": [n...], "fuera": [[n, "motivo"]...]}}` con todos tus códigos. Solo escribes ese archivo. No uses subagentes.
