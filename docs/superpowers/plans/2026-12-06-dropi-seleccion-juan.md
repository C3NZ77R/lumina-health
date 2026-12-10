# Selección de Juan en Dropi Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Dejar completos en Dropi los 32 productos que Juan escogió para el ecommerce y crear el que falta (gomitas de creatina Forcehold).

**Architecture:** Primero se mide en la web de Dropi qué tiene cada producto. Luego se corrige solo lo que esté corto, producto por producto, y Forcehold entra por carga masiva con el script que ya existe.

**Tech Stack:** Dropi web (Brave + extensión de Claude), conector `list_products`, `scripts/excel_dropi.py`, `scripts/tres_fotos.py`.

**Spec:** chat de Juan del 06/12/2026 (`shopify/seleccion_juan_ecommerce.csv`) y el pedido «eso hay que subirlo a Dropi». No hay documento de diseño aparte.

## Lo que ya está comprobado (06/12/2026, por el conector)

- Los 32 existen en Dropi como productos de Lumina (proveedor 1037502): públicos, stock 300, sin variaciones, con foto principal que carga.
- **No hay que volver a subirlos.** Una carga masiva con sus SKU falla entera por SKU repetido, y sin SKU los duplica.
- Forcehold no está en Dropi (la búsqueda devuelve 0). En `catalogo/auditoria/mercado_ofertas.json` figura «CREATINE FORCEHOLD, 120 GUMMIES» en healthy-america.com.co a $99.000 al público (precio guardado, no revisado hoy).
- La creatina 2359288 no tiene SKU, y en la tienda Shopify tampoco tiene descripción.
- **No comprobado:** cuántas fotos y qué descripción tiene cada uno dentro de Dropi. El conector no lo entrega y la sesión web está cerrada.

## Fotos por el conector de Dropi: no se puede

El conector conectado a Claude solo consulta productos, pedidos, transportadoras y ciudades, cotiza envíos y crea pedidos. No tiene ninguna herramienta para crear o editar productos ni para subir fotos (revisado el 06/12/2026). Las fotos van por la web: edición del producto, una por vez (productos que ya existen), o carga masiva con enlaces (solo productos nuevos, como Forcehold). El conector sirve para verificar después que la foto principal quedó.

## Global Constraints

- Antes de tocar precios en Dropi, entregar Excel de revisión y esperar aprobación.
- Precio de producto nuevo: costo de bodega + 3.000 mínimo, hasta 5.000; la bolsa (500) sale de la ganancia.
- Nombre de máximo 39 caracteres; descripción de mínimo 300 (150 con `ficha_corta`); 3 fotos.
- Fotos reales del producto. Nada generado con IA para Dropi.
- Sin palabras de `PROHIBIDAS` (`scripts/excel_dropi.py`) y sin mencionar INVIMA si el registro no está verificado.
- Stock 300, bodega 106996, categoría Salud.
- Un solo agente de navegador, una pestaña.

## Lo que se necesita de personas

| Quién | Qué | Bloquea |
|---|---|---|
| Camilo | Iniciar sesión en Dropi en Brave | Tareas 1 a 4 |
| Juan o Miguel | Costo de bodega de Forcehold y si hay unidades | Tarea 4 |
| Juan o Miguel | Foto de la etiqueta de Forcehold (registro INVIMA, contenido) y fotos del frasco | Tarea 4 |

## Review Focus

1. Producto que ya tiene 3 fotos: se le agregan otras y quedan repetidas. Se espera que no se toque.
2. Borrar la foto principal al cambiar fotos: el listado queda con miniatura gris. Se espera que siempre quede una principal.
3. Carga masiva procesada dos veces (ya pasó con LIS001). Se espera exactamente un Forcehold.
4. Registro INVIMA de Forcehold inexistente o de otra presentación. Se espera que no se publique.
5. Costo de Forcehold tan alto que supere los $99.000 del público. Se espera aviso antes de subirlo.

---

### Task 1: Medir los 32 dentro de Dropi

**Files:** Create: `catalogo/auditoria/juan32_dropi.csv`

**Interfaces:** Consumes: `shopify/seleccion_juan_ecommerce.csv`. Produces: columnas `id;sku;n_fotos;hay_principal;largo_descripcion;descripcion;privado`.

- [x] **Step 1:** Comprobar que `https://app.dropi.co/dashboard/products` abre sin pedir inicio de sesión.
- [x] **Step 2:** Recorrer `/dashboard/products/edit?id=<ID>` para los 32; contar tarjetas de la pestaña «Imagen del producto» y leer el texto de `.ProseMirror`. No guardar nada.
- [x] **Step 3:** Verificar que el CSV tiene 32 filas y marcar los que tengan `n_fotos < 3`, sin principal, `largo_descripcion < 300` o texto de relleno.

### Task 2: Completar fotos

**Files:** Modify: `catalogo/fotos_dropi/<SKU>/`

**Interfaces:** Consumes: `juan32_dropi.csv`; `acercamientos(caja)` y `contenido(im)` de `scripts/tres_fotos.py`.

- [x] **Step 1:** Para cada fila con `n_fotos < 3`, reunir fotos reales de `catalogo/imagenes/<SKU>/`; lo que falte para 3 sale de acercamientos de la foto real.
- [x] **Step 2:** Mirar cada foto antes de subirla: mismo producto, misma presentación.
- [x] **Step 3:** Subir una por vez en la página de edición, Guardar y confirmar.
- [x] **Step 4:** Verificar al recargar: 3 fotos y una principal; el conector devuelve `gallery` con imagen.

**Resultado Tareas 1 y 2 (06/12/2026):** 31 de 32 ya tenían 3 fotos; a SIS036 se le agregó un acercamiento y quedó con 3 y principal. Relleno «Ficha en construcción»: JQN002, BOT021, HTY101, 3QS008, PRO006. BOT021 tiene foto de otra marca (Medick 30 ml). Textos para revisar en `salida/descripciones_juan_revision.md`. La creatina sí tiene descripción en Dropi (637); falta copiarla a Shopify.

### Task 3: Completar descripciones y la creatina

**Files:** Create o Modify: `catalogo/fichas/<SKU>.json`

**Interfaces:** Consumes: `juan32_dropi.csv`.

- [x] **Step 1:** Redactar las descripciones cortas o de relleno a partir de la etiqueta o de una fuente anotada en `fuentes_descripcion`. La creatina 2359288 entra seguro si Dropi la muestra vacía.
- [x] **Step 2:** Mostrar a Camilo los textos nuevos antes de pegarlos.
- [x] **Step 3:** Pegar cada uno en `.ProseMirror` (`document.execCommand('insertHTML', …)`), Guardar y confirmar.
- [ ] **Step 4:** Si la edición permite SKU, poner `HSP002` a la creatina.
- [x] **Step 5:** Verificar al recargar que `largo_descripcion >= 300` en todas las corregidas.

**Hecho 06/12/2026:** seis descripciones pegadas y verificadas al recargar (2364929, 2366015, 2365212, 2365223, 2364845, 2366005). SKU de la creatina sin tocar.

### Task 4: Crear Forcehold

**Files:** Create: `catalogo/fichas/HSP001.json`; Modify: `catalogo/productos.csv`, `catalogo/invima.csv`, `catalogo/subidos.txt`

**Interfaces:** Produces: SKU `HSP001`, nombre `Creatina Gomitas Forcehold x120`.

- [ ] **Step 1:** Confirmar que `HSP001` y `HSP002` no existen en `productos.csv` ni en Dropi.
- [ ] **Step 2:** Verificar el registro de la etiqueta en datos.gov.co y escribir la fila en `invima.csv` (`con`, `sin_verificar` = privado, `sin` = no sube).
- [ ] **Step 3:** Escribir la fila de `productos.csv` y la ficha (claves como `fichas/FIT021.json`, `estado: ficha_lista`, 3 imágenes con enlace público).
- [ ] **Step 4:** Entregar a Camilo precio y sugerido en Excel y esperar aprobación.
- [ ] **Step 5:** Run `python3 scripts/excel_dropi.py HSP001`. Expected: `salida/dropi_HSP001.xlsx` con 1 fila y sin motivos de rechazo.
- [ ] **Step 6:** Recargar la página de productos, «Carga masiva», procesar una sola vez.
- [ ] **Step 7:** Verificar que `list_products(search="Forcehold")` devuelve exactamente 1; agregar `HSP001` a `subidos.txt`.

### Task 5: Cerrar en la tienda

**Files:** Modify: `shopify/seleccion_juan_ecommerce.csv`

- [ ] **Step 1:** Poner en Shopify la descripción de la creatina.
- [ ] **Step 2:** Crear Forcehold en Shopify, activo y publicado en Online Store, y añadirlo al CSV.
- [ ] **Step 3:** Verificar en la vista previa de la tienda que los 33 abren con foto, precio y descripción.

---

## Estado conocido de cada producto

Datos locales, no de dentro de Dropi. «Fotos reales» es lo que hay guardado en este equipo para completar. INVIMA según `catalogo/invima.csv`.

| ID Dropi | SKU | Producto | Fotos reales | Ficha | INVIMA |
|---|---|---|---|---|---|
| 2363890 | FIT021 | Chancapiedra Fitocol x60 Cápsulas | 3 | sí | sin verificar |
| 2365223 | JQN002 | Agresividad x20ml Spray Jaquin | 3 | no | sin verificar |
| 2363747 | HTY100 | Vit E 400 Selenio H.America x 60 Sof | 3 | sí | verificado |
| 2364819 | JQN101 | Bisgly Magnesio Polvo 300 g Jaquin | 2 | sí | sin verificar |
| 2363614 | SIS078 | Face Lift Hialurónico N.Systems x60 Cap | 3 | sí | verificado |
| 2364845 | MRL062 | Rescate Mineralin x 60 Cápsulas | 2 | sí | sin verificar |
| 2364598 | 3QS041 | Psyllium Papaya Linaza 3Q 1000 ml | 1 | sí | sin verificar |
| 2364818 | JQN097 | SMB Magnesio NAD+ Glutatión 150g Jaquin | 3 | sí | sin verificar |
| 2363907 | FUN060 | Esencia Floral Rescate Funat 25 ml | 6 | sí | sin verificar |
| 2363797 | HTY052 | Max For Men H.America x 60 Tab | 3 | sí | sin verificar |
| 2364595 | 3QS034 | Fósforo Omega 3 3Q Líq 1000 ml | 1 | sí | sin verificar |
| 2364762 | FUN078 | Esencia Floral Echinacea Funat 25 ml | 5 | sí | sin verificar |
| 2365745 | LIS001 | Aceite Almendras y Semillas Uva 115 ml | 0 | sí | sin verificar |
| 2364828 | MRL032 | Fucus Mineralin Gotas 30 ml | 1 | sí | sin verificar |
| 2359288 | (sin SKU) | Creatina Monohidratada Micronizad 3000mg | 0 | no | sin verificar |
| 2364788 | JQN019 | Disnehome Spray 30 ml Jaquin | 4 | sí | sin verificar |
| 2363606 | SIS020 | Crema Collagen Elastin N.Systems 8 oz | 3 | sí | verificado |
| 2363714 | FUN038 | Valeriana Gotas Funat x 60 ml | 3 | sí | verificado |
| 2364979 | BOT021 | Ansias Gotas x20ml Botanitas | 0 | no | sin verificar |
| 2363905 | FUN053 | Gomitas Probióticos Funat x45 | 3 | sí | sin verificar |
| 2363740 | HTY080 | Shark Cartilage H.America x 100 Cap | 3 | sí | verificado |
| 2363587 | HTY050 | Kamadeva H.America x 30 Cap | 3 | sí | verificado |
| 2364747 | FRE247 | Té Matcha Freshly Lulo 200g | 2 | sí | verificado |
| 2364733 | FRE219 | Milivit Calcio + Vit D3 x50 gomas | 2 | sí | sin verificar |
| 2364778 | HTY109 | Colágeno Pept 1500mg H.America x60 Sg | 5 | sí | sin verificar |
| 2364043 | SIS036 | Melatonina 10mg+B6 Nat. Systems x100 | 2 | sí | sin verificar |
| 2365212 | HTY101 | Vitaton Kids x60 Gomas H.America | 4 | sí | verificado |
| 2364929 | 3QS008 | Gink 3q Plastico x1000 gr 3Q | 3 | no | sin verificar |
| 2363794 | HTY030 | Energyton Healthy America x 30 Sof | 3 | sí | sin verificar |
| 2366005 | LIS124 | Crema Ácido Hialurónico Lissia x 410 ml | 0 | sí | sin verificar |
| 2366015 | PRO006 | Burner Stack x 360gr | 0 | no | sin verificar |
| 2364910 | SIS046 | Radiant Skin Vit C MNS x30 Caps | 4 | sí | verificado |
