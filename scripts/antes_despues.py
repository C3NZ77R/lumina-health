#!/usr/bin/env python3
"""Antes vs después de los precios de la noche 03→04/12: todos los productos de Dropi, leídos por el MCP.
Antes = catalogo/auditoria/listado_20261203_noche.jsonl (previo a la subida). Después = listado_20261204_final.jsonl.
Costo = catalogo/productos.csv (precio_bodega). Ganancia = precio − costo − EMBALAJE (no descuenta comisiones ni devoluciones).
Revisa la regla del prompt: piso (max 1.500 o 2%), que el precio no suba, que se aplicó lo planeado y que el sugerido deje espacio.
Uso: python3 scripts/antes_despues.py  ->  salida/precios_2026-12-03/ANTES_DESPUES_<fecha>.xlsx y .pdf"""
import collections, csv, datetime, html, json, os, subprocess, sys
import xlsxwriter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auditoria import productos_dropi
from auditoria_precios import piso
from precios import EMBALAJE

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
lista = lambda r: list(r.values()) if isinstance(r, dict) else r
A = {p['id']: p for p in lista(productos_dropi('catalogo/auditoria/listado_20261203_noche.jsonl'))}
D = lista(productos_dropi('catalogo/auditoria/listado_20261204_final.jsonl'))
C = {r['codigo']: int(r['precio_bodega'] or 0) for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
PLAN = {f[0]: f[4] for f in json.load(open('salida/precios_2026-12-03/filas_precios_final.json'))['filas']}
n = lambda x: int(float(x))
pct = lambda a, b: round(100 * a / b, 1) if b else None


def fila(p):
    a, costo = A.get(p['id']), C.get(p['sku'], 0)
    ant, nue, sug = (n(a['sale_price']) if a else None), n(p['sale_price']), n(p['suggested_price'])
    g = nue - costo - EMBALAJE if costo else None
    plan = PLAN.get(int(p['id']))
    if not costo: estado = 'sin costo: no se puede auditar'
    elif plan is None: estado = 'BAJO EL PISO (no se repreció: era privado)' if nue < piso(costo) else 'no estaba en el plan (sin cambio)'
    elif plan != nue: estado = f'NO aplicado (plan {plan})'
    elif nue < piso(costo): estado = 'BAJO EL PISO'
    elif ant is not None and nue > ant: estado = 'subió (no debía)'
    else: estado = 'cumple'
    return {'codigo': p['sku'], 'producto': p['name'], 'costo': costo or None, 'antes': ant, 'despues': nue, 'cambio': None if ant is None else nue - ant,
            'cambio_pct': None if ant is None else pct(nue - ant, ant), 'sug_antes': n(a['suggested_price']) if a else None, 'sug': sug,
            'gan_antes': ant - costo - EMBALAJE if costo and ant is not None else None, 'gan': g, 'margen': pct(g, nue) if g is not None else None,
            'piso': piso(costo) if costo else None, 'espacio': pct(sug - nue, nue), 'estado': estado}


F = sorted(map(fila, D), key=lambda f: f['codigo'])
assert len({f['codigo'] + f['producto'] for f in F}) == len(F) == len(D)
con = [f for f in F if f['gan'] is not None]
est = collections.Counter(f['estado'].split(' (')[0] for f in F)
bandas = collections.Counter('pérdida (<0)' if f['gan'] < 0 else 'bajo el piso' if f['despues'] < f['piso'] else
                             'piso exacto a +1.000' if f['gan'] - max(1500, f['despues'] * .02) < 1000 else '+1.000 a +5.000 sobre el piso'
                             if f['gan'] - max(1500, f['despues'] * .02) < 5000 else 'más de 5.000 sobre el piso' for f in con)
mov = collections.Counter('bajó' if f['cambio'] < 0 else 'subió' if f['cambio'] > 0 else 'igual' for f in F if f['cambio'] is not None)
med = lambda xs: sorted(xs)[len(xs) // 2] if xs else 0
R = {'total': len(F), 'con_costo': len(con), 'estados': dict(est), 'bandas': dict(bandas), 'movimiento': dict(mov),
     'gan_mediana_antes': med([f['gan_antes'] for f in con if f['gan_antes'] is not None]), 'gan_mediana': med([f['gan'] for f in con]),
     'margen_mediano': med([f['margen'] for f in con]), 'espacio_mediano': med([f['espacio'] for f in F if f['espacio'] is not None]),
     'gan_total_antes': sum(f['gan_antes'] for f in con if f['gan_antes'] is not None), 'gan_total': sum(f['gan'] for f in con)}

hoy = datetime.date.today()
base = f'salida/precios_2026-12-03/ANTES_DESPUES_{hoy:%Y-%m-%d}'
COL = [('Código', 'codigo', 9), ('Producto', 'producto', 42), ('Costo bodega', 'costo', 11), ('Precio antes', 'antes', 11), ('Precio ahora', 'despues', 11),
       ('Cambio $', 'cambio', 10), ('Cambio %', 'cambio_pct', 9), ('Sugerido antes', 'sug_antes', 11), ('Sugerido ahora', 'sug', 11),
       ('Ganancia antes', 'gan_antes', 11), ('Ganancia ahora', 'gan', 11), ('Margen % ahora', 'margen', 9), ('Piso', 'piso', 10),
       ('Espacio dropshipper %', 'espacio', 11), ('¿Cumple la regla?', 'estado', 26)]
wb = xlsxwriter.Workbook(base + '.xlsx')
fm = lambda **k: wb.add_format({'font_name': 'Arial', 'font_size': 10, 'valign': 'vcenter', **k})
VERDE, ROJO, AMBAR, GRIS = '#2E6B3F', '#C0392B', '#B9770E', '#7F8C8D'
tit, sub = fm(bold=1, font_size=18, font_color=VERDE), fm(italic=1, font_color=GRIS, text_wrap=1)
sec = fm(bold=1, font_size=12, font_color='white', bg_color=VERDE)
lab, val = fm(border=1, border_color='#D5D8DC'), fm(bold=1, border=1, border_color='#D5D8DC', align='right', num_format='#,##0')
kpi_t = fm(font_color=GRIS, text_wrap=1, align='center', border=1, border_color='#D5D8DC', bg_color='#F4F9F5')
kpi_v = lambda c, nf='#,##0': fm(bold=1, font_size=20, font_color=c, align='center', border=1, border_color='#D5D8DC', bg_color='#F4F9F5', num_format=nf)
r0 = wb.add_worksheet('Resumen'); r0.hide_gridlines(2); r0.set_column(0, 0, 3); r0.set_column(1, 6, 22)
r0.write(1, 1, 'Precios antes y después · Lumina Health en Dropi', tit)
r0.merge_range(2, 1, 2, 6, f'{hoy:%d/%m/%Y} · {R["total"]} productos leídos por el MCP de Dropi. Ganancia = precio − costo de bodega − {EMBALAJE:,} de embalaje '
               '(no descuenta comisión de Dropi ni devoluciones). Regla: piso de 1.500 o 2 % (el mayor), el precio no sube y el sugerido deja espacio.'.replace(',', '.'), sub)
r0.set_row(2, 42)
for j, (t, v, c) in enumerate([('Cumplen la regla', est['cumple'], VERDE), ('Bajo el piso', est['BAJO EL PISO'], ROJO), ('Ganancia mediana antes', R['gan_mediana_antes'], GRIS),
                               ('Ganancia mediana ahora', R['gan_mediana'], VERDE), ('Margen mediano %', R['margen_mediano'], AMBAR), ('Espacio dropshipper %', R['espacio_mediano'], VERDE)]):
    r0.write(4, 1 + j, t, kpi_t); r0.write(5, 1 + j, v, kpi_v(c, '0.0"%"' if '%' in t else '#,##0'))
r0.set_row(4, 30); r0.set_row(5, 38)
fila_r = 7
for titulo, datos in [('¿Se cumplió la regla?', est.most_common()), ('Movimiento del precio', mov.most_common()), ('Utilidad frente al piso', bandas.most_common()),
                      ('Ganancia sumando 1 unidad de cada producto', [('Antes', R['gan_total_antes']), ('Ahora', R['gan_total'])])]:
    r0.merge_range(fila_r, 1, fila_r, 2, titulo, sec); fila_r += 1
    for k, v in datos:
        r0.write(fila_r, 1, k, lab); r0.write(fila_r, 2, v, val); fila_r += 1
    fila_r += 1
r0.write(fila_r, 1, 'Colores en la hoja «Todos los productos»: verde = cumple · rojo = bajo el piso · gris = sin costo o fuera del plan.', sub)

ws = wb.add_worksheet('Todos los productos'); ws.hide_gridlines(2)
cab = fm(bold=1, font_color='white', bg_color=VERDE, text_wrap=1, align='center', border=1, border_color='white')
GRUPO = {'costo': '#5D6D7E', 'antes': '#5D6D7E', 'sug_antes': '#5D6D7E', 'gan_antes': '#5D6D7E'}  # columnas de «antes» en gris
MONEY, PCT = ('costo', 'antes', 'despues', 'cambio', 'sug_antes', 'sug', 'gan_antes', 'gan', 'piso'), ('cambio_pct', 'margen', 'espacio')
celda = {(k, z): fm(num_format='$#,##0' if k in MONEY else '0.0"%"' if k in PCT else '@', bg_color=z, border=1, border_color='#E5E8E8',
                     text_wrap=k == 'producto', bold=k in ('despues', 'gan')) for _, k, _ in COL for z in ('#FFFFFF', '#F7F9F9')}
for j, (t, k, w) in enumerate(COL):
    ws.write(0, j, t, fm(bold=1, font_color='white', bg_color=GRUPO[k], text_wrap=1, align='center', border=1, border_color='white') if k in GRUPO else cab)
    ws.set_column(j, j, w)
ws.set_row(0, 34)
for i, f in enumerate(F, 1):
    for j, (_, k, _) in enumerate(COL): ws.write(i, j, f[k], celda[k, '#F7F9F9' if i % 2 == 0 else '#FFFFFF'])
n_ = len(F)
col = {k: j for j, (_, k, _) in enumerate(COL)}
E = col['estado']
for txt, bg, fc in (('cumple', '#D5F5E3', '#1E8449'), ('BAJO', '#FADBD8', '#C0392B'), ('sin costo', '#EAEDED', GRIS), ('no estaba', '#EAEDED', GRIS)):
    ws.conditional_format(1, E, n_, E, {'type': 'text', 'criteria': 'begins with', 'value': txt, 'format': wb.add_format({'bg_color': bg, 'font_color': fc, 'bold': 1})})
for k in ('cambio', 'cambio_pct'):
    ws.conditional_format(1, col[k], n_, col[k], {'type': 'cell', 'criteria': '<', 'value': 0, 'format': wb.add_format({'font_color': '#2471A3'})})
    ws.conditional_format(1, col[k], n_, col[k], {'type': 'cell', 'criteria': '>', 'value': 0, 'format': wb.add_format({'font_color': ROJO})})
ws.conditional_format(1, col['gan'], n_, col['gan'], {'type': 'cell', 'criteria': '<', 'value': 1500, 'format': wb.add_format({'font_color': ROJO, 'bg_color': '#FDEDEC'})})
ws.conditional_format(1, col['margen'], n_, col['margen'], {'type': '3_color_scale', 'min_color': '#F5B7B1', 'mid_color': '#FCF3CF', 'max_color': '#ABEBC6'})
ws.conditional_format(1, col['espacio'], n_, col['espacio'], {'type': 'data_bar', 'bar_color': '#82E0AA', 'bar_solid': True})
ws.freeze_panes(1, 2); ws.autofilter(0, 0, n_, len(COL) - 1)
wb.close()

pz = lambda v: f'{v:,.0f}'.replace(',', '.')
td = lambda v, k: '' if v is None else ('-$' if v < 0 else '$') + pz(abs(v)) if k in MONEY else f'{v:.1f} %'.replace('.', ',') if k in PCT else html.escape(str(v))
def clase(f, k):
    v = f[k]
    if k == 'estado': return 'ok' if v == 'cumple' else 'bad' if v.startswith('BAJO') else 'gris'
    if k in ('cambio', 'cambio_pct') and v: return 'baja' if v < 0 else 'sube'
    if k == 'gan' and v is not None and v < 1500: return 'rojo'
    if k in ('despues', 'gan'): return 'neg'
    if k in GRUPO: return 'ant'
    return ''
tarj = lambda t, v, c: f'<div class="k"><div class="kt">{t}</div><div class="kv" style="color:{c}">{v}</div></div>'
tabla = lambda titulo, datos: f'<div class="caja"><div class="ct">{titulo}</div><table class="mini">' + ''.join(f'<tr><td>{html.escape(str(k))}</td><td class="r">{pz(v)}</td></tr>' for k, v in datos) + '</table></div>'
h = f"""<html><meta charset=utf-8><style>@page{{size:A4 landscape;margin:9mm}}body{{font-family:Arial;font-size:7.4pt;margin:0;color:#222}}
h1{{color:{VERDE};font-size:20pt;margin:0 0 4px}}.sub{{color:{GRIS};font-style:italic;font-size:8.5pt;margin-bottom:12px}}
.ks{{display:flex;gap:8px;margin-bottom:14px}}.k{{flex:1;background:#f4f9f5;border:1px solid #d5d8dc;border-radius:6px;text-align:center;padding:8px 4px}}
.kt{{color:{GRIS};font-size:8pt}}.kv{{font-size:20pt;font-weight:bold}}.cajas{{display:flex;gap:10px;margin-bottom:12px}}.caja{{flex:1}}
.ct{{background:{VERDE};color:#fff;font-weight:bold;padding:4px 6px;font-size:9pt}}table{{border-collapse:collapse;width:100%}}.mini td{{border:1px solid #e5e8e8;padding:3px 6px;font-size:8.5pt}}.r{{text-align:right;font-weight:bold}}
.ley{{font-size:8pt;color:{GRIS};margin:4px 0 8px}}.ley span{{padding:1px 6px;border-radius:3px;margin-right:6px}}
.big th{{background:{VERDE};color:#fff;padding:4px 3px;border:1px solid #fff;font-size:7.4pt}}.big th.ant{{background:#5d6d7e}}thead{{display:table-header-group}}
.big td{{border:1px solid #e5e8e8;padding:1px 3px;font-size:6.8pt}}.big td.n{{white-space:nowrap}}.big tr:nth-child(even) td{{background:#f7f9f9}}.big td.n{{text-align:right}}
td.ok{{background:#d5f5e3!important;color:#1e8449;font-weight:bold}}td.bad{{background:#fadbd8!important;color:#c0392b;font-weight:bold}}td.gris{{background:#eaeded!important;color:{GRIS}}}
td.baja{{color:#2471a3}}td.sube{{color:{ROJO}}}td.rojo{{color:{ROJO};background:#fdedec!important;font-weight:bold}}td.neg{{font-weight:bold}}td.ant{{color:#5d6d7e}}
h2{{color:{VERDE};font-size:12pt;margin:14px 0 4px;page-break-before:always}}</style><body>
<h1>Precios antes y después · Lumina Health en Dropi</h1>
<div class="sub">{hoy:%d/%m/%Y} · {R['total']} productos leídos por el MCP de Dropi · Antes = listado del 03/12 en la noche, antes de la subida · Ganancia = precio − costo de bodega − ${pz(EMBALAJE)} de embalaje (no descuenta comisión de Dropi ni devoluciones) · Regla: piso de $1.500 o 2 % (el mayor), el precio no sube y el sugerido deja espacio.</div>
<div class="ks">{tarj('Cumplen la regla', pz(est['cumple']), VERDE)}{tarj('Bajo el piso', pz(est['BAJO EL PISO']), ROJO)}{tarj('Ganancia mediana antes', '$' + pz(R['gan_mediana_antes']), GRIS)}
{tarj('Ganancia mediana ahora', '$' + pz(R['gan_mediana']), VERDE)}{tarj('Margen mediano', str(R['margen_mediano']).replace('.', ',') + ' %', AMBAR)}{tarj('Espacio dropshipper', str(R['espacio_mediano']).replace('.', ',') + ' %', VERDE)}</div>
<div class="cajas">{tabla('¿Se cumplió la regla?', est.most_common())}{tabla('Movimiento del precio', mov.most_common())}{tabla('Utilidad frente al piso', bandas.most_common())}
{tabla('Ganancia sumando 1 unidad de cada producto', [('Antes', R['gan_total_antes']), ('Ahora', R['gan_total'])])}</div>
<div class="ley">Colores: <span style="background:#d5f5e3;color:#1e8449">cumple</span><span style="background:#fadbd8;color:#c0392b">bajo el piso</span><span style="background:#eaeded">sin costo / fuera del plan</span><span style="color:#2471a3">bajó</span><span style="color:{ROJO}">ganancia menor a $1.500</span> · columnas grises = antes</div>
<h2>Todos los productos</h2><table class="big"><thead><tr>{''.join(f'<th class="{"ant" if k in GRUPO else ""}">{t}</th>' for t, k, _ in COL)}</tr></thead>
{''.join('<tr>' + ''.join(f'<td class="{clase(f, k)}{" n" if k in MONEY or k in PCT else ""}">{td(f[k], k)}</td>' for _, k, _ in COL) + '</tr>' for f in F)}</table></body></html>"""
open(base + '.html', 'w').write(h)
subprocess.run(['brave-browser', '--headless', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={os.path.abspath(base)}.pdf', 'file://' + os.path.abspath(base) + '.html'], capture_output=True, timeout=300)
os.remove(base + '.html')
json.dump(R, open(base + '_resumen.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1))
