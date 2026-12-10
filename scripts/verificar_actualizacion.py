#!/usr/bin/env python3
"""Compara el listado de Dropi releído con lo pedido en salida/actualizacion/filas.json (precio, sugerido, stock, privado).
Uso: python3 scripts/verificar_actualizacion.py <registro.jsonl> [filas.json]  (por omisión salida/actualizacion/filas.json)"""
import json, os, sys, collections
from auditoria import productos_dropi

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
D = {int(p['id']): p for p in productos_dropi(sys.argv[1])}
F = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'salida/actualizacion/filas.json'))['filas']
mal = collections.defaultdict(list)
for i, _, st, _, pr, su, priv in F:
    p = D.get(i)
    if not p: mal['no leído'].append(i); continue
    if int(float(p['sale_price'])) != pr: mal['precio'].append((i, p['sale_price'], pr))
    if int(float(p['suggested_price'])) != su: mal['sugerido'].append((i, p['suggested_price'], su))
    if p['stock'] != str(st): mal['stock'].append((i, p['stock']))
    if (p['is_private'] == 'true') != (priv == 'SI'): mal['privado'].append((i, p['sku'], p['is_private'], priv))
print('leídos', len(D), '· pedidos', len(F), '· públicos', sum(p['is_private'] != 'true' for p in D.values()))
for k, v in mal.items(): print(k, len(v), v[:8])
print('TODO OK' if not mal else 'HAY DIFERENCIAS')
