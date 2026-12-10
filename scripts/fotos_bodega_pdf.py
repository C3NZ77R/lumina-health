#!/usr/bin/env python3
"""Informe para gerencia: productos de Dropi que siguen sin foto real y van a la jornada de fotos en bodega (auditoría, plan y checklist).
Uso: python3 scripts/fotos_bodega_pdf.py <registro.jsonl>   (registro = scripts/registro_agente.py del listado de Dropi)
Salida: salida/bodega_fotos_<fecha>/Fotos_Bodega_Lumina_Health_<fecha>.pdf (+ .html y auditoria.json) y copia en ~/Descargas."""
import collections, datetime, glob, hashlib, html, io, json, os, re, shutil, subprocess, sys, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
from auditoria import productos_dropi
from catalogo_pdf import marcador, NOMBRES, BODEGA
from pendientes_foto import MARCA

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(RAIZ, 'catalogo', 'auditoria', 'marcador_cache.json')
ALTO, FILA, BANDA = 236, 8.6, 13.5  # mm de una columna del checklist, de un producto y de la banda de laboratorio (iguales a los del CSS)
MIN_FOTO = 2  # minutos por producto con el set montado: supuesto del estimado, no una medida
HISTORIA = [('29 nov', 470), ('4 dic', 428)]  # cartel gris en revisiones anteriores: salida/auditoria_imagenes/AUDITORIA.md y docs/auditoria/2026-12-04-cierre.md
COLORES = [('#0b3d2e', '#ffd23f'), ('#b91c1c', '#fff'), ('#06140f', '#d9f2a6'), ('#14774f', '#fff'), ('#ffd23f', '#06140f')]  # banda de cada laboratorio (fondo, texto)
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()

e = html.escape
miles = lambda n: f'{n:,}'.replace(',', '.')
lab = lambda c: {'PRO': 'Proteínas', 'FRE': 'Natural Freshly'}.get(c[:3]) or NOMBRES.get(MARCA[c[:3]], MARCA[c[:3]])
lista = lambda xs: ', '.join(xs[:-1]) + ' y ' + xs[-1] if len(xs) > 1 else xs[0]
assert miles(1368) == '1.368' and lab('HTY001') == 'Healthy America' and lab('PRO002') == 'Proteínas' and lista(['a', 'b', 'c']) == 'a, b y c'


def auditar(registro):
    """Clasifica cada producto del listado: real, bodega, por_subir (foto encontrada y en cola) o revisar (galería vacía)."""
    todos = productos_dropi(registro)
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

    def ver(u):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
            return {'gris': bool(marcador(io.BytesIO(b))), 'md5': hashlib.md5(b).hexdigest()}
        except Exception as x:
            print('no bajó', u, type(x).__name__, file=sys.stderr)

    faltan = [p['fotos'][0] for p in todos if p['fotos'] and p['fotos'][0] not in cache]
    with warnings.catch_warnings(), ThreadPoolExecutor(12) as ex:
        warnings.simplefilter('ignore')
        cache.update((u, r) for u, r in zip(faltan, ex.map(ver, faltan)) if r)
    json.dump(cache, open(CACHE, 'w'))
    if any(u not in cache for u in faltan): sys.exit('Hay imágenes que no bajaron: un informe con huecos no sirve. Vuelve a correr.')
    en_cola = {x['codigo'] for f in glob.glob(os.path.join(RAIZ, 'salida/fotos_noche/tanda_*.json')) for x in json.load(open(f))}
    con_archivo = {os.path.basename(f)[:-6] for f in glob.glob(os.path.join(RAIZ, 'salida/fotos_noche/*_1.jpg'))}
    g = collections.defaultdict(list)
    for p in todos:
        k = 'revisar' if not p['fotos'] else 'real' if not cache[p['fotos'][0]]['gris'] else 'por_subir' if p['sku'] in en_cola else 'bodega'
        p['duda'] = k == 'bodega' and p['sku'] in con_archivo  # hubo foto en internet, pero se descartó por duda de presentación
        g[k].append(p)
    assert sum(map(len, g.values())) == len(todos) and len({p['id'] for p in todos}) == len(todos)
    assert all(p['sku'] for k in ('bodega', 'por_subir', 'revisar') for p in g[k]), 'producto sin código en una lista de trabajo'
    return todos, g


def columnas(grupos):
    """Reparte los laboratorios en columnas de ALTO mm. La banda nunca queda sola al pie: entra con 2 productos. -> (columnas, {lab: nº de columna})"""
    cols, usado, donde = [[]], 0, {}
    for n, (nombre, ps) in enumerate(grupos):
        bg, fg = COLORES[n % len(COLORES)]
        for i, p in enumerate(ps):
            banda = i == 0
            if usado + FILA + (BANDA + FILA) * banda > ALTO:
                cols.append([]); usado, banda = 0, True
            if banda:
                donde.setdefault(nombre, len(cols) - 1); usado += BANDA
                cols[-1].append(f'<div class="banda" style="background:{bg};color:{fg}"><h3>{e(nombre)}</h3>'
                                f'<span>{"continúa" if i else f"{len(ps)} productos"}</span></div>')
            usado += FILA
            cols[-1].append(f'<div class="fila"><b style="background:{bg};color:{fg}">{e(p["sku"])}</b>'
                            f'<span>{e(p["name"])}{"<i></i>" if p["duda"] else ""}</span><u></u><u></u><u></u></div>')
    return cols, donde


_c, _d = columnas([('A', [{'sku': 'A1', 'name': 'x', 'duda': False}] * 30), ('B', [{'sku': 'B1', 'name': 'y', 'duda': True}] * 2)])
assert [len(c) for c in _c] == [26, 9] and _d == {'A': 0, 'B': 1} and 'continúa' in _c[1][0] and '<i></i>' in _c[1][-1]  # 25 filas + banda; sigue A con banda, luego B

TOMAS = [  # las 3 fotos de cada producto, dibujadas en línea
    ('Frente', 'El envase completo, derecho y centrado.',
     '<rect x="38" y="10" width="24" height="11" rx="2.5"/><path d="M42 21v7c-7 3-11 8-11 15v37a8 8 0 0 0 8 8h22a8 8 0 0 0 8-8V43c0-7-4-12-11-15v-7"/>'
     '<rect class="s" x="31" y="47" width="38" height="25"/><path class="d" d="M38 56h24M38 63h15"/>'),
    ('Registro INVIMA', 'Acercamiento al registro sanitario y al lote.',
     '<rect x="10" y="20" width="80" height="60" rx="5"/><path d="M20 33h44M20 43h30"/><rect class="s" x="18" y="52" width="64" height="15" rx="3"/>'
     '<text x="50" y="62.6">INVIMA</text><path d="M20 74h22"/>'),
    ('Composición y uso', 'La tabla de ingredientes y el modo de uso.',
     '<rect x="16" y="10" width="68" height="80" rx="5"/><rect class="s" x="16" y="10" width="68" height="15" rx="5"/>'
     '<path d="M24 36h28M62 36h14M24 46h22M62 46h14M24 56h30M62 56h14M24 66h18M62 66h14M24 78h52"/>'),
]

CSS = '''
@font-face{font-family:Anton;src:url("file://__F__/anton-0.woff2")}
@font-face{font-family:Inter;src:url("file://__F__/inter-1.woff2");font-weight:100 900}
@font-face{font-family:Yellowtail;src:url("file://__F__/yellowtail-2.woff2")}
@page{size:215.9mm 279.4mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:root{--deep:#06140f;--ink:#0b3d2e;--green:#14774f;--mint:#bfebd8;--lime:#d9f2a6;--sun:#ffd23f;--red:#b91c1c}
body{font:10pt/1.45 Inter,system-ui,sans-serif;color:var(--deep)}
.pg{width:215.9mm;height:279.4mm;padding:15mm 16mm 10mm;page-break-after:always;display:flex;flex-direction:column;overflow:hidden;position:relative}
h1,h2,h3,.num{font-family:Anton;font-weight:400;text-transform:uppercase;line-height:.95;letter-spacing:.005em}
h2{font-size:46pt;margin-top:3mm}h2 em{font:400 1.05em/0 Yellowtail;text-transform:none;font-style:normal}
.script{font-family:Yellowtail;text-transform:none}
.ojo{font:700 8pt Inter;letter-spacing:.16em;text-transform:uppercase}
.lede{font-size:11.5pt;line-height:1.45;max-width:150mm;margin-top:4mm}
.pie{margin-top:auto;display:flex;justify-content:space-between;font:500 7.5pt Inter;opacity:.7;padding-top:4mm}

/* 1 · portada */
.tapa{background:radial-gradient(circle at 108% 112%,#11513c 0 86mm,#0e4735 86.2mm 101mm,#0c4131 101.2mm 118mm,#0b3d2e 118.2mm);color:#fff;padding-top:16mm}
.tapa header{display:flex;justify-content:space-between;align-items:center}
.logo{font:400 16pt Anton;letter-spacing:.04em;text-transform:uppercase}.logo i{font:400 1.5em/0 Yellowtail;text-transform:none;color:var(--sun);font-style:normal;margin-right:.1em}
.chip{font:600 8pt Inter;letter-spacing:.08em;text-transform:uppercase;border:.4mm solid #ffffff55;border-radius:99mm;padding:2mm 4.5mm}
.visor{height:112mm;margin-top:15mm;position:relative;display:flex;align-items:center;justify-content:center}
.visor>b{position:absolute;width:15mm;height:15mm;border:1.3mm solid var(--sun)}
.visor>b:nth-child(1){top:0;left:0;border-right:0;border-bottom:0}.visor>b:nth-child(2){top:0;right:0;border-left:0;border-bottom:0}
.visor>b:nth-child(3){bottom:0;left:0;border-right:0;border-top:0}.visor>b:nth-child(4){bottom:0;right:0;border-left:0;border-top:0}
.visor small{position:absolute;font:700 8pt Inter;letter-spacing:.16em;text-transform:uppercase}
.visor .rec{top:6mm;left:7mm;display:flex;align-items:center;gap:2mm}.visor .rec::before{content:"";width:3mm;height:3mm;border-radius:50%;background:#ff4d3d}
.visor .hud{top:6mm;right:7mm;color:var(--mint)}
.visor .num{font-size:290pt;line-height:.8;color:var(--sun);padding-top:.06em}
.tapa h1{font-size:66pt;margin-top:13mm;white-space:nowrap}
.tapa .script{font-size:36pt;line-height:1;color:var(--lime);transform:rotate(-3deg);transform-origin:left;margin:1mm 0 0 2mm}
.tapa .lede{color:var(--mint);max-width:118mm;margin-top:6mm}
.datos{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:8mm;margin-top:auto}
.datos li{border-top:.5mm solid #ffffff40;padding-top:3mm;font-size:9.5pt;color:var(--mint)}
.datos b{display:block;font:400 30pt/1 Anton;color:#fff;margin-bottom:1mm}.datos li:last-child b{color:var(--sun)}

/* 2 · auditoría */
.aud{background:var(--lime);color:var(--ink)}
.medidor{margin-top:8mm;height:15mm;border-radius:2.5mm;background:#0b3d2e24;display:flex;align-items:center;font:600 9.5pt Inter;overflow:hidden}
.medidor i{height:100%;background:var(--ink);color:#fff;display:flex;align-items:center;padding-left:5mm;font-style:normal;border-radius:0 2.5mm 2.5mm 0}
.medidor span{padding-left:4mm}
.tiles{display:grid;grid-template-columns:1.25fr 1.25fr 1fr 1fr;gap:4mm;margin-top:5mm}
.tiles article{border-radius:4mm;padding:5.5mm 5mm 6mm;min-height:62mm;display:flex;flex-direction:column}
.tiles b{font:400 50pt/.9 Anton}.tiles h3{font-size:14pt;margin-top:auto;padding-top:5mm}.tiles p{font-size:8.5pt;line-height:1.35;margin-top:1.5mm}
.t1{background:var(--ink);color:#fff}.t1 b{color:var(--sun)}.t2{background:var(--red);color:#fff}.t3{background:var(--green);color:#fff}.t4{background:var(--sun);color:var(--deep)}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:7mm}
.caja{border:.5mm solid var(--ink);border-radius:4mm;padding:7mm 6.5mm}
.caja h3{font-size:15pt}.caja p,.caja li{font-size:9pt;line-height:1.4}.caja p{margin-top:3mm}
.baja{display:flex;align-items:flex-end;gap:3mm;margin-top:5mm}
.baja div{flex:1;border-top:.8mm solid var(--ink);padding-top:2mm;font:600 8pt Inter;letter-spacing:.06em;text-transform:uppercase}
.baja b{display:block;font:400 30pt/1 Anton;letter-spacing:0}.baja div:last-child{border-color:var(--red)}.baja div:last-child b{color:var(--red)}
.caja ul{list-style:none;margin-top:3mm}.caja li{padding-left:6mm;position:relative;margin-top:1.6mm}
.caja li::before{content:"";position:absolute;left:0;top:.9mm;width:3mm;height:3mm;border-radius:50%;background:var(--ink)}
.caja li.no::before{background:none;border:.5mm solid var(--ink)}
.caja h4{font:700 7.5pt Inter;letter-spacing:.14em;text-transform:uppercase;margin-top:5mm}
.regla{margin-top:7mm;background:var(--ink);color:#fff;border-radius:4mm;padding:5mm 6mm;font-size:10.5pt;line-height:1.4;display:flex;gap:5mm;align-items:center}
.regla .script{font-size:26pt;line-height:1;color:var(--sun);white-space:nowrap}

/* 3 · por laboratorio */
.labs{background:var(--sun);color:var(--deep)}
.barras{flex:1;display:grid;grid-auto-rows:1fr;margin-top:6mm;min-height:0}
.barras>div{display:grid;grid-template-columns:38mm 1fr;align-items:center;gap:4mm;border-bottom:.25mm solid #06140f2e}
.barras span{font:600 9.5pt Inter;text-align:right}
.barras p{display:flex;align-items:center;gap:2.5mm}
.barras i{height:5.4mm;background:var(--ink);border-radius:0 1.2mm 1.2mm 0}
.barras b{font:400 15pt/1 Anton;padding-top:.08em}.barras small{font-size:7.5pt;opacity:.75;white-space:nowrap}
.notas{display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-top:6mm}
.notas p{background:var(--deep);color:#fff;border-radius:4mm;padding:4.5mm 5.5mm;font-size:9.5pt;line-height:1.4}.notas b{color:var(--sun)}

/* 4 · plan */
.plan{background:var(--red);color:#fff}
.plan .lede{color:#ffe2dc}
.cols{display:grid;grid-template-columns:1.12fr 1fr;gap:9mm;margin-top:7mm;flex:1;min-height:0}
.pasos{list-style:none;display:flex;flex-direction:column;justify-content:space-between}
.pasos li{display:grid;grid-template-columns:15mm 1fr;gap:1mm;align-items:start}
.pasos .num{font-size:40pt;line-height:.85;color:var(--sun)}.pasos h3{font-size:15pt}.pasos p{font-size:9.3pt;line-height:1.4;margin-top:1.3mm;color:#ffe9e4}
.pasos code{font:600 8.4pt ui-monospace,Menlo,monospace;background:#00000030;border-radius:1mm;padding:.3mm 1.4mm;white-space:nowrap}
.tomas{display:flex;flex-direction:column;gap:3.5mm}
.tomas article{flex:1;background:#8f1212;border-radius:4mm;display:grid;grid-template-columns:30mm 1fr;gap:4mm;align-items:center;padding:3mm 5mm 3mm 3mm}
.tomas svg{width:30mm;height:30mm;background:#7a0d0d;border-radius:3mm;fill:none;stroke:#fff;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.tomas svg .s{fill:var(--sun);stroke:none}.tomas svg .d{stroke:var(--deep)}.tomas svg text{font:800 9px Inter;fill:var(--deep);stroke:none;text-anchor:middle;letter-spacing:.08em}
.tomas small{font:700 7.5pt Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--sun)}.tomas h3{font-size:14pt;margin-top:1mm}.tomas p{font-size:8.6pt;line-height:1.35;margin-top:1mm;color:#ffe9e4}
.tip{font-size:8.6pt;line-height:1.4;border:.4mm dashed #ffffff80;border-radius:4mm;padding:3mm 4.5mm}.tip b{color:var(--sun)}
.cuenta{margin-top:7mm;background:var(--deep);border-radius:4mm;padding:5mm 6mm;display:grid;grid-template-columns:auto auto auto 1fr;gap:9mm;align-items:center}
.cuenta div{font:600 8pt Inter;letter-spacing:.1em;text-transform:uppercase;color:var(--mint)}.cuenta b{display:block;font:400 32pt/1 Anton;color:var(--sun);letter-spacing:0}
.cuenta p{font-size:8.4pt;line-height:1.4;color:#d5e6dd}

/* 5 · checklist */
.lista{background:var(--mint);padding:10mm 11mm 7mm}
.lista header{height:14mm;display:flex;justify-content:space-between;align-items:center;border-bottom:.6mm solid var(--ink);padding-bottom:3mm;margin-bottom:3mm;color:var(--ink)}
.lista header h2{font-size:20pt;margin:0;white-space:nowrap}.lista header h2 em{color:var(--red);margin-left:.25em;font-size:.9em}
.ley{display:flex;gap:3.5mm;font:600 7.2pt Inter;align-items:center;white-space:nowrap}.ley span{display:flex;align-items:center;gap:1.2mm}
.ley u,.fila u{flex:none;width:5.2mm;height:5.2mm;border:.45mm solid var(--ink);border-radius:1.1mm;background:#fff;text-decoration:none;display:flex;align-items:center;justify-content:center;font:700 6.5pt Inter;color:#0b3d2e59}
.ley i,.fila i{flex:none;display:inline-block;width:2.6mm;height:2.6mm;border-radius:50%;background:var(--red);margin-left:1.5mm;vertical-align:.1mm}
.col2{height:236mm;display:grid;grid-template-columns:1fr 1fr;gap:6mm}
.banda{height:11.5mm;margin-bottom:2mm;border-radius:2.2mm;display:flex;justify-content:space-between;align-items:center;padding:0 4mm}
.banda h3{font-size:15pt;padding-top:.1em}.banda span{font:700 7pt Inter;letter-spacing:.12em;text-transform:uppercase}
.fila{height:7.6mm;margin-bottom:1mm;border-radius:1.8mm;background:#ffffff9c;display:flex;align-items:center;gap:1.4mm;padding:0 1.4mm 0 1.1mm}
.fila b{flex:none;width:16mm;text-align:center;border-radius:1.2mm;font:700 7.6pt/5.4mm ui-monospace,Menlo,monospace;height:5.4mm}
.fila span{flex:1;min-width:0;font:600 7.7pt/1.14 Inter;color:var(--deep);padding-left:.8mm;max-height:6.4mm;overflow:hidden}
.fila u:nth-of-type(1)::after{content:"1"}.fila u:nth-of-type(2)::after{content:"2"}.fila u:nth-of-type(3)::after{content:"3"}
.lista .pie{color:var(--ink);opacity:.85;padding-top:2.5mm}

/* 6 · anexo */
.anexo{background:var(--deep);color:#fff}
.anexo h2{font-size:40pt}.anexo h2 em{color:var(--sun)}.anexo .lede{color:var(--mint);max-width:none}
.bloque{margin-top:5mm;border-top:.5mm solid #ffffff30;padding-top:4mm}
.bloque h3{font-size:19pt}.bloque h3 b{font-weight:400;color:var(--sun);font-size:1.5em;margin-right:.12em}
.bloque>p{font-size:9.6pt;line-height:1.45;color:var(--mint);max-width:165mm;margin-top:2mm}
.pills{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:1.4mm 4mm;margin-top:4mm}
.pills li{display:flex;align-items:center;gap:2mm;font:500 7.5pt/1.12 Inter;background:#ffffff12;border-radius:1.6mm;padding:1.1mm 2mm 1.1mm 1.2mm;min-height:6.6mm}
.pills b{flex:none;font:700 7.4pt ui-monospace,Menlo,monospace;background:var(--sun);color:var(--deep);border-radius:1.1mm;padding:1mm 1.6mm}
.pills.r b{background:#ff6b5c}
.metodo{margin-top:5mm;font-size:8.2pt;line-height:1.45;color:#b8cdc3;border:.4mm solid #ffffff30;border-radius:4mm;padding:4mm 5.5mm}.metodo b{color:#fff}
'''


# lo que no cabe en su caja queda anotado en <html data-desborde>: overflow:hidden lo taparía sin avisar
MEDIR = ('<script>document.fonts.ready.then(()=>{document.documentElement.dataset.desborde=[...document.querySelectorAll(".pg,.fila span,.pills li")]'
         '.filter(x=>x.scrollHeight>x.clientHeight+1||x.scrollWidth>x.clientWidth+1).map(x=>x.className+" +"+(x.scrollHeight-x.clientHeight)+"px:"+x.textContent.slice(0,30)).join("|")})</script>')


def main(registro):
    hoy = datetime.date.today()
    fecha = f'{hoy.day} de {MESES[hoy.month - 1]} de {hoy.year}'
    lunes = hoy + datetime.timedelta(days=7 - hoy.weekday())  # «la próxima semana»
    semana = f'semana del {lunes.day} de {MESES[lunes.month - 1]}'
    todos, g = auditar(registro)
    bod, n = g['bodega'], len(g['bodega'])
    en_cat = collections.Counter(lab(p['sku']) for p in todos if p['sku'][:3] in MARCA)
    por_lab = collections.defaultdict(list)
    for p in sorted(bod, key=lambda p: p['name'].lower()): por_lab[lab(p['sku'])].append(p)
    grupos = sorted(por_lab.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    cols, donde = columnas(grupos)
    n_lista = -(-len(cols) // 2)
    pie = lambda k, t=f'Lumina Health · Productos sin foto · {fecha}': f'<div class="pie"><span>{t}</span><span>{k}</span></div>'

    tapa = f'''<section class="pg tapa">
<header><div class="logo"><i>Lumina</i>Health</div><span class="chip">Informe para gerencia · {fecha}</span></header>
<div class="visor"><b></b><b></b><b></b><b></b><small class="rec">Foto pendiente</small><div class="num">{n}</div><small class="hud">Bodega {BODEGA} · Dropi</small></div>
<h1>Productos sin foto</h1><p class="script">nos vamos a la bodega</p>
<p class="lede">Auditoría de imágenes del catálogo en Dropi y plan para la jornada de fotos en bodega, {semana}.</p>
<ul class="datos"><li><b>{miles(len(todos))}</b>productos en el catálogo</li><li><b>{miles(len(g["real"]))}</b>ya tienen foto real</li><li><b>{n}</b>hay que fotografiar</li></ul></section>'''

    pct = round(100 * len(g['real']) / len(todos))
    gris = n + len(g['por_subir'])
    baja = ''.join(f'<div><b>{v}</b>{d}</div>' for d, v in HISTORIA + [(f'{hoy.day} {MESES[hoy.month - 1][:3]}', gris)])
    aud = f'''<section class="pg aud"><div class="ojo">01 · Auditoría</div><h2>Así está el catálogo <em>hoy</em></h2>
<p class="lede">Leímos los {miles(len(todos))} productos de Dropi con el conector y revisamos la primera imagen de cada uno. El que todavía muestra el cartel gris de «foto pendiente» cuenta como sin foto.</p>
<div class="medidor"><i style="width:{100 * len(g["real"]) / len(todos):.1f}%">{pct} % del catálogo ya tiene foto real</i><span>{100 - pct} % sin foto</span></div>
<div class="tiles"><article class="t1"><b>{miles(len(g["real"]))}</b><h3>Con foto real</h3><p>Listos para vender y para hacer contenido.</p></article>
<article class="t2"><b>{n}</b><h3>Van a la bodega</h3><p>No apareció en internet una foto del mismo producto en la misma presentación.</p></article>
<article class="t3"><b>{len(g["por_subir"])}</b><h3>Foto encontrada</h3><p>Ya está descargada. Falta subirla a Dropi.</p></article>
<article class="t4"><b>{len(g["revisar"])}</b><h3>Por revisar</h3><p>Dropi los muestra sin imagen principal.</p></article></div>
<div class="dos"><div class="caja"><h3>El cartel gris va bajando</h3><div class="baja">{baja}</div>
<p>Productos con el cartel gris en cada revisión. Los {gris} de hoy son los {n} de la jornada más los {len(g["por_subir"])} con foto por subir.</p></div>
<div class="caja"><h3>Dónde se buscó</h3><ul><li>Tiendas oficiales de Lissia, Funat, Natural Systems, Mineralin y Jaquin</li>
<li>9 droguerías en línea y tiendas naturistas colombianas</li><li>Mercado Libre, producto por producto</li></ul>
<h4>Faltó revisar</h4><ul><li class="no">Facebook, Instagram, Cruz Verde, Farmatodo y Google Imágenes</li></ul></div></div>
<div class="regla"><span class="script">La regla</span><p>Ninguna foto es inventada ni hecha con IA. Si no aparecía el mismo producto en la misma presentación, no se subió nada. Por eso estos {n} necesitan cámara.</p></div>{pie(2)}</section>'''

    tope = len(grupos[0][1])
    barras = ''.join(f'<div><span>{e(k)}</span><p><i style="flex:0 0 calc((100% - 46mm)*{len(v) / tope:.4f})"></i><b>{len(v)}</b>'
                     f'<small>de {en_cat[k]} · pág. {5 + donde[k] // 2}</small></p></div>' for k, v in grupos)
    tres = [k for k, _ in grupos[:3]]
    descubiertos = sorted(grupos, key=lambda kv: -len(kv[1]) / en_cat[kv[0]])[:3]
    labs = f'''<section class="pg labs"><div class="ojo">02 · Dónde están</div><h2>Los {n}, por <em>laboratorio</em></h2>
<p class="lede">La barra muestra cuántos productos de cada laboratorio faltan por fotografiar. Al lado, cuántos tiene ese laboratorio en el catálogo y en qué página está su checklist.</p>
<div class="barras">{barras}</div>
<div class="notas"><p><b>{sum(len(v) for _, v in grupos[:3])} de los {n}</b> están en tres laboratorios: {lista(tres)}. Empezando por ahí se resuelve más de un tercio de la jornada.</p>
<p><b>Los más descubiertos:</b> {lista([f"{k} ({len(v)} de {en_cat[k]})" for k, v in descubiertos])}. Casi toda su línea está sin foto.</p></div>{pie(3)}</section>'''
    assert 3 * sum(len(v) for _, v in grupos[:3]) > n, 'la nota dice «más de un tercio»'

    pasos = [('Llevar lo justo', 'Celular con buena cámara, trípode, cartulina de fondo liso, un aro de luz o una ventana y un paño para limpiar los envases.'),
             ('Un set fijo', 'Mesa, fondo y luz quietos todo el día. Así las fotos salen parejas y sirven para el catálogo y para el contenido.'),
             ('Tres fotos por producto', 'Frente, registro INVIMA y tabla de composición. El texto tiene que leerse al hacer zoom.'),
             ('Nombrar y marcar', f'Cada archivo lleva el código: <code>{grupos[0][1][0]["sku"]}_1.jpg</code> <code>_2.jpg</code> <code>_3.jpg</code>. Se marca la casilla de cada foto en el checklist.'),
             ('Entregar por laboratorio', 'Una carpeta por laboratorio. Con eso subimos las fotos a Dropi y arrancamos el contenido.')]
    plan = f'''<section class="pg plan"><div class="ojo">03 · Plan</div><h2>La jornada en <em>bodega</em></h2>
<p class="lede">{semana.capitalize()}. Se monta un solo set y los productos pasan por él, laboratorio por laboratorio, con el checklist en la mano.</p>
<div class="cols"><ol class="pasos">{"".join(f'<li><b class="num">{i}</b><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(pasos, 1))}</ol>
<div class="tomas">{"".join(f'<article><svg viewBox="0 0 100 100">{s}</svg><div><small>Foto {i}</small><h3>{t}</h3><p>{d}</p></div></article>' for i, (t, d, s) in enumerate(TOMAS, 1))}
<p class="tip"><b>Para contenido:</b> si el producto se presta, una cuarta foto libre, en la mano o junto a su línea.</p></div></div>
<div class="cuenta"><div><b>{n}</b>productos</div><div><b>{miles(n * 3)}</b>fotos</div><div><b>≈ {round(n * MIN_FOTO / 60)} h</b>de cámara</div>
<p>Estimado a {MIN_FOTO} minutos por producto con el set montado. Conviene medir el ritmo real con los primeros 20 y ajustar. Con dos equipos alcanza en un día.</p></div>{pie(4)}</section>'''

    cab = ('<header><h2>Checklist de bodega<em>foto por foto</em></h2><div class="ley"><span><u>1</u>Frente</span><span><u>2</u>INVIMA</span>'
           '<span><u>3</u>Composición</span><span><i></i>Confirmar cuál es</span></div></header>')
    listas = ''.join(f'<section class="pg lista">{cab}<div class="col2"><div>{"".join(cols[i])}</div><div>{"".join(cols[i + 1]) if i + 1 < len(cols) else ""}</div></div>'
                     f'{pie(5 + i // 2, "Si un producto no está en la bodega, se tacha su código.")}</section>' for i in range(0, len(cols), 2))

    pill = lambda p: f'<li><b>{e(p["sku"])}</b>{e(p["name"])}</li>'
    anexo = f'''<section class="pg anexo"><div class="ojo">04 · Fuera de la jornada</div><h2>Lo que se resuelve <em>sin cámara</em></h2>
<p class="lede">Tienen el cartel gris o la galería vacía, pero no hay que fotografiarlos.</p>
<div class="bloque"><h3><b>{len(g["por_subir"])}</b>con foto ya encontrada</h3><p>Están descargadas y aprobadas. Solo falta subirlas a Dropi.</p>
<ul class="pills">{"".join(map(pill, sorted(g["por_subir"], key=lambda p: p["sku"])))}</ul></div>
<div class="bloque"><h3><b>{len(g["revisar"])}</b>por revisar en Dropi</h3><p>En el listado de hoy salen con la galería vacía. Hay que abrirlos en la página de edición: si tienen fotos sin imagen principal, se marca una; si no tienen ninguna, se suman a la jornada.</p>
<ul class="pills r">{"".join(map(pill, sorted(g["revisar"], key=lambda p: p["sku"])))}</ul></div>
<p class="metodo"><b>Cómo se hizo.</b> Catálogo de Dropi leído completo con el conector el {fecha}: {miles(len(todos))} productos de la bodega {BODEGA}. Se descargó la primera imagen de cada producto y se comparó con el cartel gris de «foto pendiente». En el checklist, el punto rojo marca {sum(p["duda"] for p in bod)} productos que tienen una foto en internet descartada por duda de presentación: en la bodega se confirma cuál es.</p>{pie(5 + n_lista)}</section>'''

    doc = (f'<!doctype html><html lang="es"><meta charset="utf-8"><title>Productos sin foto · Lumina Health</title><style>'
           f'{CSS.replace("__F__", os.path.join(RAIZ, "web", "assets", "fonts"))}</style>{tapa}{aud}{labs}{plan}{listas}{anexo}{MEDIR}</html>')
    carpeta = os.path.join(RAIZ, 'salida', f'bodega_fotos_{hoy}')
    os.makedirs(carpeta, exist_ok=True)
    base = os.path.join(carpeta, f'Fotos_Bodega_Lumina_Health_{hoy}')
    open(base + '.html', 'w', encoding='utf-8').write(doc)
    json.dump({k: sorted(p['sku'] for p in v) for k, v in g.items() if k != 'real'} | {'duda_presentacion': sorted(p['sku'] for p in bod if p['duda'])},
              open(os.path.join(carpeta, 'auditoria.json'), 'w'), indent=1)
    dom = subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--virtual-time-budget=4000', '--dump-dom', 'file://' + base + '.html'],
                         check=True, capture_output=True, text=True, timeout=600).stdout
    desborde = re.search(r'data-desborde="([^"]*)"', dom)
    assert desborde and not desborde.group(1), f'no cabe: {desborde and desborde.group(1)}'
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={base}.pdf',
                    'file://' + base + '.html'], check=True, capture_output=True, timeout=600)
    paginas = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', base + '.pdf'], capture_output=True, text=True, check=True).stdout).group(1))
    assert paginas == 5 + n_lista, f'{paginas} páginas: alguna se desbordó (se esperaban {5 + n_lista})'
    shutil.copy(base + '.pdf', os.path.expanduser('~/Descargas/'))
    print(json.dumps({'en_dropi': len(todos)} | {k: len(v) for k, v in g.items()} | {'duda_presentacion': sum(p['duda'] for p in bod),
                     'laboratorios': {k: len(v) for k, v in grupos}, 'paginas': paginas, 'pdf': base + '.pdf',
                     'MB': round(os.path.getsize(base + '.pdf') / 1e6, 2)}, ensure_ascii=False))


if __name__ == '__main__':
    main(sys.argv[1])
