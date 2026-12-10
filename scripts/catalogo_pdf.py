#!/usr/bin/env python3
"""Catálogo en PDF de lo que hay en Dropi CON foto real: foto, referencia (SKU), ID Dropi, ID de bodega y precio proveedor.
Uso: python3 scripts/catalogo_pdf.py <registro.jsonl>   (registro = scripts/registro_agente.py del listado de Dropi)
Salida: salida/catalogo_pdf/Catalogo_Lumina_Health_<fecha>.pdf y copia en ~/Descargas."""
import datetime, html, io, json, os, re, shutil, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from auditoria import productos_dropi
from marcas import marca

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(RAIZ, 'salida', 'catalogo_pdf')
POR_PAGINA = 12
BODEGA = '106996'  # única bodega de la cuenta (columna ID BODEGA de salida/actualizacion/filas*.json)
NOMBRES = {'H.America': 'Healthy America', 'N.Systems': 'Natural Systems', 'N.Medy': 'Natural Medy'}

pesos = lambda v: '$ ' + f'{round(float(v)):,}'.replace(',', '.')
assert pesos('63800') == '$ 63.800' and pesos('1250000.00') == '$ 1.250.000'


def foto(p):
    """Miniatura local de la primera foto; None si no baja o no es imagen."""
    destino = os.path.join(DIR, 'img', p['id'] + '.jpg')
    if os.path.exists(destino): return destino
    try:
        req = urllib.request.Request(p['fotos'][0], headers={'User-Agent': 'Mozilla/5.0'})
        im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=40).read())).convert('RGBA')
        fondo = Image.new('RGB', im.size, 'white'); fondo.paste(im, mask=im.split()[3])
        fondo.thumbnail((260, 260)); fondo.save(destino, 'JPEG', quality=64, optimize=True)  # el adjunto de Gmail desde Claude tope 10 MB
        return destino
    except Exception as e:
        print('sin foto', p['sku'], p['id'], type(e).__name__, file=sys.stderr)


def marcador(ruta):
    """El cartel «FOTO PENDIENTE» ya subido a Dropi: casi todo gris #eee, sin color."""
    px = list(Image.open(ruta).convert('RGB').resize((40, 40)).get_flattened_data())
    return sum(abs(r - 238) < 9 and abs(g - 238) < 9 and abs(b - 238) < 9 for r, g, b in px) > 0.8 * len(px)


def main(registro):
    os.makedirs(os.path.join(DIR, 'img'), exist_ok=True)
    todos = productos_dropi(registro)
    con = [p for p in todos if p['fotos'] and 'dummyimage' not in ''.join(p['fotos'])]
    with ThreadPoolExecutor(8) as ex:
        for p, f in zip(con, ex.map(foto, con)): p['img'] = f
    bajadas = [p for p in con if p['img']]
    ok = [p for p in bajadas if not marcador(p['img'])]
    for p in ok:
        try: m = marca(p['sku'], p['name'])
        except KeyError: m = ''
        p['marca'] = NOMBRES.get(m, m) or 'Otras marcas'
    ok.sort(key=lambda p: (p['marca'] == 'Otras marcas', p['marca'], p['name'].lower()))

    def tarjeta(p):
        e = html.escape
        return (f'<article><div class="f"><img src="file://{e(p["img"])}"></div><h3>{e(p["name"])}</h3>'
                f'<dl><div><dt>Ref.</dt><dd>{e(p["sku"] or "—")}</dd></div><div><dt>ID Dropi</dt><dd>{p["id"]}</dd></div>'
                f'<div><dt>Bodega</dt><dd>{BODEGA}</dd></div></dl>'
                f'<p class="pr"><small>Precio proveedor</small>{pesos(p["sale_price"])}</p></article>')

    paginas, marcas_vistas = [], []
    for m in dict.fromkeys(p['marca'] for p in ok):
        grupo = [p for p in ok if p['marca'] == m]
        marcas_vistas.append((m, len(grupo)))
        for i in range(0, len(grupo), POR_PAGINA):
            paginas.append(f'<section class="pg"><header><h2>{html.escape(m)}</h2><span>{len(grupo)} productos</span></header>'
                           f'<div class="g">{"".join(map(tarjeta, grupo[i:i + POR_PAGINA]))}</div>'
                           f'<footer><span>Lumina Health · Catálogo de proveedor</span><span>{len(paginas) + 2}</span></footer></section>')
    hoy = datetime.date.today()
    fuentes = os.path.join(RAIZ, 'web', 'assets', 'fonts')
    indice = ''.join(f'<li><span>{html.escape(m)}</span><b>{n}</b></li>' for m, n in marcas_vistas)
    doc = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Catálogo Lumina Health</title><style>
@font-face{{font-family:Anton;src:url("file://{fuentes}/anton-0.woff2")}}
@font-face{{font-family:Inter;src:url("file://{fuentes}/inter-1.woff2");font-weight:100 900}}
@font-face{{font-family:Yellowtail;src:url("file://{fuentes}/yellowtail-2.woff2")}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font:9pt/1.35 Inter,system-ui,sans-serif;color:#0b3d2e}}
.pg,.tapa{{width:210mm;height:297mm;padding:12mm 12mm 9mm;page-break-after:always;display:flex;flex-direction:column;overflow:hidden}}
.tapa{{background:#0b3d2e;color:#fff;padding:22mm 18mm}}
.tapa .logo{{font:400 15pt Anton;letter-spacing:.04em;text-transform:uppercase}}.tapa .logo i{{font:400 1.5em/0 Yellowtail;text-transform:none;color:#ffd23f;font-style:normal;margin-right:.1em}}
.tapa h1{{font:400 74pt/.95 Anton;text-transform:uppercase;margin-top:38mm}}.tapa h1 em{{font-style:normal;color:#ffd23f}}
.tapa p{{font-size:13pt;color:#bfebd8;margin-top:8mm;max-width:120mm}}
.tapa ul{{list-style:none;padding:0;margin-top:auto;columns:3;column-gap:10mm;font-size:9.5pt}}
.tapa li{{display:flex;justify-content:space-between;padding:1.6mm 0;border-bottom:.3mm solid #ffffff2e;break-inside:avoid}}.tapa li b{{color:#ffd23f;font-variant-numeric:tabular-nums}}
header{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:.6mm solid #0b3d2e;padding-bottom:2.5mm;margin-bottom:5mm}}
h2{{font:400 20pt/1 Anton;text-transform:uppercase;letter-spacing:.01em}}header span,footer{{font-size:7.5pt;color:#48655a}}
.g{{flex:1;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(4,minmax(0,1fr));gap:4mm;min-height:0}}
article{{border:.3mm solid #dbe6de;border-radius:3mm;padding:2.5mm;display:flex;flex-direction:column;min-height:0;background:#fff}}
.f{{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;margin-bottom:2mm}}.f img{{max-width:100%;max-height:100%;object-fit:contain}}
h3{{font:600 8pt/1.25 Inter;height:2.5em;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical}}
dl{{display:flex;gap:2mm;margin:1.8mm 0;padding:1.5mm 0;border-block:.3mm solid #dbe6de}}dl div{{flex:1;min-width:0}}
dt{{font-size:5.5pt;text-transform:uppercase;letter-spacing:.06em;color:#48655a}}dd{{font:600 8pt Inter;font-variant-numeric:tabular-nums;white-space:nowrap}}
.pr{{display:flex;justify-content:space-between;align-items:baseline;font:400 15pt/1 Anton;color:#14774f}}.pr small{{font:500 6pt Inter;text-transform:uppercase;letter-spacing:.06em;color:#48655a}}
footer{{display:flex;justify-content:space-between;padding-top:3mm}}
</style><section class="tapa"><div class="logo"><i>Lumina</i>Health</div><h1>Catálogo de <em>proveedor</em></h1>
<p>{len(ok)} productos con foto, con su referencia, ID de Dropi y precio proveedor. ID de bodega en Dropi: {BODEGA}. Precios en pesos colombianos al {hoy:%d/%m/%Y}.</p>
<ul>{indice}</ul></section>{"".join(paginas)}</html>'''
    base = os.path.join(DIR, f'Catalogo_Lumina_Health_{hoy}')
    open(base + '.html', 'w', encoding='utf-8').write(doc)
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf',
                    'file://' + base + '.html'], check=True, capture_output=True, timeout=600)
    shutil.copy(base + '.pdf', os.path.expanduser('~/Descargas/'))
    print(json.dumps({'en_dropi': len(todos), 'foto_pendiente_o_sin_foto': len(todos) - len(con), 'foto_no_bajo': len(con) - len(bajadas), 'cartel_foto_pendiente': len(bajadas) - len(ok),
                      'en_catalogo': len(ok), 'sin_sku': sum(not p['sku'] for p in ok),
                      'paginas': len(paginas) + 1, 'pdf': base + '.pdf', 'MB': round(os.path.getsize(base + '.pdf') / 1e6, 1)}, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1])
