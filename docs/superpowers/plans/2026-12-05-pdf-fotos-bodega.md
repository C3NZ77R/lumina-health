# PDF para gerencia: productos sin foto y jornada en bodega

**Objetivo:** un PDF con diseño de marca (sin fondos blancos) que le diga a gerencia cuántos productos siguen sin foto real, por qué, y cómo se resuelve con una jornada de fotos en la bodega la semana del 7 de diciembre. Incluye el checklist para marcar en bodega.

**Fuente de datos:** catálogo de Dropi releído con el conector el 05/12/2026 (`catalogo/auditoria/listado_20261205.jsonl`, 1.368 productos).

## Auditoría (resultado)

| Estado | Productos | Cómo se sabe |
|---|---|---|
| Con foto real | 950 | La primera imagen no es el cartel gris |
| A la bodega | 382 | Cartel gris (MD5 `885e2b1d…`) y sin foto en cola de subida |
| Foto encontrada, falta subirla | 31 | Cartel gris, pero están en `salida/fotos_noche/tanda_*.json` |
| Por revisar en Dropi | 5 | El conector devuelve la galería vacía |

De los 382, 4 tienen una foto en internet que se descartó por duda de presentación (FRE104, FRE150, HTY120, LIS112): van a la jornada marcados.

## Pasos

1. `scripts/fotos_bodega_pdf.py <registro.jsonl>`: clasifica cada producto con la tabla de arriba (reusa `auditoria.productos_dropi` y `catalogo_pdf.marcador`) y deja `auditoria.json`.
2. El mismo script arma el HTML con las fuentes de la web (Anton, Inter, Yellowtail) y la paleta del hero (verde, lima, amarillo, rojo), y lo pasa a PDF con Chrome sin cabeza, igual que `catalogo_pdf.py`.
3. Páginas: portada, auditoría, por laboratorio, plan de la jornada, checklist por laboratorio (3 casillas por producto), anexo con lo que no va a la bodega.
4. Verificación: el script comprueba que las cuatro categorías suman el catálogo y que el PDF tiene las páginas esperadas; después se revisa cada página a ojo.
5. Envío por Gmail al correo que indicó el dueño.

**Salida:** `salida/bodega_fotos_2026-12-05/` y copia en `~/Descargas`.
