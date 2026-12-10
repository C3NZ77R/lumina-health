#!/usr/bin/env python3
"""Suma SUBIDA al precio y al sugerido de TODO lo que hay en Dropi y lo pone público, menos lo que no se puede vender
(registro vencido, medicamento, venta con fórmula, advertencias erradas). Lee el listado del día (registro del agente).
Los precios quedan absolutos en el archivo: aplicarlo dos veces NO suma dos veces, pero regenerarlo desde un listado
ya subido sí; por eso se niega si salida/actualizacion/embalaje_3800/ ya existe.
Uso: python3 scripts/subir_embalaje.py <registro.jsonl>"""
import collections, csv, glob, json, os, sys
from auditoria import productos_dropi
from actualizar_dropi import COLS, FORMULA, ERRADAS
from excel_dropi import xlsx, STOCK, BODEGA

SUBIDA = 2100  # bolsas nuevas: embalaje 1.700 -> 3.800, el dueño pidió +2.100 a todo (30/11)
DEST = 'salida/actualizacion/embalaje_3800'

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
assert not os.path.exists(DEST), f'{DEST} ya existe: ya se generó una vez'
D = productos_dropi(sys.argv[1])
I = {r['codigo']: r for r in csv.DictReader(open('catalogo/invima.csv', encoding='utf-8-sig'), delimiter=';')}
formula = FORMULA | {f['codigo'] for f in (json.load(open(x, encoding='utf-8')) for x in glob.glob('catalogo/fichas/*.json')) if f.get('estado') == 'venta_bajo_formula'}
filas, res = [], collections.Counter()
for p in D:
    s, inv = p['sku'], I.get(p['sku'], {})
    m = [k for k, v in (('registro vencido', inv.get('estado') == 'sin'), ('medicamento', inv.get('registro', '').startswith('INVIMA')),
                        ('venta con fórmula', s in formula), ('advertencias erradas', s in ERRADAS)) if v]
    res['privado: ' + ', '.join(m) if m else 'público'] += 1
    filas.append([int(p['id']), '', STOCK, BODEGA, int(float(p['sale_price'])) + SUBIDA, int(float(p['suggested_price'])) + SUBIDA, 'SI' if m else 'NO'])
assert len({f[0] for f in filas}) == len(filas) and len(filas) > 1000, len(filas)
os.makedirs(DEST)
for n, k in enumerate(range(0, len(filas), 300), 1): xlsx(f'{DEST}/E{n:02d}.xlsx', [COLS] + filas[k:k + 300])
json.dump({'filas': filas}, open(f'{DEST}/filas.json', 'w'))
print(len(filas), 'filas ·', dict(res))
