# Listas nuevas de la bodega (recibidas el 28/11/2026)

El dueño dejó 13 CSV en `~/Descargas`; están copiados aquí. Los leyó `scripts/listas_nuevas.py` (salidas: `resumen.json`, `nuevos.csv`).

## Qué traen

| Archivo | Prefijo | Fecha de la lista | Filas |
|---|---|---|---|
| `LISIA.CSV` | LIS (Lissia, cosmética capilar) | 2026-07 | 132 |
| `lissiaa.CSV`, `lissia.CSV` | LIS, versiones viejas (abril, marzo) | — | 132, 119 |
| `herbeas.CSV` | HRB (Herbeas / N.H) | 2026-07 | 66 |
| `ledmar.CSV` | LED (Ledmar: Arawak, cosmética y otros) | 2026-08 | 43 |
| `edervit.CSV` | EDV (Edervit) | 2026-04 | 31 |
| `bi pro lista de precios.CSV` | PRO (proteínas de VARIAS marcas: Bi Pro, Mega Plex, Nitro Tech, 1UP…) | 2026-11 | 20 |
| `3q.CSV`, `NATURFAR.CSV`, `funat.CSV`, `medy.CSV`, `bio.CSV` = `biopronat.CSV` (idénticos) | 3QS, NTF, FUN, NMD, BIO: laboratorios que YA están en Dropi | varias | — |

- Codificación latin-1; encabezado de varias líneas; columnas `Código,Descripción,Unidades,ua,Precio`.
- **292 códigos nuevos** (LIS 132, HRB 66, LED 43, EDV 31, PRO 20). 14 no tienen precio: EDV010, EDV011, HRB012, HRB015, HRB023, HRB036, LED007, LIS009, LIS014, LIS015, LIS073, PRO003, PRO004, PRO005. Quedan **278 para subir**.
- Ninguna de las 36 referencias que estaban sin precio lo recibió.

## Cambios en laboratorios que ya están en Dropi

- 63 precios distintos: 4 suben (3QS043, 3QS046, 3QS047, 3QS048: 21.000 → 24.000) y 59 bajan (BIO 31, NMD 26, NTF014, 1 de FUN). La lista de BIO es de abril de 2026: puede ser más vieja que la que ya usamos. Detalle en `resumen.json` → `precio_cambiado`.
- Presentación distinta en el nombre: FUN018 (X60GR → X80GR) y FUN042 (X60 CAP → X80 CAP). 3QS009 ahora se llama «FOSFO 3 3Q PLASTICO *1000 GR».
- FUN081 a FUN084 están en Dropi y no salen en la lista nueva de Funat.

## Estado de Dropi al recibirlas (28/11, tarde)

- 1092 productos (1090 con código + 2 creados a mano). 767 públicos.
- Todos los precios ya incluyen $1.700 de embalaje; `scripts/precios.py` lo suma (`EMBALAJE`), así que `catalogo/productos.csv` ya coincide con Dropi.
- `scripts/actualizar_dropi.py` ahora toma los precios de `catalogo/productos.csv` y se puede repetir sin sumar el embalaje dos veces.
- 271 productos siguen privados con «FOTO PENDIENTE» (`salida/PEDIR_FOTOS_A_BODEGA.xlsx`).
