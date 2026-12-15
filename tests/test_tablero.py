"""Las cifras del tablero cuadran con conteos hechos aparte sobre los mismos CSV."""
import csv, datetime, re, statistics, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'scripts'))
import tablero

HOY = '2026-12-14'
csv.field_size_limit(10 ** 9)


def shopify():
    with open(RAIZ / 'shopify' / 'productos_shopify.csv', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def invima():
    with open(RAIZ / 'catalogo' / 'invima.csv', encoding='utf-8-sig', newline='') as f:
        return {x['codigo']: x for x in csv.DictReader(f, delimiter=';')}


R = tablero.resumen(tablero.cargar(HOY))
FILAS = shopify()


def test_total():
    assert R['total'] == len(FILAS) == 1355
    assert R['activos'] == sum(x['Status'] == 'active' for x in FILAS)
    assert R['activos'] + R['borradores'] == 1355


def test_con_foto():
    con = sum(bool(x['Image Src'].strip()) for x in FILAS)
    assert R['con_foto'] == con == 1350
    assert sum(R['foto'].values()) == 1355
    assert R['foto']['real'] + R['foto']['gris'] == con
    assert R['foto']['sin'] == 1355 - con


def test_fichas():
    construccion = sum('Ficha en construcción' in x['Body (HTML)'] for x in FILAS)
    vacias = sum(not x['Body (HTML)'].strip() for x in FILAS)
    assert R['ficha']['construccion'] == construccion == 610
    assert R['ficha']['vacia'] == vacias
    assert R['ficha']['completa'] == 1355 - construccion - vacias


def test_invima():
    maestro = invima()
    vigente = vencido = sin_dato = 0
    for x in FILAS:
        f = maestro.get(x['Variant SKU'].strip())
        if f is None or f['estado'] == 'sin_verificar': sin_dato += 1
        elif f['vence'] and f['vence'] < HOY: vencido += 1
        elif f['estado'] == 'con': vigente += 1
    assert R['invima']['vigente'] == vigente
    assert R['invima']['vencido'] == vencido
    assert R['invima']['sin_dato'] == sin_dato
    assert sum(R['invima'].values()) == 1355
    assert len(R['sin_codigo']) == sum(x['Variant SKU'].strip() not in maestro for x in FILAS)


def test_margen():
    margenes = [int(x['Variant Price']) - int(x['Cost per item']) for x in FILAS]
    assert R['margen_mediano'] == statistics.median(margenes)
    assert R['margen_bajo'] == sum(m < 3000 for m in margenes)
    assert R['margen_sin_dato'] == 0


def test_listos_y_causas():
    assert R['listos'] == R['n_faltas'][0]
    assert sum(R['n_faltas'].values()) == 1355
    assert len(R['casi']) == R['n_faltas'][1] == sum(R['casi_por_causa'].values())
    assert R['fallan']['ficha'] == 1355 - R['ficha']['completa']
    assert R['fallan']['foto'] == 1355 - R['foto']['real']
    assert R['fallan']['invima'] == 1355 - R['invima']['vigente']
    assert all(len(p['falta']) == 1 for p in R['casi'])


def test_tablas_suman_el_total():
    for grupos in (R['laboratorios'], R['tipos']):
        assert sum(g['n'] for _, g in grupos) == 1355
        assert sum(g['listos'] for _, g in grupos) == R['listos']


def test_juan():
    with open(RAIZ / 'shopify' / 'seleccion_juan_ecommerce.csv', encoding='utf-8-sig', newline='') as f:
        juan = list(csv.DictReader(f))
    assert len(R['juan']) == len(juan) == 32
    precios = {x['handle']: int(x['precio']) for x in juan}
    ids = {x['handle']: x['dropi_id'] for x in juan}
    for p in R['juan']:
        assert p['precio'] == precios[p['handle']]
        assert p['dropi'] == ids[p['handle']]


def test_html_autocontenido():
    pagina = tablero.pagina(R, datetime.datetime(2026, 12, 14, 9, 30))
    assert not re.search(r'https?:', pagina)
    assert not re.search(r'(?i)<link|<script[^>]+src=|@import|url\(|<img', pagina)
    assert '1.355' in pagina and '14/12/2026' in pagina and '09:30' in pagina
    assert pagina.count('<tr>') > 32 + 50


def test_main_escribe_el_archivo(tmp_path, monkeypatch):
    monkeypatch.setattr(tablero, 'SALIDA', tmp_path / 'tablero' / 'index.html')
    tablero.main()
    assert (tmp_path / 'tablero' / 'index.html').read_text(encoding='utf-8').startswith('<!DOCTYPE html>')
