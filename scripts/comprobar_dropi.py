#!/usr/bin/env python3
"""Cruza el listado completo de Dropi (registro del agente que lo leyó) con los 1.129 códigos y lo subido.
Uso: python3 scripts/comprobar_dropi.py <registro.jsonl>  -> catalogo/auditoria/dropi_<fecha>.json y salida/COMPROBACION_DROPI.csv"""
import collections, csv, glob, json, os, sys, time
from auditoria import productos_dropi
from tres_fotos import leer


def main(ruta):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    rd = lambda f, e='utf-8': {r['codigo']: r for r in csv.DictReader(open(f, encoding=e), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    D = productos_dropi(ruta)
    json.dump(D, open(f'catalogo/auditoria/dropi_{time.strftime("%Y-%m-%d")}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    hoy = {r[7]: (os.path.basename(f), r) for f in sorted(glob.glob('salida/T0*.xlsx') + glob.glob('salida/P0*.xlsx')) if 'p1' in f or not os.path.exists(f.replace('.xlsx', '_p1.xlsx')) for r in leer(f)}
    por = collections.defaultdict(list)
    for p in D: por[p['sku']].append(p)
    h = {}
    h['total_leidos'] = len(D)
    h['sin_sku'] = [(p['id'], p['name'], p['is_private']) for p in D if not p['sku']]
    h['sku_repetido'] = {s: [p['id'] for p in v] for s, v in por.items() if s and len(v) > 1}
    h['sku_ajeno'] = sorted(s for s in por if s and s not in P)
    h['faltan_de_los_1129'] = sorted(set(P) - set(por))
    h['subidos_hoy_que_no_aparecen'] = sorted(set(hoy) - set(por))
    h['stock_no_300'] = [(s, p['stock']) for s, v in por.items() if s for p in v if p['stock'] != '300']
    h['precio_distinto'] = [(s, p['sale_price'], P[s]['nuestro_precio']) for s, v in por.items() if s in P for p in v
                            if int(float(p['sale_price'])) != int(P[s]['nuestro_precio'])]
    h['ganancia_menor_3000'] = [s for s, v in por.items() if s in P for p in v if float(p['sale_price']) - float(P[s]['precio_bodega']) < 3000]
    h['subidos_hoy_publicos'] = [s for s in hoy if s in por and any(p['is_private'] != 'true' for p in por[s])]
    h['publicos_sin_invima_con'] = [s for s, v in por.items() if s in I and I[s]['estado'] != 'con' and any(p['is_private'] != 'true' for p in v)]
    h['sin_foto'] = [s for s, v in por.items() for p in v if not p['fotos']]
    h['nombre_distinto_al_subido'] = [(s, por[s][0]['name'], hoy[s][1][0]) for s in hoy if s in por and por[s][0]['name'] != hoy[s][1][0]]
    h['publicos'] = sum(p['is_private'] != 'true' for p in D); h['privados'] = sum(p['is_private'] == 'true' for p in D)
    w = csv.writer(open('salida/COMPROBACION_DROPI.csv', 'w', encoding='utf-8-sig', newline=''), delimiter=';')
    w.writerow(['codigo', 'producto_bodega', 'en_dropi', 'id_dropi', 'nombre_dropi', 'privado', 'precio_dropi', 'stock', 'invima', 'subido_hoy_en'])
    for c, p in P.items():
        d = (por.get(c) or [{}])[0]
        w.writerow([c, p['nombre'], 'si' if d else 'no', d.get('id', ''), d.get('name', ''), d.get('is_private', ''), d.get('sale_price', ''),
                    d.get('stock', ''), I[c]['estado'], hoy.get(c, ('',))[0]])
    for k, v in h.items():
        print(f'{k}: ' + (str(v) if isinstance(v, int) else f'[n={len(v)}] ' + json.dumps(v, ensure_ascii=False)[:600]))


if __name__ == '__main__':
    main(sys.argv[1])
