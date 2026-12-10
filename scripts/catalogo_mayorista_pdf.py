"""Catálogo mayorista capilar + skincare para clientes B2B (pedido de AURA PRO Beauty, 09/12/2026).
Entrada: salida/catalogo_aura_2026-12-09/dropi_todo.json (volcado de Dropi) + productos_bodega.csv (costo).
Salida: PDF + CSV de revisión en salida/catalogo_aura_2026-12-09/."""
import csv, json, os, re, html, math, subprocess, datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(RAIZ, 'salida', 'catalogo_aura_2026-12-09')
IMG = os.path.join(RAIZ, 'salida', 'catalogo_aura_2026-12-09', 'img')
BODEGA = 1037502
MIN_MAYOR = 12

S = lambda *c: set(c)
GRUPOS = [  # (sección, subsección, skus o regex del nombre)
 ('Capilar', 'Shampoo', r'^(sobre )?sham'),
 ('Capilar', 'Bálsamos y acondicionadores', r'^(b[aá]lsamo|acond)'),
 ('Capilar', 'Tratamientos, mascarillas y peinado', r'^(tratamiento|sobre (tratam|mascarilla)|crema peinar|cera moldeadora|repolarizante)'),
 ('Capilar', 'Ampollas capilares', S()),  # cajas sin publicar en Dropi: AMPOLLAS
 ('Capilar', 'Tónicos y aceites capilares', S('BOT050', 'FRE251', 'LIS003', 'LIS098', 'LIS114', 'LIS087', 'LIS106', 'FRE228', 'LIS001', 'LIS002', 'FRE011', 'SIS049')),
 ('Capilar', 'Tintes y color', r'^tinte|^ablandador'),
 ('Skincare', 'Sérums faciales en aplicaciones', S('BOT035', 'BOT037', 'SIS001', 'SIS046', 'SIS047', 'SIS050', 'SIS078', 'SIS112', 'SIS114')),
 ('Skincare', 'Cuidado facial', S('LED004', 'LED005', 'LED006', 'LED008', 'LED009', 'LED010', 'LED011', 'LED012', 'LIS115', 'LIS105', 'LIS104',
     'FRE214', 'FRE231', 'BOT062', 'FRE098', 'BOT061', 'FRE050', 'FRE053', 'FRE054', 'SIS020', 'BOT054', 'HRB057', 'FUN079', 'FUN036')),
 ('Skincare', 'Protección solar', S('LED030', 'LED031', 'LED032', 'LED033', 'LED038', 'LED039', 'LED041', 'LED042', 'BOT031', 'BOT046', 'BOT071')),
 ('Skincare', 'Jabones artesanales', r'^jab[oó]n (?!l[ií]q|[ií]ntimo)|^jabon (?!liq)'),
 ('Skincare', 'Aceites corporales', S('FRE001', 'FRE002', 'FRE003', 'FRE004', 'FRE005', 'FRE007', 'FRE009', 'FRE012', 'FRE177', 'FUN070', 'FUN071')),
 ('Skincare', 'Cuidado corporal', S('LIS010', 'LIS011', 'LIS016', 'LIS123', 'LIS124', 'LIS127', 'LIS121', 'LIS103', 'LIS120', 'LIS019', 'LIS020', 'FRE174',
     'BOT039', 'BOT040', 'BOT041', 'MRL054', 'FRE051', 'BOT064', 'NTF027', 'SIS122', 'LED016', 'FRE207')),
 ('Nutricosmética', 'Cabello, piel y uñas', S('HTY008', 'HTY009', 'BIO038', 'BOT067', 'FRE204', 'FUN010', 'NLB053', 'NTF005', 'SIS006', 'SIS007', 'SIS008',
     'JQN103', 'FRE023', 'NMD032', 'BOT016', 'FRE036', 'FRE215', 'FUN045')),
]

# Cajas de ampollas que Juan mostró en el sistema de la bodega (09/12) y aún no están en Dropi: (ref, nombre, costo, existencia)
AMPOLLAS = [('COS022', 'Ampolla Capilar Placenta · caja', 37500, 40), ('COS023', 'Ampolla Capilar Placenta de Ovejo · caja', 37500, 40),
            ('COS024', 'Ampolla Capilar Embrión de Pato · caja', 37500, 24), ('COS025', 'Ampolla Capilar Semillas de Lino · caja', 37500, 19),
            ('COS026', 'Ampolla Capilar Ortiga · caja', 37500, 32), ('COS027', 'Ampolla Capilar Anticaída · caja', 36000, 5),
            ('COS028', 'Ampolla Capilar Vitamina E · caja', 37500, 39), ('LIS135', 'Ampolla Romero + Centella Lissia · caja', 42000, 7),
            ('LIS136', 'Ampolla Romero + Keratina + Biotina Lissia · caja', 42000, 8), ('LIS137', 'Ampolla Romero + Miel Lissia · caja', 42000, 7),
            ('LIS138', 'Ampolla Cebolla + Aminoácidos + Romero Lissia · caja', 42000, 4)]

# Existencia real en el sistema de la bodega (pantallazos del 09/12, 1:23 p. m.). Dropi publica 300 en todo, así que manda esta cuando la hay.
EXISTENCIA = {'LIS001': 80, 'LIS002': 231, 'LIS003': 176, 'LIS004': -10, 'LIS005': 5, 'LIS006': 135, 'LIS007': 42, 'LIS008': 3, 'LIS010': 27, 'LIS011': 16,
    'LIS012': 7, 'LIS013': 8, 'LIS016': 17, 'LIS019': 0, 'LIS020': 0, 'LIS021': 23, 'LIS022': -29, 'LIS023': 5, 'LIS024': -21, 'LIS025': 7, 'LIS026': 156,
    'LIS027': 3, 'LIS028': 8, 'LIS029': 6, 'LIS030': 38, 'LIS031': -24, 'LIS032': -14, 'LIS033': 13, 'LIS034': -9, 'LIS035': 226, 'LIS036': 12, 'LIS037': -14,
    'LIS038': 56, 'LIS039': 10, 'LIS040': -6, 'LIS041': 49, 'LIS042': 5, 'LIS043': 16, 'LIS044': 19, 'LIS045': 24, 'LIS046': 0, 'LIS047': -14, 'LIS048': 8,
    'LIS049': -2, 'LIS050': 13, 'LIS051': 3, 'LIS052': 25, 'LIS053': -38, 'LIS054': 49, 'LIS055': -3, 'LIS056': -3, 'LIS057': 6, 'LIS058': 3, 'LIS059': 13,
    'LIS060': 10, 'LIS061': -3, 'LIS062': -6, 'LIS063': -4, 'LIS064': -12, 'LIS065': 2, 'LIS066': 6, 'LIS067': 15, 'LIS068': -1, 'LIS069': -3, 'LIS070': -6,
    'LIS071': -16, 'LIS072': -14, 'LIS073': -1, 'LIS074': 2, 'LIS075': -13, 'LIS076': 30, 'LIS077': 30, 'LIS078': -191, 'LIS079': 0, 'LIS080': 60, 'LIS081': 0,
    'LIS082': 75, 'LIS083': 1, 'LIS084': -3, 'LIS085': -41, 'LIS086': 26, 'LIS087': 23, 'LIS088': 32, 'LIS089': 16, 'LIS090': 14, 'LIS091': 11, 'LIS092': 25,
    'LIS097': -3, 'LIS108': 2, 'LIS114': 87, 'LIS115': 1, 'LIS116': 94, 'LIS117': 198, 'LIS118': 245, 'LIS131': 237, 'LIS132': 0,
    'SIS001': 98, 'SIS046': -6, 'SIS047': -1, 'SIS050': 4, 'SIS078': 26}
EXISTENCIA.update({sku: ex for sku, _, _, ex in AMPOLLAS})


def grupo(p):
    for sec, sub, regla in GRUPOS:
        if (p['sku'] in regla) if isinstance(regla, set) else re.search(regla, p['name'], re.I):
            return sec, sub


def arriba900(x):
    """Sube al siguiente precio terminado en 900 (18.900, 24.900…)."""
    return int(math.ceil((x - 900) / 1000) * 1000 + 900)


def precio_detal(costo, sugerido, mayor):
    # 50 % sobre costo si cabe bajo el precio de mercado (sugerido de Dropi); si no, el piso de 45 %.
    # En los baratos el precio Dropi ya trae ganancia fija + embalaje: el detal queda al menos 10 % sobre el mayorista.
    k = 1.50 if arriba900(costo * 1.50) <= sugerido else 1.45
    return max(arriba900(costo * k), arriba900(mayor * 1.10)), k


def disponibilidad(sku):
    ex = EXISTENCIA.get(sku)
    if ex is None or ex >= 12: return 'ok', 'Disponible'
    if ex > 0: return 'poco', 'Última unidad' if ex == 1 else f'Últimas {ex} u.'
    return 'pedido', 'Bajo pedido'


def main():
    costos = {r['codigo']: int(r['precio_bodega']) for r in csv.DictReader(open(os.path.join(RAIZ, 'productos_bodega.csv'), encoding='utf-8'), delimiter=';') if r['precio_bodega'].isdigit()}
    prods = json.load(open(os.path.join(DIR, 'dropi_todo.json')))
    filas, sin_costo = [], []

    def agrega(sec, sub, id_, sku, nombre, c, mayor, sug):
        detal, _ = precio_detal(c, sug, mayor)
        pvp = sug if sug >= arriba900(detal * 1.15) else arriba900(detal * 1.25)  # el PVP siempre deja margen sobre el detal
        assert detal >= c * 1.45 and pvp > detal > mayor > c, (sku, c, mayor, detal, pvp)
        filas.append(dict(seccion=sec, sub=sub, id=id_, sku=sku, nombre=nombre, costo=c, mayor=mayor, detal=detal, pvp=pvp,
                          margen_detal=round(detal / c - 1, 3), margen_mayor=round(mayor / c - 1, 3), sugerido_dropi=sug,
                          disponibilidad=disponibilidad(sku)[1], existencia_bodega=EXISTENCIA.get(sku, '')))

    for p in prods:
        g = grupo(p)
        if not g or p['priv'] == 'true': continue
        c = costos.get(p['sku'])
        if not c: sin_costo.append(p['sku']); continue
        agrega(*g, p['id'], p['sku'], p['name'], c, int(p['sale']), int(p['sug']))
    for sku, nombre, c, ex in AMPOLLAS:  # mayorista = costo + 5.000 (regla de bodega); PVP de referencia 1,7× costo
        agrega('Capilar', 'Ampollas capilares', '', sku, nombre, c, c + 5000, arriba900(c * 1.7))
    orden = {(s, b): i for i, (s, b, _) in enumerate(GRUPOS)}
    filas.sort(key=lambda f: (orden[(f['seccion'], f['sub'])], f['nombre'].lower()))
    with open(os.path.join(DIR, 'revision_precios.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]), delimiter=';'); w.writeheader(); w.writerows(filas)
    print(len(filas), 'productos; sin costo:', sin_costo)
    print('detal por encima del sugerido de Dropi:', [(f['sku'], f['detal'], f['sugerido_dropi']) for f in filas if f['detal'] > f['sugerido_dropi']])
    pdf(filas)


FUENTES_FOTO = ['web/assets/img/{}.webp', 'salida/auditoria_imagenes/principal/{}_p.jpg', 'salida/nuevos/fotos/{}_1.jpg', 'salida/fotos_noche/{}_1.jpg',
                'salida/fotos470/{}_1.jpg', 'catalogo/competencia/caza_1207/img/{}_1.*', 'catalogo/competencia/caza_1207/scripts_B/stg/{}_1.*']


def foto(f):
    """Miniatura del producto: la de Dropi si es real; si Dropi tiene «foto pendiente», la primera foto propia que exista en el proyecto."""
    from PIL import Image
    import glob
    if f['id']:
        p = os.path.join(IMG, f['id'] + '.jpg')
        if os.path.exists(p):
            ref = Image.open(os.path.join(IMG, '2365904.jpg')).convert('L').resize((32, 32)).tobytes()  # 2365904 = foto pendiente de Dropi
            im = Image.open(p).convert('L').resize((32, 32)).tobytes()
            if sum(abs(a - b) for a, b in zip(im, ref)) / 1024 >= 6: return p
    dest = os.path.join(IMG, f'ref_{f["sku"]}.jpg')
    if os.path.exists(dest): return dest
    for patron in FUENTES_FOTO:
        hall = sorted(glob.glob(os.path.join(RAIZ, patron.format(f['sku']))))
        if hall:
            im = Image.open(hall[0]).convert('RGBA'); im.thumbnail((200, 200))
            lienzo = Image.new('RGB', (200, 200), 'white'); lienzo.paste(im, ((200 - im.width) // 2, (200 - im.height) // 2), im)
            lienzo.save(dest, quality=88); return dest
    return None


NOMBRE = [(r'\bShampo\b', 'Shampoo'), (r'\bCanabis\b', 'Cannabis'), (r'^Acondic?\b', 'Acondicionador'), (r'\bTratam\b', 'Tratamiento'),
          (r'\bKer-colg-sab\b', 'Keratina, Colágeno y Sábila'), (r'\bKerat-colg-sab\b', 'Keratina, Colágeno y Sábila'), (r'\bHialuronuco\b', 'Hialurónico'),
          (r'\bAcido\b', 'Ácido'), (r'\bBalsamo\b', 'Bálsamo'), (r'\bJabon\b', 'Jabón'), (r'\bLiq\b', 'Líquido'), (r'\bAntibac\b', 'Antibacterial'),
          (r'\bSob\b', 'Sobres'), (r'\bFco ?x', 'x'), (r'&', ' y '), (r'\s+', ' ')]


def limpio(nombre):
    for a, b in NOMBRE: nombre = re.sub(a, b, nombre)
    return nombre.strip()


pesos = lambda v: '$' + f'{v:,}'.replace(',', '.')

CSS = """
@font-face{font-family:Anton;src:url("file://FUENTES/anton-0.woff2")}
@font-face{font-family:Inter;src:url("file://FUENTES/inter-1.woff2");font-weight:100 900}
@font-face{font-family:Yellowtail;src:url("file://FUENTES/yellowtail-2.woff2")}
@page{size:A4;margin:0}
:root{--bg:#06291f;--bg2:#0b3d2e;--card:#0e4835;--line:#1f6b51;--y:#ffd23f;--m:#3cf0a0;--c:#ff7a59;--w:#fff;--t:#d4f7e6;--d:#06291f}
*{box-sizing:border-box;margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html,body{background:var(--bg)}
body{font:8.4pt/1.42 Inter,sans-serif;color:var(--w);font-feature-settings:"tnum","cv11"}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;background:var(--bg);padding:13mm 12mm 0;break-after:page}
.marca{font:400 13pt/1 Anton;letter-spacing:.05em;text-transform:uppercase;color:var(--w)}.marca i{font:400 1.55em/0 Yellowtail;color:var(--y);font-style:normal;text-transform:none;margin-right:.12em;letter-spacing:0}
.top{display:flex;align-items:center;justify-content:space-between;height:10mm;border-bottom:.35mm solid var(--line);margin-bottom:5mm}
.top .ruta{font:700 7pt Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--t)}.top .ruta b{color:var(--y)}
.top .bod{font:800 7.5pt Inter;letter-spacing:.06em;background:var(--y);color:var(--d);padding:1.3mm 2.6mm;border-radius:10mm}
.pie{position:absolute;left:12mm;right:12mm;bottom:7mm;display:flex;justify-content:space-between;align-items:center;font-size:6.8pt;color:var(--t);border-top:.35mm solid var(--line);padding-top:2.5mm}
.pie b{color:var(--w)}.pie .num{font:400 11pt/1 Anton;color:var(--y);letter-spacing:.04em}
/* portada */
.tapa{padding:16mm 15mm;background:radial-gradient(120% 70% at 100% 0%,#14774f 0%,rgba(20,119,79,0) 60%),var(--bg)}
.tapa .marca{font-size:17pt}
.tapa .para{margin-top:11mm;display:inline-block;font:800 7.5pt Inter;letter-spacing:.16em;text-transform:uppercase;color:var(--d);background:var(--m);padding:1.6mm 3.2mm;border-radius:10mm}
.tapa h1{font:400 58pt/.9 Anton;text-transform:uppercase;margin-top:6mm;letter-spacing:.005em}.tapa h1 em{font-style:normal;color:var(--y)}
.tapa .lead{font-size:11.5pt;line-height:1.5;color:var(--t);margin-top:7mm;max-width:150mm}.tapa .lead b{color:var(--w)}
.tira{display:grid;grid-template-columns:repeat(8,1fr);gap:3mm;margin-top:7mm}.tira div{aspect-ratio:1;background:#fff;border-radius:3mm;padding:1.5mm}.tira img{width:100%;height:100%;object-fit:contain}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:6mm}
.kpi{background:var(--card);border:.35mm solid var(--line);border-radius:3mm;padding:4mm}.kpi b{display:block;font:400 22pt/1 Anton;color:var(--y);letter-spacing:.01em}.kpi span{display:block;margin-top:1.6mm;font-size:7.6pt;line-height:1.35;color:var(--t)}
.indice{margin-top:6mm;display:grid;grid-template-columns:1fr 1fr;column-gap:8mm}
.indice h5{grid-column:1/-1;font:800 7pt Inter;letter-spacing:.16em;text-transform:uppercase;color:var(--m);margin-bottom:2mm}
.indice a{display:flex;align-items:baseline;gap:2mm;padding:1.25mm 0;border-bottom:.3mm solid var(--line);color:var(--w);text-decoration:none;font-size:8.6pt}
.indice a span{flex:1;font-weight:600}.indice a small{color:var(--t);font-size:7.4pt}.indice a b{font:400 10pt Anton;color:var(--y);min-width:6mm;text-align:right}
/* páginas de texto */
h2{font:400 30pt/.95 Anton;text-transform:uppercase;letter-spacing:.005em}h2 em{font-style:normal;color:var(--y)}
.sub2{font-size:9.4pt;color:var(--t);margin:2mm 0 4.5mm;max-width:160mm}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:3mm}
.card{background:var(--card);border:.35mm solid var(--line);border-radius:3mm;padding:3.6mm 4.4mm}
.card h4{font:800 8pt Inter;letter-spacing:.12em;text-transform:uppercase;color:var(--y);margin-bottom:2mm;display:flex;gap:2mm;align-items:center}
.card h4 i{font:400 11pt/1 Anton;font-style:normal;color:var(--d);background:var(--y);border-radius:50%;width:6mm;height:6mm;display:inline-grid;place-items:center}
.card p,.card li{font-size:8.3pt;color:var(--t)}.card b{color:var(--w)}.card ul{list-style:none}.card li{padding:1mm 0 1mm 4mm;position:relative}.card li:before{content:"";position:absolute;left:0;top:2.6mm;width:1.6mm;height:1.6mm;background:var(--m);border-radius:50%}
.wide{grid-column:1/-1}.hot{background:var(--y);border-color:var(--y)}.hot h4{color:var(--d)}.hot p,.hot li,.hot b{color:var(--d)}.hot li:before{background:var(--d)}
.pasos{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-top:1mm}.paso{background:var(--bg);border-radius:2.5mm;padding:3mm}.paso b{display:block;font:400 18pt/1 Anton;color:var(--m)}.paso span{display:block;margin-top:1.5mm;font-size:7.8pt;color:var(--t);line-height:1.35}.paso span b{display:inline;font:700 7.8pt/1.35 Inter;color:var(--w)}
.leyenda{display:grid;grid-template-columns:repeat(4,1fr);gap:2.5mm;margin-top:1mm}.leyenda div{border-left:1mm solid var(--m);padding:.5mm 0 .5mm 2.5mm;font-size:7.6pt;color:var(--t)}.leyenda div b{display:block;font-size:8.4pt;color:var(--w)}.leyenda .ly{border-color:var(--y)}
.big15{display:flex;gap:7mm;align-items:center;background:var(--y);color:var(--d);border-radius:4mm;padding:6mm 7mm;margin-bottom:4mm}
.big15 b{font:400 74pt/.8 Anton}.big15 div{font:800 15pt/1.15 Inter;text-transform:uppercase;letter-spacing:.01em}.big15 small{display:block;margin-top:2mm;font:500 9pt/1.45 Inter;text-transform:none;letter-spacing:0}
.contacto{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-top:3.5mm}.contacto div{background:var(--m);color:var(--d);border-radius:3mm;padding:3.5mm 4mm}.contacto b{display:block;font:400 15pt/1 Anton;letter-spacing:.02em}.contacto span{font:700 7pt Inter;letter-spacing:.12em;text-transform:uppercase}
/* catálogo */
.hero{height:40mm;margin-top:2mm;display:flex;flex-direction:column;justify-content:flex-end;padding-bottom:4mm;margin-bottom:3mm;border-bottom:1mm solid var(--y)}
.hero small{font:800 7.5pt Inter;letter-spacing:.18em;text-transform:uppercase;color:var(--m)}.hero h2{font-size:46pt}.hero p{font-size:9pt;color:var(--t);margin-top:1.5mm}
h3{height:10mm;display:flex;align-items:flex-end;gap:3mm;padding-bottom:1.6mm;font:400 15pt/1 Anton;text-transform:uppercase;letter-spacing:.02em;color:var(--w)}h3 span{font:700 7pt Inter;letter-spacing:.1em;color:var(--y);padding-bottom:.6mm}
.fila{display:grid;grid-template-columns:13mm 1fr 19mm 19mm 22mm 25mm 23mm;align-items:center;column-gap:2.4mm;height:12.4mm;padding:0 2mm;border-bottom:.3mm solid #144f3c}
.fila:nth-child(odd of .fila){background:#0a3729}
.cab{height:8mm;background:var(--bg2);border-radius:2mm 2mm 0 0;border-bottom:.5mm solid var(--y);font:800 6.2pt/1.15 Inter;letter-spacing:.1em;text-transform:uppercase;color:var(--t)}
.cab div:nth-child(n+4){text-align:right}.cab small{display:block;font-weight:600;letter-spacing:.02em;text-transform:none;color:var(--m);font-size:6.2pt}
.ft{width:11mm;height:11mm;background:#fff;border-radius:2mm;padding:.8mm;display:grid;place-items:center}.ft img{width:100%;height:100%;object-fit:contain}
.ft.sin{background:var(--card);border:.35mm solid var(--line);font:400 8pt Anton;color:var(--y)}
.nm{font-weight:700;font-size:8.2pt;line-height:1.22;color:var(--w)}.nm small{display:block;font-weight:500;font-size:6.6pt;color:#9fd9bd;letter-spacing:.03em;margin-top:.4mm}
.id{font:700 8pt Inter;color:var(--m);letter-spacing:.02em}.id.no{font:700 6.3pt/1.2 Inter;color:var(--y)}
.n{text-align:right;font-weight:700;font-size:8.6pt}.may{color:var(--d);background:var(--y);border-radius:1.6mm;padding:1.4mm 1.6mm;font-weight:900;font-size:9pt}
.pvp small{display:block;font-weight:600;font-size:6.4pt;color:var(--m)}
.dp{justify-self:end;font:800 6.4pt Inter;letter-spacing:.04em;text-transform:uppercase;border-radius:10mm;padding:1.2mm 2.2mm;white-space:nowrap}
.dp.ok{background:var(--m);color:var(--d)}.dp.poco{background:var(--y);color:var(--d)}.dp.pedido{background:var(--c);color:var(--d)}
.nota{margin-top:3mm;font-size:7pt;color:var(--t)}
"""


def pdf(filas):
    e = html.escape
    hoy = datetime.date.today()
    total = len(filas)
    H_UTIL, H_HERO, H_SUB, H_CAB, H_FILA = 253, 49, 10, 8, 12.4  # mm útiles bajo el encabezado de página
    SEC_TXT = {'Capilar': 'Shampoo, bálsamos, tratamientos, ampollas, aceites y tintes. Lissia completo y las líneas naturales de la bodega.',
               'Skincare': 'Sérums en aplicaciones (N.Systems y Botanitas), cuidado facial, protección solar, jabones artesanales Freshly y aceites Freshly y Funat.',
               'Nutricosmética': 'Suplementos de belleza para cabello, piel y uñas: biotina, colágeno y vitamina E.'}

    def fila(f):
        im = foto(f)
        miniatura = f'<div class="ft"><img src="file://{e(im)}"></div>' if im else '<div class="ft sin">LH</div>'
        clase, disp = disponibilidad(f['sku'])
        idc = f'<div class="id">{f["id"]}</div>' if f['id'] else '<div class="id no">Con asesor<br>pronto en Dropi</div>'
        return (f'<div class="fila">{miniatura}<div class="nm">{e(limpio(f["nombre"]))}<small>REF. {e(f["sku"])}</small></div>{idc}'
                f'<div class="n">{pesos(f["detal"])}</div><div class="n"><span class="may">{pesos(f["mayor"])}</span></div>'
                f'<div class="n pvp">{pesos(f["pvp"])}<small>ganas {pesos(f["pvp"] - f["mayor"])}</small></div><div class="dp {clase}">{disp}</div></div>')

    cab = ('<div class="fila cab"><div></div><div>Producto</div><div>ID Dropi</div><div>Detal<small>1 a 11 u.</small></div>'
           '<div>Mayorista<small>desde 12 u.</small></div><div>PVP sugerido<small>tu ganancia x u.</small></div><div>Stock</div></div>')

    # paginación propia: cada página es un bloque de 297 mm con fondo oscuro completo
    paginas, indice = [], []  # paginas: (secciones de la página, html)
    cuerpo, secs, libre = '', [], H_UTIL
    minimo = H_SUB + H_CAB + 2 * H_FILA

    def cierra():
        nonlocal cuerpo, secs, libre
        paginas.append((secs, cuerpo)); cuerpo, secs, libre = '', [], H_UTIL

    for sec in dict.fromkeys(f['seccion'] for f in filas):
        de = [f for f in filas if f['seccion'] == sec]
        if libre < H_HERO + minimo: cierra()
        cuerpo += f'<div class="hero"><small>{len(de)} referencias</small><h2>{e(sec)}</h2><p>{e(SEC_TXT[sec])}</p></div>'
        libre -= H_HERO; secs.append(sec)
        for sub in dict.fromkeys(f['sub'] for f in de):
            fs = [f for f in de if f['sub'] == sub]
            i, cont = 0, ''
            while i < len(fs):
                if libre < minimo: cierra()
                if sec not in secs: secs.append(sec)
                if not i: indice.append((sec, sub, len(fs), len(paginas) + 1))
                n = min(len(fs) - i, int((libre - H_SUB - H_CAB) // H_FILA))
                cuerpo += f'<h3>{e(sub)}<span>{len(fs)} productos{cont}</span></h3>{cab}' + ''.join(fila(f) for f in fs[i:i + n])
                libre -= H_SUB + H_CAB + n * H_FILA
                if sub == 'Ampollas capilares' and i + n == len(fs):
                    cuerpo += '<p class="nota">Cajas de ampollas: aún no están publicadas en Dropi. Se piden con un asesor por WhatsApp y se despachan contra entrega igual que el resto.</p>'
                    libre -= 7
                i += n; cont = ' · continuación'
    cierra()

    PRE = 3  # portada, condiciones, garantías
    tot_pag = PRE + len(paginas)
    pie = lambda n: (f'<div class="pie"><span><b>Lumina Health</b> · Bodega Dropi <b>{BODEGA}</b> · Precios en COP al {hoy:%d/%m/%Y}</span>'
                     f'<span>WhatsApp <b>300 446 8536</b> · <b>314 843 7455</b> · <b>315 244 3105</b></span><span class="num">{n:02d} / {tot_pag:02d}</span></div>')
    top = lambda ruta: f'<div class="top"><div class="marca"><i>Lumina</i>Health</div><div class="ruta">{ruta}</div><div class="bod">BODEGA DROPI {BODEGA}</div></div>'

    vitrina = ['LIS026', 'LIS116', 'SIS078', 'LIS114', 'BOT037', 'LIS012', 'FRE110', 'LIS006']
    tira = ''.join(f'<div><img src="file://{e(foto(f))}"></div>' for s in vitrina for f in filas if f['sku'] == s and foto(f))
    idx = ''.join(f'<a><span>{e(sub)}</span><small>{e(sec)} · {n}</small><b>{p + PRE:02d}</b></a>' for sec, sub, n, p in indice)
    n_amp = sum(f['sub'] == 'Ampollas capilares' for f in filas)

    portada = f"""<section class="pg tapa"><div class="marca"><i>Lumina</i>Health</div>
<div class="para">Preparado para AURA PRO Beauty · {hoy:%d/%m/%Y}</div>
<h1>Catálogo<br><em>mayorista</em><br>capilar + skincare</h1>
<p class="lead"><b>{total} referencias</b> de cuidado del cabello y de la piel, con precio al detal, precio mayorista, precio de venta sugerido, ID de cada producto en Dropi y stock de bodega del día.</p>
<div class="tira">{tira}</div>
<div class="kpis"><div class="kpi"><b>{BODEGA}</b><span>ID de nuestra bodega en Dropi</span></div><div class="kpi"><b>12 u.</b><span>para precio mayorista, surtido entre referencias</span></div>
<div class="kpi"><b>Contraentrega</b><span>por Dropi, o transferencia con un asesor</span></div><div class="kpi"><b>15 días</b><span>para reclamos, cambios y devoluciones</span></div></div>
<div class="indice"><h5>Contenido · página</h5><a><span>Condiciones comerciales</span><small>cómo comprar, pago, envíos</small><b>02</b></a><a><span>Garantías, cambios y devoluciones</span><small>15 días</small><b>03</b></a>{idx}</div></section>"""

    condiciones = f"""<section class="pg">{top('<b>Condiciones</b> comerciales')}
<h2>Cómo <em>trabajamos</em></h2><p class="sub2">Todo pasa por Dropi: ahí ves el producto, haces el pedido y pagas contra entrega o por transferencia. Nosotros empacamos y despachamos desde Popayán.</p>
<div class="grid">
<div class="card wide"><h4>Cómo hacer tu pedido en 4 pasos</h4><div class="pasos">
<div class="paso"><b>01</b><span>Crea tu cuenta gratis en <b>Dropi</b> como dropshipper o tienda.</span></div>
<div class="paso"><b>02</b><span>Busca nuestra bodega <b>ID {BODEGA}</b> o pega el <b>ID Dropi</b> de cada producto de este catálogo.</span></div>
<div class="paso"><b>03</b><span>Crea el pedido con los datos de entrega y elige <b>contra entrega</b> o paga por <b>transferencia</b>.</span></div>
<div class="paso"><b>04</b><span>Lo empacamos en <b>máximo 48 horas</b> y sale por la transportadora que elijas en Dropi.</span></div></div></div>
<div class="card wide"><h4>Cómo leer las columnas de precios</h4><div class="leyenda">
<div><b>Detal</b>Precio por unidad comprando de 1 a 11 unidades.</div><div class="ly"><b>Mayorista</b>Desde 12 unidades por pedido, surtidas entre referencias.</div>
<div><b>PVP sugerido</b>Precio al que recomendamos vender al cliente final.</div><div><b>Tu ganancia</b>PVP sugerido menos precio mayorista, por unidad.</div></div></div>
<div class="card"><h4>Cantidades mínimas</h4><ul><li><b>Detal:</b> sin pedido mínimo, desde 1 unidad.</li><li><b>Mayorista:</b> mínimo 12 unidades por pedido, surtidas entre referencias.</li><li>Aplica igual para emprendimientos nuevos: el precio mayorista arranca en 12 unidades desde el primer pedido.</li></ul></div>
<div class="card"><h4>Forma de pago</h4><ul><li><b>Contra entrega</b> por Dropi: se paga al recibir y Dropi liquida el pedido.</li><li><b>Transferencia:</b> coordínala con un asesor por WhatsApp antes del despacho.</li></ul></div>
<div class="card"><h4>Transportadoras y tiempos</h4><ul><li><b>Tú eliges la transportadora</b> entre las que ofrece Dropi: Coordinadora, Envía, Interrapidísimo y demás.</li><li><b>Empaque y despacho:</b> máximo 48 horas después de hecho el pedido.</li><li><b>Entrega:</b> normalmente 3 a 7 días, según la transportadora y el destino.</li><li><b>Flete:</b> Dropi lo cotiza al crear el pedido según ciudad y transportadora; no está incluido en los precios.</li></ul></div>
<div class="card"><h4>Disponibilidad (columna Stock)</h4><ul><li><b>Disponible:</b> 12 o más unidades en bodega hoy.</li><li><b>Últimas unidades:</b> quedan menos de 12; confírmalas antes de vender.</li><li><b>Bajo pedido:</b> sin existencia hoy; reabastecemos en 3 a 5 días hábiles.</li><li>Stock del {hoy:%d/%m/%Y}. Antes de un pedido grande confírmalo con un asesor.</li></ul></div>
<div class="card wide hot"><h4>Beneficios para emprendimientos</h4><ul>
<li><b>Precio mayorista desde 12 unidades surtidas:</b> combina referencias de todo el catálogo para completar tu pedido.</li>
<li><b>Fotos y videos reales</b> del producto y del empaque cuando los pidas, listos para tus redes y catálogos.</li>
<li><b>Asesoría directa por WhatsApp</b> y acceso a la comunidad de vendedores Lumina Health con promociones antes que nadie.</li>
<li>Lo que ves en la foto es lo que despachamos: producto original, sellado y con lote y fecha de vencimiento visibles.</li></ul></div>
</div>{pie(2)}</section>"""

    garantias = f"""<section class="pg">{top('<b>Garantías</b>, cambios y devoluciones')}
<h2>Garantía <em>clara</em></h2><p class="sub2">Si algo llega mal, lo resolvemos. Estas son las reglas, sin letra pequeña.</p>
<div class="big15"><b>15</b><div>días para reclamar<small>Aceptamos reclamos, cambios y devoluciones hasta 15 días calendario después de la entrega, contados desde la fecha que registra la guía.</small></div></div>
<div class="grid">
<div class="card"><h4><i>1</i> Llega averiado, errado o incompleto</h4><ul><li>Lo <b>cambiamos sin costo</b> o te <b>devolvemos el valor</b> del producto.</li><li>El flete de ida y vuelta corre por nuestra cuenta.</li></ul></div>
<div class="card"><h4><i>2</i> Defecto de fábrica</h4><ul><li>Envase que gotea, válvula dañada, producto separado o con olor extraño: <b>cambio sin costo</b> dentro de los 15 días, aunque ya esté abierto.</li></ul></div>
<div class="card"><h4><i>3</i> Cambio por referencia o tono</h4><ul><li>Dentro de los 15 días, con el producto <b>sellado</b> y en su empaque original.</li><li>El flete de ida y vuelta lo asume el comprador.</li></ul></div>
<div class="card"><h4><i>4</i> Fechas de vencimiento</h4><ul><li>Despachamos con <b>mínimo 6 meses</b> de vida útil.</li><li>Si llega con menos, se cambia sin costo.</li></ul></div>
<div class="card"><h4><i>5</i> Lo que no tiene cambio</h4><ul><li>Productos abiertos o usados que no tienen defecto: son cosméticos y de higiene personal.</li><li>Reclamos después de los 15 días.</li></ul></div>
<div class="card"><h4><i>6</i> Pedidos contra entrega rechazados</h4><ul><li>Si el destinatario no recibe o rechaza el pedido, Dropi cobra el flete de envío y devolución según sus políticas.</li></ul></div>
<div class="card wide"><h4>Cómo hacer un reclamo</h4><div class="pasos">
<div class="paso"><b>01</b><span>Escríbenos por WhatsApp con el <b>número de guía</b> o el ID del pedido en Dropi.</span></div>
<div class="paso"><b>02</b><span>Envía <b>fotos o video</b> del paquete y del producto, mostrando el daño o el error.</span></div>
<div class="paso"><b>03</b><span>Te respondemos en <b>máximo 2 días hábiles</b> con la solución.</span></div>
<div class="paso"><b>04</b><span>El cambio sale en <b>máximo 5 días hábiles</b>, o el reembolso se aplica por Dropi.</span></div></div></div>
</div>
<div class="contacto"><div><span>Asesor</span><b>300 446 8536</b></div><div><span>Asesor</span><b>314 843 7455</b></div><div><span>Asesor</span><b>315 244 3105</b></div></div>
{pie(3)}</section>"""

    cat = ''.join(f'<section class="pg">{top("Catálogo · <b>" + " + ".join(map(e, secs)) + "</b>")}{c}{pie(i + PRE + 1)}</section>' for i, (secs, c) in enumerate(paginas))
    doc = (f'<!doctype html><html lang="es"><meta charset="utf-8"><title>Lumina Health · Catálogo mayorista capilar y skincare</title>'
           f'<style>{CSS.replace("FUENTES", os.path.join(RAIZ, "web", "assets", "fonts"))}</style>{portada}{condiciones}{garantias}{cat}</html>')
    base = os.path.join(DIR, f'Lumina_Health_Catalogo_Mayorista_Capilar_Skincare_{hoy}')
    open(base + '.html', 'w', encoding='utf-8').write(doc)
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf', 'file://' + base + '.html'],
                   check=True, capture_output=True)
    paginas_pdf = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', base + '.pdf'], capture_output=True, text=True).stdout).group(1))
    assert paginas_pdf == tot_pag, f'el PDF salió con {paginas_pdf} páginas y deberían ser {tot_pag}: algo se desbordó'
    print(base + '.pdf', tot_pag, 'páginas')


if __name__ == '__main__':
    main()
