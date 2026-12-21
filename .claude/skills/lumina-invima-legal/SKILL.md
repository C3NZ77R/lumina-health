---
name: lumina-invima-legal
description: Usar cuando hay que verificar o actualizar el registro sanitario INVIMA de un producto de Lumina Health, decidir si algo se puede publicar o pautar, o escribir textos de producto, anuncios, guiones o pósters que mencionen beneficios, el registro o la leyenda legal (suplemento, cosmético, alimento, medicamento).
---

# INVIMA y textos legales

El riesgo principal del negocio es legal: prometer algo que la etiqueta no dice o afirmar un registro que el producto no tiene. Hay productos que se venden sin INVIMA: el registro se menciona solo en el producto que lo tiene verificado y nunca de forma general («todos con INVIMA»). Ante la duda se omite; nunca se inventa.

## La tabla `catalogo/invima.csv`

Columnas: `codigo;descripcion;laboratorio;tipo;registro;estado;vence;titular;fuente;nivel_prueba;nota` (separador `;`, con BOM).
- `estado`: `con` | `sin` | `sin_verificar`
- `tipo`: suplemento, fitoterapeutico, alimento, cosmetico, medicamento, no_aplica, desconocido
- `fuente`: URL de datos.gov.co con el registro oficial (JSON). `NLB040` está fijo en `sin` (alerta INVIMA).

```bash
python3 scripts/invima.py check        # valida; sale con error si rompe una regla. Correr tras cualquier cambio
python3 scripts/invima.py agregar      # suma códigos nuevos de productos_bodega.csv
python3 scripts/invima.py descargar    # baja registros de los titulares conocidos (datos.gov.co)
python3 scripts/invima.py cruzar <archivo>   # propone coincidencias en catalogo/propuestas.csv
python3 scripts/invima.py aplicar      # pasa al maestro las propuestas con aceptar=si
python3 scripts/invima.py export       # salida/con_invima.csv, sin_invima.csv, invima.html
```

Nunca editar el maestro a mano sin `check` después.

## Qué se puede publicar

| estado | Dropi | Shopify / anuncios |
|---|---|---|
| `con` | público | sí, citando el registro |
| `sin_verificar` | **privado** y sin mencionar registro | sí, sin mencionar registro ni beneficios de salud |
| `sin` | no entra | sí, sin mencionar registro ni beneficios de salud (salvo alerta INVIMA, como `NLB040`: no) |
| medicamento (`INVIMA 20xxM`) | privado (suelen exigir fórmula) | **no pautar con dinero** (Decreto 677/1995, Res. 4320/2004; Meta y TikTok restringen) |
| fitoterapéutico (`PFM`, `PFT`; `tipo` = fitoterapeutico) | público si `con` | mismo cuidado que medicamento: leyenda de medicamento, **no pautar con dinero** |

`scripts/excel_dropi.py` aplica la columna de Dropi solo: privado = `estado != con`, `catalogo/privados.txt` o registro que empieza por `INVIMA`.

**Tipo `desconocido` o sin registro** (ej. `sin_verificar`): no poner registro ni beneficios de salud. Leer la etiqueta (foto real) para fijar el tipo; si no se puede, la pieza lleva solo nombre, marca, presentación y datos neutros de la etiqueta, sin leyenda de tipo, y se avisa al entregar.

## Leyenda final según tipo

- **Suplemento**: «Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.»
- **Cosmético** (`NSOC…`): sin leyenda; «Notificación sanitaria INVIMA: <registro>». En piezas cortas: «Cosmético de uso externo. No se ingiere.» Solo efectos cosméticos del fabricante.
- **Alimento** (`RSA-…`, `NSA-…`): sin leyenda; «Registro sanitario INVIMA: <registro>». Nada de efectos en salud.
- **Medicamento / fitoterapéutico**: «Es un medicamento. No exceder su consumo. Leer indicaciones y contraindicaciones. Si los síntomas persisten, consultar al médico.» Solo la indicación aprobada.

Ojo: un producto que parece suplemento puede ser cosmético (Face Lift, Radiant Skin) o medicamento (Valeriana Funat). Mirar el prefijo del registro, no el nombre.

## Palabras prohibidas

cura, trata, tratamiento, previene, elimina, combate, adelgaza, baja de peso, quema grasa, 100%, garantizado, milagro(so), sin efectos secundarios, sin contraindicaciones; testimonios de salud; comparaciones con otras marcas. Lista viva: `PROHIBIDAS` en `scripts/excel_dropi.py`. Para suplementos describir el nutriente («aporta vitamina D3»), no el efecto.

En pósters y videos, el texto legal se compone con Pillow o subtítulos, nunca dejado a la IA generativa (sale con errores).
