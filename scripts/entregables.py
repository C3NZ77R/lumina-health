#!/usr/bin/env python3
"""Entregables de la auditoría: salida/CORREGIR_EN_DROPI.html y salida/SIN_FOTO.csv. Solo lee catalogo/ y salida/*.xlsx.
Uso: python3 scripts/entregables.py <journal de la revisión de fotos de publicados (27/11)>"""
import collections, csv, glob, html, json, os, sys
from auditoria import filas
from catalogos import norm, puntaje, cantidades, compatibles, SALIDA as CATALOGO

ORDEN = {'critica': 0, 'alta': 1, 'media': 2, 'baja': 3}
OCULTAR = ('HTY045', 'FUN032', 'FRE203')
# condiciones del segundo revisor sobre los textos: lo que se cambia antes de ofrecerlos para pegar
CAMBIOS = {'HTY045': ('Lea la lista completa en la etiqueta.', '[FALTA: leer en el frasco el medicamento que va entre «insulina» y «cafeína», agregarlo y borrar este corchete.]'),
           'NTF002': ('Posología: 25 gotas 3 veces al día.', 'Posología: 20 a 30 gotas 3 veces al día.')}
NOTAS = {'NTF002': 'Se conservó la dosis publicada (20 a 30 gotas); la etiqueta fotografiada, de un registro anterior, dice 25. Confirmar en el frasco actual.',
         'FRE090': 'La fuente citada del registro no lo publica y la caja fotografiada muestra uno anterior: confirmar el número en la caja.',
         'SIS016': 'El registro vence el 22/12/2026: pedir la renovación.'}
# fotos cuya etiqueta contradice la tabla o parecen redibujadas (hallazgos de los agentes de INVIMA y descripciones)
ETIQUETA = {'BOT012': ([1, 3], 'La etiqueta visible muestra otro número de registro y otra categoría'),
            'FIT002': ([1], 'La etiqueta imprime un registro vencido'), 'FUN069': ([2], 'La etiqueta imprime un registro vencido y otra fórmula'),
            'FRE054': ([1, 2], 'Parece imagen redibujada: cotejar con el envase'), 'FRE105': ([1, 2], 'Parece imagen redibujada: cotejar con el envase'),
            'FRE203': ([2, 3], 'Parece redibujada; la etiqueta muestra otra notificación sanitaria'),
            'BOT029': ([3], 'Los laterales de la foto muestran la etiqueta de otro producto: retirarla'),
            'SIS013': ([2], 'La foto muestra un registro distinto al publicado: no usarla hasta ver el frasco')}


def juntar(*listas):
    """{codigo: (fotos malas ordenadas, [motivos])} a partir de (codigo, fotos, motivo)."""
    out = {}
    for c, f, m in (x for l in listas for x in l):
        a, b = out.get(c, (set(), []))
        out[c] = (a | set(f), b + [m])
    return {c: (sorted(a), b) for c, (a, b) in out.items()}


assert juntar([('A', [3], 'x')], [('A', [1, 3], 'y')]) == {'A': ([1, 3], ['x', 'y'])}


def main(journal):
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    A = 'catalogo/auditoria/'
    J = lambda f: json.load(open(f, encoding='utf-8'))
    D = J(A + 'dropi.json'); porsku = {p['sku']: p for p in D if p['sku']}
    P = {r['codigo']: r for r in csv.DictReader(open('catalogo/productos.csv', encoding='utf-8'), delimiter=';')}
    versiones = collections.defaultdict(list)
    for f in sorted(glob.glob('salida/viejos/*.xlsx') + glob.glob('salida/TANDA_*.xlsx'), key=os.path.getmtime):
        for r in filas(f): versiones[r['sku']].append(r)
    vivo = {s: ([r for r in versiones[s] if r['nombre'] == p['name']] or versiones[s])[-1] for s, p in porsku.items() if s in versiones}
    pend = {r['sku']: r for f in glob.glob('salida/TANDA_*.xlsx') for r in filas(f)}
    e = html.escape

    # --- descripciones
    textos = [p for p in J(A + 'descripciones_publicas.json')['refutados']['productos'] if p['veredicto'] == 'corregir']
    registros = {r['codigo']: r for r in csv.DictReader(open('catalogo/invima.csv', encoding='utf-8-sig'), delimiter=';')}
    for p in textos:
        if p['codigo'] in CAMBIOS:
            viejo, nuevo = CAMBIOS[p['codigo']]; t = html.unescape(p['texto_nuevo'])
            assert t.count(viejo) == 1, p['codigo']; p['texto_nuevo'] = t.replace(viejo, nuevo)
    fito = {p['codigo'] for p in textos if registros[p['codigo']]['registro'].startswith(('PFM', 'PFT'))}
    textos.sort(key=lambda p: (p['codigo'] not in OCULTAR, ORDEN[p['gravedad']], p['codigo']))
    largos = [p['codigo'] for p in textos if not 150 <= len(html.unescape(p['texto_nuevo'])) <= 2500]
    assert not largos, f'texto fuera de rango: {largos}'
    h = ['<!doctype html><meta charset="utf-8"><title>Correcciones en Dropi</title><style>'
         'body{font:15px/1.45 system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px}'
         'section{border:1px solid #ccc;border-radius:8px;padding:12px;margin:14px 0}.u{border:2px solid #b00020}'
         'textarea{width:100%;height:220px}img{width:180px;height:180px;object-fit:contain;border:1px solid #ccc;margin:4px}'
         'figure{display:inline-block;margin:0;text-align:center}.m img{border:4px solid #b00020}button{padding:6px 14px}</style>',
         '<h1>Correcciones en Dropi</h1><p>Busca cada producto en Dropi por su ID o código. Los textos se armaron con fotos de etiqueta: '
         '<b>antes de pegarlos, compáralos con el envase de la bodega</b> (varias fotos son de un registro anterior).</p>',
         '<h2>0. Primero: dejar de ofrecer</h2><p><b>Registro INVIMA vencido según la tabla.</b> Desactívalos (o stock 0) hasta tener constancia de renovación:</p><ul>']
    h += [f'<li>{p["sku"]} · {e(p["name"])} · ID {p["id"]} · {e(registros[p["sku"]]["registro"])} vencido el {registros[p["sku"]]["vence"]}</li>'
          for p in D if p['sku'] and registros[p['sku']]['estado'] == 'sin']
    h.append('</ul><p><b>Públicos creados a mano, sin código ni revisión.</b> Ponlos privados hasta identificar producto, registro y condición de venta:</p><ul>' + ''.join(
        f'<li>ID {p["id"]} · {e(p["name"])} · stock {p["stock"]}</li>' for p in D if not p['sku']) + '</ul>')
    h.append(f'<h2>1. Descripciones ({len(textos)})</h2><p>Los textos se reconstruyeron a partir de los archivos que cargamos, no se leyeron de Dropi.</p>')
    for p in textos:
        c = p['codigo']; d = porsku[c]; urg = c in OCULTAR
        privado = c in fito or c in ('FRE203', 'FRE090')
        h.append(f'<section class="{"u" if urg else ""}"><h3>{c} · {e(d["name"])} · ID {d["id"]}</h3>'
                 f'<p><b>{"OCULTAR HOY (ponlo privado). " if urg else ""}Gravedad {p["gravedad"]}.</b> {e(html.unescape(p["evidencia"]))}</p>'
                 f'<p><b>Qué hacer antes de pegar:</b> {e(NOTAS.get(c) or html.unescape(p["accion"]))}</p>'
                 + ('<p style="color:#b00020"><b>Mantener PRIVADO' + (' hasta que un asesor regulatorio apruebe publicar indicaciones de fitoterapéuticos' if c in fito else ' hasta confirmar en el envase') + '.</b></p>' if privado else '') +
                 f'<textarea readonly>{e(html.unescape(p["texto_nuevo"]))}</textarea><br>'
                 '<button onclick="const t=this.parentNode.querySelector(\'textarea\');t.select();document.execCommand(\'copy\');this.textContent=\'Copiado\'">Copiar texto</button></section>')

    # --- fotos
    antes = [(x['codigo'], x['malas'], x.get('motivo') or x.get('nota') or 'Banner, sello o foto que no corresponde (revisión del 27/11)')
             for l in open(journal, encoding='utf-8') for d in [json.loads(l)] if d.get('type') == 'result'
             for x in (d.get('result') or {}).get('productos', []) if x['malas'] and x['codigo'] in porsku and porsku[x['codigo']]['is_private'] != 'true']
    nuevas = [(x['codigo'], x['fotos_malas'], f"{x['gravedad'].replace('_', ' ')}: {x['motivo']}") for x in J(A + 'fotos_publicados_privados.json')['problemas']]
    etiqueta = [(c, f, m) for c, (f, m) in ETIQUETA.items() if c in porsku]
    repetidas = [(x['codigo'], x['repetidas'], 'Foto repetida') for l in open(journal, encoding='utf-8') for d in [json.loads(l)] if d.get('type') == 'result'
                 for x in (d.get('result') or {}).get('productos', []) if x['repetidas'] and not x['malas'] and x['codigo'] in porsku and porsku[x['codigo']]['is_private'] != 'true']
    fotos = juntar(antes, nuevas, etiqueta, repetidas)
    h.append(f'<h2>2. Fotos de productos publicados ({len(fotos)})</h2><p>Las marcadas en rojo son las que hay que cambiar o confirmar. '
             'Las de los 13 señalados el 27/11 pueden estar ya corregidas; los reemplazos están en <code>salida/fotos_reemplazo/</code>.</p>')
    for c in sorted(fotos, key=lambda c: (porsku[c]['is_private'] == 'true', c)):
        malas, motivos = fotos[c]; d = porsku[c]
        imgs = ''.join(f'<figure class="{"m" if n in malas else ""}"><img loading="lazy" src="{e(u)}"><figcaption>Foto {n}</figcaption></figure>'
                       for n, u in enumerate(vivo.get(c, {}).get('fotos', []), 1))
        h.append(f'<section><h3>{c} · {e(d["name"])} · ID {d["id"]} · {"privado" if d["is_private"] == "true" else "PÚBLICO"}</h3>'
                 f'<p>Cambiar o confirmar foto(s) {", ".join(map(str, malas))}. {e(" / ".join(motivos))}</p>{imgs}</section>')
    manual = [p for p in D if not p['sku']]
    h.append('<h2>3. Productos creados a mano (sin código)</h2><ul>' + ''.join(
        f'<li>ID {p["id"]} · {e(p["name"])} · {"privado" if p["is_private"] == "true" else "PÚBLICO"} · stock {p["stock"]}: '
        'ponle el código de bodega y stock 300, y revisa que no esté repetido.</li>' for p in manual) + '</ul>')
    open('salida/CORREGIR_EN_DROPI.html', 'w', encoding='utf-8').write(''.join(h))

    # --- sin foto
    cat = J(CATALOGO)
    for r in cat: r['_n'], r['_q'] = norm(r['titulo']), cantidades(r['titulo'])
    fichas = {x['codigo']: x for x in map(J, glob.glob('catalogo/fichas/*.json'))}
    sin = []
    for c, p in P.items():
        fila = vivo.get(c) if c in porsku else pend.get(c)
        if fila and 'dummyimage' not in ''.join(fila['fotos']): continue
        a, q = norm(p['nombre']), cantidades(p['nombre'])
        cands = sorted((r for r in cat if r['lab'] == c[:3] and r['imagenes'] and compatibles(q, r['_q']) and puntaje(a, r['_n']) >= 0.5),
                       key=lambda r: -puntaje(a, r['_n']))[:6]
        nf = len(fichas.get(c, {}).get('imagenes', []))
        enlaces = len({u for r in cands for u in r['imagenes']})
        via = ('0 no buscar: registro vencido' if registros[c]['estado'] == 'sin'
               else '1 ya hay fotos en la ficha' if nf >= 3 else '2 revisar candidatas ya descargadas' if nf + enlaces >= 3
               else '3 completar 1-2 candidatas' if nf + enlaces else '4 buscar en la web o foto de bodega')
        donde = (f'Dropi {"privado" if porsku[c]["is_private"] == "true" else "público"} ID {porsku[c]["id"]}' if c in porsku
                 else fila['archivo'] if fila else 'fuera: sin precio, alerta o código no de bodega')
        sin.append([c, p['nombre'], p['laboratorio'], donde, via, nf, enlaces, cands[0]['url'] if cands else ''])
    sin.sort(key=lambda r: (r[4], r[0]))
    w = csv.writer(open('salida/SIN_FOTO.csv', 'w', encoding='utf-8-sig', newline=''), delimiter=';')
    w.writerow(['codigo', 'producto_bodega', 'laboratorio', 'donde_esta', 'como_conseguir_la_foto', 'fotos_en_ficha', 'enlaces_candidatos', 'pagina_candidata'])
    w.writerows(sin)
    print('descripciones', len(textos), '· fotos por revisar', len(fotos), 'públicos', sum(porsku[c]['is_private'] != 'true' for c in fotos), '· manuales', len(manual))
    print('sin foto real', len(sin), dict(sorted(collections.Counter(r[4] for r in sin).items())))
    print('por ubicación', dict(collections.Counter(r[3].split(' ID')[0].split(':')[0].rstrip('_0123456789.xlsx') for r in sin)))
    print('con ficha', [r[0] for r in sin if r[4].startswith('1')])


if __name__ == '__main__':
    main(sys.argv[1])
