#!/usr/bin/env python3
"""PDF corto para reunión: los exclusivos con más potencial según la investigación web del 14-15 dic.

Uso: python3 scripts/reunion_exclusivos_pdf.py -> salida/reunion_exclusivos_<fecha>/ y copia en ~/Descargas.
Fuente: shopify/exclusivos.csv (precio, mercado, demanda, INVIMA). El top y el «por qué» están escritos a mano abajo.
"""
import csv, datetime, html, os, shutil, subprocess

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = [  # sku, por qué (una línea, sin promesas de salud)
    ('HTY097', 'El mismo producto se vende en 5 tiendas grandes desde 98.900. Quedamos casi a la par.'),
    ('FUN066', 'El magnesio es la categoría más buscada. Éxito lo tiene a 66.060 y hay 5 vendedores en Mercado Libre.'),
    ('HTY116', 'D3 con K2 en 5 tiendas y con videos en Mercado Libre. Producto de recompra.'),
    ('SIS035', 'Farmatodo 53.500, Falabella 57.900. Mucha demanda y marca reconocida.'),
    ('PRO009', 'Bi Pro es la proteína más vendida del país. Este sabor nos queda por debajo del mercado.'),
    ('PRO020', 'Está en 5 canales (Éxito, Falabella, Farmatodo, ML, Addi) desde 190.990.'),
    ('SIS076', 'Está en 4 marketplaces desde 62.900. Antioxidante que se puede pautar sin problema.'),
    ('HTY075', 'Falabella lo vende a 89.000 y nosotros a 88.900. Premium y sin competencia de landings.'),
    ('HTY062', 'Tres vendedores en Mercado Libre entre 69.900 y 90.250.'),
    ('SIS116', 'Anuncios con video en Mercado Libre a 74.000. Nicho de visión, poco peleado.'),
    ('HTY032', 'Probiótico con varios listados y videos. Falabella lo vende a 61.900.'),
    ('HTY053', 'Entre 64.900 y 80.000 en 4 tiendas. Nicho femenino constante.'),
]
INV = {'con': ('INVIMA vigente', 'ok'), 'sin_verificar': ('INVIMA: leer etiqueta', 'ojo'), 'sin': ('Registro vencido', 'no')}


def pesos(v):
    return '$' + f'{int(float(v)):,}'.replace(',', '.') if v else '—'


ex = {r['sku']: r for r in csv.DictReader(open(os.path.join(RAIZ, 'shopify/exclusivos.csv'), encoding='utf-8'))}
assert all(s in ex for s, _ in TOP), [s for s, _ in TOP if s not in ex]
n = {k: sum(r['invima'] == k for r in ex.values()) for k in INV}

tarjetas = ''
for i, (sku, porque) in enumerate(TOP, 1):
    r = ex[sku]
    foto = os.path.join(RAIZ, 'catalogo/fotos_por_id', r['dropi_id'] + '.jpg')
    assert os.path.exists(foto), foto
    inv, cls = INV[r['invima']]
    ratio = r['precio_vs_mercado'].replace('.', ',') + '×' if r['precio_vs_mercado'] else '—'
    tarjetas += f'''<div class="c"><img src="file://{foto}"><div>
<p class="n"><b>{i}</b> {html.escape(r['titulo'])}</p>
<p class="p">Nosotros <b>{pesos(r['precio_tienda'])}</b> · mercado desde {pesos(r['mercado_min'])} <span>({ratio})</span></p>
<p class="t"><span class="d">Demanda {r['demanda']} · {r['urls']} tiendas</span> <span class="{cls}">{inv}</span></p>
<p class="w">{html.escape(porque)}</p></div></div>'''

hoy = datetime.date.today()
doc = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Exclusivos con más potencial</title><style>
@page{{size:A4;margin:12mm 12mm}}
*{{box-sizing:border-box;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font:9pt/1.35 system-ui,sans-serif;color:#0b3d2e}}
h1{{font-size:21pt;line-height:1.1}}h2{{font-size:11.5pt;margin:5mm 0 2.5mm;border-bottom:.5mm solid #0b3d2e;padding-bottom:1mm}}
.r{{color:#48655a;margin:1.5mm 0 4mm}}
.k{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}}.k div{{background:#f5f8f3;border-left:1.2mm solid #1fa971;padding:2.5mm 3mm}}
.k b{{display:block;font-size:17pt;line-height:1.1}}.k span{{font-size:8pt;color:#48655a}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:3mm}}
.c{{display:flex;gap:3mm;border:.3mm solid #dbe6de;border-radius:2mm;padding:2.5mm;break-inside:avoid}}
.c img{{width:26mm;height:26mm;object-fit:contain;flex:none;background:#fff}}
.n{{font-weight:600;font-size:9.5pt;line-height:1.2}}.n b{{color:#1fa971;margin-right:1mm}}
.p{{margin-top:1mm}}.p span{{color:#48655a}}.t{{margin-top:1mm;font-size:7.5pt}}
.t span{{display:inline-block;padding:.3mm 1.5mm;border-radius:1mm;margin-right:1mm}}.d{{background:#f5f8f3}}
.ok{{background:#bfebd8;color:#14774f}}.ojo{{background:#ffe9a8;color:#7a5600}}.no{{background:#f8d7d4;color:#b3261e}}
.w{{margin-top:1mm;color:#48655a;font-size:8pt}}
ul{{padding-left:4.5mm}}li{{margin:1mm 0}}.dos{{display:grid;grid-template-columns:1fr 1fr;gap:6mm}}
.pie{{margin-top:5mm;font-size:7.5pt;color:#48655a}}
</style>
<h1>Los exclusivos con más potencial</h1>
<p class="r">Reunión Lumina Health · {hoy:%d/%m/%Y} · Investigación web de los 1.355 productos, uno por uno, en Farmatodo, Falabella, Éxito, Mercado Libre, Rappi y Addi.</p>
<div class="k">
<div><b>1.355</b><span>productos investigados</span></div>
<div><b>70</b><span>quedan para nuestra tienda</span></div>
<div><b>1.285</b><span>van al catálogo de la red</span></div>
<div><b>≈ 33.000</b><span>por venta en la tienda, contra ≈ 3.000 por dropshipper</span></div>
</div>
<h2>Top 12 para empujar primero</h2>
<p class="r" style="margin-top:-1mm">Criterio: el mercado ya lo compra (demanda alta o media, varias tiendas), nuestro precio queda máximo 1,5 veces el más barato y se puede pautar en Meta. Quedan por fuera los medicamentos y los registros vencidos.</p>
<div class="g">{tarjetas}</div>
<div class="dos">
<div><h2>Lo que muestra el análisis</h2><ul>
<li><b>Healthy America y Natural Systems</b> son la mitad de los 70. Están en las grandes cadenas a un precio parecido al nuestro.</li>
<li><b>Proteína y creatina</b> (Bi Pro, Mega Plex, Crea Stack) es donde la demanda es más alta y el ticket más grande.</li>
<li>De los 23 exclusivos que habíamos escogido a ojo, la web solo confirmó 3. Las gomitas NT Labs, Jaquin y Mineralin no aparecen en ninguna tienda.</li>
<li>Jabones, esencias, Mieltertos y tés Funat: el mercado los vende de 2 a 3 veces más barato. Van a la red.</li>
</ul></div>
<div><h2>Cuidado antes de pautar</h2><ul>
<li><b>{n['con']} con INVIMA vigente</b>, {n['sin_verificar']} sin verificar y {n['sin']} con el registro vencido (Glucosamina Freshly, Resveratrol Complex, Saw Palmetto). Los vencidos no se pautan.</li>
<li>Wellflex, Neo Veins, P-Natal y la Glucosamina NS son medicamentos: se venden, pero no se pautan con dinero.</li>
<li>Bi Pro 3 lb: el Piña Colada está a 220.900 y el Vainilla a 342.900. Hay que revisar el precio.</li>
<li>9 exclusivos siguen en borrador en Shopify, entre ellos el Bi Pro Caja, los Mega Plex y el Crea Stack.</li>
</ul></div></div>
<p class="pie">Detalle de los 70: shopify/exclusivos.csv · Plan: docs/marketing/plan_exclusivos_ecommerce.md · Precios en pesos colombianos; «mercado desde» es el precio más bajo visto en la búsqueda del 14-15 dic.</p>
</html>'''
out = os.path.join(RAIZ, 'salida', f'reunion_exclusivos_{hoy}')
os.makedirs(out, exist_ok=True)
base = os.path.join(out, f'Exclusivos_con_mas_potencial_{hoy}')
open(base + '.html', 'w', encoding='utf-8').write(doc)
subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                f'--print-to-pdf={base}.pdf', 'file://' + base + '.html'], check=True, capture_output=True, timeout=300)
os.remove(base + '.html')
shutil.copy(base + '.pdf', os.path.expanduser('~/Descargas/'))
print(base + '.pdf')
