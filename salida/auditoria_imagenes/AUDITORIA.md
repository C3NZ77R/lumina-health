# Auditoría de imágenes en Dropi (29/11/2026)

Fuente: listado completo del proveedor 1037502 leído con el conector (`catalogo/listas_nuevas/listado_20261129_final.jsonl`, 1370 activos) + huella MD5 de la primera imagen de cada producto (`catalogo/auditoria/imagenes_2026-11-29/png_hashes.json`).

| Estado | Productos | Cómo se sabe |
|---|---|---|
| **Sin ninguna imagen real** (solo «FOTO PENDIENTE») | **470** (193 nuevos + 277 viejos; todos privados) | La primera imagen es la PNG gris del marcador: MD5 `885e2b1d4fcf51b053a3968dac42b00a` (470 iguales). Lista: `SIN_IMAGEN.xlsx` / `sin_imagen.csv`. |
| Con fotos reales, sin imagen principal marcada | 218 | El conector las da vacías (`gallery[0]`), pero las 218 tienen fotos reales según `catalogo/fotos_reales_subidas.txt` (147) y `salida/nuevos/fotos/hechos.txt` (71); comprobado a mano en EDV004. Pasa cuando las fotos se cambian en la página de edición. El listado de Dropi les muestra miniatura gris. |
| Con imagen real | 682 | jpg/webp/png distintas del marcador. |

Los 470 por laboratorio: Herbeats 62, Natural Freshly 59, Lissia 58, Ledmar 38, Jaquin 35, Botanitas 28, 3Q 25, Edervit 25, Funat 21, Mineralin 21, NT Labs 20, Natural Medy 20, Natural System 19, Fitocol 10, Proteínas 10, Healthy America 9, Naturfar 6, Biopronat 4.
INVIMA: 20 `con`, 22 `sin`, 428 `sin_verificar`.

**Decisión del dueño (29/11):** no se piden fotos a la bodega. Las fotos salen de la competencia (otros proveedores en Dropi, tiendas, Mercado Libre, redes), por descarga o pantallazo recortado; si hace falta, con el fondo cambiado a un color plano. Plan: `docs/superpowers/plans/2026-11-29-fotos-470-sin-imagen.md`.
