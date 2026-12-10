#!/usr/bin/env python3
"""Archivos de «Actualización Masiva» de Dropi: pone el precio y el sugerido de catalogo/productos.csv (ya incluyen el embalaje) y fija privado/público.
Se puede repetir sin sumar el embalaje dos veces. Los productos sin código conservan el precio que tengan.
Columnas de la plantilla oficial (Formato_actualizacion_productos.xls). Lee el listado de Dropi del día.
Uso: python3 scripts/actualizar_dropi.py <dropi_listado.json> [filas_por_archivo]"""
import collections, csv, glob, json, os, sys
from excel_dropi import xlsx, STOCK, BODEGA
from tres_fotos import leer

COLS = ['ID DROPI', 'ID VARIACION (OPCIONAL)', 'CANTIDAD', 'ID BODEGA', 'PRECIO DE VENTA', 'PRECIO SUGERIDO', 'PRODUCTO PRIVADO (SI,NO)']
FORMULA = {'HTY043', 'HTY044', 'SIS029', 'SIS081', 'SIS121', 'FUN068', 'NTF021'}
ERRADAS = {'HTY045', 'FUN032'}  # advertencias publicadas que contradicen la etiqueta


def motivos(sku, inv, pendientes, formula):
    if not sku: return []
    m = []
    if inv['estado'] == 'sin': m.append('registro vencido')
    if inv['registro'].startswith('INVIMA'): m.append('medicamento')
    if sku in formula: m.append('venta con fórmula')
    if sku in pendientes: m.append('foto pendiente')
    if sku in ERRADAS: m.append('advertencias erradas')
    return m


def main(listado, tam=300):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    D = json.load(open(listado, encoding='utf-8'))
    I = {r['codigo']: r for r in csv.DictReader(open('catalogo/invima.csv', encoding='utf-8-sig'), delimiter=';')}
    P = {r['codigo']: r for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
    H = json.load(open('catalogo/auditoria/hallazgos.json', encoding='utf-8'))
    pendientes = {r[7] for f in glob.glob('salida/P0*.xlsx') for r in leer(f)} | set(H['dropi_privados_con_foto_pendiente'])
    if os.path.exists('catalogo/fotos_reales_subidas.txt'): pendientes -= set(open('catalogo/fotos_reales_subidas.txt').read().split())
    formula = FORMULA | {f['codigo'] for f in map(lambda x: json.load(open(x, encoding='utf-8')), glob.glob('catalogo/fichas/*.json')) if f.get('estado') == 'venta_bajo_formula'}
    filas, resumen = [], collections.Counter()
    for p in D:
        m = motivos(p['sku'], I.get(p['sku'], {}), pendientes, formula)
        privado = 'SI' if m else 'NO'
        resumen['privado: ' + ', '.join(m) if m else 'público'] += 1
        precio, sugerido = (int(P[p['sku']]['nuestro_precio']), int(P[p['sku']]['precio_sugerido'])) if p['sku'] in P else (int(float(p['sale_price'])), int(float(p['suggested_price'])))
        filas.append([int(p['id']), '', STOCK, BODEGA, precio, sugerido, privado])
    assert len({f[0] for f in filas}) == len(filas)
    os.makedirs('salida/actualizacion', exist_ok=True)
    for n, k in enumerate(range(0, len(filas), tam), 1):
        xlsx(f'salida/actualizacion/U{n:02d}_{len(filas[k:k + tam])}.xlsx', [COLS] + filas[k:k + tam])
    json.dump({'filas': filas}, open('salida/actualizacion/filas.json', 'w'))
    print(len(filas), 'filas ·', dict(resumen))


if __name__ == '__main__':
    main(sys.argv[1], *map(int, sys.argv[2:3]))
