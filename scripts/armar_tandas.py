#!/usr/bin/env python3
"""Arma las tandas de lo que falta en Dropi a partir de las filas ya preparadas (respaldo de salida/) y las revalida.
Fuente de lo publicado: catalogo/auditoria/dropi.json. Salida: salida/T01_fotos_50.xlsx ... y salida/tandas.json.
Uso: python3 scripts/armar_tandas.py <carpeta con TANDA_*.xlsx> [filas_por_archivo]"""
import csv, glob, json, os, re, sys
from excel_dropi import xlsx, COLS, NOMBRE_MAX, STOCK, BODEGA, PISO, LEY_SD, es_privado
from aplicar_lotes import LEY_MEDICAMENTO
from tres_fotos import leer

MIN_DESC = 200   # regla de Dropi vista el 28/11 (antes no existía)
EXT = re.compile(r'(?i)\.(jpe?g|png|webp|gif)$')


def revisar(r, p, inv, retenidos, formula):
    """Corrige lo corregible de la fila y devuelve los motivos que impiden subirla."""
    m = []
    c = r[7]
    if inv['estado'] == 'sin': m.append('INVIMA sin/vencido')
    if c == 'NLB040' or re.search(r'\dB$', c): m.append('código excluido')
    if not int(p['precio_bodega'] or 0): m.append('sin precio')
    r[1], r[2], r[9], r[10], r[4], r[6] = int(p['nuestro_precio'] or 0), int(p['precio_sugerido'] or 0), STOCK, BODEGA, 'Salud', 'SIMPLE'
    if r[1] - int(p['precio_bodega'] or 0) < PISO: m.append('ganancia < 3000')
    fotos = r[15].split(',')
    if len(set(fotos)) < 3 or not all(EXT.search(u.split('&')[0] if 'dummyimage' in u else u) for u in fotos): m.append('menos de 3 fotos válidas')
    if not 0 < len(r[0]) <= NOMBRE_MAX: m.append('nombre')
    d = r[3]
    reg = inv['registro'] if inv['estado'] == 'con' else ''
    if reg and reg in d:
        if reg.startswith('SD') and LEY_SD not in d: d = d.rstrip() + '\n\n' + LEY_SD
        if reg.startswith(('PFM', 'PFT', 'INVIMA')) and 'Es un medicamento' not in d: d = d.rstrip() + '\n\n' + LEY_MEDICAMENTO
    d = d.replace('Notificación sanitario', 'Notificación sanitaria')
    if len(d) < MIN_DESC:  # Dropi rechaza el archivo entero si una descripción tiene menos de 200 caracteres
        extra = (f'Referencia de bodega {c}, laboratorio {p["laboratorio"]}. Antes de usarlo, lea la etiqueta del envase y verifique '
                 'la fecha de vencimiento, las condiciones de conservación y que el nombre y el contenido coincidan con esta presentación.')
        partes = d.rstrip().split('\n\n')
        ley = [x for x in partes if x.startswith(('Este producto es un suplemento', 'Es un medicamento', 'Registro sanitario', 'Notificación sanitaria'))]
        d = '\n\n'.join([x for x in partes if x not in ley] + [extra] + ley)
    r[3] = d
    if not MIN_DESC <= len(d) <= 2500: m.append(f'descripción de {len(d)}')
    privado = r[5] == 'SI' or es_privado(c, inv, retenidos) or c in formula or 'dummyimage' in r[15] or (inv['vence'] and inv['vence'] < '2027-01-31')
    r[5] = 'SI' if privado else 'NO'  # nunca pasa de privado a público
    return m


def main(origen, tam=50):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    rd = lambda f, e='utf-8': {x['codigo']: x for x in csv.DictReader(open(f, encoding=e), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    D = json.load(open('catalogo/auditoria/dropi.json', encoding='utf-8'))
    en_dropi = {x['sku'] for x in D if x['sku']} | set(open('catalogo/subidos.txt').read().split())
    nombres_dropi = {x['name'].lower() for x in D}
    retenidos = {l.split()[0] for l in open('catalogo/privados.txt', encoding='utf-8') if l.strip()}
    formula = {'HTY043', 'HTY044', 'SIS029', 'SIS081', 'SIS121', 'FUN068', 'NTF021'}
    filas = {}
    for f in sorted(glob.glob(os.path.join(origen, 'TANDA_*.xlsx'))):
        for r in leer(f):
            if r[7] in en_dropi: continue
            if r[7] not in filas or 'dummyimage' in filas[r[7]][15]: filas[r[7]] = r  # una con fotos reales gana
    buenas, malas, usados = [], [], set(nombres_dropi)
    for c, r in sorted(filas.items()):
        m = revisar(r, P[c], I[c], retenidos, formula)
        if r[0].lower() in usados: r[0] = f'{r[0][:NOMBRE_MAX - len(c) - 1].rstrip()} {c}'
        if r[0].lower() in usados: m.append('nombre repetido')
        if m: malas.append((c, m)); continue
        usados.add(r[0].lower()); buenas.append(r)
    con_foto = [r for r in buenas if 'dummyimage' not in r[15]]
    sin_foto = [r for r in buenas if 'dummyimage' in r[15]]
    con_foto.sort(key=lambda r: (r[5], r[7]))  # públicas primero
    archivos = []
    for nombre, grupo in (('fotos', con_foto), ('foto_pendiente', sin_foto)):
        for k in range(0, len(grupo), tam):
            parte = grupo[k:k + tam]
            ruta = f'salida/T{len(archivos) + 1:02d}_{nombre}_{len(parte)}.xlsx'
            xlsx(ruta, [COLS] + parte)
            archivos.append({'archivo': ruta, 'skus': [r[7] for r in parte], 'publicas': sum(r[5] == 'NO' for r in parte)})
    json.dump({'archivos': archivos, 'rechazadas': malas}, open('salida/tandas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    assert not {s for a in archivos for s in a['skus']} & en_dropi
    print('faltan en Dropi', len(filas), '· con fotos', len(con_foto), '· foto pendiente', len(sin_foto), '· rechazadas', len(malas))
    print('públicas', sum(r[5] == 'NO' for r in buenas), '· archivos', [os.path.basename(a['archivo']) for a in archivos])
    for c, m in malas: print('  ', c, m)


if __name__ == '__main__':
    main(sys.argv[1], *map(int, sys.argv[2:3]))
