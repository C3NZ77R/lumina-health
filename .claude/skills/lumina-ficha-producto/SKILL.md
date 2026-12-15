---
name: lumina-ficha-producto
description: Usar cuando hay que escribir o completar la ficha de un producto de Lumina Health (catalogo/fichas/<CODIGO>.json con descripción, fotos y medidas), repartir códigos entre agentes para fichas, o cruzar catálogos de marcas y droguerías para encontrar la página del producto.
---

# Ficha de producto

La regla completa está en `catalogo/BRIEF_FICHAS.md` (75 líneas). **Léela entera y pásala tal cual a cada agente** que haga fichas: es el brief probado. Aquí va el flujo alrededor.

## Salida por código

- `catalogo/fichas/<CODIGO>.json` (campos: codigo, nombre, presentacion, tipo, registro, descripcion, fuentes_descripcion, imagenes[{archivo,url,pagina}], peso_kg, largo_cm, ancho_cm, alto_cm, estado, nota)
- `catalogo/imagenes/<CODIGO>/1.jpg, 2.jpg, 3.jpg…`
- `estado`: `ficha_lista` | `sin_imagenes` | `sin_fuente`

## Flujo en bloque (muchos códigos)

1. `python3 scripts/catalogos.py bajar [--prefijos LIS,HRB]` → baja catálogos de tiendas (Shopify/Woo/VTEX/Falabella) a `catalogo/fuentes/catalogos.json`.
2. `python3 scripts/catalogos.py cruzar [tamaño] [min_fotos]` → `catalogo/lotes/lote_NN.json` con candidatos por código.
3. Un agente revisa cada lote y escribe `catalogo/lotes/revisado_NN.json`.
4. `python3 scripts/aplicar_lotes.py` → convierte los revisados en fichas, baja y filtra imágenes. No pisa fichas listas o retenidas.
5. Validar armando el Excel: `python3 scripts/excel_dropi.py <PREFIJO>` lista cada ficha rechazada con su motivo (palabras prohibidas, nombre > 39, menos de 3 fotos, descripción corta…).

## Lo que no se negocia

- Nada inventado: cada dato de composición, dosis y uso sale de una URL en `fuentes_descripcion`. Si no hay fuente, se omite y se explica en `nota`.
- Fotos de la **presentación exacta** (x60 ≠ x120), lado menor ≥ 600 px, sin marcas de agua ni banners.
- Descripción de 500–1.200 caracteres (Dropi rechaza < 200), sin palabras de la lista `PROHIBIDAS` de `scripts/excel_dropi.py`.
- Leyenda final según el tipo de registro: ver `lumina-invima-legal`.
- Los agentes no editan `catalogo/productos.csv`, `catalogo/invima.csv`, scripts ni fichas ajenas; responden con una tabla código · estado · n.º imágenes · nota.

## Errores comunes

| Síntoma | Causa |
|---|---|
| Ficha rechazada por nombre | más de 39 caracteres (el panel dice 40 pero falla) |
| Descripción con «cura», «previene», «100%» | copiada de tienda; reescribir desde la etiqueta |
| Foto de otra presentación | buscada por marca sin comprobar cápsulas/ml/g |
| Medidas vacías | usar la tabla de pesos del brief |
