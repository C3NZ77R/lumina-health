# Segunda revisión a ciegas (Tarea 6, paso 3) — con tipo

Otro revisor ya aprobó algunas fotos; tú no sabes por qué. Revisas de cero cada foto de tu entrada y solo queda lo que tú también apruebas. Reglas: `.superpowers/sdd/2026-11-29-fotos-470-sin-imagen/task-6-brief.md` (y las que cita). Además:
- Abre en grande (curl a /tmp/claude-1000/rev2_fotos/ + Read) TODA foto donde la miniatura no deje leer marca, nombre exacto, contenido neto y tono/sabor. No confíes en nombres de archivo ni de URL.
- Mismo nombre del envase que el de la bodega (desodorante ≠ antitranspirante; mascarilla ≠ tratamiento; cápsulas ≠ ml). Si el contenido no aparece en ninguna parte, fuera.
Entrada: `<carpeta>/para_rev2_X.json` = `{codigo: {"hoja": "NNN.jpg", "fotos": [n...]}}`; url de la foto n en `<carpeta>/indice.json` → `candidatas[codigo][n-1]`.
Salida: `<carpeta>/rev2_X.json` = `{codigo: {"frente": [n], "angulo": [n], "poster": [n], "fuera": [[n, motivo]]}}`. Solo escribes ese archivo. No uses subagentes.
Devuelve solo: códigos revisados y cuántos con 0, 1, 2 y 3+ fotos ok.
