#!/usr/bin/env python3
"""Precios de Lumina Health para competir como bodega mayorista (regla del dueño, 04/12): ganancia mínima 3.000 en todo;
4.000 o 5.000 solo donde seguimos bajo el mercado; la bolsa (500) sale de la ganancia, no del precio. No toca Dropi.
Costo = catalogo/productos.csv. Antes = listado de Dropi del 04/12 (final). Competencia mayorista:
  1) otras bodegas en Dropi (dropi_precios.csv, precio al proveedor), dato real;
  2) si no hay, tiendas al público (mercado.json) × MAYORISTA_DE_TIENDA, marcado como ESTIMADO.
Uso: python3 scripts/precios_mayorista.py  ->  salida/precios_final_<fecha>/Lumina_Health_Precios_FINAL_<fecha>.xlsx y .pdf
(Excel: Resumen, Precios por producto, Proyección y deuda, Alertas)"""
import collections, csv, datetime, json, math, os, sys
import xlsxwriter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auditoria import productos_dropi
from precios import FLETE, LABS

MAYORISTA_DE_TIENDA = 0.55  # shortcut: precio mayorista ≈ 55% del más barato al público (las bodegas de Dropi piden ~50% del sugerido); cambiar por dato real cuando lo haya
arriba = lambda v: math.ceil(v / 100) * 100
abajo = lambda v: math.floor(v / 100) * 100
c900 = lambda v: math.ceil((round(v) + 100) / 1000) * 1000 - 100


MIN, MAX = 3000, 5000  # dueño 04/12: mínimo 3.000 de ganancia en todo; hasta 5.000 solo si seguimos claramente bajo el mercado
BOLSA = 500            # sale de nuestra ganancia, NO se suma al precio


def nuevo_precio(costo, comp, tienda):
    """-> (precio, motivo). comp = competencia mayorista; tienda = más barato al público.
    Techo = lo menor entre 100 bajo la competencia y lo que deja al dropshipper vender bajo la tienda más barata (tras FLETE).
    Sube 1.000 o 2.000 sobre el mínimo solo si sobra holgura; si no, 3.000 aunque quedemos más caros."""
    techos = [t for t in (comp and comp - 100, tienda and tienda - FLETE - 100) if t]
    if not techos: return arriba(costo + MIN), 'sin dato de mercado: mínimo 3.000'
    h = min(techos) - (costo + MIN)
    if h < 0: return arriba(costo + MIN), 'competencia más barata: mínimo 3.000'
    if h >= 6000: return arriba(costo + MAX), 'muy bajo el mercado: 5.000'
    if h >= 3000: return arriba(costo + MIN + 1000), 'bajo el mercado: 4.000'
    return arriba(costo + MIN), 'precio ya justo: 3.000'


assert nuevo_precio(10000, None, None) == (13000, 'sin dato de mercado: mínimo 3.000')
assert nuevo_precio(10000, 12000, None)[0] == 13000
assert nuevo_precio(10000, 30000, 50000)[0] == 15000
assert nuevo_precio(10000, 17000, None)[0] == 14000
assert nuevo_precio(10000, 30000, 30000)[0] == 13000   # la tienda a 30.000 no deja espacio al dropshipper


def datos_mercado():
    """-> (DR, M): otras bodegas en Dropi {codigo: [(precio, proveedor)]} y tiendas al público (mercado.json). Rutas desde la raíz."""
    M = json.load(open('catalogo/auditoria/mercado.json', encoding='utf-8'))
    DR = collections.defaultdict(list)
    for x in csv.DictReader(open('dropi_precios.csv', encoding='utf-8'), delimiter=';'):
        if x['codigo_bodega'].strip(): DR[x['codigo_bodega'].strip()].append((float(x['precio_proveedor']), x['proveedor_dropi'].title()))
    return DR, M


def precio_regla(sku, costo, DR, M, sug_antes=None):
    """Regla vigente para un código -> (nuevo, motivo, sugerido, comp, fuente, quien, m, dudoso).
    sug_antes None = producto nuevo: el sugerido parte del factor del laboratorio."""
    d = min(DR[sku]) if DR.get(sku) else None
    m, dudoso = M.get(sku), None
    # cruce dudoso: una tienda al público a menos de 0,8× o más de 4× nuestro costo casi seguro es otra presentación; no se usa para decidir
    if m and not 0.8 <= m['min'] / costo <= 4: dudoso, m = m, None
    if d: comp, fuente, quien = int(d[0]), 'Bodega en Dropi (real)', d[1]
    elif m: comp, fuente, quien = abajo(m['min'] * MAYORISTA_DE_TIENDA), 'Estimado desde tienda', m['ofertas'][0]['tienda']
    else: comp, fuente, quien = None, 'Sin dato', ''
    nuevo, motivo = nuevo_precio(costo, comp, m and m['min'])
    # sugerido: deja al dropshipper flete + su margen, sin pasar el más barato al público si se puede
    minimo, lab = c900(nuevo + FLETE), c900(costo * LABS[sku[:3]][1] * 0.95)
    sug = max(minimo, min(lab, max(lab if sug_antes is None else sug_antes, minimo)))  # no sube el sugerido que ya había, salvo para cubrir el flete
    if m and c900(m['min'] - 1100) >= minimo: sug = min(sug, c900(m['min'] - 1100))
    return nuevo, motivo, sug, comp, fuente, quien, m, dudoso


assert precio_regla('HTY001', 10000, {}, {})[:3] == (13000, 'sin dato de mercado: mínimo 3.000', 28900)  # sin mercado: sugerido = precio + flete
assert precio_regla('HTY001', 60000, {}, {})[2] == 82900                                            # factor HTY 1,45 × 0,95 supera precio + flete
assert precio_regla('HTY001', 10000, {'HTY001': [(30000, 'X')]}, {})[0] == 15000

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    D = productos_dropi('catalogo/auditoria/listado_20261204_final.jsonl')
    P = {r['codigo']: r for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
    DR, M = datos_mercado()
    hoy = datetime.date.today()
    dest = f'salida/precios_final_{hoy}'
    os.makedirs(dest, exist_ok=True)
    filas, sin_costo, dudosos = [], [], []
    for p in sorted(D, key=lambda p: p['sku'] or 'ZZZ'):
        r = P.get(p['sku'])
        costo = int(r['precio_bodega'] or 0) if r else 0
        if not costo: sin_costo.append(p); continue
        antes, sug_antes = int(float(p['sale_price'])), int(float(p['suggested_price']))
        nuevo, motivo, sug, comp, fuente, quien, m, dudoso = precio_regla(p['sku'], costo, DR, M, sug_antes)
        if dudoso: dudosos.append((p['sku'], p['name'], costo, dudoso['min'], dudoso['ofertas'][0]['titulo'], dudoso['ofertas'][0]['url']))
        filas.append([p['sku'], int(p['id']), p['name'], LABS[p['sku'][:3]][0], 'Público' if p['is_private'] == 'false' else 'Privado', costo,
                      antes, antes - costo, sug_antes, nuevo, nuevo - costo, sug, comp, fuente, quien, m and m['min'], motivo, int(p['stock'] or 0)])
    assert all(MIN <= f[10] < MAX + 100 and f[11] >= f[9] + FLETE for f in filas)

    # ================= SALIDAS: un Excel y un PDF con todo =================
    import html, subprocess
    N = len(filas)
    G, GA, BJ = [f[10] for f in filas], [f[7] for f in filas], [f[6] - f[9] for f in filas]
    media = lambda v: sum(v) / len(v)
    prom = round(media(G)); neta, neta_min = prom - BOLSA, MIN - BOLSA
    DIAS, DEUDA, ESC = 30, 380000, (50, 100, 150, 200)   # supuestos del dueño (04/12): mes de 30 días, deuda de 380.000, escenarios de ventas diarias
    techo_ = math.ceil
    real = [f for f in filas if f[13].startswith('Bodega')]
    bajo_costo = sorted([f for f in real if f[12] < f[5]], key=lambda f: f[12] - f[5])
    mas_caros = sorted([f for f in real if f[9] > f[12] >= f[5]], key=lambda f: f[12] - f[9])
    sobres = sorted([f for f in filas if f[5] < 5000], key=lambda f: f[5])
    por_sku = {f[0]: f for f in filas}
    al_costo = sum(f[12] == f[5] for f in real)
    assert len(bajo_costo) + len(mas_caros) == sum(f[9] > f[12] for f in real) and len(por_sku) == N
    REGLA = (f'{hoy:%d/%m/%Y} · Regla: todo producto gana mínimo 3.000. Sube a 4.000 o 5.000 solo si seguimos bajo la otra bodega y el dropshipper aún puede vender '
             'bajo la tienda más barata. La bolsa (500) sale de nuestra ganancia: no se suma al precio. PROPUESTA: nada de esto está subido a Dropi.')
    FUENTES = ('De dónde sale cada número. Costo: lista de la bodega (productos_bodega.csv). Precio ANTES: lo que hay hoy en Dropi (listado leído el 04/12 a las 11:00). '
               'Otras bodegas en Dropi: precios al proveedor tomados el 26/11. Tiendas al público: tiendas naturistas y droguerías en línea; cuando no hay otra bodega, '
               'la competencia mayorista se ESTIMA como el 55% de la tienda más barata. Sugerido: deja 15.000 al dropshipper para flete y su margen. '
               'Ganancia = precio − costo de bodega. No descuenta comisiones de Dropi, devoluciones ni publicidad.')
    base = f'{dest}/Lumina_Health_Precios_FINAL_{hoy}'

    # ---------------- Excel ----------------
    wb = xlsxwriter.Workbook(base + '.xlsx')
    VERDE, VERDE_C, ROJO_C, AMAR_C, AZUL_C, GRIS = '#0b3d2e', '#d3efdf', '#f8d6d2', '#fbe9c2', '#dbe7f6', '#eef3f0'
    F = lambda **k: wb.add_format({'font_name': 'Arial', 'font_size': 10, 'valign': 'vcenter', 'border': 1, 'border_color': '#c3d1c9', **k})
    T = lambda **k: wb.add_format({'font_name': 'Arial', **k})  # sin borde: títulos y notas
    tit, h2 = T(bold=True, font_size=18, font_color=VERDE), T(bold=True, font_size=12, font_color=VERDE)
    sub = T(font_size=10, font_color='#2b3a33', text_wrap=True, valign='top')
    hd = lambda color: F(bold=True, font_color='white', bg_color=color, text_wrap=True, align='center')
    HD, HD_ANT, HD_COMP, HD_ID = hd(VERDE), hd('#8a5a00'), hd('#1f4e8c'), hd('#3d4d45')
    COP = '$ #,##0'
    txt, etq = F(), F(bold=True, bg_color=GRIS)
    cop, copb, pct, num = F(num_format=COP), F(num_format=COP, bold=True), F(num_format='0.0%'), F(num_format='#,##0', align='center')
    kv, kc, kp = F(num_format='#,##0', bold=True, font_size=11), F(num_format=COP, bold=True, font_size=11), F(num_format='0.0%', bold=True, font_size=11)
    kc_v = F(num_format=COP, bold=True, font_size=11, bg_color=VERDE_C)
    # convención de modelo financiero: letra azul + fondo amarillo = supuesto que se puede cambiar; letra verde = dato que viene de otra hoja
    inp_c = F(num_format=COP, bold=True, font_size=11, font_color='#0000FF', bg_color='#FFF2CC')
    inp_n = F(num_format='#,##0', bold=True, font_size=11, font_color='#0000FF', bg_color='#FFF2CC', align='center')
    enlace = F(num_format=COP, bold=True, font_size=11, font_color='#008000')
    L = xlsxwriter.utility.xl_col_to_name
    PP, PY = "'Precios por producto'!", "'Proyección y deuda'!"
    R = 3; pri, ult = R + 2, R + 1 + N   # filas de Excel (desde 1) donde están los productos
    col = lambda c: f'{PP}${L(c)}${pri}:${L(c)}${ult}'
    s, h, y, al = (wb.add_worksheet(n) for n in ('Resumen', 'Precios por producto', 'Proyección y deuda', 'Alertas'))

    # --- hoja: Precios por producto ---
    COLS = [('Código', 9, txt, HD_ID), ('ID Dropi', 10, txt, HD_ID), ('Producto', 46, txt, HD_ID), ('Laboratorio', 16, txt, HD_ID), ('Estado', 8, txt, HD_ID),
            ('Nos cuesta (bodega)', 12, copb, HD_ID),
            ('Precio ANTES', 12, cop, HD_ANT), ('Ganancia ANTES', 12, cop, HD_ANT), ('Margen ANTES', 9, pct, HD_ANT), ('Sugerido ANTES', 12, cop, HD_ANT),
            ('Precio NUEVO', 12, copb, HD), ('Ganancia NUEVA', 12, copb, HD), ('Ganancia neta (menos bolsa)', 12, cop, HD), ('Margen NUEVO', 9, pct, HD),
            ('Sugerido NUEVO', 12, cop, HD), ('Baja $', 11, copb, HD), ('Baja %', 8, pct, HD),
            ('Competencia mayorista', 13, cop, HD_COMP), ('Fuente del dato', 21, txt, HD_COMP), ('Quién', 18, txt, HD_COMP), ('Tienda más barata (público)', 13, cop, HD_COMP),
            ('Nosotros vs. competencia', 13, cop, HD_COMP), ('Por qué queda ahí', 34, txt, HD_ID)]
    h.write(0, 0, 'Lumina Health · Precios nuevos por producto', tit)
    h.merge_range(1, 0, 1, 14, REGLA, sub); h.set_row(1, 30)
    for c, (t, w, fmt, hf) in enumerate(COLS): h.write(R, c, t, hf); h.set_column(c, c, w)
    h.set_row(R, 42)
    for i, f in enumerate(filas):
        r, n = R + 1 + i, R + 2 + i
        vals = f[:6] + [f[6], (f'=G{n}-F{n}', f[7]), (f'=IF(G{n}=0,0,H{n}/G{n})', f[7] / f[6]), f[8],
                        f[9], (f'=K{n}-F{n}', f[10]), (f'=L{n}-{PY}$B$5', f[10] - BOLSA), (f'=IF(K{n}=0,0,L{n}/K{n})', f[10] / f[9]), f[11],
                        (f'=G{n}-K{n}', f[6] - f[9]), (f'=IF(G{n}=0,0,P{n}/G{n})', (f[6] - f[9]) / f[6]),
                        f[12], f[13], f[14], f[15], (f'=IF(R{n}="","",K{n}-R{n})', '' if f[12] is None else f[9] - f[12]), f[16]]
        for c, v in enumerate(vals):
            if v is None or v == '': h.write_blank(r, c, None, COLS[c][2])
            elif isinstance(v, tuple): h.write_formula(r, c, v[0], COLS[c][2], v[1])   # valor en caché: LibreOffice no recalcula al abrir
            else: h.write(r, c, v, COLS[c][2])
    rng = lambda c: f'{L(c)}{pri}:{L(c)}{ult}'
    relleno = lambda color: wb.add_format({'bg_color': color})
    h.conditional_format(rng(11), {'type': 'cell', 'criteria': '>=', 'value': 4000, 'format': relleno(VERDE_C)})
    h.conditional_format(rng(11), {'type': 'cell', 'criteria': '<', 'value': 4000, 'format': relleno(AMAR_C)})
    h.conditional_format(rng(15), {'type': 'cell', 'criteria': '>', 'value': 0, 'format': relleno(VERDE_C)})
    h.conditional_format(rng(15), {'type': 'cell', 'criteria': '<', 'value': 0, 'format': relleno(ROJO_C)})
    h.conditional_format(rng(21), {'type': 'formula', 'criteria': f'=AND(ISNUMBER($V{pri}),$V{pri}>0,LEFT($S{pri},6)="Bodega")', 'format': relleno(ROJO_C)})   # solo con dato real; y un texto vacío no es "mayor que 0"
    h.conditional_format(rng(21), {'type': 'formula', 'criteria': f'=AND(ISNUMBER($V{pri}),$V{pri}<=0,LEFT($S{pri},6)="Bodega")', 'format': relleno(VERDE_C)})
    h.conditional_format(rng(18), {'type': 'text', 'criteria': 'begins with', 'value': 'Estimado', 'format': relleno(AMAR_C)})
    h.conditional_format(rng(18), {'type': 'text', 'criteria': 'begins with', 'value': 'Bodega', 'format': relleno(AZUL_C)})
    h.freeze_panes(R + 1, 3); h.autofilter(R, 0, R + N, len(COLS) - 1)

    # --- hoja: Proyección y deuda ---
    y.set_column(0, 0, 50); y.set_column(1, 6, 17)
    y.write(0, 0, 'Lumina Health · La deuda y lo que queda al mes', tit)
    y.merge_range(1, 0, 1, 6, 'Celdas AMARILLAS con letra azul = supuestos que pueden cambiar: todo lo demás se recalcula solo. '
                  'La bolsa sale de nuestra ganancia; no está en el precio.', sub)
    y.write(3, 0, 'Ganancia promedio por venta (viene de la lista de precios)', etq); y.write_formula(3, 1, f'=ROUND(AVERAGE({col(11)}),0)', enlace, prom)
    for r, (t, v, fmt) in enumerate([('Costo de la bolsa por pedido', BOLSA, inp_c), ('Días de venta en el mes', DIAS, inp_n),
                                     ('Deuda a pagar en el mes', DEUDA, inp_c), ('Ganancia mínima por producto (la regla)', MIN, inp_c)], 4):
        y.write(r, 0, t, etq); y.write(r, 1, v, fmt)
    y.write(8, 0, 'Ganancia NETA por venta (promedio − bolsa)', etq); y.write_formula(8, 1, '=B4-B5', kc_v, neta)
    y.write(9, 0, 'Ganancia NETA mínima por venta (mínima − bolsa)', etq); y.write_formula(9, 1, '=B8-B5', kc, neta_min)
    y.write_row(11, 0, ['PAGAR LA DEUDA', 'Con la ganancia promedio', 'Si todo se vende a la mínima'], HD); y.set_row(11, 30)
    y.write(12, 0, 'Ventas necesarias en el mes', etq)
    y.write_formula(12, 1, '=ROUNDUP(B7/B9,0)', kv, techo_(DEUDA / neta)); y.write_formula(12, 2, '=ROUNDUP(B7/B10,0)', kv, techo_(DEUDA / neta_min))
    y.write(13, 0, 'Ventas necesarias por día', etq)
    y.write_formula(13, 1, '=ROUNDUP(B7/B9/B6,0)', kv, techo_(DEUDA / neta / DIAS)); y.write_formula(13, 2, '=ROUNDUP(B7/B10/B6,0)', kv, techo_(DEUDA / neta_min / DIAS))
    y.write_row(15, 0, ['VENTAS AL DÍA', 'Ventas en el mes', 'Ganancia bruta (mes)', 'Costo de las bolsas (mes)', 'Ganancia NETA (mes)',
                        'Neta después de pagar la deuda', 'Días para juntar la deuda'], HD); y.set_row(15, 30)
    for i, v in enumerate(ESC, 16):
        n, q = i + 1, v * DIAS
        y.write(i, 0, v, inp_n)
        y.write_formula(i, 1, f'=A{n}*$B$6', num, q); y.write_formula(i, 2, f'=B{n}*$B$4', cop, q * prom); y.write_formula(i, 3, f'=B{n}*$B$5', cop, q * BOLSA)
        y.write_formula(i, 4, f'=C{n}-D{n}', kc_v, q * neta); y.write_formula(i, 5, f'=E{n}-$B$7', cop, q * neta - DEUDA)
        y.write_formula(i, 6, f'=ROUNDUP($B$7/(A{n}*$B$9),0)', num, techo_(DEUDA / (v * neta)))
    ch = wb.add_chart({'type': 'column'})
    fuente = {'name': 'Arial', 'size': 9, 'color': '#666666'}
    ch.add_series({'name': 'Ganancia neta al mes', 'categories': ['Proyección y deuda', 16, 0, 19, 0], 'values': ['Proyección y deuda', 16, 4, 19, 4],
                   'fill': {'color': '#257de0'}, 'gap': 200, 'data_labels': {'value': True, 'num_format': COP, 'font': {'name': 'Arial', 'size': 9, 'color': '#191919'}}})
    ch.set_title({'name': 'Ganancia neta al mes según las ventas diarias (ya sin las bolsas)', 'name_font': {'name': 'Arial', 'size': 11, 'color': '#191919'}, 'overlay': False})
    ch.set_legend({'none': True})
    ch.set_x_axis({'name': 'Ventas al día', 'name_font': fuente, 'num_font': fuente, 'line': {'color': '#c2c2c2'}})
    ch.set_y_axis({'num_format': COP, 'num_font': fuente, 'line': {'none': True}, 'major_gridlines': {'visible': True, 'line': {'color': '#e7e7e7', 'width': 0.75}}})
    ch.set_chartarea({'border': {'none': True}}); ch.set_size({'width': 760, 'height': 300})
    y.insert_chart('A22', ch)
    y.merge_range(38, 0, 42, 6, 'Cómo leerlo. La ganancia promedio supone que se vende un poco de todo el catálogo; si lo que más sale es lo de 3.000, mirar la columna '
                  '"Si todo se vende a la mínima". ' + FUENTES, sub)

    # --- hoja: Alertas ---
    ALERTAS = [('Otra bodega vende bajo nuestro costo', ROJO_C, 'Negociar el costo con el proveedor o no competir aquí: ni vendiendo sin ganancia la alcanzamos.',
                [(f[0], f[2], f[3], f[5], f[9], f[12], f[14]) for f in bajo_costo]),
               ('Más caros que otra bodega (dato real)', AMAR_C, 'Es el costo de sostener los 3.000 mínimos. Si el producto se mueve, pedir mejor costo al proveedor.',
                [(f[0], f[2], f[3], f[5], f[9], f[12], f[14]) for f in mas_caros]),
               ('Costo menor a 5.000: los 3.000 lo dejan caro', AZUL_C, 'Venderlo por caja o display. Suelto, con flete de 15.000, casi ningún dropshipper lo mueve.',
                [(f[0], f[2], f[3], f[5], f[9], f[15], 'Tienda más barata al público' if f[15] else '') for f in sobres]),
               ('Cruce dudoso con tienda (no se usó)', GRIS, 'La publicación parece otra presentación. Revisar a mano antes de usar ese precio.',
                [(c, nom, por_sku[c][3], costo, por_sku[c][9], tienda, titulo) for c, nom, costo, tienda, titulo, _ in dudosos]),
               ('Sin costo de bodega (no se tocó)', GRIS, 'Pedir el costo a bodega. Sigue con el precio que tiene hoy en Dropi (columna Precio NUEVO).',
                [(p['sku'], p['name'], '', None, int(float(p['sale_price'])), None, '') for p in sin_costo])]
    al.write(0, 0, 'Lumina Health · Alertas: lo que hay que mirar a mano', tit)
    al.merge_range(1, 0, 1, 8, 'No son errores de cálculo: son productos donde la regla se cumple pero el resultado merece una decisión. Filtren por "Tipo de alerta".', sub)
    for c, (t, w) in enumerate([('Tipo de alerta', 42), ('Código', 9), ('Producto', 44), ('Laboratorio', 16), ('Nos cuesta', 12), ('Precio NUEVO', 12),
                                ('Precio de referencia', 13), ('Referencia: quién / qué', 40), ('Diferencia (nuevo − referencia)', 14), ('Qué hacer', 80)]):
        al.write(R, c, t, HD_ID); al.set_column(c, c, w)
    al.set_row(R, 42)
    r = R + 1
    for tipo, color, hacer, items in ALERTAS:
        ft = F(bold=True, bg_color=color)
        for cod, nom, lab_, costo, nuevo, ref, quien in items:
            n = r + 1
            al.write(r, 0, tipo, ft); al.write(r, 1, cod, txt); al.write(r, 2, nom, txt); al.write(r, 3, lab_, txt); al.write(r, 7, quien, txt); al.write(r, 9, hacer, txt)
            for c, v in ((4, costo), (5, nuevo), (6, ref)): al.write(r, c, v, cop) if v is not None else al.write_blank(r, c, None, cop)
            al.write_formula(r, 8, f'=IF(OR(F{n}="",G{n}=""),"",F{n}-G{n})', copb, '' if nuevo is None or ref is None else nuevo - ref)
            r += 1
    n_alertas = r - R - 1
    al.freeze_panes(R + 1, 3); al.autofilter(R, 0, r - 1, 9)

    # --- hoja: Resumen ---
    s.set_column(0, 0, 56); s.set_column(1, 2, 14); s.set_column(3, 3, 3); s.set_column(4, 4, 28); s.set_column(5, 9, 22)
    s.write(0, 0, 'Lumina Health · Resumen de los precios nuevos', tit)
    s.merge_range(1, 0, 1, 9, REGLA, sub); s.set_row(1, 30)
    tot = f'COUNTA({col(0)})'
    r = 3; s.write(r, 0, 'Lo principal', h2)
    principal = [('Productos recalculados', f'={tot}', kv, N),
                 ('Bajan de precio', f'=COUNTIF({col(15)},">0")', kv, sum(b > 0 for b in BJ)),
                 ('Suben de precio', f'=COUNTIF({col(15)},"<0")', kv, sum(b < 0 for b in BJ)),
                 ('Ganancia promedio ANTES (precio − costo)', f'=AVERAGE({col(7)})', kc, media(GA)),
                 ('Ganancia promedio NUEVA (precio − costo)', f'=AVERAGE({col(11)})', kc_v, media(G)),
                 ('Ganancia neta promedio (ya sin la bolsa)', f'=AVERAGE({col(12)})', kc_v, media(G) - BOLSA),
                 ('Baja promedio por producto', f'=AVERAGE({col(15)})', kc, media(BJ)),
                 ('Ventas al día para pagar la deuda (ver Proyección y deuda)', f'={PY}B14', kv, techo_(DEUDA / neta / DIAS)),
                 ('Alertas para revisar a mano (ver hoja Alertas)', f'=COUNTA(Alertas!$A${R + 2}:$A${R + 1 + n_alertas})', kv, n_alertas)]
    for t, fo, fmt, v in principal:
        r += 1; s.write(r, 0, t, etq); s.write_formula(r, 1, fo, fmt, v)

    def tabla(r, titulo, cab, items):
        """items: (etiqueta, formato_etiqueta, criterio_fórmula_B, valor). Columna C = % del catálogo. -> siguiente fila libre"""
        s.write(r, 0, titulo, h2); r += 1
        s.write_row(r, 0, [cab, 'Productos', '% del catálogo'], HD)
        for t, ft, fo, v in items:
            r += 1; s.write(r, 0, t, ft); s.write_formula(r, 1, fo.replace('{A}', f'A{r + 1}'), kv, v); s.write_formula(r, 2, f'=B{r + 1}/{tot}', kp, v / N)
        return r + 2

    r = tabla(r + 2, 'Cómo quedó la ganancia', 'Ganancia por producto',
              [(g, F(num_format=COP, bold=True, bg_color=AMAR_C if g == MIN else VERDE_C), f'=COUNTIF({col(11)},{{A}})', G.count(g)) for g in (3000, 4000, 5000)])
    motivos = collections.Counter(f[16] for f in filas)
    r = tabla(r, 'Por qué queda cada precio', 'Motivo', [(m, txt, f'=COUNTIF({col(22)},{{A}})', k) for m, k in motivos.most_common()])
    r = tabla(r, 'Frente a la competencia', 'Dato que tenemos',
              [('Con precio REAL de otra bodega en Dropi', F(bg_color=AZUL_C), f'=COUNTIF({col(18)},"Bodega*")', len(real)),
               ('     de esos, quedamos igual o más baratos', F(bg_color=VERDE_C), f'=COUNTIFS({col(18)},"Bodega*",{col(21)},"<=0")', sum(f[9] <= f[12] for f in real)),
               ('     de esos, seguimos más caros', F(bg_color=ROJO_C), f'=COUNTIFS({col(18)},"Bodega*",{col(21)},">0")', sum(f[9] > f[12] for f in real)),
               ('Con competencia ESTIMADA desde tiendas', F(bg_color=AMAR_C), f'=COUNTIF({col(18)},"Estimado*")', sum(f[13].startswith('Estimado') for f in filas)),
               ('Sin dato de competencia', txt, f'=COUNTIF({col(18)},"Sin dato")', sum(f[13] == 'Sin dato' for f in filas))])
    fin_izq = r
    # por laboratorio, a la derecha
    s.write(3, 4, 'Por laboratorio', h2)
    s.write_row(4, 4, ['Laboratorio', 'Productos', 'Costo promedio', 'Ganancia ANTES (prom.)', 'Ganancia NUEVA (prom.)', 'Baja promedio'], HD)
    labs = sorted({f[3] for f in filas})
    for r, lb in enumerate(labs, 5):
        g = [f for f in filas if f[3] == lb]; n = r + 1
        s.write(r, 4, lb, txt); s.write_formula(r, 5, f'=COUNTIF({col(3)},$E{n})', num, len(g))
        for c, src, v in ((6, 5, media([f[5] for f in g])), (7, 7, media([f[7] for f in g])), (8, 11, media([f[10] for f in g])), (9, 15, media([f[6] - f[9] for f in g]))):
            s.write_formula(r, c, f'=AVERAGEIF({col(3)},$E{n},{col(src)})', cop, v)
    r = 5 + len(labs); s.write(r, 4, 'Todo el catálogo', etq); s.write_formula(r, 5, f'={tot}', kv, N)
    for c, src, v in ((6, 5, media([f[5] for f in filas])), (7, 7, media(GA)), (8, 11, media(G)), (9, 15, media(BJ))): s.write_formula(r, c, f'=AVERAGE({col(src)})', kc, v)
    r = max(fin_izq, r + 2)
    s.merge_range(r, 0, r + 6, 9, 'Colores. En "Ganancia NUEVA": AMARILLO = 3.000 (el mínimo), VERDE = 4.000 o 5.000. En "Baja": VERDE = bajó. '
                  'En "Nosotros vs. competencia": VERDE = igual o más baratos, ROJO = más caros (solo se colorea cuando el dato es real; contra un estimado queda sin color). En "Fuente del dato": AZUL = precio real de otra bodega en Dropi, '
                  'AMARILLO = estimado desde tiendas (verificar antes de confiar).\n' + FUENTES, sub)
    s.activate()
    wb.close()

    # ---------------- PDF ----------------
    e = html.escape
    ps = lambda v: '—' if v is None else ('−' if v < 0 else '') + '$ ' + f'{abs(round(v)):,}'.replace(',', '.')
    nm = lambda v: f'{v:,}'.replace(',', '.')
    pc = lambda v: f'{v:.1%}'.replace('.', ',')
    tile = lambda v, t, c='': f'<div class="t {c}"><b>{v}</b><span>{t}</span></div>'
    seg = [('good', '✓ Igual o más baratos', sum(f[9] <= f[12] for f in real)), ('warn', '! Hasta 2.000 más caros', sum(0 < f[9] - f[12] <= 2000 for f in real)),
           ('crit', '✕ Más de 2.000 más caros', sum(f[9] - f[12] > 2000 for f in real))]
    assert sum(k for _, _, k in seg) == len(real)
    gan_tabla = ''.join(f'<tr><td>{ps(g)}</td><td>{nm(G.count(g))}</td><td>{pc(G.count(g) / N)}</td><td class="iz">{t}</td></tr>' for g, t in
                        ((3000, 'El mínimo. Competencia más barata, sin dato de mercado o precio ya justo.'), (4000, 'Seguimos bajo el mercado con holgura.'),
                         (5000, 'Muy por debajo del mercado: el dropshipper sigue vendiendo bajo la tienda más barata.')))
    mx = ESC[-1] * DIAS * neta
    barras = ''.join(f'<div class="br"><span>{v} ventas al día</span><div><i style="width:{v * DIAS * neta / mx * 72:.1f}%"></i><b>{ps(v * DIAS * neta)}</b></div></div>' for v in ESC)
    esc_tabla = ''.join(f'<tr><td>{v}</td><td>{nm(v * DIAS)}</td><td>{ps(v * DIAS * prom)}</td><td>{ps(v * DIAS * BOLSA)}</td><td class="n">{ps(v * DIAS * neta)}</td>'
                        f'<td>{ps(v * DIAS * neta - DEUDA)}</td><td>{techo_(DEUDA / (v * neta))}</td></tr>' for v in ESC)
    al_fila = lambda f: (f'<tr><td>{f[0]}</td><td class="iz">{e(f[2])}</td><td>{ps(f[5])}</td><td>{ps(f[12])}<small>{e(f[14])}</small></td><td class="n">{ps(f[9])}</td>'
                         f'<td class="r">+{ps(f[9] - f[12])[2:]}</td></tr>')
    al_cab = '<thead><tr><th>Código</th><th>Producto</th><th>Nos cuesta</th><th>La otra bodega lo vende a</th><th>Nuestro precio nuevo</th><th>Quedamos más caros por</th></tr></thead>'
    TOP = 15
    veces = lambda f: f'{f[9] / f[5]:.1f}'.replace('.', ',') + ' veces'
    sob_filas = ''.join(f'<tr><td>{f[0]}</td><td class="iz">{e(f[2])}</td><td>{ps(f[5])}</td><td class="n">{ps(f[9])}</td><td>{veces(f)}</td><td>{ps(f[15])}</td></tr>' for f in sobres)

    def tr(f):
        vs = None if f[12] is None else f[9] - f[12]
        cls = 'az' if f[13].startswith('Bodega') else 'am' if f[13].startswith('Estimado') else ''
        return (f'<tr><td>{f[0]}</td><td class="iz">{e(f[2])}</td><td>{ps(f[5])}</td><td class="a">{ps(f[6])}</td><td class="a">{ps(f[7])}</td>'
                f'<td class="n">{ps(f[9])}</td><td class="{"g" if f[10] > MIN else "n"}">{ps(f[10])}</td><td class="b">{ps(f[6] - f[9])} <small>{(f[6] - f[9]) / f[6]:.0%}</small></td>'
                f'<td>{ps(f[11])}</td><td class="{cls}">{ps(f[12])}<small>{"real Dropi" if cls == "az" else "estimado" if cls == "am" else ""}</small></td>'
                f'<td class="{"" if vs is None else "e" if cls == "am" else "r" if vs > 0 else "v"}">{"—" if vs is None else ("+" if vs > 0 else "") + ps(vs)}</td></tr>')

    cabp = ('<thead><tr><th>Código</th><th>Producto</th><th>Nos cuesta</th><th class="ha">Precio antes</th><th class="ha">Ganancia antes</th><th>Precio nuevo</th>'
            '<th>Ganancia nueva</th><th>Baja</th><th>Sugerido nuevo</th><th class="hc">Competencia mayorista</th><th class="hc">Nosotros vs. comp.</th></tr></thead>')
    secs = ''.join(f'<h3>{e(lb)} <span>{sum(f[3] == lb for f in filas)} productos</span></h3><table class="p">{cabp}<tbody>{"".join(tr(f) for f in filas if f[3] == lb)}</tbody></table>'
                   for lb in labs)
    CSS = '''
@page{size:A4 landscape;margin:11mm 10mm}
*{box-sizing:border-box;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:root{--surface:#fff;--ink:#191919;--ink2:#555;--grid:#e7e7e7;--axis:#c2c2c2;--brand:#0b3d2e;--series-1:#257de0;--good:#0aac23;--warn:#fbb315;--crit:#dc3c3d}
body{font:9pt/1.35 "Noto Sans","DejaVu Sans",system-ui,sans-serif;color:var(--ink);background:var(--surface)}
h1{font-size:23pt;line-height:1.1;color:var(--brand)}h2{font-size:14pt;color:var(--brand);margin:0 0 2mm;break-after:avoid}
h3{font-size:12.5pt;margin:6mm 0 2mm;break-after:avoid;color:var(--brand)}h3 span{font-size:9pt;font-weight:400;color:var(--ink2)}
.sub{font-size:10pt;color:var(--ink2);margin:1.5mm 0 4mm}.pg{break-before:page}.nota{font-size:8.6pt;color:var(--ink2);margin-top:2.5mm}
.regla{border:.3mm solid var(--grid);border-left:1.6mm solid var(--brand);border-radius:2mm;padding:3mm 4mm;margin-bottom:4mm;font-size:10pt}
.regla ol{margin-left:5mm}.regla li{margin:.6mm 0}
.ts{display:flex;gap:3mm;margin-bottom:5mm}.t{flex:1;border:.3mm solid var(--grid);border-radius:2mm;padding:3mm 3.5mm}
.t b{display:block;font-size:19pt;line-height:1.15;font-weight:600}.t span{font-size:8.6pt;color:var(--ink2)}.t.k{background:#eef6f1;border-color:#bfdccb}
.dos{display:flex;gap:8mm}.dos>div{flex:1}
table{width:100%;border-collapse:collapse}thead{display:table-header-group}tr{break-inside:avoid}
th{background:var(--brand);color:#fff;font-size:7.8pt;font-weight:600;text-align:right;padding:1.6mm 1.5mm;vertical-align:bottom}
th.ha{background:#8a5a00}th.hc{background:#1f4e8c}th:nth-child(-n+2){text-align:left}
td{padding:1.25mm 1.5mm;border-bottom:.25mm solid var(--grid);text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
td:first-child{text-align:left;color:var(--ink2)}td.iz{text-align:left;white-space:normal}
table.p td:nth-child(2){width:27%}table.p tbody tr:nth-child(even),table.z tbody tr:nth-child(even){background:#f6f8f7}
small{display:block;font-size:6.9pt;color:var(--ink2);font-weight:400}
td.a{color:#6b4600}td.n{font-weight:700}td.g{font-weight:700;background:#d3efdf}td.b{font-weight:700}td.az{background:#dbe7f6}td.am{background:#fbe9c2}
td.r{color:#a3180f;font-weight:700}td.e{color:var(--ink2)}td.v{color:#0a6b2c;font-weight:700}
.seg{display:flex;gap:2px;height:28px;margin:2mm 0}.seg i{font-style:normal;border-radius:4px;color:#fff;font-weight:600;font-size:9pt;padding:0 2.5mm;line-height:28px;overflow:visible;white-space:nowrap}
.seg .good{background:var(--good)}.seg .warn{background:var(--warn);color:#0b0b0b}.seg .crit{background:var(--crit)}
.leg{list-style:none;display:flex;gap:6mm;font-size:9pt;margin-top:1.5mm}.leg s{display:inline-block;width:3mm;height:3mm;border-radius:.6mm;margin-right:1.5mm;vertical-align:-.3mm}
.leg .good{background:var(--good)}.leg .warn{background:var(--warn)}.leg .crit{background:var(--crit)}
.bars{border-left:.3mm solid var(--axis);padding:1mm 0;margin:2mm 0 1mm 30mm}.br{display:flex;align-items:center;height:9mm;position:relative}
.br span{position:absolute;left:-30mm;width:28mm;text-align:right;font-size:9pt;color:var(--ink2)}.br div{flex:1;display:flex;align-items:center}
.br i{display:block;height:20px;background:var(--series-1);border-radius:0 4px 4px 0}.br b{margin-left:2mm;font-size:10pt;font-weight:600}
'''
    doc = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Lumina Health · Precios nuevos</title><style>{CSS}</style>
<h1>Lumina Health · Precios nuevos</h1>
<p class="sub">{hoy:%d/%m/%Y} · Propuesta final para revisar. <b>Nada de esto está subido a Dropi todavía.</b></p>
<div class="regla"><b>La regla, en cuatro líneas</b><ol>
<li>Todo producto gana <b>mínimo 3.000</b> (precio − lo que nos cuesta), aunque quedemos más caros que otra bodega.</li>
<li>Sube a <b>4.000 o 5.000</b> solo si seguimos por debajo de la otra bodega y el dropshipper aún puede vender bajo la tienda más barata.</li>
<li>La <b>bolsa de 500</b> sale de nuestra ganancia. No se le suma al precio.</li>
<li>El sugerido deja 15.000 al dropshipper para flete y su margen.</li></ol></div>
<div class="ts">{tile(nm(N), 'productos con precio nuevo')}{tile(ps(media(GA)), 'ganancia promedio ANTES')}{tile(ps(media(G)), 'ganancia promedio NUEVA', 'k')}
{tile(ps(neta), 'ganancia neta por venta, ya sin la bolsa', 'k')}{tile(ps(media(BJ)), 'baja promedio del precio')}{tile(nm(n_alertas), 'alertas para revisar a mano')}</div>
<div class="dos"><div><h2>Cómo quedó la ganancia</h2>
<table class="z"><thead><tr><th>Ganancia</th><th>Productos</th><th>% del catálogo</th><th style="text-align:left">Cuándo</th></tr></thead><tbody>{gan_tabla}</tbody></table>
<p class="nota">{nm(sum(f[13] == "Sin dato" for f in filas))} productos no tienen dato de competencia y quedan en 3.000 por seguridad.</p></div>
<div><h2>Frente a otra bodega de Dropi</h2>
<p>De los {len(real)} productos donde conocemos el precio real de otra bodega:</p>
<div class="seg">{"".join(f'<i class="{c}" style="flex:{k}">{k / len(real):.0%}</i>' for c, _, k in seg if k)}</div>
<ul class="leg">{"".join(f'<li><s class="{c}"></s>{e(t)}: <b>{k}</b></li>' for c, t, k in seg)}</ul>
<p class="nota">Dato de las otras bodegas: 26/11. En {len(bajo_costo)} de esos productos la otra bodega vende por debajo de lo que nos cuesta a nosotros (ver Alertas).</p></div></div>

<div class="pg"><h1>La deuda y lo que queda al mes</h1>
<p class="sub">Cada venta deja en promedio {ps(prom)}; menos {ps(BOLSA)} de la bolsa quedan <b>{ps(neta)} netos</b>. Mes de {DIAS} días.</p>
<div class="ts">{tile(ps(DEUDA), 'deuda a pagar en el mes')}{tile(nm(techo_(DEUDA / neta)), 'ventas en el mes para pagarla', 'k')}{tile(nm(techo_(DEUDA / neta / DIAS)), 'ventas al día para pagarla', 'k')}
{tile(nm(techo_(DEUDA / neta_min)), 'ventas en el mes si todo se vende a 3.000')}{tile(f'{techo_(DEUDA / (ESC[0] * neta))} días', f'para juntar la deuda con {ESC[0]} ventas al día')}</div>
<h2>Ganancia neta al mes según las ventas diarias</h2><p class="nota" style="margin:0">Ya descontadas las bolsas. Antes de pagar la deuda.</p>
<div class="bars">{barras}</div>
<table class="z" style="margin-top:4mm"><thead><tr><th>Ventas al día</th><th>Ventas en el mes</th><th>Ganancia bruta</th><th>Costo de las bolsas</th><th>Ganancia NETA</th>
<th>Neta después de la deuda</th><th>Días para juntar la deuda</th></tr></thead><tbody>{esc_tabla}</tbody></table>
<p class="nota">La ganancia promedio supone que se vende un poco de todo el catálogo. No descuenta comisiones de Dropi, devoluciones ni publicidad: es lo que deja el producto, no la utilidad final.</p></div>

<div class="pg"><h1>Alertas: lo que hay que mirar a mano</h1>
<p class="sub">No son errores de cálculo. La regla se cumple, pero el resultado merece una decisión de ustedes.</p>
<h2>1. Otra bodega vende por debajo de nuestro costo · {len(bajo_costo)} productos</h2>
<p class="nota" style="margin:0 0 2mm">Aquí el problema es el precio al que compramos. Negociar con el proveedor o no competir en estos.</p>
<table class="z">{al_cab}<tbody>{"".join(map(al_fila, bajo_costo))}</tbody></table>
<h2 style="margin-top:6mm">2. Más caros que otra bodega · {len(mas_caros)} productos (los {min(TOP, len(mas_caros))} con mayor diferencia)</h2>
<p class="nota" style="margin:0 0 2mm">Es el costo de sostener los 3.000 mínimos. En {al_costo} de estos la otra bodega vende exactamente a lo que nos cuesta a nosotros. La lista completa está en la hoja Alertas del Excel.</p>
<table class="z">{al_cab}<tbody>{"".join(map(al_fila, mas_caros[:TOP]))}</tbody></table>
<h2 style="margin-top:6mm">3. Productos de menos de 5.000 de costo · {len(sobres)} productos</h2>
<p class="nota" style="margin:0 0 2mm">Con 3.000 de ganancia quedan a varias veces su costo. Sueltos casi no se mueven: mejor por caja o display.</p>
<table class="z"><thead><tr><th>Código</th><th>Producto</th><th>Nos cuesta</th><th>Precio nuevo</th><th>Precio frente al costo</th><th>Tienda más barata</th></tr></thead><tbody>{sob_filas}</tbody></table>
<p class="nota">Además: {len(dudosos)} cruces con tiendas que parecían otra presentación no se usaron, y {len(sin_costo)} productos sin costo de bodega no se tocaron. Están en la hoja Alertas.</p></div>

<div class="pg"><h1>Lista completa por laboratorio</h1>
<p class="sub">En «Competencia mayorista»: azul = precio real de otra bodega en Dropi, amarillo = estimado desde tiendas. En «Nosotros vs. comp.»: rojo con + = más caros, verde = igual o más baratos; en gris cuando la comparación es contra un estimado.
Ganancia nueva resaltada en verde = 4.000 o 5.000.</p>{secs}
<p class="nota" style="margin-top:5mm">{e(FUENTES)}</p></div></html>'''
    open(base + '.html', 'w', encoding='utf-8').write(doc)
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={os.path.abspath(base)}.pdf',
                    'file://' + os.path.abspath(base) + '.html'], check=True, capture_output=True, timeout=300)
    os.remove(base + '.html')
    print(f'{N} productos · {len(sin_costo)} sin costo · ganancia {dict(sorted(collections.Counter(G).items()))} · promedio {prom} · neta {neta} · '
          f'deuda: {techo_(DEUDA / neta)} ventas/mes · alertas {n_alertas} · {base}.xlsx y .pdf')

    # ---------------- tandas de «Actualización Masiva» de Dropi (formato oficial) y su reversa ----------------
    from actualizar_dropi import COLS as COLS_DROPI
    from excel_dropi import xlsx, BODEGA
    TANDAS = 4   # ~342 filas cada una: el tamaño ya probado el 03/12 (349)
    privado = lambda f: 'NO' if f[4] == 'Público' else 'SI'
    subir = [[f[1], '', f[17], BODEGA, f[9], f[11], privado(f)] for f in filas]
    volver = [[f[1], '', f[17], BODEGA, f[6], f[8], privado(f)] for f in filas]   # deja precio y sugerido como estaban antes de subir
    os.makedirs(f'{dest}/dropi', exist_ok=True)
    for viejo in os.listdir(f'{dest}/dropi'): os.remove(f'{dest}/dropi/{viejo}')
    tam = math.ceil(N / TANDAS)
    for nombre, datos in (('SUBIR', subir), ('REVERTIR', volver)):
        for k in range(TANDAS):
            lote = datos[k * tam:(k + 1) * tam]
            xlsx(f'{dest}/dropi/{nombre}_{k + 1}_de_{TANDAS}_{len(lote)}.xlsx', [COLS_DROPI] + lote)
    xlsx(f'{dest}/dropi/PRUEBA_3.xlsx', [COLS_DROPI] + subir[:3])
    json.dump({'filas': subir}, open(f'{dest}/dropi/filas_subida.json', 'w'))
    assert len({f[0] for f in subir}) == N and all(f[4] >= 4000 and f[5] >= f[4] + FLETE for f in subir)
    print('tandas:', sorted(os.listdir(f'{dest}/dropi')))
