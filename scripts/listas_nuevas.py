#!/usr/bin/env python3
"""Lee las listas de precios de la bodega (catalogo/listas_nuevas/*.CSV, latin-1) y las compara con productos_bodega.csv.
Solo lee; escribe catalogo/listas_nuevas/resumen.json y nuevos.csv (codigo;descripcion;unidad;precio_bodega;archivo;fecha_lista).
Uso: python3 scripts/listas_nuevas.py"""
import collections, csv, glob, json, os, re

MESES = 'ENERO FEBRERO MARZO ABRIL MAYO JUNIO JULIO AGOSTO SEPTIEMBRE OCTUBRE NOVIEMBRE DICIEMBRE'.split()


def leer(ruta):
    """-> (fecha 'AAAA-MM' de la lista, [(codigo, descripcion, unidad, precio)])."""
    t = open(ruta, 'rb').read().decode('latin-1')
    m = re.search(r'(' + '|'.join(MESES) + r') de (\d{4})', t)
    fecha = f'{m.group(2)}-{MESES.index(m.group(1)) + 1:02d}' if m else ''
    filas = []
    for r in csv.reader(t.splitlines()):
        if len(r) >= 5 and re.fullmatch(r'[A-Z0-9]{3}\d{3}[A-Z]?', r[0].strip()):
            p = r[4].strip()
            assert re.fullmatch(r'\d+', p), (ruta, r)  # un precio con punto o coma no se adivina
            filas.append((r[0].strip(), ' '.join(r[1].split()), r[2].strip(), int(p)))
    return fecha, filas


assert re.fullmatch(r'[A-Z0-9]{3}\d{3}[A-Z]?', '3QS001') and re.fullmatch(r'[A-Z0-9]{3}\d{3}[A-Z]?', 'FRE173B')


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    B = {r['codigo']: r for r in csv.DictReader(open('productos_bodega.csv', encoding='utf-8'), delimiter=';')}
    por = {}  # codigo -> (fecha, archivo, desc, unidad, precio): gana la lista más reciente
    res = {}
    for f in sorted(glob.glob('catalogo/listas_nuevas/*.CSV')):
        fecha, filas = leer(f)
        res[os.path.basename(f)] = {'fecha': fecha, 'filas': len(filas), 'prefijos': dict(collections.Counter(c[:3] for c, *_ in filas))}
        for c, d, u, p in filas:
            if c not in por or fecha > por[c][0]: por[c] = (fecha, os.path.basename(f), d, u, p)
    nuevos = {c: v for c, v in por.items() if c not in B}
    cambios = {c: (int(B[c]['precio_bodega']), v[4], v[1], v[0]) for c, v in por.items() if c in B and int(B[c]['precio_bodega']) != v[4]}
    nombre = {c: (B[c]['descripcion'], v[2]) for c, v in por.items() if c in B and ' '.join(B[c]['descripcion'].split()) != v[2]}
    w = csv.writer(open('catalogo/listas_nuevas/nuevos.csv', 'w', encoding='utf-8', newline=''), delimiter=';')
    w.writerow(['codigo', 'descripcion', 'unidad', 'precio_bodega', 'archivo', 'fecha_lista'])
    for c, (fe, a, d, u, p) in sorted(nuevos.items()): w.writerow([c, d, u, p, a, fe])
    out = {'archivos': res, 'codigos_en_listas': len(por), 'nuevos': len(nuevos), 'nuevos_por_prefijo': dict(collections.Counter(c[:3] for c in nuevos)),
           'nuevos_sin_precio': sorted(c for c, v in nuevos.items() if not v[4]),
           'precio_cambiado': cambios, 'antes_sin_precio_ahora_con': sorted(c for c, v in cambios.items() if v[0] == 0),
           'nombre_cambiado': nombre}
    json.dump(out, open('catalogo/listas_nuevas/resumen.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in out.items():
        print(k + ':', v if isinstance(v, int) else json.dumps(v, ensure_ascii=False)[:900])


if __name__ == '__main__':
    main()
