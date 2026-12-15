"""Tabla de datos de TODOS los productos para decidir exclusivo (ecommerce) o red (dropshippers).

Uso: python3 scripts/exclusivos_datos.py  →  salida/exclusivos_2026-12-14/datos_parte{1,2,3}.csv
Fuentes: shopify/productos_shopify.csv, catalogo/auditoria/mercado.json, catalogo/invima.csv,
salida/colecciones_2026-12-14/colecciones.csv, shopify/seleccion_juan_ecommerce.csv.
Las 3 partes van ordenadas por nicho para que cada revisor compare productos parecidos.
"""
import csv, json, os

OUT = 'salida/exclusivos_2026-12-14'
filas = list(csv.DictReader(open('shopify/productos_shopify.csv')))
mercado = json.load(open('catalogo/auditoria/mercado.json'))
invima = {r['codigo']: r['estado'] for r in csv.DictReader(open('catalogo/invima.csv', encoding='utf-8-sig'), delimiter=';')}
colec = {r['Handle']: r['colecciones'] for r in csv.DictReader(open('salida/colecciones_2026-12-14/colecciones.csv'))}
juan = {r['dropi_id'] for r in csv.DictReader(open('shopify/seleccion_juan_ecommerce.csv'))}

datos = []
for r in filas:
    i = r['Tags'].split('dropi-')[1].split(',')[0].strip()
    sku = r['Variant SKU'].strip()
    precio, costo = int(float(r['Variant Price'] or 0)), int(float(r['Cost per item'] or 0))
    m = mercado.get(sku, {})
    datos.append({
        'dropi_id': i, 'sku': sku, 'titulo': r['Title'].strip(), 'nicho': r['Type'],
        'colecciones': colec.get(r['Handle'], ''), 'precio_tienda': precio, 'costo': costo,
        'margen_ecom': precio - costo, 'mercado_min': m.get('min', ''), 'tiendas_mercado': m.get('n', ''),
        'precio_vs_mercado': round(precio / m['min'], 2) if m.get('min') else '',
        'invima': invima.get(sku, 'sin_dato'), 'con_foto': 'si' if r['Image Src'] else 'no',
        'lista_juan': 'si' if i in juan else '', 'estado_tienda': r['Status'],
    })

datos.sort(key=lambda d: (d['nicho'], d['titulo'].lower()))
os.makedirs(OUT, exist_ok=True)
tercio = -(-len(datos) // 3)
for k in range(3):
    with open(f'{OUT}/datos_parte{k + 1}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(datos[0]))
        w.writeheader()
        w.writerows(datos[k * tercio:(k + 1) * tercio])
assert len({d['dropi_id'] for d in datos}) == len(filas), 'ID de Dropi repetido o perdido'
print(len(datos), 'productos en 3 partes de', tercio)
