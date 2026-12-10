#!/usr/bin/env python3
"""Integra los códigos de catalogo/listas_nuevas/nuevos.csv a productos_bodega.csv.
  python3 scripts/nuevos.py respaldar <archivo>   copia a catalogo/respaldos/<archivo>.<fecha-hora>
  python3 scripts/nuevos.py integrar              respalda y escribe productos_bodega.csv (bodega + nuevos)
  python3 scripts/nuevos.py verificar <registro.jsonl> <archivo.xlsx>…  (sale con 1 si algo no está ok)
  python3 scripts/nuevos.py fotos <aprobadas.json>   baja las fotos aprobadas (2 revisores) a salida/nuevos/fotos/CODIGO_n.jpg,
                                                  completa a 3 con acercamientos de la primera; escribe salida/nuevos/fotos/fotos.json
  python3 scripts/nuevos.py pedir_fotos <registro.jsonl>  salida/nuevos/PEDIR_FOTOS_NUEVOS.xlsx (nuevos con < 3 fotos reales)
  python3 scripts/nuevos.py tandas <registro.jsonl> [filas_por_archivo=50]
                                                  vía rápida: los de subir.txt, TODOS privados, «FOTO PENDIENTE» y ficha genérica,
                                                  en salida/nuevos/N00_PRUEBA_3.xlsx + N01_*.xlsx … y tandas.json"""
import csv, datetime, json, re, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BODEGA = RAIZ / 'productos_bodega.csv'
NUEVOS = RAIZ / 'catalogo' / 'listas_nuevas' / 'nuevos.csv'
COLS = ['codigo', 'descripcion', 'unidad', 'precio_bodega']


def leer(ruta):
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def respaldar(ruta):
    ruta = Path(ruta)
    destino = RAIZ / 'catalogo' / 'respaldos' / f'{ruta.name}.{datetime.datetime.now():%Y%m%d-%H%M%S}'
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ruta, destino)
    return destino


def integrar(bodega, nuevos):
    hay = {r['codigo'] for r in bodega}
    out = [{k: r[k] for k in COLS} for r in bodega]
    for r in nuevos:
        if r['codigo'] in hay: sys.exit(f"{r['codigo']} ya está en la bodega; no lo duplico")
        hay.add(r['codigo'])
        out.append({k: r[k].replace(';', ',') if k == 'descripcion' else r[k] for k in COLS})
    return out


def cmd_integrar():
    out = integrar(leer(BODEGA), leer(NUEVOS))
    print('respaldo:', respaldar(BODEGA))
    with open(BODEGA, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print(f'{len(out)} filas en {BODEGA.name}')


def cargar_listado(D, minimo):
    """sku -> producto de Dropi; se niega con un listado incompleto (no duplicar a ciegas)."""
    if len(D) < minimo: sys.exit(f'listado de Dropi con {len(D)} productos, se esperaban al menos {minimo}: vuelva a leerlo')
    return {p['sku']: p for p in D if p['sku']}


def descripcion(codigo, bodega):
    from marcas import marca
    from pendientes_foto import bonito, SIGLAS
    m = marca(codigo, bodega)
    return (f"{bonito(' '.join(re.sub(SIGLAS, ' ', bodega).split()))}\n" + (f'Marca: {m}.\n' if m else '') +
            f'\nReferencia {codigo} de la lista de la bodega, con la presentación indicada en el nombre.\n\n'
            'Ficha en construcción: la foto, la composición, el modo de uso y las advertencias están pendientes de confirmar '
            'con la etiqueta del producto.')


def filas_rapidas(codigos, P, I, en_dropi, nombres_dropi):
    """Una fila privada con marcador por código; devuelve (filas, rechazadas[(codigo, motivos)])."""
    from armar_tandas import revisar
    from excel_dropi import fila, NOMBRE_MAX, PROHIBIDAS
    from pendientes_foto import FOTOS, nombre_corto, medidas
    usados, filas, fuera = {n.lower() for n in nombres_dropi}, [], []
    for c in codigos:
        if c in en_dropi: fuera.append((c, ['ya está en Dropi'])); continue
        p, inv = P[c], I[c]
        w, l, a, h = medidas(p['nombre'])
        f = {'codigo': c, 'nombre': nombre_corto(c, p['nombre']), 'descripcion': descripcion(c, p['nombre']),
             'imagenes': [{'url': u} for u in FOTOS], 'peso_kg': w, 'largo_cm': l, 'ancho_cm': a, 'alto_cm': h}
        r = fila(f, p, True)
        n = 2
        while r[0].lower() in usados:
            r[0] = f'{r[0][:NOMBRE_MAX - len(c) - 1].rstrip()} {c}' if n == 2 else f'{r[0][:NOMBRE_MAX - 3]} {n}'; n += 1
        usados.add(r[0].lower())
        m = [x for x in revisar(r, p, inv, set(), set()) if x != 'INVIMA sin/vencido']  # entra privada igual (como los 23 «sin» ya cargados)
        if m: fuera.append((c, m)); continue
        assert r[5] == 'SI'
        filas.append(r)
    return filas, fuera


def cmd_tandas(registro, tam='50'):
    import os
    from auditoria import productos_dropi
    from excel_dropi import xlsx, COLS, PROHIBIDAS
    os.chdir(RAIZ)
    D = productos_dropi(registro)
    S = cargar_listado(D, 1092)
    rd = lambda f, e='utf-8': {r['codigo']: r for r in csv.DictReader(open(f, encoding=e), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    codigos = open('catalogo/listas_nuevas/subir.txt').read().split()
    filas, fuera = filas_rapidas(codigos, P, I, set(S), [p['name'] for p in D])
    prueba = [next(r for r in filas if r[7].startswith(x)) for x in ('LIS', 'PRO', 'HRB')]
    resto = [r for r in filas if r not in prueba]
    salida = Path('salida/nuevos'); salida.mkdir(parents=True, exist_ok=True)
    archivos = [('N00_PRUEBA_3.xlsx', prueba)] + [(f'N{i // int(tam) + 1:02d}_{len(resto[i:i + int(tam)])}.xlsx', resto[i:i + int(tam)])
                                                  for i in range(0, len(resto), int(tam))]
    for nombre, fs in archivos: xlsx(salida / nombre, [COLS] + fs)
    revisar_texto = {r[7]: [w for w in PROHIBIDAS if re.search(rf'(?i)\b{re.escape(w)}\b', r[0] + ' ' + r[3])] for r in filas}
    json.dump({'archivos': [{'archivo': n, 'skus': [r[7] for r in fs]} for n, fs in archivos],
               'motivos_privado': {r[7]: ['vía rápida: ficha en construcción y FOTO PENDIENTE'] + [f'palabra a revisar: {w}' for w in revisar_texto[r[7]]] for r in filas},
               'reales': {r[7]: 0 for r in filas}, 'rechazadas': fuera},
              open(salida / 'tandas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(salida / 'rechazadas.csv', 'w', encoding='utf-8', newline='') as fh:
        csv.writer(fh, delimiter=';').writerows([['codigo', 'motivos']] + [[c, ' | '.join(m)] for c, m in fuera])
    assert len(filas) + len(fuera) == len(codigos) and len({r[7] for r in filas}) == len(filas)
    assert len({r[0].lower() for r in filas}) == len(filas) and not {r[0].lower() for r in filas} & {p['name'].lower() for p in D}
    for nombre, fs in archivos: print(nombre, len(fs))
    print('filas', len(filas), '· rechazadas', len(fuera), fuera[:5])


def verificar(D, filas):
    """[(sku, ok|falta|repetido|distinto, detalle)] de cada fila del xlsx contra el listado de Dropi."""
    por = {}
    for p in D: por.setdefault(p['sku'], []).append(p)
    out = []
    for f in filas:
        v = por.get(f['sku'], [])
        if not v: out.append((f['sku'], 'falta', '')); continue
        if len(v) > 1: out.append((f['sku'], 'repetido', ' '.join(p['id'] for p in v))); continue
        p = v[0]
        mal = [k for k, a, b in (('precio', int(float(p['sale_price'])), f['precio']), ('stock', p['stock'], '300'),
                                 ('privado', p['is_private'], 'true')) if a != b]
        out.append((f['sku'], 'distinto' if mal else 'ok', ','.join(mal) + (f" id={p['id']}" if not mal else '')))
    return out


def cmd_verificar(registro, *archivos):
    import os
    from auditoria import productos_dropi, filas
    os.chdir(RAIZ)
    D, malos = productos_dropi(registro), 0
    nuevo = not os.path.exists('catalogo/listas_nuevas/cargas.csv')
    with open('catalogo/listas_nuevas/cargas.csv', 'a', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter=';')
        if nuevo: w.writerow(['archivo', 'sku', 'resultado', 'detalle'])
        for a in archivos:
            P = {r['codigo']: r for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
            fs = [r | {'precio': int(P[r['sku']]['nuestro_precio'])} for r in filas(a)]
            res = verificar(D, fs)
            for sku, r, d in res: w.writerow([os.path.basename(a), sku, r, d])
            malos += sum(r != 'ok' for _, r, _ in res)
            print(os.path.basename(a), {r: sum(x[1] == r for x in res) for r in ('ok', 'falta', 'repetido', 'distinto')},
                  [x for x in res if x[1] != 'ok'][:5])
    print('leídos', len(D))
    sys.exit(1 if malos else 0)


def compartidas(aprobadas):
    """Códigos que comparten una misma foto aprobada (p. ej. dos tonos): ninguno la usa."""
    dueños = {}
    for c, urls in aprobadas.items():
        for u in set(urls): dueños.setdefault(u, set()).add(c)
    return {c for cs in dueños.values() if len(cs) > 1 for c in cs}


def cuadrar(im, caja=None):
    """Recorta (si hay caja) y centra en blanco 1000x1000, como las fotos de wsrv."""
    from PIL import Image
    im = im.convert('RGBA')
    im = Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB')
    if caja: im = im.crop(caja)
    im.thumbnail((1000, 1000))
    lienzo = Image.new('RGB', (1000, 1000), 'white')
    lienzo.paste(im, ((1000 - im.width) // 2, (1000 - im.height) // 2))
    return lienzo


def cmd_fotos(aprobadas_json, indice='catalogo/listas_nuevas/candidatas/indice.json', salida_json='salida/nuevos/fotos/fotos.json'):
    import os
    from aplicar_lotes import bajar
    from tres_fotos import contenido, acercamientos
    os.chdir(RAIZ)
    ind = json.load(open(indice))['candidatas']
    aprob = {c: [ind[c][n - 1]['url'] for n in ns] for c, ns in json.load(open(aprobadas_json)).items() if ns}
    fuera = compartidas(aprob)
    dest = Path('salida/nuevos/fotos'); dest.mkdir(parents=True, exist_ok=True)
    out = {}
    for c, urls in sorted(aprob.items()):
        if c in fuera: out[c] = {'reales': 0, 'archivos': [], 'nota': 'foto compartida con otro código'}; continue
        ims = [im for _, _, im in map(bajar, urls[:3]) if im is not None]
        if not ims: out[c] = {'reales': 0, 'archivos': [], 'nota': 'no se pudo bajar'}; continue
        x0, y0, x1, y1 = contenido(ims[0])
        partes = [cuadrar(im) for im in ims] + [cuadrar(ims[0], (x, y, x + w, y + h)) for x, y, w, h in acercamientos((x0, y0, x1, y1))]
        archivos = []
        for n, im in enumerate(partes[:3], 1):
            f = dest / f'{c}_{n}.jpg'; im.save(f, quality=90); archivos.append(str(f))
        out[c] = {'reales': len(ims), 'archivos': archivos}
    json.dump(out, open(salida_json, 'w'), indent=1)
    from collections import Counter
    print(Counter(v['reales'] for v in out.values()), '· compartidas', sorted(fuera))


def cmd_pedir_fotos(registro):
    import os
    from auditoria import productos_dropi
    from excel_dropi import xlsx
    os.chdir(RAIZ)
    ids = {p['sku']: p['id'] for p in productos_dropi(registro) if p['stock'] != '0'}  # las copias duplicadas quedaron en stock 0
    rd = lambda f, e='utf-8': {r['codigo']: r for r in csv.DictReader(open(f, encoding=e), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    ruta = Path('salida/nuevos/fotos/fotos.json')
    reales = {c: v['reales'] for c, v in json.load(open(ruta)).items()} if ruta.exists() else {}
    cods = [c for c in open('catalogo/listas_nuevas/subir.txt').read().split() if reales.get(c, 0) < 3]
    cods.sort(key=lambda c: (I[c]['estado'] != 'con', c))
    filas = [[c, P[c]['nombre'], P[c]['laboratorio'], int(ids[c]) if c in ids else '', '', '', ''] for c in cods]
    xlsx('salida/nuevos/PEDIR_FOTOS_NUEVOS.xlsx', [['CODIGO', 'PRODUCTO (BODEGA)', 'LABORATORIO', 'ID DROPI', 'FOTO 1 FRENTE',
                                                 'FOTO 2 REGISTRO SANITARIO', 'FOTO 3 COMPOSICION']] + filas)
    print(len(filas), 'filas ·', sum(I[c]['estado'] == 'con' for c in cods), 'con registro primero · sin ID:', [c for c in cods if c not in ids])


if __name__ == '__main__':
    cmds = {'respaldar': lambda a: print(respaldar(a)), 'integrar': cmd_integrar, 'tandas': cmd_tandas, 'verificar': cmd_verificar, 'fotos': cmd_fotos, 'pedir_fotos': cmd_pedir_fotos}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds: sys.exit(__doc__)
    cmds[sys.argv[1]](*sys.argv[2:])
