#!/usr/bin/env python3
"""Auditoría de precios y ganancia por producto, y tandas de «Actualización Masiva» que quitan el embalaje del precio.
Lee el listado de Dropi del día (registro del agente), catalogo/productos.csv (costo de bodega) y catalogo/auditoria/mercado.json.
No toca Dropi. Se puede repetir: los precios nuevos salen del costo, no del precio actual, así que no restan dos veces.
Uso: python3 scripts/auditoria_precios.py <listado.jsonl>   ->  salida/precios_<fecha>/"""
import collections, csv, datetime, html, json, math, os, shutil, subprocess, sys
import xlsxwriter
from auditoria import productos_dropi
from actualizar_dropi import COLS
from excel_dropi import xlsx, BODEGA
from precios import EMBALAJE, FLETE, LABS

MARGEN_MIN = 0.02  # el dueño acepta 2-3% con tal de quedar bajo el mercado; menos que eso es vender a pérdida
PISO_NETO = 1500   # ganancia mínima en pesos tras costo y embalaje (dueño, 03/12 noche): con 2% solo, la mediana quedaba en 600 y una devolución de cada siete la borraba
TANDAS = 3
arriba = lambda v: math.ceil(v / 100) * 100
abajo = lambda v: math.floor(v / 100) * 100


def piso(costo):
    """Precio mínimo al proveedor: cubre costo + embalaje (ahora lo asumimos) y deja el mayor entre MARGEN_MIN sobre el precio y PISO_NETO."""
    return max(arriba((costo + EMBALAJE) / (1 - MARGEN_MIN)), arriba(costo + EMBALAJE + PISO_NETO))


def sin_embalaje(costo, actual, base):
    """base = precio de lista sin embalaje. Nunca sube el precio actual ni baja del piso (salvo que el actual ya esté bajo el piso)."""
    return min(actual, max(base, piso(costo)))


def posicion(pvp, m):
    if not m: return 'sin dato'
    return 'debajo del más barato' if pvp < m['min'] else 'en el rango' if pvp <= m['mediana'] else 'encima del mercado'


def techo(m):
    """Precio al proveedor que deja al dropshipper vender 3% bajo el más barato tras flete y su margen (FLETE)."""
    return abajo(m['min'] * 0.97 - FLETE)


def precio_final(costo, sin_emb, t, d_min):
    """Baja hasta el más exigente de los topes (tiendas, otra bodega de Dropi) sin pasar del piso. -> (precio, motivo)"""
    topes = [x for x in (t, d_min) if x is not None]
    if not topes or min(topes) >= sin_emb: return sin_emb, 'solo embalaje'
    p = max(piso(costo), min(topes))
    if p >= sin_emb: return sin_emb, 'ya en el piso'
    return p, 'bajo el mercado' if p == min(topes) else 'al piso'


assert precio_final(10000, 20000, 18000, None) == (18000, 'bajo el mercado')
assert precio_final(10000, 20000, 9000, 16000) == (15300, 'al piso')
assert precio_final(10000, 20000, None, None) == (20000, 'solo embalaje') and precio_final(10000, 13500, 9000, None) == (13500, 'ya en el piso')
assert piso(10000) == 15300 and piso(200000) == 208000 and piso(200000) - 200000 - EMBALAJE >= 0.02 * piso(200000)  # barato: mandan los 1.500; caro: manda el 2%
assert sin_embalaje(10000, 16800, 13000) == 15300   # el piso de 3.000 no cubre el embalaje de 3.800: sube al mínimo
assert sin_embalaje(50000, 63800, 60000) == 60000   # caso normal: baja justo el embalaje
assert sin_embalaje(10000, 13500, 13000) == 13500   # nunca sube
assert posicion(30000, {'min': 31000, 'mediana': 35000}) == 'debajo del más barato' and posicion(40000, {'min': 31000, 'mediana': 35000}) == 'encima del mercado'

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    D = productos_dropi(sys.argv[1])
    P = {r['codigo']: r for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
    M = json.load(open('catalogo/auditoria/mercado.json', encoding='utf-8'))
    DR = collections.defaultdict(list)  # otros proveedores de Dropi con el mismo producto (dropi_precios.csv, 26/11)
    for x in csv.DictReader(open('dropi_precios.csv', encoding='utf-8'), delimiter=';'):
        if x['codigo_bodega'].strip(): DR[x['codigo_bodega'].strip()].append((float(x['precio_proveedor']), x['proveedor_dropi'].title()))
    hoy = datetime.date.today()
    dest = f'salida/precios_{hoy}'
    os.makedirs(dest, exist_ok=True)
    filas, tanda, sin_costo = [], [], []
    for p in sorted(D, key=lambda p: p['sku'] or 'ZZZ'):
        r = P.get(p['sku'])
        actual, sug, costo = int(float(p['sale_price'])), int(float(p['suggested_price'])), int(r['precio_bodega'] or 0) if r else 0
        if not costo:
            sin_costo.append(p); continue
        base = int(r['nuestro_precio']) - EMBALAJE
        m = M.get(p['sku'])
        t = techo(m) if m else None
        d_min = abajo(min(v for v, _ in DR[p['sku']]) - 100) if p['sku'] in DR else None
        nuevo, motivo = precio_final(costo, sin_embalaje(costo, actual, base), t, d_min)
        baja = actual - nuevo
        sug_n = sug - baja
        gan = nuevo - costo - EMBALAJE
        filas.append({'codigo': p['sku'], 'id': int(p['id']), 'producto': p['name'], 'lab': LABS[p['sku'][:3]][0], 'publico': p['is_private'] == 'false',
                      'costo': costo, 'actual': actual, 'sug': sug, 'emb_hoy': actual - base, 'gan_hoy': actual - costo - EMBALAJE,
                      'nuevo': nuevo, 'sug_n': sug_n, 'baja': baja, 'gan': gan, 'margen': gan / nuevo, 'regla': r['regla_precio'], 'motivo': motivo,
                      'd_prom': round(sum(v for v, _ in DR[p['sku']]) / len(DR[p['sku']])) if p['sku'] in DR else None,
                      'd_quien': DR[p['sku']][0][1] if len(DR.get(p['sku'], [])) == 1 else f"{len(DR.get(p['sku'], []))} bodegas", 'm_prom': m and m['promedio'],
                      'm_min': m and m['min'], 'm_med': m and m['mediana'], 'm_n': m['n'] if m else 0,
                      'm_tienda': m and m['ofertas'][0]['tienda'], 'm_url': m and m['ofertas'][0]['url'], 'm_titulo': m and m['ofertas'][0]['titulo'],
                      'pos': posicion(sug_n, m), 'techo': t, 'alcanzable': '' if not m else 'sí' if t >= piso(costo) else 'no',
                      'prop': min(nuevo, max(t, piso(costo))) if m else nuevo})
        if baja: tanda.append([int(p['id']), '', int(p['stock'] or 0), BODEGA, nuevo, sug_n, 'SI' if p['is_private'] == 'true' else 'NO'])
    assert len({f['id'] for f in filas}) == len(filas) and all(f['gan'] >= 0 or f['baja'] == 0 for f in filas)

    # --- tandas de actualización masiva (formato oficial de Dropi) ---
    for viejo in [x for x in os.listdir(dest) if x.startswith('PRECIOS_FINAL_')]: os.remove(f'{dest}/{viejo}')
    tam = math.ceil(len(tanda) / TANDAS)
    for n in range(TANDAS):
        lote = tanda[n * tam:(n + 1) * tam]
        xlsx(f'{dest}/PRECIOS_FINAL_{n + 1}_de_{TANDAS}_{len(lote)}.xlsx', [COLS] + lote)
    json.dump({'filas': tanda}, open(f'{dest}/filas_precios_final.json', 'w'))

    # --- Excel de ganancia y auditoría ---
    wb = xlsxwriter.Workbook(f'{dest}/Ganancias_y_Auditoria_Precios_{hoy}.xlsx')
    neg, cop, pct = wb.add_format({'bold': True, 'bg_color': '#0b3d2e', 'font_color': 'white', 'text_wrap': True}), wb.add_format({'num_format': '$ #,##0'}), wb.add_format({'num_format': '0.0%'})

    def hoja(nombre, cols, datos):
        h = wb.add_worksheet(nombre)
        h.freeze_panes(1, 2); h.autofilter(0, 0, len(datos), len(cols) - 1)
        for c, (titulo, clave, ancho, fmt) in enumerate(cols):
            h.write(0, c, titulo, neg); h.set_column(c, c, ancho, fmt)
            for i, f in enumerate(datos, 1):
                v = f[clave]
                if v is not None: h.write(i, c, 'sí' if v is True else 'no' if v is False else v)

    hoja('Ganancia por producto', [('Código', 'codigo', 9, None), ('Producto', 'producto', 44, None), ('Laboratorio', 'lab', 18, None), ('Público', 'publico', 8, None),
                                   ('Costo bodega', 'costo', 12, cop), ('Precio hoy en Dropi', 'actual', 12, cop), ('Embalaje cobrado hoy', 'emb_hoy', 11, cop),
                                   ('Ganancia real hoy (precio − costo − 3.800)', 'gan_hoy', 14, cop), ('Precio nuevo', 'nuevo', 12, cop), ('Baja', 'baja', 9, cop), ('Por qué queda ahí', 'motivo', 15, None),
                                   ('GANANCIA NUEVA por unidad', 'gan', 13, cop), ('Margen sobre precio', 'margen', 9, pct), ('Sugerido hoy', 'sug', 11, cop), ('Sugerido nuevo', 'sug_n', 11, cop),
                                   ('Otras bodegas Dropi (promedio)', 'd_prom', 13, cop), ('Bodega(s) Dropi', 'd_quien', 16, None), ('Tiendas (promedio)', 'm_prom', 12, cop), ('Tienda más barata', 'm_min', 12, cop)], filas)
    con = sorted([f for f in filas if f['m_n']], key=lambda f: (f['pos'], -(f['sug_n'] / f['m_min'])))
    hoja('Auditoría vs mercado', [('Código', 'codigo', 9, None), ('Producto', 'producto', 44, None), ('Posición (sugerido nuevo vs mercado)', 'pos', 22, None),
                                  ('Sugerido nuevo (PVP)', 'sug_n', 12, cop), ('Mercado: más barato', 'm_min', 12, cop), ('Mercado: mediana', 'm_med', 12, cop), ('Tiendas', 'm_n', 7, None),
                                  ('Tienda más barata', 'm_tienda', 22, None), ('Publicación comparada', 'm_titulo', 40, None), ('Enlace', 'm_url', 30, None),
                                  ('Precio nuevo proveedor', 'nuevo', 12, cop), ('Precio máx. para quedar 3% bajo el más barato', 'techo', 14, cop), ('¿Alcanzable sin perder?', 'alcanzable', 10, None),
                                  ('Precio propuesto', 'prop', 12, cop), ('Costo bodega', 'costo', 12, cop)], con)
    hoja('Sin dato de mercado', [('Código', 'codigo', 9, None), ('Producto', 'producto', 44, None), ('Laboratorio', 'lab', 18, None), ('Precio nuevo', 'nuevo', 12, cop),
                                 ('Sugerido nuevo', 'sug_n', 12, cop), ('Regla frente a otros proveedores Dropi', 'regla', 22, None)], [f for f in filas if not f['m_n']])
    wb.close()

    # --- PDF de ganancia por producto ---
    pesos = lambda v: '—' if v is None else ('−' if v < 0 else '') + '$ ' + f'{abs(int(v)):,}'.replace(',', '.')
    tot = collections.Counter(f['pos'] for f in filas)
    gs = sorted(f['gan'] for f in filas)
    PILDORA = {'debajo del más barato': ('ok', 'Debajo'), 'en el rango': ('med', 'En rango'), 'encima del mercado': ('mal', 'Encima'), 'sin dato': ('nd', 'Sin dato')}

    def dif(f):
        if not f['d_prom']: return '<td class="nd">—</td>'
        d = f['nuevo'] - f['d_prom']
        return f'<td class="{"mal" if d > 0 else "ok"}">{"+" if d > 0 else "−"}{pesos(abs(d))[2:]}</td>'

    def tr(f):
        cls, txt = PILDORA[f['pos']]
        return (f'<tr><td>{f["codigo"]}</td><td>{html.escape(f["producto"])}</td><td>{pesos(f["costo"])}</td><td class="n">{pesos(f["nuevo"])}</td>'
                f'<td class="g">{pesos(f["gan"])} <small>{f["margen"]:.0%}</small></td>'
                f'<td>{pesos(f["d_prom"])}{f" <small>{html.escape(f["d_quien"])}</small>" if f["d_prom"] else ""}</td>{dif(f)}'
                f'<td>{pesos(f["m_prom"])}{f" <small>{f["m_n"]} tienda{"s" * (f["m_n"] > 1)}</small>" if f["m_n"] else ""}</td><td>{pesos(f["m_min"])}</td>'
                f'<td>{pesos(f["sug_n"])}</td><td><span class="p {cls}">{txt}</span></td></tr>')

    cab = ('<thead><tr><th>Código</th><th>Producto</th><th>Nos cuesta</th><th>Nuestro precio en Dropi</th><th>Ganancia</th><th>Otras bodegas Dropi (promedio)</th>'
           '<th>Nosotros vs. bodegas</th><th>Tiendas (promedio)</th><th>Tienda más barata</th><th>Nuestro sugerido</th><th>Frente al mercado</th></tr></thead>')
    sec = ''
    for lab in sorted({f['lab'] for f in filas}):
        g = [f for f in filas if f['lab'] == lab]
        sec += f'<h2>{html.escape(lab)} <span>{len(g)} productos</span></h2><table>{cab}<tbody>{"".join(map(tr, g))}</tbody></table>'
    nd = sum(1 for f in filas if f['d_prom'])
    caros = sum(1 for f in filas if f['d_prom'] and f['nuevo'] > f['d_prom'])
    tarjeta = lambda n, t, c='': f'<div class="t {c}"><b>{n}</b><span>{t}</span></div>'
    doc = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Ganancia y precios por producto</title><style>
@page{{size:A4 landscape;margin:12mm 10mm}}*{{box-sizing:border-box;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font:9pt/1.35 "Noto Sans","DejaVu Sans",sans-serif;color:#111a16}}
h1{{font-size:24pt;line-height:1.1;letter-spacing:-.01em}}.r{{margin:2mm 0 4mm;font-size:10.5pt;color:#2b3a33;max-width:230mm}}
.ts{{display:flex;gap:3mm;margin-bottom:4mm}}.t{{flex:1;border:.4mm solid #c3d1c9;border-radius:2mm;padding:2.5mm 3mm;border-left:1.6mm solid #0b3d2e}}
.t b{{display:block;font-size:17pt;line-height:1.1}}.t span{{font-size:8.5pt;color:#2b3a33}}.t.mal{{border-left-color:#a3180f}}.t.ok{{border-left-color:#10643a}}.t.med{{border-left-color:#8a5a00}}
.l{{font-size:9pt;color:#2b3a33;margin-bottom:2mm}}.l b{{color:#111a16}}
h2{{font-size:14pt;margin:7mm 0 2mm;break-after:avoid}}h2 span{{font-size:9pt;font-weight:400;color:#2b3a33;margin-left:2mm}}
table{{width:100%;border-collapse:collapse}}thead{{display:table-header-group}}tr{{break-inside:avoid}}
th{{background:#0b3d2e;color:#fff;font-size:7.8pt;font-weight:600;line-height:1.2;text-align:right;padding:1.6mm 1.5mm;vertical-align:bottom}}th:nth-child(-n+2){{text-align:left}}
td{{padding:1.3mm 1.5mm;border-bottom:.25mm solid #c3d1c9;text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}
td:nth-child(1){{text-align:left;font-size:8pt;color:#2b3a33}}td:nth-child(2){{text-align:left;white-space:normal;font-weight:500;width:27%}}
tbody tr:nth-child(even){{background:#eef3f0}}small{{display:block;font-size:7pt;color:#3d4d45;font-weight:400}}
td.n{{font-weight:700}}td.g{{font-weight:700;color:#0b3d2e}}td.mal{{color:#a3180f;font-weight:700}}td.ok{{color:#10643a;font-weight:700}}td.nd{{color:#5b6a62}}
.p{{display:inline-block;min-width:17mm;text-align:center;padding:.5mm 2mm;border-radius:1.5mm;font-size:7.8pt;font-weight:700}}
.p.ok{{background:#d3efdf;color:#0a4a2a}}.p.med{{background:#fbe9c2;color:#5e3d00}}.p.mal{{background:#f8d6d2;color:#7d130c}}.p.nd{{background:#e3e8e5;color:#3d4d45}}
</style><h1>Ganancia y precios por producto</h1>
<p class="r">{f"{len(filas):,}".replace(",", ".")} productos subidos a Dropi · {hoy:%d/%m/%Y}. Precios nuevos: sin embalaje y bajados hasta el mercado o hasta el piso (1.500 de ganancia o 2%, lo que dé más). Ganancia = nuestro precio − costo de bodega − {pesos(EMBALAJE)} de embalaje que asumimos. No descuenta comisiones de Dropi ni devoluciones.</p>
<div class="ts">{tarjeta(pesos(gs[len(gs) // 2]), 'ganancia mediana por unidad')}{tarjeta(tot["encima del mercado"], 'sugerido encima del mercado', 'mal')}{tarjeta(tot["en el rango"], 'en el rango de las tiendas', 'med')}
{tarjeta(tot["debajo del más barato"], 'debajo de la tienda más barata', 'ok')}{tarjeta(f'{caros} de {nd}', 'más caros que otra bodega de Dropi', 'mal')}{tarjeta(tot["sin dato"], 'sin precio de tiendas todavía')}</div>
<p class="l"><b>Cómo leerlo.</b> «Otras bodegas Dropi» es el precio promedio al que otros proveedores de Dropi ofrecen el mismo producto (dato del 26/11, {nd} productos con dato).
«Nosotros vs. bodegas» en <b style="color:#a3180f">rojo con +</b> es que estamos más caros; en <b style="color:#10643a">verde con −</b>, más baratos.
«Tiendas» son droguerías y tiendas naturistas en línea (precio al público, sin envío). «Frente al mercado» compara nuestro sugerido con esas tiendas.
<b>Bodegas mayoristas fuera de Dropi: todavía sin precios</b>; es la Sección C del plan.</p>{sec}</html>'''
    base = os.path.abspath(f'{dest}/Ganancia_por_producto_{hoy}')
    open(base + '.html', 'w', encoding='utf-8').write(doc)
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf', 'file://' + base + '.html'],
                   check=True, capture_output=True, timeout=300)
    os.remove(base + '.html')

    q = lambda cond: sum(1 for f in filas if cond(f))
    resumen = {'en_dropi': len(D), 'con_costo': len(filas), 'sin_costo': [p['name'] for p in sin_costo], 'filas_en_tandas': len(tanda),
               'embalaje_cobrado_hoy': dict(collections.Counter(f['emb_hoy'] for f in filas)),
               'bajan_menos_por_piso': q(lambda f: f['nuevo'] > int(P[f['codigo']]['nuestro_precio']) - EMBALAJE),
               'ganancia': {'min': gs[0], 'mediana': gs[len(gs) // 2], 'max': gs[-1], 'bajo_5pct': q(lambda f: f['margen'] < 0.05), 'pierden_hoy': q(lambda f: f['gan_hoy'] < 0)},
               'mercado': dict(tot), 'motivo': dict(collections.Counter(f['motivo'] for f in filas)), 'dropshipper_bajo_tienda': q(lambda f: f['m_min'] and f['nuevo'] + FLETE < f['m_min']), 'mas_caros_que_bodega_dropi': q(lambda f: f['d_prom'] and f['nuevo'] > f['d_prom']), 'encima_alcanzable': q(lambda f: f['pos'] == 'encima del mercado' and f['alcanzable'] == 'sí'),
               'encima_no_alcanzable': q(lambda f: f['pos'] == 'encima del mercado' and f['alcanzable'] == 'no'),
               'mas_caro_que_otro_proveedor_dropi': q(lambda f: f['regla'] == 'mas_caro_que_dropi')}
    json.dump(resumen, open(f'{dest}/resumen.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(resumen, ensure_ascii=False, indent=1))
