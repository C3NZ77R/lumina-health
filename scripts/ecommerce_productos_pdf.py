#!/usr/bin/env python3
"""PDF interno: todos los productos que entran al e-commerce y por qué, en demanda y competencia (sin precios).

Uso: python3 scripts/ecommerce_productos_pdf.py -> salida/ecommerce_productos_<fecha>/ (PDF + CSV) y copia en ~/Descargas.
Fuente: investigación web de los 1.355 (salida/investigacion_web_2026-12-14/consolidado.csv) + tipo INVIMA del maestro.
Criterio: demanda alta o media, o categoría en tendencia (HOT) aunque la marca no aparezca online. Fuera: registro INVIMA vencido.
"""
import csv, datetime, hashlib, html, os, re, shutil, subprocess, sys, collections, tempfile
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'scripts'))
import invima as I

# (clave, título, regex sobre el nombre, por qué se busca la categoría). Gana el primero que coincide.
TEMAS = [
    ('crea', 'Creatina', r'creatin|crea stack', 'La creatina es el suplemento de gimnasio que más ha crecido. Se compra cada mes.'),
    ('prot', 'Proteínas y nutrición deportiva', r'bi pro|whey|protein|proteina|bioprofit|mass|bcaa|burner|glutamina|citrulina|arginina|pancake',
     'Proteína en polvo: compra recurrente del público de gimnasio, con marcas que la gente busca por nombre.'),
    ('mag', 'Magnesio', r'magnes|magen|citramag|cal.?mag', 'Magnesio es de lo más buscado en suplementos: citrato, bisglicinato, cloruro y gomitas.'),
    ('gom', 'Gomitas', r'gomita|gomas', 'Las gomitas son el formato que más entra en redes: fáciles de tomar y muy visuales.'),
    ('cuid', 'Cuidado personal', r'jab[oó]n|aceite|crema|sundark|arawak|minoxidil|concha', 'Jabones artesanales, aceites y cuidado de piel: buenos para combos y regalos.'),
    ('col', 'Colágeno, piel y cabello', r'col[aá]g|collagen|colagmin|biotin|bhsn|hyaluronic|capell|juvenal|rejuvicare|glutath|whitone|astaxan|edercolag|silinat|\bsil\b',
     'Colágeno y biotina se compran por rutina de belleza: público femenino fiel que recompra.'),
    ('omega', 'Omega 3 y aceites', r'omega|krill|primrose|coconut|lecitina|cla 1000|garlic', 'Omega 3 es un básico de la canasta de suplementos, con recompra mensual.'),
    ('kids', 'Niños y familia', r'kids|jr|niños|nutrix|bioprosure|nt sure|factorvit|vitaton', 'Nutrición para niños y adultos mayores: compra de la mamá, muy fiel a la marca.'),
    ('sue', 'Sueño y calma', r'melaton|valerian|passi|passycalm|sleep|bon nuit|rescate|tryptoph|st john', 'Dormir mejor es una de las búsquedas que más crece en bienestar.'),
    ('mente', 'Energía y mente', r'ginseng|ginkgo|gingo|energyton|brainy|neuro|neur formula|maca|melena|reishi|fungi|shilajit|nad\+|resveratrol|coq10|binergy|full 100|full mach|ashawanda|v10|origen|advance hgh',
     'Energía, foco y hongos funcionales (melena de león, reishi): tendencia fuerte en redes.'),
    ('dig', 'Digestión, fibra y probióticos', r'fibra|psyllium|fibrafrut|probiot|prebi|fybofort|enteroph|enzymax|digestar|ciruel|levadura|alcachofa|finacid|antax|linaza|apetifort',
     'Digestión y fibra: necesidad diaria, compra repetida y mucha conversación en redes.'),
    ('hig', 'Hígado y depuración', r'milk thistle|sylbin|hepan|hepato|clorofil|chlo|aloe|moringa|spirulina|diuremax|vinagre|cranberry|urovital|cistixin|te 100|\bt[ée]\b',
     'Clorofila, vinagre de manzana, tés y depurativos: rutinas de bienestar que se venden con contenido.'),
    ('art', 'Articulaciones y huesos', r'glucosam|c[uú]rcuma|turmeric|flex|wellflex|castañ|venas|veins|vein|venasfull|gel indias|árnica|arnica', 'Articulaciones y circulación: público adulto que compra todos los meses.'),
    ('def', 'Defensas y garganta', r'mieltertos|prop[oó]|echinacea|defense|colostrum|calostro|polypep|or[eé]gano|jengibre|sangre de drago|cal[eé]ndula|ortiga|espino',
     'Defensas y garganta: picos fuertes en temporada de lluvias y gripa.'),
    ('mujer', 'Mujer y hombre', r'pausia|climaterix|soy iso|women|natal|men|kamadeva|high t|saw palm|pros formula|natsulin|lsina', 'Menopausia, próstata y vitalidad: nichos con búsqueda constante y poca vergüenza de comprar online.'),
    ('vit', 'Vitaminas y minerales', r'vit|d3|b12|b-complex|complejo b|zinc|selen|calci|potas|hierro|chromium|cromo|mitrum|geriavital|duovit|enerc|liv-c|iltraforce|methyl',
     'Vitaminas D, C, E y complejos: lo primero que la gente busca cuando empieza a suplementarse.'),  # al final: atrapa lo que no encaja en otra
]
HOT = {'crea', 'prot', 'mag', 'gom', 'col', 'mente'}
NO_DIRECTO = re.compile(r'no aparece|sin listado|no hay |sin (nt labs|funat|3q|botanitas|herbeats|tienda|presencia|precio de la marca)|no indexad', re.I)
PLACEHOLDER = '885e2b1d4fcf51b053a3968dac42b00a'  # md5 del cartel «FOTO PENDIENTE»
MINIS = tempfile.mkdtemp(prefix='minis_')


def tema(titulo):
    t = titulo.lower()
    return next((k for k, _, rx, _ in TEMAS if re.search(rx, t)), 'vit')


def canales(mk):
    mk = re.sub(r'\([^)]*\)', '', mk).replace('Exito', 'Éxito')
    vistos = [c.strip() for c in mk.split('|') if c.strip() and c.strip() != 'sin_evidencia']
    return list(dict.fromkeys(vistos))


def competencia(r):
    n, ch = int(r['urls_encontradas'] or 0), canales(r['marketplaces'])
    lista = ', '.join(ch)
    if not n or NO_DIRECTO.search(r['motivo']):
        txt = 'Nadie lo vende online con esta marca y presentación.'
        return 'baja', txt + (f' La categoría sí se mueve en {lista}.' if ch else '')
    tiendas = f'{n} tienda' + ('s' if n > 1 else '')
    if n >= 3:
        return 'alta', f'El mismo producto está en {tiendas} ({lista}). Hay que ganar con contenido y servicio.'
    return 'media', f'El mismo producto está en {tiendas}' + (f' ({lista})' if ch else '') + '. Poca competencia directa.'


def foto(did):
    p = os.path.join(RAIZ, 'catalogo/fotos_por_id', did + '.jpg')
    if not os.path.exists(p) or hashlib.md5(open(p, 'rb').read()).hexdigest() == PLACEHOLDER:
        return None
    mini = os.path.join(MINIS, did + '.jpg')  # miniatura: con la foto original el PDF pesa 80 MB
    if not os.path.exists(mini):
        im = Image.open(p).convert('RGB')
        im.thumbnail((220, 220))
        im.save(mini, quality=80)
    return mini


M = {f['codigo']: f for f in I.leer(I.MAESTRO)}
R = list(csv.DictReader(open(os.path.join(RAIZ, 'salida/investigacion_web_2026-12-14/consolidado.csv'), encoding='utf-8')))
sel = []
for r in R:
    r['tema'] = tema(r['titulo'])
    if r['invima'] == 'sin':
        continue
    if r['demanda'] in ('alta', 'media'):
        r['dem'] = r['demanda']
    elif r['tema'] in HOT:
        r['dem'] = 'tendencia'
    else:
        continue
    r['comp'], r['comp_txt'] = competencia(r)
    senal = r['senales_pauta'].lower() + ' ' + r['tiktok'].lower()
    r['video'] = bool(re.search(r'clip|video|^si|pauta', senal)) and not senal.startswith('no no')
    tipo = M.get(r['sku'], {}).get('tipo', '')
    r['inv'] = ('Medicamento: se vende, no se pauta', 'no') if tipo in ('medicamento', 'fitoterapeutico') else \
        ('INVIMA vigente', 'ok') if r['invima'] == 'con' else ('INVIMA: leer etiqueta', 'ojo')
    r['foto'] = foto(r['dropi_id'])
    sel.append(r)

assert len({r['dropi_id'] for r in sel}) == len(sel)
ORD_D, ORD_C = {'alta': 0, 'media': 1, 'tendencia': 2}, {'baja': 0, 'media': 1, 'alta': 2}
sel.sort(key=lambda r: (ORD_D[r['dem']], ORD_C[r['comp']], r['titulo']))
por_tema = collections.defaultdict(list)
for r in sel:
    por_tema[r['tema']].append(r)

DEM_TXT = {'alta': 'Demanda alta', 'media': 'Demanda media', 'tendencia': 'Categoría en tendencia'}
COMP_TXT = {'baja': 'Competencia baja', 'media': 'Competencia media', 'alta': 'Competencia alta'}


def porque(r):
    d = {'alta': 'La categoría se busca mucho y la venden las cadenas grandes.', 'media': 'La categoría tiene búsqueda y ventas en tiendas online.',
         'tendencia': 'La categoría está pegando y esta marca no sale en la web: nadie más la tiene.'}[r['dem']]
    c = r['comp_txt'].replace('Nadie lo vende online con esta marca y presentación. ', '') if r['dem'] == 'tendencia' else r['comp_txt']
    c = '' if c.startswith('Nadie') and r['dem'] == 'tendencia' else ' ' + c
    v = ' Ya hay videos vendiendo esta categoría: el formato funciona.' if r['video'] else ''
    return f"{d}{c}{v}"


def tarjeta(r):
    img = f'<img src="file://{r["foto"]}">' if r['foto'] else '<div class="sf"></div>'
    cod = r['sku'] or r['dropi_id']
    return (f'<div class="c">{img}<div><p class="n">{html.escape(r["titulo"])} <i>{cod}</i></p>'
            f'<p class="t"><span class="d{r["dem"][0]}">{DEM_TXT[r["dem"]]}</span><span class="c{r["comp"][0]}">{COMP_TXT[r["comp"]]}</span>'
            f'<span class="{r["inv"][1]}">{r["inv"][0]}</span></p><p class="w">{html.escape(porque(r))}</p></div></div>')


cuenta = collections.Counter
nd, nc = cuenta(r['dem'] for r in sel), cuenta(r['comp'] for r in sel)
indice = ''.join(f'<tr><td>{t}</td><td>{len(por_tema[k])}</td><td>{sum(r["dem"] == "alta" for r in por_tema[k])}</td>'
                 f'<td>{sum(r["comp"] == "baja" for r in por_tema[k])}</td></tr>' for k, t, _, _ in TEMAS if por_tema[k])
secciones = ''.join(f'<section><h2>{t} <span>{len(por_tema[k])} productos</span></h2><p class="l">{linea}</p>'
                    f'<div class="g">{"".join(map(tarjeta, por_tema[k]))}</div></section>'
                    for k, t, _, linea in TEMAS if por_tema[k])
ninv = cuenta(r['inv'][1] for r in sel)
hoy = datetime.date.today()
FUENTES = os.path.join(RAIZ, 'shopify/tema/assets')
doc = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Productos para el e-commerce</title><style>
@font-face{{font-family:Anton;src:url("file://{FUENTES}/anton-0.woff2")}}
@font-face{{font-family:Inter;src:url("file://{FUENTES}/inter-1.woff2");font-weight:100 900}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
html{{background:#0b3d2e}}
body{{font:8.5pt/1.34 Inter,sans-serif;color:#eaf5ee;padding:11mm 11mm 12mm;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
h1,h2,h3,.k b{{font-family:Anton,sans-serif;font-weight:400;letter-spacing:.02em;text-transform:uppercase}}
h1{{font-size:30pt;line-height:1.05;color:#ffd23f}}.r{{color:#a8c7b8;margin:2mm 0 5mm;font-size:9.5pt}}
h2{{font-size:17pt;margin:0 0 1mm;border-bottom:.5mm solid #1fa971;padding-bottom:1mm;break-after:avoid;color:#ffd23f}}h2 span{{font:400 8.5pt Inter,sans-serif;color:#a8c7b8;text-transform:none;letter-spacing:0}}
h3{{font-size:13pt;margin:5mm 0 2mm;color:#bfebd8}}
section{{margin-top:7mm}}section:first-of-type{{break-before:page}}.l{{color:#a8c7b8;margin-bottom:3mm;font-size:9pt}}
.k{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}}.k div{{background:#114a38;border-left:1.2mm solid #ffd23f;padding:2.5mm 3mm}}
.k b{{display:block;font-size:24pt;line-height:1.1;color:#fff}}.k span{{font-size:8pt;color:#a8c7b8}}
table{{width:100%;border-collapse:collapse;font-size:9pt}}th{{text-align:left;font-size:7pt;text-transform:uppercase;color:#a8c7b8;padding:1mm 2mm}}
td{{padding:1mm 2mm;border-bottom:.2mm solid #1f5a46}}td+td,th+th{{text-align:right;width:15mm}}
b{{color:#fff}}ul{{padding-left:4.5mm}}li{{margin:1.2mm 0}}.dos{{display:grid;grid-template-columns:1fr 1.15fr;gap:7mm}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:2.2mm}}
.c{{display:flex;gap:2.5mm;background:#114a38;border:.3mm solid #1f5a46;border-radius:2mm;padding:2mm;break-inside:avoid}}
.c img,.sf{{width:18mm;height:18mm;object-fit:contain;flex:none;background:#fff;border-radius:1mm}}.sf{{background:#0b3d2e}}
.n{{font-weight:600;font-size:8.8pt;line-height:1.2;color:#fff}}.n i{{font:400 7pt Inter,sans-serif;color:#a8c7b8}}
.t{{margin-top:1mm;font-size:6.8pt}}.t span{{display:inline-block;padding:.2mm 1.3mm;border-radius:1mm;margin:0 .8mm .6mm 0;font-weight:600}}
.da{{background:#1fa971;color:#fff}}.dm{{background:#bfebd8;color:#0b3d2e}}.dt{{background:#c9d4ff;color:#1e2f6e}}
.cb{{background:#ffd23f;color:#0b3d2e}}.cm{{background:#e7efe9;color:#0b3d2e}}.ca{{background:transparent;color:#e7efe9;border:.2mm solid #a8c7b8}}
.ok{{background:#bfebd8;color:#14774f}}.ojo{{background:#ffe9a8;color:#7a5600}}.no{{background:#f8d7d4;color:#b3261e}}
.w{{margin-top:.8mm;color:#d3e6dc;font-size:7.6pt}}
</style>
<h1>Productos para el e-commerce</h1>
<p class="r">Lumina Health · {hoy:%d/%m/%Y} · Sale de la investigación web de los 1.355 productos, uno por uno (Farmatodo, Falabella, Éxito, Mercado Libre, Rappi, Addi). Este documento no habla de precio: solo demanda y competencia.</p>
<div class="k">
<div><b>{len(sel)}</b><span>productos para el e-commerce</span></div>
<div><b>{nd["alta"]}</b><span>con demanda alta</span></div>
<div><b>{nd["media"]}</b><span>con demanda media</span></div>
<div><b>{nd["tendencia"]}</b><span>de categorías en tendencia (creatina, magnesio, gomitas, colágeno…)</span></div>
</div>
<div class="dos"><div>
<h3>Cómo se escogieron</h3><ul>
<li><b>Demanda:</b> entra todo lo que en la investigación salió con demanda alta o media, es decir, que la gente ya lo busca y lo compra en tiendas online.</li>
<li><b>Categorías en tendencia:</b> también entra creatina, proteína, magnesio, gomitas, colágeno y energía/hongos aunque la marca exacta no aparezca en la web. Ahí la búsqueda existe y nadie más tiene ese producto.</li>
<li><b>Competencia</b> = cuántas tiendas venden el mismo producto (misma marca y presentación). <b>Baja</b>: nadie lo tiene online. <b>Media</b>: 1 o 2 tiendas. <b>Alta</b>: 3 o más.</li>
<li>Quedan fuera los productos con el registro INVIMA vencido y los que no mostraron demanda.</li>
</ul></div><div>
<h3>Por categoría</h3>
<table><tr><th>Categoría</th><th>Productos</th><th>Demanda alta</th><th>Compet. baja</th></tr>{indice}</table>
</div></div>
<h3>Competencia en total</h3>
<p><b>{nc["baja"]}</b> con competencia baja (nadie más los vende online) · <b>{nc["media"]}</b> media · <b>{nc["alta"]}</b> alta. Los de demanda alta y competencia baja van primero en cada categoría.</p>
<h3>Antes de pautar</h3>
<p><b>{ninv["ok"]}</b> con INVIMA vigente · <b>{ninv["ojo"]}</b> hay que leer el registro en la etiqueta · <b>{ninv["no"]}</b> son medicamentos o fitoterapéuticos: se venden en la tienda, pero no se pautan con dinero.</p>
{secciones}
</html>'''
out = os.path.join(RAIZ, 'salida', f'ecommerce_productos_{hoy}')
os.makedirs(out, exist_ok=True)
base = os.path.join(out, f'Productos_ecommerce_{hoy}')
with open(base + '.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['dropi_id', 'sku', 'producto', 'categoria', 'demanda', 'competencia', 'invima', 'por_que'])
    titulo = {k: t for k, t, _, _ in TEMAS}
    for k, _, _, _ in TEMAS:
        for r in por_tema[k]:
            w.writerow([r['dropi_id'], r['sku'], r['titulo'], titulo[k], DEM_TXT[r['dem']], COMP_TXT[r['comp']], r['inv'][0], porque(r)])
open(base + '.html', 'w', encoding='utf-8').write(doc)
subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                f'--print-to-pdf={base}.pdf', 'file://' + base + '.html'], check=True, capture_output=True, timeout=600)
os.remove(base + '.html')
shutil.rmtree(MINIS)
shutil.copy(base + '.pdf', os.path.expanduser('~/Descargas/'))
print(len(sel), dict(nd), dict(nc), dict(ninv), {k: len(v) for k, v in por_tema.items()}, base + '.pdf')
