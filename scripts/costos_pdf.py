#!/usr/bin/env python3
"""PDF con TODOS los productos de bodega y lo que nos cuesta adquirirlos (precio_bodega), por laboratorio.
Los que no tienen precio de bodega salen con el costo estimado de salida/PRECIOS_ESTIMADOS.csv (marcado ≈) o «sin costo».
Uso: python3 scripts/costos_pdf.py   ->  salida/Costos_Lumina_Health_<fecha>.pdf y copia en ~/Descargas."""
import csv, datetime, html, os, shutil, subprocess
from precios import LABS

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
pesos = lambda v: '$ ' + f'{int(v):,}'.replace(',', '.')
leer = lambda f: list(csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';'))

prods = leer('productos_bodega.csv')
est = {r['codigo']: int(r['costo_estimado']) for r in leer('salida/PRECIOS_ESTIMADOS.csv')}
lab = lambda r: LABS.get(r['codigo'][:3], ('Otros',))[0]
prods.sort(key=lambda r: (lab(r), r['descripcion']))
con = [r for r in prods if int(r['precio_bodega'] or 0)]
assert len({r['codigo'] for r in prods}) == len(prods), 'códigos repetidos'


def fila(r):
    c = int(r['precio_bodega'] or 0)
    if c: costo, cls = pesos(c), ''
    elif r['codigo'] in est: costo, cls = '≈ ' + pesos(est[r['codigo']]), ' class="e"'
    else: costo, cls = 'sin costo', ' class="s"'
    return f'<tr{cls}><td>{r["codigo"]}</td><td>{html.escape(r["descripcion"])}</td><td>{costo}</td></tr>'


secciones = ''
for m in dict.fromkeys(map(lab, prods)):
    g = [r for r in prods if lab(r) == m]
    secciones += (f'<h2>{html.escape(m)} <span>{len(g)} productos</span></h2><table><thead><tr><th>Código</th><th>Producto</th>'
                  f'<th>Nos cuesta</th></tr></thead><tbody>{"".join(map(fila, g))}</tbody></table>')
hoy = datetime.date.today()
sin = len(prods) - len(con)
doc = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Costos Lumina Health</title><style>
@page{{size:A4;margin:14mm 12mm}}
*{{box-sizing:border-box;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font:8.5pt/1.3 system-ui,sans-serif;color:#0b3d2e}}
h1{{font-size:22pt}}.r{{margin:2mm 0 6mm;color:#48655a;font-size:9.5pt}}
h2{{font-size:12pt;margin:6mm 0 2mm;border-bottom:.6mm solid #0b3d2e;padding-bottom:1mm;break-after:avoid}}h2 span{{font:400 8pt system-ui;color:#48655a}}
table{{width:100%;border-collapse:collapse}}thead{{display:table-header-group}}tr{{break-inside:avoid}}
th{{text-align:left;font-size:6.5pt;text-transform:uppercase;letter-spacing:.06em;color:#48655a;padding:1mm 1.5mm}}
td{{padding:.9mm 1.5mm;border-bottom:.2mm solid #dbe6de}}tbody tr:nth-child(even){{background:#f4f8f5}}
td:first-child{{width:20mm;font-variant-numeric:tabular-nums;color:#48655a}}
td:last-child,th:last-child{{text-align:right;width:30mm;font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}}
.e td:last-child{{color:#b26a00}}.s td:last-child{{color:#b3261e;font-weight:400}}
</style><h1>Lo que nos cuesta cada producto</h1>
<p class="r">{len(prods)} productos · precio de bodega (costo de adquisición por unidad, pesos colombianos) al {hoy:%d/%m/%Y}.<br>
{len(con)} con costo de la lista de bodega · <b style="color:#b26a00">≈ {sum(r["codigo"] in est for r in prods if r not in con)} con costo estimado</b> (bodega no dio precio; estimado con un producto parecido)
 · <b style="color:#b3261e">{sin - sum(r["codigo"] in est for r in prods if r not in con)} sin costo</b>.</p>{secciones}</html>'''
base = os.path.join(RAIZ, 'salida', f'Costos_Lumina_Health_{hoy}')
open(base + '.html', 'w', encoding='utf-8').write(doc)
subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf',
                'file://' + base + '.html'], check=True, capture_output=True, timeout=300)
os.remove(base + '.html')
shutil.copy(base + '.pdf', os.path.expanduser('~/Descargas/'))
print(len(prods), 'productos |', len(con), 'con costo |', sin, 'sin precio de bodega |', base + '.pdf')
