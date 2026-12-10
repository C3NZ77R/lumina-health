#!/usr/bin/env python3
"""Calcula nuestro precio con piso de ganancia y escribe catalogo/productos.csv.
Uso: python3 scripts/precios.py   (corre sus asserts antes de escribir)"""
import csv, math, os

PISO = 3000      # ganancia mínima en pesos
CUT = 0.03       # bajar vs. proveedor Dropi más barato
MARGEN = 0.20    # margen sin competencia
FLETE = 15000    # flete + margen del dropshipper
EMBALAJE = 3800  # bolsa + papel burbuja + vinipel por pedido (dueño: 1.700 el 28/11, bolsas nuevas 3.800 el 30/11); se suma al precio y al sugerido
LABS = {'HTY': ('Healthy America', 1.45), 'SIS': ('Natural System', 1.55), 'JQN': ('Jaquin', 1.5),
        'NMD': ('Natural Medy', 1.9), 'BOT': ('Botanitas', 1.45), 'NLB': ('NT Labs', 1.7),
        'FUN': ('Funat', 1.45), 'MRL': ('Mineralin', 1.8), 'BIO': ('Biopronat', 1.45),
        '3QS': ('3Q', 1.45), 'FRE': ('Natural Freshly', 1.5), 'FIT': ('Fitocol', 1.6), 'NTF': ('Naturfar', 1.55),
        'LIS': ('Lissia', 1.5), 'HRB': ('Herbeas', 1.5), 'LED': ('Ledmar', 1.5), 'EDV': ('Edervit', 1.5),
        'PRO': ('Proteínas (varias marcas)', 1.5)}
CAMPOS = ['codigo', 'nombre', 'laboratorio', 'presentacion', 'precio_bodega', 'nuestro_precio', 'ganancia',
          'precio_sugerido', 'regla_precio', 'descripcion', 'fuentes_descripcion', 'n_imagenes',
          'estado_invima', 'estado', 'id_dropi', 'nota']
CALC = ['precio_bodega', 'nuestro_precio', 'ganancia', 'precio_sugerido', 'regla_precio']

up = lambda v, m: math.ceil(round(v) / m) * m
c900 = lambda v: math.ceil((round(v) + 100) / 1000) * 1000 - 100


def precio(bodega, dropi=(), sugeridos=(), factor=1.5):
    """-> (nuestro_precio, precio_sugerido, regla). dropi = precios proveedor de la competencia."""
    if not bodega:
        return 0, 0, 'sin_precio'
    piso = up(bodega + PISO, 100)
    if dropi:
        obj = math.floor(round(min(dropi) * (1 - CUT)) / 100) * 100
        u, regla = (obj, 'bajo_competencia') if obj >= piso else (piso, 'mas_caro_que_dropi')
        s = c900(max(sum(sugeridos) / len(sugeridos) if sugeridos else 0, u + FLETE))
    else:
        u, regla = max(up(bodega * (1 + MARGEN), 500), piso), 'sin_competencia'
        s = c900(max(bodega * factor * 0.95, u + FLETE))
    return u, s, regla


assert precio(10000)[0] == 13000                      # 20% daría 12.000: sube al piso
assert precio(50000)[0] == 60000
assert precio(20000, [21000])[::2] == (23000, 'mas_caro_que_dropi')
assert precio(20000, [30000])[::2] == (29100, 'bajo_competencia')
assert precio(0) == (0, 0, 'sin_precio')
assert precio(1234)[0] - 1234 >= PISO

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    rd = lambda f: list(csv.DictReader(open(f, encoding='utf-8'), delimiter=';'))
    dr = {}
    for r in rd('dropi_precios.csv'):
        c = r['codigo_bodega'].strip()
        if c:
            dr.setdefault(c, []).append((float(r['precio_proveedor']), float(r['precio_sugerido'])))
    out = 'catalogo/productos.csv'
    prev = {r['codigo']: r for r in rd(out)} if os.path.exists(out) else {}  # conserva fichas ya hechas
    filas, cuenta = [], {}
    for r in rd('productos_bodega.csv'):
        c, b = r['codigo'], int(float(r['precio_bodega'] or 0))
        d = dr.get(c, [])
        u, s, regla = precio(b, [x[0] for x in d], [x[1] for x in d], LABS[c[:3]][1])
        if b: u, s = u + EMBALAJE, s + EMBALAJE
        f = prev.get(c) or dict.fromkeys(CAMPOS, '') | {'codigo': c, 'nombre': r['descripcion'],
                                                        'laboratorio': LABS[c[:3]][0], 'estado': 'pendiente'}
        f.update(zip(CALC, [b, u, u - b if b else 0, s, regla]))
        assert not b or u - b >= PISO, c
        cuenta[regla] = cuenta.get(regla, 0) + 1
        filas.append(f)
    os.makedirs('catalogo', exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, CAMPOS, delimiter=';')
        w.writeheader()
        w.writerows(filas)
    print(len(filas), 'filas ·', cuenta, '· 0 con ganancia <', PISO)
