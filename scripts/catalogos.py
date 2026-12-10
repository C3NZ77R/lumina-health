#!/usr/bin/env python3
"""Baja en bloque los catálogos de marcas y droguerías y propone candidatos por código de bodega.
  python3 scripts/catalogos.py bajar [lista.json] [--prefijos LIS,HRB]  -> catalogo/fuentes/catalogos.json (suma a lo ya bajado; con lista, solo esas tiendas)
  python3 scripts/catalogos.py cruzar [tamaño] [min_fotos]  -> catalogo/lotes/lote_NN.json (sin ficha o incompletas; salta lo ya evaluado)
"""
import csv, html, json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from invima import norm, puntaje, leer, FORMATOS, FUENTES, MAESTRO, RAIZ

SALIDA = FUENTES / 'catalogos.json'
TIENDAS = FUENTES / 'tiendas.json'     # [{"url_base", "tipo": "shopify|woo|vtex", "marca": prefijo si la tienda es de una sola}]
FALABELLA = {'HTY': 'HEALTHY AMERICA', 'SIS': 'NATURAL SYSTEM', 'JQN': 'JAQUIN DE FRANCIA', 'NMD': 'NATURAL MEDY', 'BOT': 'BOTANITAS',
             'NLB': 'NT LABS', 'FUN': 'FUNAT', 'MRL': 'MINERALIN', 'BIO': 'BIOPRONAT', '3QS': '3Q', 'FRE': 'NATURAL FRESHLY', 'FIT': 'FITOCOL', 'NTF': 'NATURFAR',
             'LIS': 'LISSIA', 'HRB': 'HERBEATS', 'LED': 'LEDMAR', 'EDV': 'EDERVIT', 'PRO': 'BI PRO'}
AGENTE = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
LOTES = RAIZ / 'catalogo' / 'lotes'
SHOPIFY = {'HTY': 'https://healthy-america.com.co', 'BOT': 'https://botanitas.com'}
WOO = {'SIS': 'https://tienda.sistemanatural.com', 'NMD': 'https://naturalmedy.com', 'MRL': 'https://tu.mineralin.com.co'}
VTEX = ['https://www.locatelcolombia.com', 'https://www.carulla.com', 'https://www.larebajavirtual.com', 'https://www.drogueriascafam.com.co']
# prefijo -> (búsqueda en droguerías, formas aceptadas de la marca)
MARCAS = {'HTY': ('healthy america', ['healthyamerica']), 'SIS': ('natural systems', ['naturalsystem', 'sistemanatural', 'millenium', 'milenium']),
          'JQN': ('jaquin', ['jaquin']), 'NMD': ('natural medy', ['naturalmedy']), 'BOT': ('botanitas', ['botanit']),
          'NLB': ('nt labs', ['ntlabs']), 'FUN': ('funat', ['funat']), 'MRL': ('mineralin', ['mineralin', 'mineralim']),
          'BIO': ('biopronat', ['biopronat']), '3QS': ('3q', ['3q']), 'FRE': ('freshly', ['freshly', 'fresly']),
          'FIT': ('fitocol', ['fitocol']), 'NTF': ('naturfar', ['naturfar']),
          'LIS': ('lissia', ['lissia']), 'HRB': ('herbeats', ['herbeat', 'herbeas']), 'LED': ('ledmar', ['ledmar', 'arawak', 'sundark']),
          'EDV': ('edervit', ['edervit']), 'PRO': ('bi pro', ['bipro', 'megaplex', 'nitrotech', '1up'])}


def get(url, crudo=False):
    req = urllib.request.Request(url, headers={'User-Agent': AGENTE, 'Accept': 'text/html' if crudo else 'application/json', 'Accept-Language': 'es-CO'})
    for intento in (1, 2, 3):
        time.sleep(0.8)  # las ráfagas ya causaron un bloqueo a la conexión del usuario
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode('utf-8', 'ignore') if crudo else json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or intento == 3: raise
            time.sleep(30 * intento)


def falabella(lab):
    """Página de marca -> ficha de cada producto (todas las fotos, descripción y especificaciones)."""
    datos = lambda u: json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', get(u, True), re.S).group(1))['props']['pageProps']
    base = 'https://www.falabella.com.co/falabella-co/brand/' + urllib.parse.quote(FALABELLA[lab])
    for pagina in range(1, 13):
        p = datos(f'{base}?page={pagina}')
        for x in p.get('results') or []:
            if lab not in marcas_en(x.get('brand', '')): continue
            try:
                d = datos(urllib.parse.quote(x['url'], safe=':/?&=%+'))['productData']
            except Exception:
                continue
            fotos = [m['url'] for v in d.get('variants', []) if str(v.get('id')) == str(x.get('skuId')) or len(d['variants']) == 1
                     for m in v.get('medias', []) if m.get('mediaType') == 'image']
            fotos = [re.sub(r'media\.falabella\.com(\.co)?', 'media.falabella.com', re.sub(r'/(public|w=[^/]*)$', '', u)) + '/w=1500' for u in fotos]
            specs = '<br>'.join(f"{s['name']}: {s['value']}" for s in (d.get('attributes') or {}).get('specifications', []))
            yield rec(lab, x['displayName'], x['url'], fotos, html.unescape(d.get('description') or '') + '<br>' + specs)
        if pagina * 48 >= int((p.get('pagination') or {}).get('count', 0)): return


def texto(s):
    s = re.sub(r'(?i)<(br|/p|/li|/h\d|/tr|/div)[^>]*>', '\n', s or '')
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    return re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t\xa0]+', ' ', s)).strip()


IA = re.compile(r'(?i)chat-?gpt|gemini[-_]?generated|dall-?e|midjourney')  # fotos inventadas: no muestran el producto real


def rec(lab, titulo, url, imagenes, desc):
    imgs = list(dict.fromkeys(i.split('?')[0] for i in imagenes if i and not IA.search(i)))  # sin ?v=: Dropi exige que termine en extensión
    return {'lab': lab, 'titulo': html.unescape(titulo), 'url': url, 'imagenes': imgs, 'texto': texto(desc)}


def paginas(url, saco, tam):
    for p in range(1, 21):
        lote = saco(get(url.format(p)))
        yield from lote
        if len(lote) < tam: return


def marcas_en(texto):
    """Prefijos de las marcas nombradas en el texto."""
    t = re.sub(r'[^a-z0-9 ]', '', texto.lower())
    junto = t.replace(' ', '')
    return [l for l, (_, formas) in MARCAS.items() if any((re.search(rf'\b{f}\b', t) if len(f) < 4 else f in junto) for f in formas)]


assert marcas_en('Ok Sure 3Q 1000 gr') == ['3QS'] and marcas_en('Jarabe NT Labs') == ['NLB'] and marcas_en('Omega 3 x3qt') == []


def multimarca(tipo, base):
    """Una tienda que vende varias marcas: cada publicación se asigna a la marca que nombra."""
    if tipo == 'shopify':
        for x in paginas(base + '/products.json?limit=250&page={}', lambda d: d['products'], 250):
            for l in marcas_en(' '.join([x.get('vendor', ''), x['title'], str(x.get('tags', '')), x.get('product_type', '')]))[:1]:
                yield rec(l, x['title'], f"{base}/products/{x['handle']}", [i['src'] for i in x['images']], x.get('body_html'))
        return
    for lab, (q, _) in MARCAS.items():
        for x in paginas(base + '/wp-json/wc/store/v1/products?per_page=100&search=' + urllib.parse.quote(q) + '&page={}', lambda d: d, 100):
            sellos = [x.get('name', ''), x.get('permalink', ''), x.get('sku', '')]
            sellos += [c.get('name', '') for k in ('categories', 'tags', 'brands') for c in x.get(k) or []]
            sellos += [t.get('name', '') for a in x.get('attributes') or [] for t in a.get('terms') or []]
            if lab in marcas_en(' | '.join(sellos)):
                yield rec(lab, x['name'], x.get('permalink', base), [i['src'] for i in x['images']],
                          (x.get('short_description') or '') + '<br>' + (x.get('description') or ''))


def html_tienda(base, listas, patron):
    """Tiendas sin API: sitemap o páginas de lista -> ficha de cada producto (JSON-LD, og:image y galería)."""
    enlaces = []
    for lista in listas:
        pagina = get(lista, True)
        if '<sitemapindex' in pagina:
            pagina = ' '.join(get(html.unescape(u), True) for u in re.findall(r'<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>', pagina) if 'image' not in u)
        urls = re.findall(r'<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>', pagina) or [urllib.parse.urljoin(base, u) for u in re.findall(r'href="([^"#?]+)', pagina)]
        enlaces += [html.unescape(u) for u in urls if re.search(patron, u) and marcas_en(u.rsplit('/', 1)[-1].replace('-', ' ')) and '/mx/' not in u]
    fallos = 0
    for u in list(dict.fromkeys(enlaces))[:450]:
        try:
            p = get(urllib.parse.quote(u, safe=':/?&=%+'), True)
        except Exception:
            fallos += 1
            if fallos > 15: return  # la tienda nos está cortando: no insistir
            continue
        fotos, nombre, desc = [], '', ''
        for bloque in re.findall(r'(?s)<script[^>]*application/ld\+json[^>]*>(.*?)</script>', p):
            try: d = json.loads(bloque.strip())
            except ValueError: continue
            for x in (d if isinstance(d, list) else d.get('@graph', [d])):
                if isinstance(x, dict) and x.get('@type') == 'Product':
                    im = x.get('image') or []
                    fotos += [i.get('url', '') if isinstance(i, dict) else i for i in (im if isinstance(im, list) else [im])]
                    nombre, desc = x.get('name', nombre), x.get('description', desc)
        fotos += re.findall(r'(?:data-image-large-src|data-zoom-url|data-zoom-image)="([^"]+)"', p)
        fotos += re.findall(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', p)
        titulo = nombre or html.unescape((re.findall(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', p) or [''])[0])
        lab = marcas_en(f'{titulo} {u.rsplit("/", 1)[-1].replace("-", " ")}')[:1]
        if lab and titulo and fotos:
            yield rec(lab[0], titulo, u, [urllib.parse.urljoin(base, html.unescape(f)) for f in fotos], desc)


def bajar_fuente(f):
    tipo, lab, base = f
    try:
        if tipo == 'falabella': return list(falabella(lab))
        if tipo == 'html': return list(html_tienda(base, *lab))
        if lab is None: return list(multimarca(tipo, base))
        if tipo == 'shopify':
            return [rec(lab, x['title'], f"{base}/products/{x['handle']}", [i['src'] for i in x['images']], x.get('body_html'))
                    for x in paginas(base + '/products.json?limit=250&page={}', lambda d: d['products'], 250)]
        if tipo == 'woo':
            return [rec(lab, x['name'], x.get('permalink', base), [i['src'] for i in x['images']],
                        (x.get('short_description') or '') + '<br>' + (x.get('description') or ''))
                    for x in paginas(base + '/wp-json/wc/store/v1/products?per_page=100&page={}', lambda d: d, 100)]
        out, q = [], urllib.parse.quote(MARCAS[lab][0])
        for desde in range(0, 1000, 50):
            d = get(f'{base}/api/catalog_system/pub/products/search?ft={q}&_from={desde}&_to={desde + 49}')
            for x in d:
                marca = re.sub(r'[^a-z0-9]', '', (x.get('brand', '') + x.get('productName', '')).lower())
                if any(m in marca for m in MARCAS[lab][1]):
                    out.append(rec(lab, x['productName'], x.get('link', base), [i['imageUrl'] for i in x['items'][0].get('images', [])], x.get('description')))
            if len(d) < 50: break
        return out
    except Exception as e:  # una tienda caída no tumba las demás; se informa
        print(f'  {tipo} {lab} {base}: {type(e).__name__} {str(e)[:70]}', file=sys.stderr)
        return []


def bajar(lista=None, prefijos=None):
    labs = [l for l in MARCAS if prefijos is None or l in prefijos]  # con prefijos solo VTEX y Falabella de esas marcas
    fuentes = [] if prefijos is not None else [('shopify', l, b) for l, b in SHOPIFY.items()] + [('woo', l, b) for l, b in WOO.items()]
    fuentes += [('vtex', l, b) for l in labs for b in VTEX]
    if lista: fuentes = []
    origen = Path(lista) if lista else TIENDAS
    for t in json.loads(origen.read_text(encoding='utf-8')) if origen.exists() and (prefijos is None or lista) else []:
        base = t['url_base'].rstrip('/')
        if t['tipo'] == 'html': fuentes.append(('html', (t['listas'], t['patron']), base))
        else: fuentes += [('vtex', l, base) for l in MARCAS] if t['tipo'] == 'vtex' else [(t['tipo'], t.get('marca'), base)]
    if not lista: fuentes += [('falabella', l, 'https://www.falabella.com.co') for l in FALABELLA if l in labs]
    with ThreadPoolExecutor(4) as ex:
        todo = [r for lote in ex.map(bajar_fuente, fuentes) for r in lote]
    previos = [r for f in sorted(FUENTES.glob('catalogos*.json')) for r in json.loads(f.read_text(encoding='utf-8'))]  # una tienda que hoy falla no borra lo ya bajado
    todo = list({(r['lab'], r['url'], r['titulo']): r | {'imagenes': [i for i in r['imagenes'] if not IA.search(i)]} for r in previos + todo}.values())
    FUENTES.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(todo, ensure_ascii=False), encoding='utf-8')
    for lab in MARCAS:
        l = [r for r in todo if r['lab'] == lab]
        print(f'{lab}: {len(l)} publicaciones, {sum(len(r["imagenes"]) >= 3 for r in l)} con 3+ fotos')


UNIDADES = {'n': r'(?:SOFTGELS?|SOFT|SOF|CAPSULAS?|CAPS?|CAPLETS|TABLETAS?|TABS?|GOMAS|GUMMIES|SOBRES?|SACHETS?|SACH|AMPOLLAS?|AMP)',
            'ml': r'(?:ML|CC)', 'g': r'(?:GRS?|G|GRAMOS)', 'mg': r'(?:MG)', 'mcg': r'(?:MCG|UG)', 'ui': r'(?:UI|IU)'}


def cantidades(s):
    """{'n': {60}, 'mg': {400}, ...} a partir de un nombre como 'MAGNESIUM 400MG X60 SOF'."""
    s = s.upper().replace('Á', 'A').replace('.', '')
    out = {}
    for k, u in UNIDADES.items():
        v = {int(n) for n in re.findall(rf'(\d+)\s*{u}(?![A-Z])', s)}
        if v: out[k] = v
    resto = {int(n) for n in re.findall(rf'(?:\bX|\*)\s*(\d+)(?!\s*(?:\d|ML|CC|G|MG|MCG))', s)}  # 'X60' suelto
    if resto: out['n'] = out.get('n', set()) | resto
    return out


def compatibles(a, b):
    """Falso si ambos nombres dan una cantidad de la misma unidad y no coinciden."""
    return all(a[k] & b[k] for k in a.keys() & b.keys())


assert cantidades('MAGNESIUM 400MG X60 SOF') == {'n': {60}, 'mg': {400}}
assert cantidades('ACEITE ALMENDRAS Fco x 240ml') == {'ml': {240}}
assert compatibles(cantidades('BIOTINA X120 SOF'), cantidades('Biotina 120 Softgels'))
assert not compatibles(cantidades('BIOTINA X120 SOF'), cantidades('Biotina x 60 cápsulas'))
assert not compatibles(cantidades('VITCER X800GR'), cantidades('Vit-Cer x700 Gr'))


def registros_en(s):
    s = re.sub(r'\s*-\s*', '-', s.upper())
    return list(dict.fromkeys(m.group(0) for p in FORMATOS for m in p.finditer(s)))


_fotos = {}


def distintas(urls):
    """Cuántas fotos distintas y de 600 px o más hay entre esos enlaces."""
    from aplicar_lotes import bajar as bajar_foto, huella
    def una(u):
        if u not in _fotos:
            _, _, im = bajar_foto(u)
            _fotos[u] = huella(im) if im is not None and min(im.size) >= 600 else None
        return _fotos[u]
    vistas = []
    with ThreadPoolExecutor(3) as ex:
        for h in ex.map(una, urls[:14]):
            if h is not None and all(bin(h ^ v).count('1') > 10 for v in vistas): vistas.append(h)
    return len(vistas)


def cruzar(tam=45, minimo=3, umbral=0.5, solo=None):
    cat = json.loads(SALIDA.read_text(encoding='utf-8'))
    oficial = {}
    for ruta in FUENTES.glob('invima_rs_nso_*.csv'):
        for r in leer(ruta): oficial[r['registro']] = r
    for r in cat: r['_n'], r['_q'] = norm(r['titulo']), cantidades(r['titulo'])
    inv = {f['codigo']: f for f in leer(MAESTRO)}
    fichas = {p.stem: json.loads(p.read_text(encoding='utf-8') or '{}') for p in (RAIZ / 'catalogo' / 'fichas').glob('*.json')}
    hechos = {c for c, f in fichas.items() if f.get('estado') != 'sin_imagenes'}
    vistos = {}  # lo que un agente ya evaluó: sin candidatos nuevos no vale repetirlo
    for ruta in LOTES.glob('ronda*/lote_*.json'):
        for i in json.loads(ruta.read_text(encoding='utf-8')):
            vistos.setdefault(i['codigo'], set()).update(k['url'] for k in i['candidatos'])
    def uno(p):
        c = p['codigo']
        if (solo is not None and c not in solo) or c in hechos or c == 'NLB040' or inv[c]['estado'] == 'sin' or p['precio_bodega'] == '0': return None
        a, q = norm(p['nombre']), cantidades(p['nombre'])
        cands = sorted(((puntaje(a, r['_n']), r) for r in cat if r['lab'] == c[:3] and r['imagenes'] and compatibles(q, r['_q'])),
                       key=lambda x: (-x[0], -len(set(q) & set(x[1]['_q'])), -len(x[1]['imagenes'])))
        cands = [x for x in cands if x[0] >= umbral][:6]
        if not cands or sum(len(r['imagenes']) for _, r in cands) + len(fichas.get(c, {}).get('imagenes', [])) < minimo: return None
        if solo is None and c in vistos and {r['url'] for _, r in cands} <= vistos[c]: return None
        out = []
        previas = len(fichas.get(c, {}).get('imagenes', []))
        if minimo > 1 and distintas([u for _, r in cands for u in r['imagenes']]) + previas < minimo: return None  # con 1 basta que haya enlace  # sin fotos suficientes no vale gastar un agente
        largos = sorted(range(len(cands)), key=lambda i: -len(cands[i][1]['texto']))[:2]
        for i, (s, r) in enumerate(cands):
            regs = [{'registro': g, 'oficial': {k: oficial[g][k] for k in ('producto', 'titular', 'estado_invima', 'vence', 'presentacion', 'expediente')} if g in oficial else None}
                    for g in registros_en(r['texto'])[:3]]
            out.append({'i': i, 'puntaje': s, 'titulo': r['titulo'], 'url': r['url'], 'n_imagenes': len(r['imagenes']),
                        'archivos': [u.rsplit('/', 1)[-1][:80] for u in r['imagenes'][:8]], 'texto': r['texto'][:1600 if i in largos else 250], 'registros': regs})
        return ({'codigo': c, 'bodega': p['nombre'], 'laboratorio': p['laboratorio'],
                      'invima': {k: inv[c][k] for k in ('estado', 'registro', 'tipo', 'nota')}, 'candidatos': out})
    with ThreadPoolExecutor(4) as ex:
        items = [x for x in ex.map(uno, leer(RAIZ / 'catalogo' / 'productos.csv')) if x]
    LOTES.mkdir(parents=True, exist_ok=True)
    for viejo in LOTES.glob('lote_*.json'): viejo.unlink()
    for n in range(0, len(items), tam):
        (LOTES / f'lote_{n // tam + 1:02d}.json').write_text(json.dumps(items[n:n + tam], ensure_ascii=False, indent=1), encoding='utf-8')
    from collections import Counter
    print(f'{len(items)} códigos con candidatos en {len(list(LOTES.glob("lote_*.json")))} lotes ·', dict(Counter(i['codigo'][:3] for i in items)))


if __name__ == '__main__':
    if sys.argv[1:2] == ['bajar']:
        a = sys.argv[2:]
        pre = {x for v in a[a.index('--prefijos') + 1:a.index('--prefijos') + 2] for x in v.split(',')} if '--prefijos' in a else None
        if pre is not None: a = a[:a.index('--prefijos')] + a[a.index('--prefijos') + 2:]
        bajar(a[0] if a else None, pre)
    elif sys.argv[1:2] == ['cruzar']: cruzar(*map(int, sys.argv[2:3]))
    else: sys.exit(__doc__)
