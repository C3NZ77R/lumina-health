#!/usr/bin/env python3
"""Dropi exige 3 fotos: a los productos pendientes con 1 o 2 se les añaden ACERCAMIENTOS de su misma foto real (nada generado).
Los recortes los entrega wsrv.nl a partir del enlace original; de paso evita sitios que bloquean la descarga de Dropi.
Reúne las tandas 6 a 10 en salida/TANDA_6a10_3fotos_NN.xlsx. Solo usa fotos aprobadas en catalogo/lotes/revision_fotos.json;
quien no tenga ninguna va con «FOTO PENDIENTE» a TANDA_6a10_foto_pendiente. Lo de TANDA_6a10_PRUEBA_3 no se repite.
Uso: python3 scripts/tres_fotos.py"""
import glob, html, json, os, re, shutil, urllib.parse, zipfile, collections
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageChops
from aplicar_lotes import bajar
from excel_dropi import xlsx, COLS
from pendientes_foto import FOTOS

FILAS_POR_ARCHIVO = 50   # shortcut: Dropi descarga cada foto al importar; subir si archivos grandes pasan sin error


def enlace(origen, caja=None):
    """Enlace público terminado en .jpg; caja = (x, y, ancho, alto) en píxeles de la foto original."""
    p = f'url={urllib.parse.quote(origen, safe="")}'
    if caja: p += '&cx={}&cy={}&cw={}&ch={}&precrop'.format(*caja)
    return f'https://wsrv.nl/foto.jpg?{p}&w=1000&h=1000&fit=contain&cbg=white&bg=white&output=jpg&filename=foto.jpg'


def contenido(im):
    """Caja del producto sobre fondo liso; toda la imagen si el fondo no lo es."""
    rgb = im.convert('RGBA')
    rgb = Image.alpha_composite(Image.new('RGBA', rgb.size, 'white'), rgb).convert('RGB')
    d = ImageChops.difference(rgb, Image.new('RGB', rgb.size, rgb.getpixel((2, 2)))).convert('L').point(lambda v: 255 if v > 18 else 0)
    return d.getbbox() or (0, 0, *rgb.size)


def acercamientos(caja):
    """Centro (la etiqueta) y parte baja (donde suele ir el contenido neto), dentro de la caja del producto."""
    x0, y0, x1, y1 = caja
    w, h = x1 - x0, y1 - y0
    r = lambda fx, fy, fw, fh: (x0 + int(w * fx), y0 + int(h * fy), int(w * fw), int(h * fh))
    return [r(.12, .25, .76, .55), r(.08, .52, .84, .46)]


assert acercamientos((0, 0, 100, 100)) == [(12, 25, 76, 55), (8, 52, 84, 46)]
assert enlace('https://a/b,c.png', (1, 2, 3, 4)).endswith('.jpg') and ',' not in enlace('https://a/b,c.png', (1, 2, 3, 4))


def leer(f):
    t = zipfile.ZipFile(f).read('xl/worksheets/sheet1.xml').decode()
    out = []
    for _, r in re.findall(r'<row r="(\d+)">(.*?)</row>', t, re.S)[1:]:
        fila = [''] * 20
        for ref, s, v in re.findall(r'<c r="([A-Z]+)\d+"[^>]*>(?:<is><t[^>]*>(.*?)</t></is>|<v>(.*?)</v>)</c>', r, re.S):
            fila[ord(ref) - 65] = html.unescape(s) if s else (float(v) if '.' in v else int(v))
        out.append(fila)
    return out


CACHE = 'catalogo/lotes/enlaces_vistos.json'  # url -> caja del producto; deja reanudar si se corta


def cajas(urls):
    """{url: caja del producto} de las que abren como imagen; recuerda las ya vistas."""
    vistos = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    def una(u):
        _, _, im = bajar(u)
        return u, contenido(im) if im is not None else None
    with ThreadPoolExecutor(12) as ex:
        for n, (u, caja) in enumerate(ex.map(una, [u for u in urls if u not in vistos]), 1):
            if caja: vistos[u] = caja
            if n % 40 == 0:
                json.dump(vistos, open(CACHE, 'w')); print(n, 'enlaces revisados', flush=True)
    json.dump(vistos, open(CACHE, 'w'))
    return {u: tuple(vistos[u]) for u in urls if u in vistos}


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    viejos = sorted(glob.glob('salida/TANDA_0*.xlsx') + glob.glob('salida/TANDA_10*.xlsx'))
    filas = [r for f in viejos for r in leer(f)]
    assert len({r[7] for r in filas}) == len(filas), 'SKU repetidos'
    revision = json.load(open('catalogo/lotes/revision_fotos.json', encoding='utf-8'))
    assert {r[7] for r in filas} <= set(revision), 'hay productos sin revisar'
    prueba = {r[7] for r in leer('salida/TANDA_6a10_PRUEBA_3.xlsx')}
    filas = [r for r in filas if r[7] not in prueba]
    sin_foto = [r for r in filas if not revision[r[7]]]
    filas = [r for r in filas if revision[r[7]]]
    for r in filas: r[15] = ','.join(revision[r[7]])
    for r in sin_foto: r[15], r[5] = ','.join(FOTOS), 'SI'  # ninguna foto mostraba este producto
    origenes = sorted({u for r in filas for u in r[15].split(',')})
    fotos = cajas(origenes)
    caidas = []
    for r in filas:
        reales = [u for u in r[15].split(',') if u in fotos]
        if not reales: caidas.append(r[7]); continue
        nuevas = [enlace(u) for u in reales[:3]]
        for caja in acercamientos(fotos[reales[0]]):
            if len(nuevas) == 3: break
            nuevas.append(enlace(reales[0], caja))
        r[15] = ','.join(nuevas)
    filas = [r for r in filas if r[7] not in caidas]
    todos = sorted({u for r in filas for u in r[15].split(',')})
    ok = cajas(todos)
    malas = [r[7] for r in filas if not all(u in ok for u in r[15].split(','))]
    buenas = [r for r in filas if r[7] not in malas]
    assert all(len(set(r[15].split(','))) == 3 for r in buenas)
    for f in viejos:
        os.makedirs('salida/viejos', exist_ok=True); shutil.move(f, f.replace('salida/', 'salida/viejos/'))
    caso = lambda r: sum('precrop' in u for u in r[15].split(','))
    for nombre, grupo in (('3fotos', buenas), ('foto_pendiente', sin_foto)):
        for n, k in enumerate(range(0, len(grupo), FILAS_POR_ARCHIVO), 1):
            xlsx(f'salida/TANDA_6a10_{nombre}_{n:02d}.xlsx', [COLS] + grupo[k:k + FILAS_POR_ARCHIVO])
            print(f'TANDA_6a10_{nombre}_{n:02d}', len(grupo[k:k + FILAS_POR_ARCHIVO]))
    print('con fotos', len(buenas), '· foto pendiente', len(sin_foto), '· en la prueba', len(prueba), '· acercamientos por fila',
          dict(collections.Counter(map(caso, buenas))), '· sin foto viva', caidas, '· enlace nuevo falló', malas, '· públicas', sum(r[5] == 'NO' for r in buenas))
    json.dump({'caidas': caidas, 'malas': malas}, open('catalogo/lotes/tres_fotos.json', 'w'))


if __name__ == '__main__':
    main()
