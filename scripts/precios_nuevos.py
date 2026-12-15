#!/usr/bin/env python3
"""Precio con la regla vigente (precios_mayorista.precio_regla, dueño 04/12) para productos que aún NO están en Dropi.
Sin --aplicar solo escribe la revisión: salida/precios_nuevos_<fecha>/revision.csv (para que el dueño apruebe).
Con --aplicar respalda catalogo/productos.csv y pone nuestro_precio, ganancia, precio_sugerido y regla_precio de esos códigos,
que es lo que lee excel_dropi.py. Los demás códigos no se tocan.
Orden tras una lista nueva: precios.py (refresca costos y pisa precios con la regla vieja) → este con --aplicar → excel_dropi.py.
Uso: python3 scripts/precios_nuevos.py <codigos.txt | COD1 COD2 ...> [--aplicar]"""
import csv, datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from precios_mayorista import datos_mercado, precio_regla, MIN, FLETE
from precios import CAMPOS
from nuevos import respaldar

PRODUCTOS = 'catalogo/productos.csv'


def calcular(codigos, P, DR, M):
    """-> (filas de revisión, códigos sin costo, códigos que no están en productos.csv)."""
    filas, sin_costo, faltan = [], [], []
    for c in codigos:
        r = P.get(c)
        if not r: faltan.append(c); continue
        costo = int(float(r['precio_bodega'] or 0))
        if not costo: sin_costo.append(c); continue
        nuevo, motivo, sug, comp, fuente, quien, m, _ = precio_regla(c, costo, DR, M)
        assert nuevo - costo >= MIN and sug >= nuevo + FLETE, c
        filas.append({'codigo': c, 'nombre': r['nombre'], 'costo': costo, 'precio_regla_vieja': r['nuestro_precio'],
                      'precio': nuevo, 'ganancia': nuevo - costo, 'sugerido': sug, 'competencia': comp or '', 'fuente': fuente,
                      'quien': quien, 'tienda_min': m['min'] if m else '', 'motivo': motivo})
    return filas, sin_costo, faltan


_P = {'HTY001': {'nombre': 'X', 'precio_bodega': '10000', 'nuestro_precio': '16800'}, 'HTY002': {'nombre': 'Y', 'precio_bodega': ''}}
_f, _s, _x = calcular(['HTY001', 'HTY002', 'ZZZ999'], _P, {}, {})
assert [(f['precio'], f['ganancia'], f['sugerido']) for f in _f] == [(13000, 3000, 28900)] and _s == ['HTY002'] and _x == ['ZZZ999']

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    args = [a for a in sys.argv[1:] if a != '--aplicar']
    if not args: sys.exit(__doc__)
    codigos = open(args[0]).read().split() if os.path.isfile(args[0]) else args
    codigos = list(dict.fromkeys(c.strip().upper() for c in codigos if c.strip()))
    rows = list(csv.DictReader(open(PRODUCTOS, encoding='utf-8'), delimiter=';'))
    P = {r['codigo']: r for r in rows}
    filas, sin_costo, faltan = calcular(codigos, P, *datos_mercado())

    dest = f'salida/precios_nuevos_{datetime.date.today()}'
    os.makedirs(dest, exist_ok=True)
    if filas:
        with open(f'{dest}/revision.csv', 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.DictWriter(fh, list(filas[0]), delimiter=';'); w.writeheader(); w.writerows(filas)
    print(f'{len(filas)} con precio → {dest}/revision.csv')
    if sin_costo: print('sin costo de bodega (no entran, ver precio_estimado.py):', ' '.join(sin_costo))
    if faltan: print('no están en catalogo/productos.csv (correr antes nuevos.py integrar y precios.py):', ' '.join(faltan))

    if '--aplicar' in sys.argv and filas:
        print('respaldo:', respaldar(PRODUCTOS))
        for f in filas:
            P[f['codigo']].update(nuestro_precio=f['precio'], ganancia=f['ganancia'], precio_sugerido=f['sugerido'], regla_precio='mayorista_0412')
        with open(PRODUCTOS, 'w', encoding='utf-8', newline='') as fh:
            w = csv.DictWriter(fh, CAMPOS, delimiter=';'); w.writeheader(); w.writerows(rows)
        print(f'{len(filas)} códigos actualizados en {PRODUCTOS}')
