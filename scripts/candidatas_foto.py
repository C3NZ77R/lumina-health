#!/usr/bin/env python3
"""Fotos candidatas (reales, de tiendas ya descargadas o de la ficha) para los productos con «FOTO PENDIENTE».
Baja cada candidata, descarta las chicas o repetidas y arma una hoja por cada 4 productos para revisión visual.
Uso: python3 scripts/candidatas_foto.py <lista de códigos.txt> <carpeta de salida> [urls.json {codigo: [[url, pagina], ...]}]"""
import collections, csv, glob, json, os, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from aplicar_lotes import bajar, huella
from catalogos import norm, puntaje, cantidades, compatibles, SALIDA

MAX = 8


def candidatas(codigos, P, fichas, cat):
    out = {}
    for c in codigos:
        a, q = norm(P[c]['nombre']), cantidades(P[c]['nombre'])
        urls = [(i['url'], i.get('pagina', '')) for i in fichas.get(c, {}).get('imagenes', []) if str(i.get('url', '')).startswith('http')]
        cands = sorted(((puntaje(a, r['_n']), r) for r in cat if r['lab'] == c[:3] and r['imagenes'] and compatibles(q, r['_q'])), key=lambda x: -x[0])
        for s, r in cands:
            if s < 0.5: break
            urls += [(u, r['url']) for u in r['imagenes']]
        out[c] = list(dict.fromkeys(urls))[:16]
    return out


def main(lista, dest, dadas=None):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    os.makedirs(dest, exist_ok=True)
    P = {r['codigo']: r for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
    fichas = {x['codigo']: x for x in (json.load(open(f, encoding='utf-8')) for f in glob.glob('catalogo/fichas/*.json'))}
    cat = json.load(open(SALIDA, encoding='utf-8'))
    for r in cat: r['_n'], r['_q'] = norm(r['titulo']), cantidades(r['titulo'])
    codigos = open(lista).read().split()
    C = {c: [tuple(x) for x in v] for c, v in json.load(open(dadas)).items()} if dadas else candidatas(codigos, P, fichas, cat)
    todas = sorted({u for v in C.values() for u, _ in v})
    por_dominio = collections.defaultdict(list)
    for u in todas: por_dominio[urllib.parse.urlsplit(u).netloc].append(u)
    imgs = {}
    def dominio(us):  # un hilo por tienda y pausa entre fotos: no saturar a nadie
        for u in us:
            _, datos, im = bajar(u); time.sleep(0.8)
            if im is not None and min(im.size) >= 500:  # solo miniatura + huella: las fotos completas agotan la memoria
                h = huella(im); im = im.convert('RGBA'); im.thumbnail((230, 235))
                imgs[u] = (h, Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB'))
    with ThreadPoolExecutor(8) as ex: list(ex.map(dominio, por_dominio.values()))
    elegidas = {}
    for c, v in C.items():
        vistas, ok = [], []
        for u, pag in v:
            if u not in imgs: continue
            h = imgs[u][0]
            if any(bin(h ^ x).count('1') <= 10 for x in vistas): continue
            vistas.append(h); ok.append({'url': u, 'pagina': pag})
            if len(ok) == MAX: break
        elegidas[c] = ok
    F = ImageFont.load_default(size=18)
    hojas, con = [], [c for c in codigos if elegidas[c]]
    for n, k in enumerate(range(0, len(con), 4), 1):
        g = con[k:k + 4]; W = 230
        h = Image.new('RGB', (W * MAX, 270 * len(g)), 'white'); d = ImageDraw.Draw(h)
        for y, c in enumerate(g):
            d.text((6, y * 270 + 2), f"{c} | BODEGA: {P[c]['nombre']} | {P[c]['laboratorio']}", fill='black', font=F)
            for x, e in enumerate(elegidas[c]):
                im = imgs[e['url']][1]; h.paste(im, (x * W + 5, y * 270 + 28)); d.text((x * W + 8, y * 270 + 30), str(x + 1), fill='red', font=F)
            d.line((0, y * 270 + 268, W * MAX, y * 270 + 268), fill='gray', width=2)
        ruta = f'{dest}/{n:03d}.jpg'; h.save(ruta, quality=82); hojas.append({'hoja': ruta, 'codigos': g})
    json.dump({'candidatas': elegidas, 'hojas': hojas, 'sin_candidatas': [c for c in codigos if not elegidas[c]]},
              open(f'{dest}/indice.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(codigos), 'códigos ·', len(con), 'con candidatas ·', len(hojas), 'hojas ·', len(codigos) - len(con), 'sin candidatas')


if __name__ == '__main__':
    main(*sys.argv[1:4])
