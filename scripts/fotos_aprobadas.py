#!/usr/bin/env python3
"""Baja las fotos aprobadas en la revisión visual y las deja listas para Dropi: JPG 1000x1000 sobre blanco, sin recortar.
Entrada: catalogo/auditoria/candidatas/indice.json + catalogo/auditoria/fotos_aprobadas.json ({codigo: [número de foto en la hoja, ...]}).
Salida: catalogo/fotos_dropi/<CODIGO>/1.jpg ... y catalogo/fotos_dropi/listas.json ({codigo: [rutas]}).
Uso: python3 scripts/fotos_aprobadas.py"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from aplicar_lotes import bajar


def cuadrar(im, lado=1000):
    im = im.convert('RGBA'); im = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB')
    im.thumbnail((lado, lado), Image.LANCZOS)
    fondo = Image.new('RGB', (lado, lado), 'white'); fondo.paste(im, ((lado - im.width) // 2, (lado - im.height) // 2))
    return fondo


assert cuadrar(Image.new('RGB', (1200, 800), 'red')).size == (1000, 1000)


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    idx = {}
    for d in ('candidatas', 'candidatas_web', 'candidatas_web2'):  # códigos distintos en cada revisión
        f = f'catalogo/auditoria/{d}/indice.json'
        if os.path.exists(f): idx.update(json.load(open(f, encoding='utf-8'))['candidatas'])
    ok = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'catalogo/auditoria/fotos_aprobadas.json', encoding='utf-8'))
    trabajos = [(c, k, idx[c][n - 1]['url']) for c, ns in ok.items() for k, n in enumerate(ns[:3], 1) if 0 < n <= len(idx.get(c, []))]
    def una(t):
        c, k, u = t
        _, _, im = bajar(u)
        if im is None: return c, None
        d = f'catalogo/fotos_dropi/{c}'; os.makedirs(d, exist_ok=True)
        ruta = f'{d}/{k}.jpg'; cuadrar(im).save(ruta, quality=90)
        return c, os.path.abspath(ruta)
    listas = {}
    with ThreadPoolExecutor(4) as ex:
        for c, r in ex.map(una, trabajos):
            if r: listas.setdefault(c, []).append(r)
    listas = {c: sorted(v) for c, v in listas.items()}
    json.dump(listas, open(sys.argv[2] if len(sys.argv) > 2 else 'catalogo/fotos_dropi/listas.json', 'w'), indent=1)
    print('productos con fotos listas', len(listas), '· con 3', sum(len(v) >= 3 for v in listas.values()), '· con 1-2', sum(len(v) < 3 for v in listas.values()))


if __name__ == '__main__':
    main()
