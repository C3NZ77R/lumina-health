#!/usr/bin/env python3
"""Tanda con TODOS los que faltan (pedido del usuario 27/11): privados, con imagen «FOTO PENDIENTE» y solo datos de la lista de bodega
(o la ficha ya revisada si existe). No entran: sin precio, NLB040 (alerta INVIMA) ni los códigos «B» que no son de la bodega.
Salida: salida/TANDA_11_*.xlsx. Uso: python3 scripts/pendientes_foto.py"""
import csv, glob, html, json, os, re, shutil, zipfile, collections
from catalogos import cantidades
from marcas import marca as marca_de
from excel_dropi import errores, fila, xlsx, nombres, COLS, NOMBRE_MAX

FOTOS = [f'https://dummyimage.com/800x800/eeeeee/333333.png&text=FOTO+PENDIENTE{n}&.png' for n in ('', '+', '++')]
MARCA = {'HTY': 'H.America', 'SIS': 'N.Systems', 'JQN': 'Jaquin', 'NMD': 'N.Medy', 'BOT': 'Botanitas', 'NLB': 'NT Labs', 'FUN': 'Funat',
         'MRL': 'Mineralin', 'BIO': 'Biopronat', '3QS': '3Q', 'FRE': 'Freshly', 'FIT': 'Fitocol', 'NTF': 'Naturfar',
         'LIS': 'Lissia', 'HRB': 'Herbeats', 'LED': 'Ledmar', 'EDV': 'Edervit', 'PRO': ''}  # PRO y LED: marcas.marca decide por nombre
SIGLAS = r'(?i)\b(H\.?A|N\.?S|NF|MNR|FRESLY|FRRESLY|FRESHLY|BOTANITAS|BOTANIT|FUNAT|NATURFAR|BIOPRONAT|MINERALIM|MINERALIN|JAQUIN|FITOCOL|NT LABS|NT BLABS|SYSTEM|MEDY|N\.?H|LISSIA|LIS|HERBEATS|HERB|LEDMAR|EDERVIT)\b'


def bonito(s):
    out = []
    for p in s.replace('*', ' x').split():
        m = re.fullmatch(r'(?i)(x?)(\d+(?:[.,]\d+)?)(mg|mcg|ml|gr|g|ui|iu|kg|oz)?', p)
        if m: out.append(('x' if m.group(1) else '') + m.group(2) + (m.group(3) or '').lower().replace('iu', 'UI').replace('ui', 'UI'))
        elif p.upper() in ('UI', 'IU'): out.append('UI')
        elif p.upper() in ('DE', 'CON', 'Y', 'X', 'ML', 'MG', 'GR', 'G', 'EN', 'LA'): out.append(p.lower())
        else: out.append(p.capitalize())
    return ' '.join(out)


def nombre_corto(codigo, bodega):
    """Nombre de la bodega legible + marca, <= NOMBRE_MAX, sin perder cantidades."""
    marca = marca_de(codigo, bodega)
    limpio = ' '.join(re.sub(SIGLAS, ' ', bodega).split())
    palabras = bonito(limpio).split()
    q = cantidades(bodega)
    extra = [marca] if marca else []
    if marca and codigo[:3] in ('LIS', 'HRB', 'LED', 'EDV', 'PRO'):  # solo prefijos nuevos (los 38 de 3QS ya publicados no cambian); la marca ya dicha en el nombre no se repite al final; queda con la grafía de marcas.marca
        pat = r'(?i)\b' + r'\s*'.join(map(re.escape, marca.replace(' ', ''))) + r'\b'
        if re.search(pat, ' '.join(palabras)):
            palabras = re.sub(pat, marca, ' '.join(palabras)).split(); extra = []
    while len(' '.join(palabras + extra)) > NOMBRE_MAX:
        quitables = [i for i, p in enumerate(palabras) if not re.search(r'\d', p) and p.lower() not in ('ml', 'mg', 'g', 'gr') and i > 0]
        if not quitables: break
        palabras.pop(quitables[-1])
    n = ' '.join(palabras + extra)
    if len(n) > NOMBRE_MAX or not all(q[k] <= cantidades(n).get(k, set()) for k in q):
        n = bonito(limpio)[:NOMBRE_MAX - len(codigo) - 1].rstrip() + ' ' + codigo  # el código identifica lo que el recorte pierde
    return n[:NOMBRE_MAX]


def medidas(bodega):
    q = cantidades(bodega)
    ml, g = max(q.get('ml', {0})), max(q.get('g', {0}))
    if ml >= 200: return 0.6, 8, 8, 20
    if ml: return 0.12, 4, 4, 11
    if g >= 400: return 0.9, 13, 13, 18
    return 0.25, 7, 7, 13


assert len(nombre_corto('HTY001', 'ALIVE X60 SOF H.A')) <= NOMBRE_MAX and 'x60' in nombre_corto('HTY001', 'ALIVE X60 SOF H.A')
assert '240ml' in nombre_corto('FRE003', 'ACEITE BIOPRONNABIS CORP Fcox240ml').replace(' ', '') or '240' in nombre_corto('FRE003', 'ACEITE BIOPRONNABIS CORP Fcox240ml')


def skus(f):
    return re.findall(r'<c r="H(?!1")\d+"[^>]*><is><t[^>]*>(.*?)</t>', zipfile.ZipFile(f).read('xl/worksheets/sheet1.xml').decode())


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    for viejo in glob.glob('salida/TANDA_*sitios_problema.xlsx'):  # sus productos entran aquí: dejarlos arriba duplicaría
        os.makedirs('salida/viejos', exist_ok=True); shutil.move(viejo, viejo.replace('salida/', 'salida/viejos/'))
    rd = lambda f, e='utf-8': {r['codigo']: r for r in csv.DictReader(open(f, encoding=e), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    pend = [f for f in glob.glob('salida/TANDA_*.xlsx') if '/TANDA_11' not in f]
    hechos = set(open('catalogo/subidos.txt').read().split()) | {c for f in pend for c in skus(f)}
    usados = {html.unescape(n).lower() for f in pend for n in re.findall(r'<c r="A(?!1")\d+"[^>]*><is><t[^>]*>(.*?)</t>', zipfile.ZipFile(f).read('xl/worksheets/sheet1.xml').decode())}
    subidos = set(open('catalogo/subidos.txt').read().split())
    usados |= {n.lower() for c, n in nombres().items() if c in subidos}
    grupos, fuera = collections.defaultdict(list), collections.defaultdict(list)
    for c, p in P.items():
        if c in hechos: continue
        if p['precio_bodega'] == '0': fuera['sin precio'].append(c); continue
        if c == 'NLB040': fuera['alerta INVIMA'].append(c); continue
        if re.search(r'\dB$', c): fuera['código que no es de la bodega'].append(c); continue
        ruta = f'catalogo/fichas/{c}.json'
        f = json.load(open(ruta, encoding='utf-8')) if os.path.exists(ruta) else {}
        inv = I[c]
        w, l, a, h = medidas(p['nombre'])
        reg = inv['registro'] if inv['estado'] == 'con' else ''
        base = {'codigo': c, 'estado': 'ficha_lista', 'fuentes_descripcion': ['lista de bodega'], 'imagenes': [{'url': u} for u in FOTOS],
                'peso_kg': f.get('peso_kg') or w, 'largo_cm': f.get('largo_cm') or l, 'ancho_cm': f.get('ancho_cm') or a, 'alto_cm': f.get('alto_cm') or h,
                'nombre': nombres().get(c) or nombre_corto(c, p['nombre'])}
        propia = f and f.get('estado') != 'revisar' and not [m for m in errores(f | base | {'descripcion': f.get('descripcion', ''), 'ficha_corta': True}, p, inv)]
        if propia:
            d = f['descripcion']
        else:
            limpio = bonito(' '.join(re.sub(SIGLAS, ' ', p['nombre']).split()))
            d = (f"{limpio}\nMarca: {p['laboratorio']}.\n\nReferencia {c} de la lista de la bodega, con la presentación indicada en el nombre.\n\n"
                 'Ficha en construcción: la foto, la composición, el modo de uso y las advertencias están pendientes de confirmar con la etiqueta del producto.')
            if reg: d += f'\n\nRegistro sanitario INVIMA: {reg}'
        r = fila(base | {'descripcion': d}, p, True)
        n = 2
        while r[0].lower() in usados: r[0] = f'{r[0][:NOMBRE_MAX - len(c) - 1].rstrip()} {c}' if n == 2 else f'{r[0][:NOMBRE_MAX - 3]} {n}'; n += 1
        usados.add(r[0].lower())
        grupo = 'sin_INVIMA' if inv['estado'] == 'sin' else 'formula_medica' if f.get('estado') == 'venta_bajo_formula' else 'foto_pendiente'
        grupos[grupo].append(r)
    for g, filas in grupos.items():
        partes = [filas[i:i + 100] for i in range(0, len(filas), 100)]
        for n, parte in enumerate(partes, 1):
            ruta = f'salida/TANDA_11_{g}' + (f'_{n:02d}' if len(partes) > 1 else '') + '.xlsx'
            xlsx(ruta, [COLS] + parte); print(ruta, len(parte))
    todas = [r for v in grupos.values() for r in v]
    assert all(r[5] == 'SI' and 0 < len(r[0]) <= NOMBRE_MAX and r[1] - int(P[r[7]]['precio_bodega']) >= 3000 and r[9] == 300 and len(r[15].split(',')) == 3 for r in todas)
    assert len({r[7] for r in todas}) == len(todas) and not {r[7] for r in todas} & hechos
    assert len({r[0].lower() for r in todas}) == len(todas), 'nombres repetidos'
    assert hechos & set(P) | {r[7] for r in todas} | {c for v in fuera.values() for c in v} == set(P)
    print('total', len(todas), {g: len(v) for g, v in grupos.items()}, '· fuera', {k: len(v) for k, v in fuera.items()}, '· cubiertos', len(set(P)))
    print('con código en el nombre:', [(r[7], r[0]) for r in todas if r[7] in r[0]])


if __name__ == '__main__':
    main()
