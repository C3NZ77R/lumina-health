"""Une la propuesta de vitrina y las colecciones en un CSV de importación de Shopify (no toca el original)."""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
FUENTE, SALIDA = R / 'shopify/productos_shopify.csv', R / 'shopify/productos_shopify_v2.csv'
lee = lambda p: list(csv.DictReader(open(p, encoding='utf-8', newline='')))

def unir():
    base = lee(FUENTE)
    vit = {x['Handle']: x for x in lee(R / 'salida/vitrina_2026-12-14/propuesta_vitrina.csv')}
    col = {x['Handle']: x for x in lee(R / 'salida/colecciones_2026-12-14/colecciones.csv')}
    for f in base:
        v = vit[f['Handle']]
        f['Title'] = v['titulo_nuevo'] or f['Title']
        if v['body_nuevo']: f['Body (HTML)'] = v['body_nuevo']
        nec = [c for c in col[f['Handle']]['colecciones'].split('|') if c]  # ya vienen como etiqueta nec-…
        f['Tags'] = ', '.join([t.strip() for t in f['Tags'].split(',') if t.strip() and not t.strip().startswith('nec-')] + nec)
        f['SEO Title'] = (f['Title'] + ' | Lumina Health')[:70]
        f['SEO Description'] = (f['Title'] + '. Pago contra entrega y envío gratis en toda Colombia.')[:160]
        if f['Image Src']: f['Image Alt Text'] = f['Title']
    return base

if __name__ == '__main__':
    filas = unir()
    with open(SALIDA, 'w', encoding='utf-8', newline='') as s:
        w = csv.DictWriter(s, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(filas)
    fuente = lee(FUENTE)
    assert [x['Handle'] for x in filas] == [x['Handle'] for x in fuente] and len(filas) == 1355
    assert all(a['Variant Price'] == b['Variant Price'] and a['Status'] == b['Status'] for a, b in zip(filas, fuente))  # solo cambia texto y etiquetas
    assert not any('construcci' in x['Body (HTML)'] for x in filas)
    print(len(filas), 'filas ·', sum(a['Title'] != b['Title'] for a, b in zip(filas, fuente)), 'títulos nuevos ·',
          sum('nec-' in x['Tags'] for x in filas), 'con colección')
