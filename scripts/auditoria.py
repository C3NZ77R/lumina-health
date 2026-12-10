#!/usr/bin/env python3
"""Auditoría de lo publicado y lo pendiente. Solo lee; escribe en catalogo/auditoria/.
Uso: python3 scripts/auditoria.py <transcript_del_listado_de_Dropi.jsonl>"""
import collections, csv, glob, html, json, os, re, sys, zipfile
from PIL import Image
from catalogos import cantidades

CAMPOS = ('id', 'sku', 'name', 'sale_price', 'suggested_price', 'stock', 'is_private')
RECLAMOS = re.compile(r'(?i)(?<!\w)(cura\w*|tratamiento|trata(?:r|n)?|previene|prevenir|alivia\w*|combate|elimina|adelgaza\w*|quema grasa|'
                      r'ayuda(?:n|r)?|contribuye\w*|mejora\w*|fortalece\w*|reduce\w*|favorece\w*|protege\w*|apoya\w*|estimula\w*|regula\w*|'
                      r'coadyuvante|indicad[oa]|ansiedad|diabetes|c[aá]ncer|artritis|hipertensi[oó]n|colesterol|depresi[oó]n|insomnio)(?!\w)')


def productos_dropi(ruta):
    """Productos tal como los devolvió el conector, leídos del registro del agente (última versión por id)."""
    out = {}

    def textos(o):
        if isinstance(o, str): yield o
        elif isinstance(o, dict):
            for v in o.values(): yield from textos(v)
        elif isinstance(o, list):
            for v in o: yield from textos(v)

    for linea in open(ruta, encoding='utf-8'):
        for t in textos(json.loads(linea)):
            if 'is_private:' not in t or '- id:' not in t: continue
            for bloque in re.split(r'\n\s*- id: ', t)[1:]:
                bloque = 'id: ' + bloque
                p = {k: (m.group(1).strip().strip('"') if (m := re.search(rf'(?m)^\s*{k}: (.*)$', bloque)) else '') for k in CAMPOS}
                p['fotos'] = re.findall(r'https://[^"\s]+', bloque.split('gallery', 1)[-1].split('variations', 1)[0])
                if p['id'].isdigit(): out[p['id']] = p
    return list(out.values())


_m = 'items[1]:\n  - id: 7\n    sku: HTY001\n    name: "X"\n    sale_price: 5\n    suggested_price: 9\n    stock: 3\n    is_private: true\n    gallery[1]{urlS3}:\n      "https://a/1.jpg"\n    variations[0]:\n'
open('/tmp/_aud.jsonl', 'w').write(json.dumps({'content': _m}) + '\n')
assert productos_dropi('/tmp/_aud.jsonl') == [{'id': '7', 'sku': 'HTY001', 'name': 'X', 'sale_price': '5', 'suggested_price': '9', 'stock': '3', 'is_private': 'true', 'fotos': ['https://a/1.jpg']}]


def filas(ruta):
    t = zipfile.ZipFile(ruta).read('xl/worksheets/sheet1.xml').decode()
    for _, r in re.findall(r'<row r="(\d+)">(.*?)</row>', t, re.S)[1:]:
        c = {m[0]: html.unescape(m[1] or m[2]) for m in re.findall(r'<c r="([A-Z]+)\d+"[^>]*>(?:<is><t[^>]*>(.*?)</t></is>|<v>(.*?)</v>)</c>', r, re.S)}
        if c.get('H'):
            yield {'sku': c['H'], 'nombre': c.get('A', ''), 'desc': c.get('D', ''), 'privado': c.get('F') == 'SI', 'fotos': c.get('P', '').split(','), 'archivo': os.path.basename(ruta)}


def huella(ruta):
    p = Image.open(ruta).convert('L').resize((17, 16)).tobytes()
    return sum(1 << (y * 16 + x) for y in range(16) for x in range(16) if p[y * 17 + x] > p[y * 17 + x + 1])


def main(transcript):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    rd = lambda f, e='utf-8': {r['codigo']: r for r in csv.DictReader(open(f, encoding=e), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    F = {json.load(open(f))['codigo']: json.load(open(f)) for f in glob.glob('catalogo/fichas/*.json')}
    D = productos_dropi(transcript)
    por_sku = collections.defaultdict(list)
    for p in D: por_sku[p['sku']].append(p)
    pend = {r['sku']: r for f in sorted(glob.glob('salida/TANDA_*.xlsx')) for r in filas(f)}
    versiones = collections.defaultdict(list)
    for f in sorted(glob.glob('salida/viejos/*.xlsx') + glob.glob('salida/TANDA_*.xlsx'), key=os.path.getmtime):
        for r in filas(f): versiones[r['sku']].append(r)
    vivo = {}  # fila que corresponde a lo que hay en Dropi: mismo SKU y mismo nombre; si no, la última
    for s, ps in por_sku.items():
        if s in versiones:
            iguales = [r for r in versiones[s] if r['nombre'] == ps[0]['name']]
            vivo[s] = (iguales or versiones[s])[-1]
    priv = {l.split()[0]: l.split('\t', 1)[-1].strip() for l in open('catalogo/privados.txt', encoding='utf-8') if l.strip()}
    h = {}
    def ck(k, v): h[k] = v
    ck('dropi_total', len(D)); ck('dropi_sin_sku', [(p['id'], p['name']) for p in D if not p['sku']])
    ck('sku_repetido', {s: [(p['id'], p['name'], p['is_private']) for p in ps] for s, ps in por_sku.items() if s and len(ps) > 1})
    ck('sku_desconocido', sorted(s for s in por_sku if s and s not in P))
    ck('precio_bajo_piso', [(s, p['sale_price'], P[s]['precio_bodega']) for s, ps in por_sku.items() if s in P for p in ps if float(p['sale_price']) - float(P[s]['precio_bodega']) < 3000])
    ck('stock_distinto_300', [(s, p['stock']) for s, ps in por_sku.items() if s for p in ps if p['stock'] != '300'])
    publicos = sorted(s for s, ps in por_sku.items() if s in P and any(p['is_private'] != 'true' for p in ps))
    ck('publicos', len(publicos)); ck('privados', sum(p['is_private'] == 'true' for p in D))
    def motivo(s):
        m = []
        if I[s]['estado'] != 'con': m.append('INVIMA ' + I[s]['estado'])
        if I[s]['registro'].startswith('INVIMA'): m.append('medicamento')
        if s in priv: m.append('retenido: ' + priv[s][:90])
        if F.get(s, {}).get('estado') in ('venta_bajo_formula', 'revisar', 'sin_imagenes', 'sin_fuente'): m.append('ficha ' + F[s]['estado'])
        return m
    ck('publico_que_no_deberia', {s: motivo(s) for s in publicos if motivo(s)})
    ck('privado_ya_publicable', sorted(s for s, ps in por_sku.items() if s in P and all(p['is_private'] == 'true' for p in ps) and not motivo(s) and F.get(s, {}).get('estado') == 'ficha_lista'))
    ck('reclamos_en_publicos', {s: sorted({m.lower() for m in RECLAMOS.findall(vivo[s]['desc'])}) for s in publicos if s in vivo and RECLAMOS.search(vivo[s]['desc'])})
    ck('registro_distinto_en_publicos', {s: (re.findall(r'INVIMA: (.+)', vivo[s]['desc']), I[s]['registro']) for s in publicos
                                         if s in vivo and re.findall(r'INVIMA: (.+)', vivo[s]['desc']) and re.findall(r'INVIMA: (.+)', vivo[s]['desc'])[0].strip() != I[s]['registro']})
    ck('publicos_sin_fila_local', [s for s in publicos if s not in vivo])
    # la misma foto en dos códigos con cantidades distintas: al menos uno está mal
    usos = collections.defaultdict(set)
    for s, r in list(vivo.items()) + [(s, r) for s, r in pend.items() if s not in vivo]:
        for u in r['fotos']:
            if 'dummyimage' not in u: usos[u].add(s)
    def choca(ss):
        q = [cantidades(P[s]['nombre']) for s in ss if s in P]
        return any(a[k].isdisjoint(b[k]) for n, a in enumerate(q) for b in q[n + 1:] for k in a.keys() & b.keys())
    ck('foto_compartida_cantidades_distintas', sorted({tuple(sorted(ss)) for ss in usos.values() if len(ss) > 1 and choca(ss)}))
    # estado de los 1.129
    subidos = {s for s in por_sku if s in P}
    manuales = {'HTY056'} if len(por_sku.get('HTY056', [])) else set()
    estado = {}
    for s in P:
        estado[s] = ('en Dropi' if s in subidos else 'en archivo con foto pendiente' if s in pend and 'dummyimage' in ''.join(pend[s]['fotos'])
                     else 'en archivo listo' if s in pend else 'fuera')
    ck('estado_1129', dict(collections.Counter(estado.values())))
    ck('dropi_privados_con_foto_pendiente', sorted(s for s in subidos if s in vivo and 'dummyimage' in ''.join(vivo[s]['fotos'])))
    ck('por_archivo_pendiente', {a: {'filas': len(v), 'ya_en_dropi': sum(x in subidos for x in v)} for a, v in
                                 ((os.path.basename(f), [r['sku'] for r in filas(f)]) for f in sorted(glob.glob('salida/TANDA_*.xlsx')))})
    sinfoto = [s for s in P if (s in vivo and 'dummyimage' in ''.join(vivo[s]['fotos'])) or (s not in subidos and (s not in pend or 'dummyimage' in ''.join(pend[s]['fotos'])))]
    ck('sin_foto_real', len(sinfoto)); ck('sin_foto_real_por_marca', dict(collections.Counter(s[:3] for s in sinfoto)))
    revisadas = set()
    for f in ('catalogo/lotes/revision_fotos.json', 'catalogo/auditoria/fotos_revisadas_antes.json'):
        if os.path.exists(f): revisadas |= set(json.load(open(f, encoding='utf-8')))
    ck('en_dropi_fotos_sin_revisar_a_ojo', sorted(subidos - revisadas - set(h['dropi_privados_con_foto_pendiente'])))
    ck('invima', dict(collections.Counter(r['estado'] for r in I.values())))
    os.makedirs('catalogo/auditoria', exist_ok=True)
    json.dump(h, open('catalogo/auditoria/hallazgos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump([{**p, 'estado_invima': I.get(p['sku'], {}).get('estado'), 'archivo': vivo.get(p['sku'], {}).get('archivo'), 'descripcion': vivo.get(p['sku'], {}).get('desc'),
                'bodega': P.get(p['sku'], {}).get('nombre')} for p in D], open('catalogo/auditoria/dropi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    w = csv.writer(open('catalogo/auditoria/estado_1129.csv', 'w', encoding='utf-8-sig', newline=''), delimiter=';')
    w.writerow(['codigo', 'producto', 'laboratorio', 'estado', 'sin_foto_real', 'invima', 'archivo'])
    for s, p in P.items():
        w.writerow([s, p['nombre'], p['laboratorio'], estado[s], 'si' if s in set(sinfoto) else 'no', I[s]['estado'], (pend.get(s) or vivo.get(s) or {}).get('archivo', '')])
    for k, v in h.items():
        print(f'{k}: ' + (json.dumps(v, ensure_ascii=False)[:420] if not isinstance(v, (int,)) else str(v)) + (f'  [n={len(v)}]' if isinstance(v, (list, dict)) else ''))


if __name__ == '__main__':
    main(sys.argv[1])
