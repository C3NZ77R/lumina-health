#!/usr/bin/env python3
"""Quita de los archivos por subir lo que YA está en Dropi (volver a cargarlo lo duplicaría) y rescata los rezagados.
Antes: refrescar catalogo/auditoria/dropi.json con auditoria.py. Los originales quedan en salida/viejos/.
Uso: python3 scripts/sincronizar.py"""
import glob, json, os, shutil, sys, time
from excel_dropi import xlsx, COLS
from pendientes_foto import FOTOS
from tres_fotos import leer

REZAGADOS = 'salida/TANDA_rezagados.xlsx'


def repartir(archivos, antiguos, en_dropi):
    """archivos: {ruta: filas} por subir · antiguos: filas ya retiradas, de la más vieja a la más nueva.
    -> ({ruta: filas sin lo publicado}, [rezagados: filas retiradas que no están en Dropi ni en ningún archivo])."""
    quedan = {f: [r for r in v if r[7] not in en_dropi] for f, v in archivos.items()}
    cubiertos = en_dropi | {r[7] for v in quedan.values() for r in v}
    rezagados = {r[7]: r for r in antiguos if r[7] not in cubiertos}
    for r in rezagados.values():
        r[5] = 'SI'  # salió de un archivo viejo sin revalidar: entra privado
        if len(set(r[15].split(','))) < 3: r[15] = ','.join(FOTOS)
    return quedan, list(rezagados.values())


_f = lambda s, fotos='a,b,c': [s, 0, 0, '', '', 'NO', '', s, '', 0, 0, '', '', '', '', fotos]
_q, _r = repartir({'x': [_f('A'), _f('B')]}, [_f('A'), _f('C', 'a'), _f('B')], {'A'})
assert [r[7] for r in _q['x']] == ['B'] and [(r[7], r[5], r[15].count('dummyimage')) for r in _r] == [('C', 'SI', 3)]


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    en_dropi = {p['sku'] for p in json.load(open('catalogo/auditoria/dropi.json', encoding='utf-8')) if p['sku']}
    previos = set(open('catalogo/subidos.txt').read().split())
    if previos - en_dropi and '--forzar' not in sys.argv:  # un listado a medias volvería a poner por subir lo publicado
        sys.exit(f'El listado de Dropi no trae {len(previos - en_dropi)} códigos ya anotados como subidos; refresca dropi.json o usa --forzar')
    archivos = {f: leer(f) for f in sorted(glob.glob('salida/TANDA_*.xlsx'))}
    antiguos = [r for f in sorted(glob.glob('salida/viejos/*.xlsx'), key=os.path.getmtime) for r in leer(f)]
    quedan, rezagados = repartir(archivos, antiguos, en_dropi | previos)
    cambios = {f: v for f, v in quedan.items() if len(v) != len(archivos[f])}
    if rezagados: cambios[REZAGADOS] = quedan.get(REZAGADOS, []) + rezagados
    os.makedirs('salida/viejos', exist_ok=True)
    marca = time.strftime('%Y%m%d-%H%M%S')
    for f, filas in cambios.items():
        if os.path.exists(f):
            shutil.copy2(f, f.replace('salida/', 'salida/viejos/').replace('.xlsx', f'_antes_{marca}.xlsx'))
        if filas: xlsx(f, [COLS] + filas)
        else: os.remove(f)
        print(os.path.basename(f), len(archivos.get(f, [])), '->', len(filas))
    if rezagados: print('rezagados', [r[7] for r in rezagados])
    shutil.copy2('catalogo/subidos.txt', f'catalogo/subidos_antes_{marca}.txt')
    open('catalogo/subidos.txt', 'w').write('\n'.join(sorted(en_dropi | previos)) + '\n')
    finales = [r[7] for f in glob.glob('salida/TANDA_*.xlsx') for r in leer(f) if 'PRUEBA' not in f]
    assert not set(finales) & (en_dropi | previos), 'quedó algo ya publicado'
    print('en Dropi', len(en_dropi), '· por subir (sin contar pruebas)', len(set(finales)))


if __name__ == '__main__':
    main()
