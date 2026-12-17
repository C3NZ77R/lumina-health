"""Título y descripción SEO por producto para la tienda Shopify (Zenda).

Lee (no toca) shopify/productos_shopify_v2.csv, el sitemap de productos guardado,
RETENIDOS_por_ley.txt, catalogo/invima.csv y shopify/seleccion_juan_ecommerce.csv.
Escribe en salida/seo_2026-12-16/:
  seo_productos_import.csv  Handle, Title, SEO Title, SEO Description (importar con «Overwrite»)
  seo_revision.csv          lo mismo + antes/después, largos, prioridad, duda
  retenidos_excluidos.txt
Solo arma texto con nombre, categoría y condiciones de compra: nada de beneficios.
Lo que tiene duda no entra al archivo de importación. Termina con asserts.

Uso: python3 scripts/seo_productos.py <sitemap_productos.xml>
     (bajar antes: curl -s https://tr3kn6-gr.myshopify.com/sitemap_products_1.xml -o <archivo>)
"""
import csv, json, os, re, sys, zlib
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from excel_dropi import PROHIBIDAS
from seo_keywords import PRESENTACION, plano

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'salida', 'seo_2026-12-16')
# Lista del proyecto + las del encargo de SEO (enfermedades no se listan: no se escriben beneficios).
MALAS = re.compile(r'(?<!\w)(' + '|'.join(map(re.escape, PROHIBIDAS + [
    'eliminar', 'adelgazar', 'adelgazante', 'efectivo', 'efectiva', 'ansiedad', 'depresión'])) + r')(?!\w)', re.I)

CATEGORIA = {  # Type -> cómo se nombra en la frase
    'Vitaminas y suplementos': 'Vitaminas y suplementos',
    'Polvos, fibras y alimentos': 'Polvos, fibras y alimentos naturales',
    'Jarabes y tónicos': 'Jarabes y tónicos naturales',
    'Gotas y esencias': 'Gotas y esencias florales',
    'Cuidado personal': 'Cuidado personal',
    'Cuidado capilar': 'Cuidado capilar',
    'Jabones': 'Jabones naturales',
    'Proteínas y nutrición deportiva': 'Proteínas y nutrición deportiva',
    'Tés e infusiones': 'Tés e infusiones',
}
SUFIJOS = [' | Comprar en Colombia', ' | Precio Colombia', ' | Colombia', '']
PLANTILLAS = [
    'Compra {t} en Zenda. Pago contra entrega y envío gratis a toda Colombia.',
    'Compra {t} en línea en Zenda. {c} con pago contra entrega y envío gratis a toda Colombia.',
    '{t} a un clic en Zenda: pides en línea, pagas al recibir y el envío es gratis a toda Colombia.',
    '{t} en Zenda. {c} con pago contra entrega y envío gratis a cualquier ciudad de Colombia.',
    'Pide {t} en Zenda y paga cuando te llegue. {c} con envío gratis a toda Colombia.',
    '{t}: cómpralo en línea en Zenda, tienda de productos naturales. Pago contra entrega y envío gratis en Colombia.',
    'Compra {t} en Zenda, tienda en línea de productos naturales en Colombia. Pagas contra entrega y el envío es gratis a todo el país.',
    '{t} disponible en Zenda, tienda colombiana de productos naturales y cuidado personal. Pide en línea, paga contra entrega y recibe con envío gratis.',
]


def titulo_seo(t, precio=False):
    """-> (título ≤60, duda). Quita relleno de empaque antes de cortar."""
    duda = ''
    if len(t) > 60:
        t = re.sub(r'\b(caja blíster de|frasco de|barra de|lata de) ', '', t)
        t = t.replace('cápsulas blandas', 'softgels')
    if len(t) > 60:  # solo se corta el título SEO; el nombre visible no cambia
        t = t[:61].rsplit(' ', 1)[0]
    suf = ([' | Precio y Contra Entrega'] if precio else []) + SUFIJOS
    return next(t + s for s in suf if len(t + s) <= 60), duda


COLAS = [' Contra entrega y envío gratis en Colombia.', ' Pago contra entrega y envío gratis a toda Colombia.',
         ' Pídelo en Zenda con pago contra entrega y envío gratis a toda Colombia.']
HECHOS = [(r'(?:Composici[oó]n|Ingredientes)[^:<]*:\s*(.+?)</p>', 'Composición: '), (r'Presentaci[oó]n:\s*(.+?)</p>', 'Presentación: ')]


def descripcion_hechos(t, body):
    """Descripción armada con un dato real de la ficha (composición o presentación), o ''."""
    for pat, intro in HECHOS:
        m = re.search(pat, body)
        if not m or MALAS.search(m.group(1)) or re.search(r'consult|etiqueta', m.group(1), re.I) or (intro != 'Composición: ' and len(m.group(1)) < 25):
            continue
        h = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(1))).strip().rstrip('.')
        for cola in COLAS:
            pre = t + '. ' + intro
            hueco = 155 - len(pre) - len(cola) - 1
            if hueco < 20:
                continue
            c = h
            if len(c) > hueco:
                c = c[:hueco + 1].rsplit(' ', 1)[0]
                if ', ' in c[len(c) * 6 // 10:]:
                    c = c.rsplit(', ', 1)[0]
                c = re.sub(r'(\s+(y|con|de|del|en|la|el|por|a))+$', '', c).rstrip(' ,;:(')
                if c.count('(') > c.count(')'):
                    c = c.rsplit('(', 1)[0].rstrip(' ,')
            d = pre + c + '.' + cola
            if 120 <= len(d) <= 155:
                return d
    return ''


ENCABEZADOS = [(r'(Composici[oó]n|Ingredientes)[\w ]*', 'Composición de {n}'), (r'Modo de uso[\w ]*|Posolog[ií]a', '¿Cómo se {v} {n}?'),
               (r'Advertencias|Contraindicaciones[\w ]*', 'Advertencias y contraindicaciones'), (r'Presentaci[oó]n', 'Presentación')]
SE_TOMA = {'Vitaminas y suplementos', 'Polvos, fibras y alimentos', 'Jarabes y tónicos', 'Gotas y esencias',
           'Proteínas y nutrición deportiva', 'Tés e infusiones'}


def cuerpo(body, t, tipo):
    """Mismo texto de la ficha, con subtítulos en la forma en que se busca. No agrega afirmaciones."""
    n = PRESENTACION.sub('', t)
    def cambia(m):
        for pat, h in ENCABEZADOS:
            if re.fullmatch(pat, m.group(1).strip()):
                return '<h2>%s</h2><p>%s</p>' % (h.format(n=n, v='toma' if tipo in SE_TOMA else 'usa'), m.group(2)[0].upper() + m.group(2)[1:])
        return m.group(0)
    return re.sub(r'<p>([^:<]{3,45}):\s*(.+?)</p>', cambia, body)


def descripcion_seo(handle, t, tipo):
    """-> descripción de 120 a 155 o '' si ninguna plantilla cabe."""
    ok = [p.format(t=t, c=CATEGORIA.get(tipo, 'Productos naturales')) for p in PLANTILLAS]
    ok = [d for d in ok if 120 <= len(d) <= 155]
    return ok[zlib.crc32(handle.encode()) % len(ok)] if ok else ''


def main(sitemap):
    vivos = set(re.findall(r'/products/([^<]+)</loc>', open(sitemap, encoding='utf-8').read()))
    filas = [f for f in csv.DictReader(open(os.path.join(RAIZ, 'shopify', 'productos_shopify_v2.csv'), encoding='utf-8-sig'))
             if f['Handle'] in vivos]
    retenidos = {l.split(';')[0]: l.strip() for l in
                 open(os.path.join(RAIZ, 'salida', 'publicar_2026-12-04', 'RETENIDOS_por_ley.txt'), encoding='utf-8') if ';' in l}
    invima = {f['codigo']: f for f in csv.DictReader(open(os.path.join(RAIZ, 'catalogo', 'invima.csv'), encoding='utf-8-sig'), delimiter=';')}
    kw = json.load(open(os.path.join(SALIDA, 'keywords.json'), encoding='utf-8'))
    juan = [f['handle'] for f in csv.DictReader(open(os.path.join(RAIZ, 'shopify', 'seleccion_juan_ecommerce.csv'), encoding='utf-8-sig'))]

    vistos, rev, excluidos = {}, [], []
    for f in filas:
        h, t = f['Handle'], f['Title'].strip()
        cod = h.rsplit('-', 1)[-1].upper()
        sug = kw.get(h, {})
        propias = next(iter(sug.values()), [])  # lo que Google sugiere para nombre + marca
        todas = list(dict.fromkeys(s for l in sug.values() for s in l))
        ts, duda = titulo_seo(t, any('precio' in s for s in todas))
        ds = descripcion_hechos(t, f['Body (HTML)']) or descripcion_seo(h, t, f['Type'])
        dudas = [duda] if duda else []
        if not ds: dudas.append('ninguna descripción cabe en 120-155')
        if MALAS.search(ts + ' ' + ds): dudas.append('el nombre trae palabra prohibida: ' + MALAS.search(ts + ' ' + ds).group(1))
        if t.lower() in vistos: dudas.append('mismo nombre que ' + vistos[t.lower()] + ': ¿producto duplicado?')
        vistos.setdefault(t.lower(), h)
        inv = invima.get(cod, {})
        if inv.get('estado') == 'sin': dudas.append('INVIMA en estado «sin»')
        if inv.get('tipo') == 'medicamento': dudas.append('tipo medicamento')
        ret = cod in retenidos
        if ret: excluidos.append(retenidos[cod] + ';' + h)
        rev.append({'Handle': h, 'codigo': cod, 'marca': f['Vendor'], 'Title': t,
                    'seo_title_antes': f['SEO Title'], 'SEO Title': ts, 'largo_titulo': len(ts),
                    'seo_desc_antes': f['SEO Description'], 'SEO Description': ds, 'largo_desc': len(ds),
                    'Body (HTML)': cuerpo(f['Body (HTML)'], t, f['Type']),
                    # shortcut: demanda = cuántas sugerencias da Google, no volumen real; cambiar al tener datos de Search Console
                    'demanda': 2 * len(propias) + len(todas), 'busquedas': ' | '.join(todas[:8]),
                    'invima': inv.get('estado', ''), 'tipo': inv.get('tipo', ''),
                    'prioridad': 1 if h in juan else '', 'retenido': 'si' if ret else '',
                    'importar': '' if (ret or dudas) else 'si', 'duda': '; '.join(dudas)})

    imp = [r for r in rev if r['importar']]
    os.makedirs(SALIDA, exist_ok=True)
    for nombre, datos, cols in (('seo_revision.csv', rev, list(rev[0])),
                                ('seo_productos_import.csv', imp, ['Handle', 'Title', 'Body (HTML)', 'SEO Title', 'SEO Description'])):
        with open(os.path.join(SALIDA, nombre), 'w', newline='', encoding='utf-8') as s:
            w = csv.DictWriter(s, cols, extrasaction='ignore'); w.writeheader(); w.writerows(datos)
    open(os.path.join(SALIDA, 'retenidos_excluidos.txt'), 'w', encoding='utf-8').write('\n'.join(excluidos) + '\n')

    top = sorted(imp, key=lambda r: -r['demanda'])[:50]
    open(os.path.join(SALIDA, 'prioridad_indexar.txt'), 'w', encoding='utf-8').write(
        ''.join('https://tr3kn6-gr.myshopify.com/products/%s\t%s\t%s\n' % (r['Handle'], r['demanda'], r['busquedas']) for r in top))

    # --- comprobación obligatoria
    sin_etq = lambda x: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x)).strip().lower()
    assert all(len(sin_etq(r['Body (HTML)'])) >= len(sin_etq(f['Body (HTML)'])) - 60 for r, f in zip(rev, filas)), 'el cuerpo perdió texto'
    assert len({r['SEO Title'] for r in imp}) == len(imp), 'título SEO repetido'
    assert len({r['SEO Description'] for r in imp}) == len(imp), 'descripción SEO repetida'
    assert all(len(r['SEO Title']) <= 60 for r in imp), 'título > 60'
    assert all(120 <= len(r['SEO Description']) <= 155 for r in imp), 'descripción fuera de 120-155'
    assert not any(MALAS.search(r['SEO Title'] + ' ' + r['SEO Description']) for r in imp), 'palabra prohibida'
    assert not any(r['codigo'] in retenidos for r in imp), 'retenido en la importación'
    assert all(r['Handle'] in vivos for r in imp) and len(rev) == len(vivos), 'handle fuera del catálogo'

    # --- cifras para el informe
    antes_t = Counter(f['SEO Title'] for f in filas); antes_d = Counter(f['SEO Description'] for f in filas)
    print('publicados:', len(rev), '| listos para importar:', len(imp), '| retenidos:', len(excluidos),
          '| con duda (no retenidos):', sum(1 for r in rev if r['duda'] and not r['retenido']))
    print('ANTES: con título SEO', sum(1 for f in filas if f['SEO Title']), '| termina en «Lumina Health»',
          sum(1 for f in filas if f['SEO Title'].endswith('| Lumina Health')), '| título SEO cortado/sin marca',
          sum(1 for f in filas if not f['SEO Title'].endswith('| Lumina Health')), '| títulos SEO repetidos',
          sum(v for v in antes_t.values() if v > 1), '| descripciones repetidas', sum(v for v in antes_d.values() if v > 1),
          '| descripción < 120:', sum(1 for f in filas if len(f['SEO Description']) < 120),
          '| nombre > 60:', sum(1 for f in filas if len(f['Title']) > 60))
    print('DESPUÉS: sufijos', Counter(r['SEO Title'].rpartition(' | ')[2] if ' | ' in r['SEO Title'] else '(sin sufijo)' for r in imp))
    print('dudas:', Counter(d.split(':')[0] for r in rev for d in r['duda'].split('; ') if d))
    print('prioridad Juan:', len(juan), 'en lista |', sum(1 for r in rev if r['prioridad']), 'publicados |',
          sum(1 for r in imp if r['prioridad']), 'importables')
    print('asserts OK')


if __name__ == '__main__':
    main(sys.argv[1])
