#!/usr/bin/env python3
"""Precios públicos de la competencia por marca (tiendas naturistas, droguerías VTEX, Falabella) y cruce con nuestros productos.
Solo lee páginas públicas de catálogo, una petición cada 0,8 s por tienda (catalogos.get).
Uso: python3 scripts/mercado.py bajar    -> catalogo/auditoria/mercado_ofertas.json
     python3 scripts/mercado.py cruzar   -> catalogo/auditoria/mercado.json  {codigo: {min, mediana, n, ofertas[]}}
No cubre Mercado Libre, Farmatodo ni Cruz Verde: bloquean las consultas sin navegador (van por agente de navegador)."""
import json, re, statistics, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from catalogos import get, paginas, marcas_en, MARCAS, VTEX, FALABELLA, SHOPIFY, WOO, FUENTES, RAIZ, cantidades, compatibles, norm, puntaje, leer

OFERTAS = RAIZ / 'catalogo' / 'auditoria' / 'mercado_ofertas.json'
MERCADO = RAIZ / 'catalogo' / 'auditoria' / 'mercado.json'
DESCARTES = RAIZ / 'catalogo' / 'auditoria' / 'mercado_descartes.json'  # {codigo: [url, ...]}: cruces falsos revisados a mano
UMBRAL = 0.6  # más estricto que el cruce de fotos (0,5): un producto mal emparejado da un precio falso


def tiendas():
    t = {}
    for f in ('tiendas.json', 'tiendas2.json', 'tiendas3.json'):
        for x in json.loads((FUENTES / f).read_text()):
            if x['tipo'] in ('woo', 'shopify', 'vtex'): t[x['url_base'].replace('//www.', '//')] = (x['url_base'], x['tipo'], x.get('marca', ''))
    for lab, u in SHOPIFY.items(): t.setdefault(u.replace('//www.', '//'), (u, 'shopify', lab))
    for lab, u in WOO.items(): t.setdefault(u.replace('//www.', '//'), (u, 'woo', lab))
    for u in VTEX: t.setdefault(u.replace('//www.', '//'), (u, 'vtex', ''))
    return list(t.values()) + [('https://www.falabella.com.co', 'falabella', '')]


def woo_precio(x):
    p = x.get('prices') or {}
    return int(p.get('price') or 0) / 10 ** int(p.get('currency_minor_unit') or 0)


def ofertas(base, tipo, marca):
    """-> (lab, titulo, precio, url) de una tienda."""
    if tipo == 'shopify':
        for x in paginas(base + '/products.json?limit=250&page={}', lambda d: d['products'], 250):
            lab = marca or (marcas_en(' '.join([x.get('vendor', ''), x['title'], str(x.get('tags', ''))])) or [''])[0]
            for v in x['variants'][:6]:
                if lab and v.get('available', True):
                    yield lab, x['title'] + ('' if v['title'] == 'Default Title' else ' ' + v['title']), float(v['price']), f"{base}/products/{x['handle']}"
    elif tipo == 'woo':
        for lab, (q, _) in ({marca: MARCAS[marca]} if marca else MARCAS).items():
            url = base + '/wp-json/wc/store/v1/products?per_page=100&page={}' + ('' if marca else '&search=' + urllib.parse.quote(q))
            for x in paginas(url, lambda d: d, 100):
                sellos = [x.get('name', ''), x.get('permalink', '')] + [c.get('name', '') for k in ('categories', 'tags', 'brands') for c in x.get(k) or []]
                if (marca or lab in marcas_en(' | '.join(sellos))) and x.get('is_in_stock', True):
                    yield lab, x['name'], woo_precio(x), x.get('permalink', base)
    elif tipo == 'vtex':
        for lab, (q, _) in MARCAS.items():
            for k in range(0, 500, 50):
                lote = get(f'{base}/api/catalog_system/pub/products/search?ft={urllib.parse.quote(q)}&_from={k}&_to={k + 49}')
                for x in lote:
                    of = x['items'][0]['sellers'][0]['commertialOffer']
                    if lab in marcas_en(x.get('brand', '') + ' ' + x['productName']) and of.get('AvailableQuantity', 1):
                        yield lab, x['productName'], float(of['Price']), x.get('link', base)
                if len(lote) < 50: break
    elif tipo == 'falabella':
        datos = lambda u: json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', get(u, True), re.S).group(1))['props']['pageProps']
        for lab, m in FALABELLA.items():
            for pagina in range(1, 13):
                p = datos(f'https://www.falabella.com.co/falabella-co/brand/{urllib.parse.quote(m)}?page={pagina}')
                for x in p.get('results') or []:
                    if lab in marcas_en(x.get('brand', '')):
                        yield lab, x['displayName'], min(float(v.replace('.', '').replace(',', '.')) for pr in x['prices'] for v in pr['price']), x['url']
                if pagina * 48 >= int((p.get('pagination') or {}).get('count', 0)): break


def bajar():
    def una(t):
        out = []
        try:
            for lab, titulo, precio, url in ofertas(*t):
                if precio >= 1000: out.append({'lab': lab, 'titulo': titulo, 'precio': round(precio), 'url': url, 'tienda': urllib.parse.urlparse(t[0]).netloc.replace('www.', '')})
        except Exception as e:
            print('  corte en', t[0], repr(e)[:90], flush=True)
        print(len(out), t[0], flush=True)
        return out
    with ThreadPoolExecutor(12) as ex:  # una hebra por tienda: cada tienda sigue recibiendo 1 petición cada 0,8 s
        todo = [o for lote in ex.map(una, tiendas()) for o in lote]
    OFERTAS.write_text(json.dumps(todo, ensure_ascii=False), encoding='utf-8')
    print(len(todo), 'ofertas de', len({o['tienda'] for o in todo}), 'tiendas')


def emparejar(nombre, lab, cat, fuera=()):
    """Ofertas de la misma marca, misma presentación y nombre parecido; una por tienda (la más barata)."""
    a, q = norm(nombre), cantidades(nombre)
    por = {}
    for r in cat:
        if r['lab'] != lab or r['url'] in fuera or not compatibles(q, r['_q']) or (q and not r['_q']): continue
        if q and not (set(q) & set(r['_q']) - {'mg', 'mcg'}): continue  # 360 ml contra 800 g: es otro producto
        s = puntaje(a, r['_n'])
        if s >= UMBRAL and (r['tienda'] not in por or r['precio'] < por[r['tienda']]['precio']):
            por[r['tienda']] = {'tienda': r['tienda'], 'precio': r['precio'], 'titulo': r['titulo'], 'url': r['url'], 'puntaje': round(s, 2)}
    return sorted(por.values(), key=lambda o: o['precio'])


def cruzar():
    cat = json.loads(OFERTAS.read_text(encoding='utf-8'))
    for r in cat: r['_n'], r['_q'] = norm(r['titulo']), cantidades(r['titulo'])
    out, fuera = {}, json.loads(DESCARTES.read_text(encoding='utf-8')) if DESCARTES.exists() else {}
    for p in leer(RAIZ / 'catalogo' / 'productos.csv'):
        of = emparejar(p['nombre'], p['codigo'][:3], cat, fuera.get(p['codigo'], ()))
        if len(of) >= 3:  # un precio 60% bajo la mediana suele ser otra presentación o una muestra
            med = statistics.median(o['precio'] for o in of)
            of = [o for o in of if o['precio'] >= 0.4 * med]
        if of:
            out[p['codigo']] = {'min': of[0]['precio'], 'mediana': round(statistics.median(o['precio'] for o in of)), 'promedio': round(statistics.mean(o['precio'] for o in of)), 'n': len(of), 'ofertas': of[:6]}
    MERCADO.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(out), 'productos con precio de mercado ·', sum(v['n'] >= 2 for v in out.values()), 'con 2 tiendas o más')


_c = [{'lab': 'HTY', 'titulo': 'Biotina Healthy America 120 Softgels', 'precio': 50000, 'url': 'https://a/biotina', 'tienda': 'a'},
      {'lab': 'HTY', 'titulo': 'Biotina Healthy America x 60 softgels', 'precio': 30000, 'url': '', 'tienda': 'b'}]
for _r in _c: _r['_n'], _r['_q'] = norm(_r['titulo']), cantidades(_r['titulo'])
assert [o['precio'] for o in emparejar('BIOTINA X120 SOF H.A', 'HTY', _c)] == [50000]  # la de 60 no cuenta
assert emparejar('BIOTINA X120 SOF H.A', 'HTY', _c, ['https://a/biotina']) == []  # descartada a mano en mercado_descartes.json
_c[1]['titulo'] = 'Biotina Healthy America polvo 800 g'; _c[1]['_n'], _c[1]['_q'] = norm(_c[1]['titulo']), cantidades(_c[1]['titulo'])
assert len(emparejar('BIOTINA X360ML H.A', 'HTY', _c)) == 0
assert woo_precio({'prices': {'price': '2590000', 'currency_minor_unit': 2}}) == 25900

if __name__ == '__main__':
    {'bajar': bajar, 'cruzar': cruzar}.get(sys.argv[1] if sys.argv[1:] else '', lambda: sys.exit(__doc__))()
