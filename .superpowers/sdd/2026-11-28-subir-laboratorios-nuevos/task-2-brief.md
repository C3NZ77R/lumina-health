### Task 2: Titulares INVIMA de los laboratorios nuevos

**Files:** Create: `catalogo/listas_nuevas/titulares.json` = `{prefijo: {"laboratorio": str, "trozos": [str], "evidencia": [{"titular", "grupo", "vigentes", "vencidos", "consulta"}], "nota": str}}`.

Método (no se inventa ningún titular): consultas a `https://www.datos.gov.co/resource/ui32-p9f2.json` con `$select=titular,grupo,estadoregistro,count(*) as n`, `$group=titular,grupo,estadoregistro`, una vez con `upper(titular) like '%<MARCA>%'`, otra con `upper(nombrerol) like '%<MARCA>%'` y otra con `upper(producto) like '%<MARCA>%'`. Un titular entra a `trozos` solo si (a) aparece en esas consultas con productos de la marca y (b) la etiqueta de al menos un producto de la lista (foto de tienda o de bodega) lo nombra como titular o fabricante. Los trozos van en mayúsculas, sin apóstrofes ni tildes (la consulta los rompe).

Lo que ya mostró una consulta del 28/11 (punto de partida, por confirmar con (b)):

| Prefijo | Titular hallado | Tipo esperado |
|---|---|---|
| LIS | LISSIA LABORATORIOS … PROPIEDAD DE CARLOS BUITRAGO BUITRAGO (y la forma invertida «CARLOS BUITRAGO BUITRAGO PROPIETARIO…»); unas 1.000 vigentes, 300 vencidas | Cosméticos `NSOC…`; ningún suplemento |
| HRB | HERBEATS PHARMACEUTICAL S.A.S (alimentos) y NATURAL'S HERBEAT'S de CESAR ANDRES HERNANDEZ MANRIQUE (cosméticos y alimentos, muchas vencidas) | Alimentos `RSA/NSA`, cosméticos, quizá suplementos `SD` |
| LED | Ningún titular se llama Ledmar. Los productos con LEDMAR o ARAWAK en el nombre son de LABORATORIOS PRONABELL S.A.S. (fitoterapéuticos, cosméticos y 2 suplementos; la mayoría vencidos). SUNDARK no aparece | Cremas Arawak y Sundark: cosméticos; jarabes y cápsulas: fitoterapéuticos o suplementos |
| EDV | EDERVIT SALUD Y NUTRICION S.A.S (26 cosméticos vigentes, 1 fitoterapéutico). Productos con EDERVIT en el nombre también figuran con JG PHARMA LAB S.A.S. y COMERCIALIZADORA BIOHEL (alimentos) | Los jarabes y polvos pueden estar a nombre del fabricante: confirmar en etiqueta |
| PRO | Sin consultar. Una consulta por marca: BI PRO, MEGA PLEX, NITRO TECH, 1UP, STACK, TRI CARBS, PANCAKE | Importados: alimentos `RSA/RSiA` o suplementos `SD`, a nombre del importador |

- [ ] **Step 1:** Correr las consultas (una a la vez, 1 s entre ellas) y llenar `evidencia`.
- [ ] **Step 2:** Confirmar (b) con fotos de etiqueta de las tiendas oficiales; lo que no se confirme queda en `nota` y no entra a `trozos`.
- [ ] **Step 3:** Pasa cuando cada prefijo tiene al menos un trozo confirmado, o una `nota` que explique por qué no (entonces todo ese prefijo queda `sin_verificar` y privado).


## Contexto extra del controlador
- Carpeta del proyecto: /home/camilo/Escritorio/lumina health (no es git). Solo escribes `catalogo/listas_nuevas/titulares.json` y tu reporte.
- Códigos y nombres de los productos nuevos: `catalogo/listas_nuevas/nuevos.csv` (`codigo;descripcion;...`), prefijos LIS, HRB, LED, EDV, PRO.
- Consultas con `curl -sG` y `--data-urlencode` a la URL del plan; 1 s entre consultas (`sleep 1` dentro del mismo comando bash está bien).
- Paso (b): para confirmar que la etiqueta nombra al titular/fabricante, busca fotos de etiqueta (cara posterior) en la tienda oficial de la marca o en droguerías grandes (WebSearch/WebFetch; descarga la imagen con curl a /tmp/claude-1000/titulares/ y ábrela con Read). Basta UN producto de la lista por titular. Si no logras confirmar, deja el titular en `evidencia` y explica en `nota`; no lo pongas en `trozos`.
- Para PRO las marcas son importadas (Bi Pro es colombiana — Bi Pro / Pronutrition, confirma), el titular será el importador.
- `trozos` = subcadenas en MAYÚSCULAS sin tildes ni apóstrofes que identifiquen al titular en el campo `titular` del dato abierto (ej. "LISSIA LABORATORIOS", "CARLOS BUITRAGO BUITRAGO").
- No uses subagentes. Educación: no envíes datos del dueño a ningún servicio.
- Reporte: escribe todo el detalle en `.superpowers/sdd/2026-11-28-subir-laboratorios-nuevos/task-2-report.md` y devuelve solo: estado (DONE / DONE_WITH_CONCERNS / BLOCKED), trozos por prefijo en una línea, y dudas.
