import csv

BASE = 'shopify/productos_shopify.csv'
COMBOS = 'shopify/combos_navidad.csv'


def leer(ruta):
    with open(ruta, encoding='utf-8', newline='') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def test_combos():
    cols_base, base = leer(BASE)
    cols, filas = leer(COMBOS)
    assert cols == cols_base
    assert len(filas) == 5
    assert len({f['Handle'] for f in filas}) == 5
    for f in filas:
        precio, tachado, costo = int(f['Variant Price']), int(f['Variant Compare At Price']), int(f['Cost per item'])
        assert f['Handle'].startswith('combo-')
        assert costo < precio < tachado
        assert f['Status'] == 'draft'
        assert f['Type'] == 'Combos' and f['Tags'] == 'combo,navidad-2026'
        assert f'{tachado - precio:,}'.replace(',', '.') in f['Body (HTML)']
