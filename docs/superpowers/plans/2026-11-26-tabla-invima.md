# Tabla INVIMA (con registro / sin registro) — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Clasificar cada referencia de `productos_bodega.csv` como «con INVIMA» o «sin INVIMA», con el número de registro y la prueba, y entregar dos tablas.

**Architecture:** Un solo archivo maestro `catalogo/invima.csv` (una fila por código). Se llena en tres pasadas, de la más barata a la más cara: datos abiertos del INVIMA, páginas de la marca y tiendas, y por último lo que solo la bodega puede responder. Dos tablas de salida se generan de ese archivo.

**Tech Stack:** Python 3 (solo librería estándar), CSV con `;`, navegador para leer páginas.

**Spec:** pedido del usuario del 26/11/2026 (este chat). Este plan se ejecuta **antes** del plan de subida: las descripciones y la decisión de subir dependen de él.

## Global Constraints

- Nunca marcar «con INVIMA» sin un número de registro y una fuente (URL o foto de etiqueta). Sin prueba = `sin_verificar`, no `con`.
- El registro debe corresponder al mismo producto, marca y titular. Un registro de otro laboratorio con nombre parecido no cuenta.
- Estado del registro: solo `vigente` o `en trámite de renovación` cuentan como «con INVIMA». `vencido`, `cancelado` o inexistente van a «sin INVIMA».
- No resolver CAPTCHAs. Si la consulta del INVIMA lo pide, se usa otra fuente o lo consulta el usuario.
- NLB040 (Magnesium Glycinate Ultrateck) queda fijo en «sin INVIMA · alerta 4-2026».
- Códigos de 3 letras = laboratorio (HTY, SIS, JQN, NMD, BOT, NLB, FUN, MRL, BIO, 3QS, FRE, FIT, NTF).

## Review Focus

1. Producto con dos presentaciones (x60 y x120) y un solo registro: ambas filas heredan el registro solo si el registro cubre esa presentación.
2. Número de registro copiado de una tienda con un dígito mal: validar contra el formato (`SD2019-0001234`, `RSA-…`, `NSOC…`, `PFM…`, `INVIMA 20xxM-…`) y marcar `formato_dudoso`.
3. Registro vencido que la tienda sigue mostrando: la fecha de vencimiento manda, no la página.
4. Productos que no necesitan registro INVIMA (por ejemplo, algunos accesorios): categoría `no_aplica`, no «sin INVIMA».
5. Códigos duplicados (FRE173/FRE173B, FRE174/FRE174B): una fila por código, sin colapsarlos.

---

## Estructura de archivos

- Create: `catalogo/invima.csv` — columnas: `codigo;descripcion;laboratorio;tipo;registro;estado;vence;titular;fuente;nivel_prueba;nota`
  - `tipo`: `suplemento` | `fitoterapeutico` | `alimento` | `cosmetico` | `medicamento` | `no_aplica` | `desconocido`
  - `estado`: `con` | `sin` | `sin_verificar`
  - `nivel_prueba`: `invima` (dato oficial) | `marca` (sitio del laboratorio) | `tienda` | `etiqueta` (foto) | `bodega` (dicho por la bodega)
- Create: `scripts/invima.py` — arma, valida y exporta.
- Create: `salida/con_invima.csv`, `salida/sin_invima.csv`, `salida/invima.html` (tabla con filtro por laboratorio y botón «Copiar para Excel», mismo estilo que `index.html`).

### Task 1: Archivo maestro y validador

**Files:** Create `scripts/invima.py`, `catalogo/invima.csv`

**Interfaces — Produces:**
- `python3 scripts/invima.py init` → crea `catalogo/invima.csv` con las 1.129 filas, `estado=sin_verificar`, NLB040 ya en `sin`.
- `python3 scripts/invima.py check` → sale con error si: hay códigos repetidos o faltantes frente a `productos_bodega.csv`; una fila `con` no tiene `registro` y `fuente`; una fila `con` tiene `vence` anterior a hoy; `registro` no cumple ningún formato conocido.
- `python3 scripts/invima.py export` → escribe los tres archivos de `salida/`.

- [ ] **Step 1:** Escribir `check` con sus asserts y un archivo de prueba de 5 filas malas (una por regla); correr y ver que falla en las 5.
- [ ] **Step 2:** Escribir `init`; correr `init` y luego `check`. Esperado: `1129 filas · 0 con · 1 sin · 1128 sin_verificar · OK`.

### Task 2: Pasada 1 — datos oficiales

- [ ] **Step 1:** Buscar en datos.gov.co los conjuntos abiertos del INVIMA (suplementos dietarios, fitoterapéuticos, alimentos, cosméticos). Guardar los que existan en `catalogo/fuentes/` con la fecha de descarga. Si no hay descarga abierta, anotarlo en el plan y pasar a Task 3 sin bloquear.
- [ ] **Step 2:** Añadir `python3 scripts/invima.py cruzar <archivo>`: cruza por titular (nombre del laboratorio) y nombre de producto normalizado; **propone** coincidencias en `catalogo/propuestas.csv` con un puntaje, no escribe en el maestro.
- [ ] **Step 3:** Revisar las propuestas: aceptar solo las de producto y presentación iguales. Pasarlas al maestro con `nivel_prueba=invima`.
- [ ] **Step 4:** `check`. Anotar cuántas quedaron `con`.

### Task 3: Pasada 2 — marca y tiendas (por laboratorio)

Un laboratorio a la vez, en este orden (de más a menos referencias): FRE 254, HTY 131, SIS 127, JQN 105, BOT 89, FUN 84, MRL 68, NLB 58, NMD 55, 3QS 49, BIO 40, NTF 39, FIT 30.

- [ ] **Step 1 (por laboratorio):** Para cada fila `sin_verificar`, buscar el registro en el sitio oficial de la marca y luego en Falabella, Farmatodo, Éxito, Locatel. Copiar número, fuente (URL) y `nivel_prueba`.
- [ ] **Step 2 (por laboratorio):** Si se encuentra la ficha pero **no** muestra registro, dejar `sin_verificar` con `nota=ficha sin registro`.
- [ ] **Step 3 (por laboratorio):** `check` y guardar. Reportar al usuario: con / sin / sin verificar.

### Task 4: Pasada 3 — lo que falta, con la bodega

- [ ] **Step 1:** Exportar `salida/pendientes_bodega.csv` (código, producto, laboratorio) con las filas `sin_verificar`.
- [ ] **Step 2:** El usuario la pasa a la bodega y pide el registro sanitario o foto de la etiqueta. Lo que vuelva entra con `nivel_prueba=bodega` o `etiqueta`.
- [ ] **Step 3:** Lo que la bodega no pueda respaldar queda en `sin`.

### Task 5: Entrega

- [ ] **Step 1:** `python3 scripts/invima.py check && python3 scripts/invima.py export`.
- [ ] **Step 2:** Abrir `salida/invima.html` en el servidor local y confirmar que los conteos de las dos tablas suman 1.129 (más `no_aplica`).
- [ ] **Step 3:** Entregar al usuario las dos tablas y la lista de pendientes.

## Qué no cubre este plan

- No decide si se venden los productos sin INVIMA: eso lo decide el usuario (ver plan de subida, Task 1).
- No consulta alertas sanitarias producto por producto; solo la de Ultrateck ya conocida. Se puede añadir una pasada por laboratorio en la página de alertas del INVIMA.
