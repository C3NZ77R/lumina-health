#!/usr/bin/env python3
"""Precio para productos sin precio de bodega: costo estimado con el producto más parecido del mismo laboratorio
(o el precio público de la competencia × 0,45 si lo hay), y luego la regla normal de precios.py (ganancia ≥ 3.000 + embalaje).
Solo lee; escribe salida/PRECIOS_ESTIMADOS.csv. Uso: python3 scripts/precio_estimado.py <precios_competencia.json>"""
import csv, json, os, sys
from catalogos import norm, puntaje, cantidades
from precios import precio, LABS, EMBALAJE, PISO

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
B = [r for r in csv.DictReader(open('productos_bodega.csv', encoding='utf-8'), delimiter=';') if int(r['precio_bodega'] or 0)]
B += [r for r in csv.DictReader(open('catalogo/listas_nuevas/nuevos.csv', encoding='utf-8'), delimiter=';') if int(r['precio_bodega'] or 0)]
for r in B: r['_n'], r['_q'] = norm(r['descripcion']), cantidades(r['descripcion'])
comp = {p['codigo']: p for p in json.load(open(sys.argv[1]))['productos']}
filas = [['codigo', 'producto', 'costo_estimado', 'base_del_costo', 'precio_dropi', 'precio_sugerido', 'costo_maximo_para_ganar_3000', 'confianza']]
for c, nombre, _ in json.load(open('catalogo/auditoria/sin_precio.json')):
    pub = [x['precio'] for x in comp.get(c, {}).get('precios_publico', [])]
    a, q = norm(nombre), cantidades(nombre)
    vecinos = sorted(((puntaje(a, r['_n']) + (0.3 if r['_q'] == q else 0), r) for r in B if r['codigo'][:3] == c[:3] and r['codigo'] != c), key=lambda x: -x[0])
    if pub:
        costo, base, conf = round(min(pub) * 0.45 / 100) * 100, f'precio público {min(pub)} × 0,45', 'media'
    elif vecinos and vecinos[0][0] >= 0.3:
        s, r = vecinos[0]; costo, base, conf = int(r['precio_bodega']), f"parecido a {r['codigo']} {r['descripcion']}", 'media' if s >= 0.6 else 'baja'
        k = next((k for k in ('n', 'ml', 'g') if k in q and k in r['_q']), None)
        if k and max(q[k]) != max(r['_q'][k]):  # otra presentación: costo proporcional al tamaño, amortiguado (los grandes rinden más)
            f = min(max((max(q[k]) / max(r['_q'][k])) ** 0.8, 0.35), 2.5)
            costo, base = round(costo * f / 100) * 100, base + f' × {f:.2f} por tamaño'
    else:
        continue
    u, sug, _ = precio(costo, factor=LABS.get(c[:3], ('', 1.5))[1] if c[:3] in LABS else 1.5)
    u, sug = u + EMBALAJE, max(sug + EMBALAJE, int(min(pub)) if pub else 0)
    filas.append([c, nombre, costo, base, u, sug, u - EMBALAJE - PISO, conf])
csv.writer(open('salida/PRECIOS_ESTIMADOS.csv', 'w', encoding='utf-8-sig', newline=''), delimiter=';').writerows(filas)
print(len(filas) - 1, 'con precio estimado de', len(json.load(open('catalogo/auditoria/sin_precio.json'))))
for f in filas[1:]: print(f[0], f[4], f[5], f[7], '|', f[3][:60])
