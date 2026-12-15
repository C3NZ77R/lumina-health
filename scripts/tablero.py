#!/usr/bin/env python3
"""Tablero de mando del catálogo: lee los CSV/JSON locales y escribe salida/tablero/index.html.

  python3 scripts/tablero.py            genera el tablero y dice dónde quedó

Solo lee. La página es un único archivo, sin CDN ni fuentes remotas: se abre con doble clic.
El cruce entre fuentes se hace por el código de bodega (último tramo del Handle de Shopify,
igual al Variant SKU) y, para la selección de Juan, por el Handle y el id de Dropi (etiqueta dropi-<id>).
Lo que no se puede cruzar se cuenta como «sin dato»; no se adivina.
"""
import csv, datetime, html, json, re, statistics, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from invima import leer, MAESTRO, RAIZ  # leer(): CSV con «;» y BOM, el formato de catalogo/*.csv

SHOPIFY = RAIZ / 'shopify' / 'productos_shopify.csv'
JUAN = RAIZ / 'shopify' / 'seleccion_juan_ecommerce.csv'
PRODUCTOS = RAIZ / 'catalogo' / 'productos.csv'
FICHAS = RAIZ / 'catalogo' / 'fichas'
GRISES = RAIZ / 'catalogo' / 'auditoria' / 'grises_20261204_final.txt'
JUAN_DROPI = RAIZ / 'catalogo' / 'auditoria' / 'juan32_dropi.csv'
SALIDA = RAIZ / 'salida' / 'tablero' / 'index.html'

EN_CONSTRUCCION = 'Ficha en construcción'
MARGEN_MINIMO = 3000
CUANTOS_ARREGLAR = 50

FOTO = {'real': 'Foto real', 'gris': 'Imagen gris', 'sin': 'Sin foto'}
FICHA = {'completa': 'Completa', 'construccion': 'En construcción', 'vacia': 'Vacía'}
INVIMA = {'vigente': 'Vigente', 'vencido': 'Vencido', 'sin_registro': 'Sin registro', 'sin_dato': 'Sin dato'}
CAUSAS = {'foto': 'Foto real', 'ficha': 'Ficha completa', 'invima': 'INVIMA vigente', 'margen': f'Margen ≥ {MARGEN_MINIMO:,}'.replace(',', '.')}


def leer_shopify(ruta=SHOPIFY):
    csv.field_size_limit(10 ** 9)
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        filas = list(csv.DictReader(f))
    return [x for x in filas if x['Title'].strip()]  # las filas sin título son imágenes extra del mismo producto


def numero(texto):
    try:
        return int(float(texto))
    except (TypeError, ValueError):
        return None


def estado_invima(fila, hoy):
    """vigente / vencido / sin_registro / sin_dato a partir de una fila de catalogo/invima.csv (o None si no cruzó)."""
    if fila is None: return 'sin_dato', 'sin código para cruzar con invima.csv'
    vence = fila['vence']
    if fila['estado'] == 'con':
        if vence and vence < hoy: return 'vencido', f'venció el {vence}'
        return 'vigente', f'vence el {vence}' if vence else 'sin fecha de vencimiento anotada'
    if fila['estado'] == 'sin':
        if vence and vence < hoy: return 'vencido', f'venció el {vence}'
        return 'sin_registro', fila['nota'] or 'marcado «sin» en invima.csv'
    if fila['registro']: return 'sin_dato', f'registro candidato {fila["registro"]} sin verificar'
    return 'sin_dato', 'sin verificar en invima.csv'


def cargar(hoy=None):
    """Lista de productos de Shopify, cada uno con lo que se pudo cruzar de las demás fuentes."""
    hoy = hoy or datetime.date.today().isoformat()
    catalogo = {f['codigo'].upper(): f for f in leer(PRODUCTOS)}
    invima = {f['codigo'].upper(): f for f in leer(MAESTRO)}
    fichas = {p.stem.upper() for p in FICHAS.glob('*.json')}
    grises = set(GRISES.read_text(encoding='utf-8').split())
    juan = {f['handle']: f for f in csv.DictReader(open(JUAN, encoding='utf-8-sig', newline=''))}
    juan_dropi = {f['id']: f for f in leer(JUAN_DROPI)}
    conocidos = set(catalogo) | set(invima)
    productos = []
    for x in leer_shopify():
        cola = x['Handle'].rsplit('-', 1)[-1].upper()
        sku = x['Variant SKU'].strip().upper()
        codigo = cola if cola in conocidos else sku if sku in conocidos else None
        dropi = re.search(r'dropi-(\d+)', x['Tags'])
        precio, costo = numero(x['Variant Price']), numero(x['Cost per item'])
        cuerpo = x['Body (HTML)']
        inv, detalle = estado_invima(invima.get(codigo), hoy)
        p = {
            'handle': x['Handle'], 'titulo': x['Title'].strip(), 'tipo': x['Type'].strip() or 'Sin tipo',
            'vendor': x['Vendor'].strip(), 'activo': x['Status'].strip() == 'active',
            'codigo': codigo, 'dropi': dropi.group(1) if dropi else None,
            'laboratorio': catalogo[codigo]['laboratorio'] if codigo in catalogo else None,
            'precio': precio, 'costo': costo, 'margen': None if precio is None or costo is None else precio - costo,
            'imagen': bool(x['Image Src'].strip()),
            'foto': 'sin' if not x['Image Src'].strip() else 'gris' if codigo in grises else 'real',
            'ficha': 'construccion' if EN_CONSTRUCCION in cuerpo else 'completa' if cuerpo.strip() else 'vacia',
            'ficha_json': codigo in fichas, 'invima': inv, 'invima_detalle': detalle,
            'juan': x['Handle'] in juan,
        }
        if p['juan']:
            p['juan_fila'] = juan[x['Handle']]
            p['juan_dropi'] = juan_dropi.get(p['dropi'])
        p['falta'] = [c for c, ok in (('foto', p['foto'] == 'real'), ('ficha', p['ficha'] == 'completa'),
                                      ('invima', inv == 'vigente'),
                                      ('margen', p['margen'] is not None and p['margen'] >= MARGEN_MINIMO)) if not ok]
        productos.append(p)
    return productos


def mediana(valores):
    valores = [v for v in valores if v is not None]
    return statistics.median(valores) if valores else None


def grupo(productos):
    n = len(productos)
    return {'n': n, 'foto': sum(p['foto'] == 'real' for p in productos), 'ficha': sum(p['ficha'] == 'completa' for p in productos),
            'invima': sum(p['invima'] == 'vigente' for p in productos), 'listos': sum(not p['falta'] for p in productos),
            'margen': mediana(p['margen'] for p in productos)}


def por(productos, clave, vacio):
    grupos = {}
    for p in productos:
        grupos.setdefault(p[clave] or vacio, []).append(p)
    return sorted(((k, grupo(v)) for k, v in grupos.items()), key=lambda kv: -kv[1]['n'])


def que_le_falta(p):
    """Texto de lo único que le falta a un producto y qué tan a la mano está arreglarlo (0 = lo más fácil)."""
    causa = p['falta'][0]
    if causa == 'ficha':
        if p['ficha_json']: return 0, 'Ficha: ya hay ficha verificada en catalogo/fichas, falta subirla a la tienda'
        return 3, 'Ficha: sigue «en construcción» y no hay ficha verificada en disco' if p['ficha'] == 'construccion' else 'Ficha: el Body está vacío'
    if causa == 'foto':
        return 2, 'Foto: tiene la imagen gris de relleno' if p['foto'] == 'gris' else 'Foto: no tiene imagen'
    if causa == 'invima':
        if p['invima'] == 'sin_dato' and 'candidato' in p['invima_detalle']: return 1, f'INVIMA: {p["invima_detalle"]}'
        if p['invima'] == 'sin_dato': return 4, f'INVIMA: {p["invima_detalle"]}'
        return 5, f'INVIMA: {INVIMA[p["invima"]].lower()} ({p["invima_detalle"]})'
    return 3, f'Margen: {pesos(p["margen"])} (mínimo {pesos(MARGEN_MINIMO)})' if p['margen'] is not None else 'Margen: falta precio o costo'


def resumen(productos):
    """Todas las cifras del tablero. Las pruebas comparan esto con conteos hechos aparte."""
    n = len(productos)
    inv = Counter(p['invima'] for p in productos)
    margenes = [p['margen'] for p in productos if p['margen'] is not None]
    casi = [p for p in productos if len(p['falta']) == 1]
    for p in casi:
        p['dificultad'], p['arreglo'] = que_le_falta(p)
    casi.sort(key=lambda p: (not p['juan'], p['dificultad'], -(p['margen'] or 0), p['titulo']))
    return {
        'total': n, 'activos': sum(p['activo'] for p in productos), 'borradores': sum(not p['activo'] for p in productos),
        'con_foto': sum(p['imagen'] for p in productos), 'foto': Counter(p['foto'] for p in productos),
        'ficha': Counter(p['ficha'] for p in productos), 'ficha_json': sum(p['ficha_json'] for p in productos),
        'ficha_json_sin_subir': sum(p['ficha_json'] and p['ficha'] != 'completa' for p in productos),
        'invima': inv, 'invima_candidato': sum('candidato' in p['invima_detalle'] for p in productos),
        'margen_mediano': mediana(margenes), 'margen_bajo': sum(m < MARGEN_MINIMO for m in margenes),
        'margen_sin_dato': n - len(margenes), 'margen_min': min(margenes, default=None), 'margen_max': max(margenes, default=None),
        'listos': sum(not p['falta'] for p in productos),
        'fallan': {c: sum(c in p['falta'] for p in productos) for c in CAUSAS},
        'n_faltas': Counter(len(p['falta']) for p in productos),
        'casi': casi, 'casi_por_causa': Counter(p['falta'][0] for p in casi),
        'sin_codigo': [p for p in productos if not p['codigo']],
        'sin_laboratorio': sum(not p['laboratorio'] for p in productos),
        'sin_dropi': sum(not p['dropi'] for p in productos),
        'laboratorios': por(productos, 'laboratorio', 'Sin dato (sin código)'),
        'tipos': por(productos, 'tipo', 'Sin tipo'),
        'juan': [p for p in productos if p['juan']],
    }


# ---------- HTML ----------

def pesos(v):
    return 'sin dato' if v is None else '$' + f'{round(v):,}'.replace(',', '.')


def miles(v):
    return f'{v:,}'.replace(',', '.')


def pct(parte, total):
    return 0 if not total else round(100 * parte / total, 1)


def e(texto):
    return html.escape(str(texto))


def cifra(valor, etiqueta, nota='', clase=''):
    return f'<div class="cifra {clase}"><b>{e(valor)}</b><span>{e(etiqueta)}</span><small>{nota}</small></div>'


def barra(parte, total, clase=''):
    p = pct(parte, total)
    return (f'<td data-v="{p}"><div class="celda"><div class="barra {clase}"><i style="width:{p}%"></i></div>'
            f'<span>{str(p).replace(".", ",")}%</span></div></td>')


def pastilla(clase, texto, detalle=''):
    extra = f'<small>{e(detalle)}</small>' if detalle else ''
    return f'<span class="p {clase}">{e(texto)}</span>{extra}'


def p_foto(p): return pastilla({'real': 'ok', 'gris': 'mal', 'sin': 'mal'}[p['foto']], FOTO[p['foto']])
def p_ficha(p): return pastilla('ok' if p['ficha'] == 'completa' else 'mal', FICHA[p['ficha']])
def p_invima(p): return pastilla({'vigente': 'ok', 'vencido': 'mal', 'sin_registro': 'mal', 'sin_dato': 'nd'}[p['invima']], INVIMA[p['invima']], p['invima_detalle'])


def tabla_grupos(titulo_col, grupos):
    filas = ''.join(
        f'<tr><td data-v="{e(k)}">{e(k)}</td><td class="n" data-v="{g["n"]}">{miles(g["n"])}</td>'
        f'{barra(g["foto"], g["n"])}{barra(g["ficha"], g["n"])}{barra(g["invima"], g["n"])}'
        f'<td class="n" data-v="{g["margen"] or 0}">{pesos(g["margen"])}</td>'
        f'<td class="n" data-v="{g["listos"]}">{miles(g["listos"])}</td></tr>' for k, g in grupos)
    return (f'<div class="tabla"><table class="orden"><thead><tr><th>{titulo_col}</th><th class="n">Productos</th>'
            f'<th>% con foto real</th><th>% con ficha completa</th><th>% INVIMA vigente</th>'
            f'<th class="n">Margen mediano</th><th class="n">Listos</th></tr></thead><tbody>{filas}</tbody></table></div>')


def fecha_archivo(ruta):
    return datetime.datetime.fromtimestamp(ruta.stat().st_mtime).strftime('%d/%m/%Y %H:%M')


def pagina(r, ahora):
    n = r['total']
    inv, foto, ficha = r['invima'], r['foto'], r['ficha']
    sin_dato_invima = inv['sin_dato']
    cifras = ''.join([
        cifra(miles(n), 'Productos en la tienda', f'{miles(r["activos"])} activos · {r["borradores"]} en borrador'),
        cifra(miles(r['con_foto']), 'Con foto', f'{miles(foto["real"])} con foto real · {miles(foto["gris"])} con imagen gris de relleno · {foto["sin"]} sin imagen'),
        cifra(miles(ficha['completa']), 'Con ficha completa', f'{miles(ficha["construccion"])} «en construcción» · {ficha["vacia"]} con el Body vacío'),
        cifra(miles(inv['vigente']), 'INVIMA vigente', f'{pct(inv["vigente"], n)}% de la tienda'.replace('.', ','), 'ok'),
        cifra(miles(inv['vencido']), 'INVIMA vencido', 'fecha de vencimiento ya pasada' + (f' · más {inv["sin_registro"]} «sin registro»' if inv['sin_registro'] else ''), 'mal'),
        cifra(miles(sin_dato_invima), 'INVIMA sin dato', f'{miles(sin_dato_invima - len(r["sin_codigo"]))} sin verificar · {len(r["sin_codigo"])} sin código para cruzar', 'nd'),
        cifra(pesos(r['margen_mediano']), 'Margen mediano (precio − costo)', f'de {pesos(r["margen_min"])} a {pesos(r["margen_max"])}'),
        cifra(miles(r['margen_bajo']), f'Con margen menor a {pesos(MARGEN_MINIMO)}', f'{r["margen_sin_dato"]} sin precio o costo'),
    ])
    causas = ''.join(
        f'<tr><td>{e(CAUSAS[c])}</td><td class="n">{miles(n - r["fallan"][c])}</td><td class="n">{miles(r["fallan"][c])}</td>{barra(r["fallan"][c], n, "roja")}</tr>'
        for c in CAUSAS)
    faltas = ' · '.join(f'{miles(r["n_faltas"][k])} {"cumplen todo" if k == 0 else f"fallan en {k}"}' for k in sorted(r['n_faltas']))
    juan = ''.join(
        f'<tr><td data-v="{e(p["titulo"])}">{e(p["titulo"])}<small>{e(p["codigo"] or "sin código")} · Dropi {e(p["dropi"])}'
        f'{" · borrador" if not p["activo"] else ""}</small></td>'
        f'<td data-v="{p["foto"]}">{p_foto(p)}<small>{e((p["juan_dropi"] or {}).get("n_fotos", "sin dato"))} fotos en Dropi</small></td>'
        f'<td data-v="{p["ficha"]}">{p_ficha(p)}</td><td data-v="{p["invima"]}">{p_invima(p)}</td>'
        f'<td class="n" data-v="{p["precio"] or 0}">{pesos(p["precio"])}</td><td class="n" data-v="{p["margen"] or 0}">{pesos(p["margen"])}</td>'
        f'<td data-v="{len(p["falta"])}">{pastilla("ok", "Listo") if not p["falta"] else pastilla("mal", "Falta: " + ", ".join(CAUSAS[c].split()[0] for c in p["falta"]))}</td></tr>'
        for p in sorted(r['juan'], key=lambda p: (len(p['falta']), p['titulo'])))
    juan_listos = sum(not p['falta'] for p in r['juan'])
    arreglar = ''.join(
        f'<tr><td class="n">{i}</td><td>{e(p["titulo"])}<small>{e(p["codigo"] or "sin código")} · {e(p["laboratorio"] or "sin dato")}'
        f'{" · selección de Juan" if p["juan"] else ""}</small></td><td>{e(p["arreglo"])}</td><td class="n">{pesos(p["margen"])}</td></tr>'
        for i, p in enumerate(r['casi'][:CUANTOS_ARREGLAR], 1))
    casi_causa = ' · '.join(f'{miles(v)} por {CAUSAS[c].lower()}' for c, v in r['casi_por_causa'].most_common())
    sin_codigo = '; '.join(f'«{e(p["titulo"])}» (Dropi {e(p["dropi"])})' for p in r['sin_codigo']) or 'ninguno'
    fuentes = ''.join(f'<tr><td>{cifra_}</td><td><code>{e(ruta.relative_to(RAIZ))}</code><small>modificado el {fecha_archivo(ruta)}</small></td><td>{como}</td></tr>' for cifra_, ruta, como in [
        ('Productos, activos, con foto, ficha, precio, costo, margen, tipo', SHOPIFY, 'Una fila por producto (las que traen Title). «Con foto» = Image Src con valor. «Ficha completa» = Body con texto y sin la frase «Ficha en construcción». Margen = Variant Price − Cost per item.'),
        ('Imagen gris de relleno', GRISES, 'Lista de códigos cuya imagen publicada es el marcador gris. Es del 4 de diciembre: una foto subida después no se refleja aquí.'),
        ('INVIMA vigente / vencido / sin dato', MAESTRO, 'Vigente = estado «con» y fecha de vencimiento futura o sin anotar. Vencido = fecha de vencimiento pasada. «Sin verificar» cuenta como sin dato, aunque tenga un registro candidato.'),
        ('Laboratorio', PRODUCTOS, 'Columna laboratorio, por código. Las columnas n_imagenes, estado_invima e id_dropi de este archivo están vacías, por eso no se usan.'),
        ('Ficha verificada en disco', FICHAS, f'Un JSON por código ({len(list(FICHAS.glob("*.json")))} fichas). Solo se usa para ordenar la lista de arreglos.'),
        ('Los 32 de Juan', JUAN, 'Cruce por Handle con la tienda.'),
        ('Fotos en Dropi de los 32', JUAN_DROPI, 'Cruce por id de Dropi (etiqueta dropi-&lt;id&gt; de Shopify).'),
    ])
    return f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tablero del catálogo · Lumina Health</title>
<style>
:root{{--verde:#1f5a3d;--tinta:#1c2420;--gris:#5d6963;--linea:#dfe5e1;--fondo:#f6f8f6;--rojo:#9b2c1f;--ambar:#7a5a00}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--fondo);color:var(--tinta);font:16px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:20px 16px 48px}}
header{{border-bottom:3px solid var(--verde);padding-bottom:12px;margin-bottom:20px}}
h1{{margin:0;font-size:1.6rem;color:var(--verde)}}
h2{{font-size:1.2rem;margin:36px 0 4px;color:var(--verde)}}
p{{margin:4px 0 12px}} .nota{{color:var(--gris);font-size:.9rem}}
small{{display:block;color:var(--gris);font-size:.8rem;font-weight:400}}
.cifras{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}}
.cifra{{background:#fff;border:1px solid var(--linea);border-top:4px solid var(--verde);border-radius:6px;padding:14px}}
.cifra b{{display:block;font-size:2rem;line-height:1.1;font-variant-numeric:tabular-nums}}
.cifra span{{display:block;font-weight:600;margin:4px 0}}
.cifra.mal{{border-top-color:var(--rojo)}} .cifra.nd{{border-top-color:#8a938e}}
.listo{{display:grid;grid-template-columns:minmax(220px,1fr) 2fr;gap:16px;align-items:start}}
.listo .cifra b{{font-size:2.6rem;color:var(--verde)}}
.tabla{{overflow-x:auto;background:#fff;border:1px solid var(--linea);border-radius:6px}}
table{{border-collapse:collapse;width:100%;font-size:.92rem}}
th,td{{padding:8px 10px;text-align:left;border-bottom:1px solid var(--linea);vertical-align:top}}
th{{background:#eef3ef;white-space:nowrap;font-size:.85rem}}
tbody tr:last-child td{{border-bottom:0}}
.n{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
.orden th{{cursor:pointer;user-select:none}} .orden th:hover{{background:#e0e9e3}}
.orden th::after{{content:" ↕";color:#9aa6a0}} .orden th[data-dir="1"]::after{{content:" ↑";color:var(--verde)}} .orden th[data-dir="-1"]::after{{content:" ↓";color:var(--verde)}}
.celda{{display:flex;align-items:center;gap:8px;min-width:130px}}
.celda span{{width:3.6em;text-align:right;font-variant-numeric:tabular-nums}}
.barra{{flex:1;height:10px;background:#e6ebe7;border-radius:5px;overflow:hidden}}
.barra i{{display:block;height:100%;background:var(--verde)}} .barra.roja i{{background:var(--rojo)}}
.p{{display:inline-block;padding:1px 8px;border-radius:10px;font-size:.8rem;font-weight:600;border:1px solid;white-space:nowrap}}
.p.ok{{color:var(--verde);background:#e7f2ea}} .p.ok::before{{content:"✓ "}}
.p.mal{{color:var(--rojo);background:#fbeceA}} .p.mal::before{{content:"✗ "}}
.p.nd{{color:var(--ambar);background:#fbf3d9}} .p.nd::before{{content:"? "}}
code{{font-size:.85em;background:#eef3ef;padding:1px 4px;border-radius:3px;word-break:break-all}}
footer{{margin-top:40px;border-top:1px solid var(--linea);padding-top:8px}}
footer li{{margin-bottom:6px}}
@media(max-width:700px){{.listo{{grid-template-columns:1fr}} .cifra b{{font-size:1.7rem}} h1{{font-size:1.3rem}}}}
</style></head><body><main>
<header><h1>Tablero del catálogo · Lumina Health</h1>
<p class="nota">Generado el {ahora:%d/%m/%Y} a las {ahora:%H:%M} con <code>scripts/tablero.py</code>, a partir de archivos locales. No consulta la tienda ni Dropi en vivo: muestra lo que dicen los archivos, con la fecha de cada uno al final.</p></header>

<section class="cifras">{cifras}</section>

<h2>Listo para vender</h2>
<p class="nota">Un producto está listo cuando cumple las cuatro cosas: foto real (no la imagen gris), ficha completa, INVIMA vigente y margen de {pesos(MARGEN_MINIMO)} o más.</p>
<div class="listo">
{cifra(miles(r['listos']), f'listos de {miles(n)}', f'{str(pct(r["listos"], n)).replace(".", ",")}% de la tienda. {faltas}.')}
<div class="tabla"><table><thead><tr><th>Requisito</th><th class="n">Cumplen</th><th class="n">Fallan</th><th>% que falla</th></tr></thead><tbody>{causas}</tbody></table></div>
</div>
<p class="nota">Un mismo producto puede fallar por varias causas, así que las columnas no suman {miles(n)}. En INVIMA, «falla» incluye {miles(sin_dato_invima)} sin dato: no se sabe si tienen registro, no es que esté vencido.</p>

<h2>Por laboratorio</h2>
<p class="nota">Clic en un encabezado para ordenar. El laboratorio sale de catalogo/productos.csv por código; {r['sin_laboratorio']} productos no se pudieron cruzar.</p>
{tabla_grupos('Laboratorio', r['laboratorios'])}

<h2>Por tipo de producto</h2>
<p class="nota">Columna Type de Shopify.</p>
{tabla_grupos('Tipo', r['tipos'])}

<h2>Los {len(r['juan'])} de Juan</h2>
<p class="nota">{juan_listos} de {len(r['juan'])} están listos. Selección de shopify/seleccion_juan_ecommerce.csv.</p>
<div class="tabla"><table class="orden"><thead><tr><th>Producto</th><th>Foto</th><th>Ficha</th><th>INVIMA</th><th class="n">Precio</th><th class="n">Margen</th><th>Estado</th></tr></thead><tbody>{juan}</tbody></table></div>

<h2>Qué arreglar primero</h2>
<p class="nota">A {miles(len(r['casi']))} productos les falta una sola cosa para estar listos ({casi_causa}). Aquí van los primeros {min(CUANTOS_ARREGLAR, len(r['casi']))}: primero los de la selección de Juan, después lo más fácil de resolver (ficha ya escrita en disco, registro INVIMA candidato por verificar, foto) y, a igual dificultad, el de mayor margen.</p>
<div class="tabla"><table><thead><tr><th class="n">#</th><th>Producto</th><th>Qué le falta</th><th class="n">Margen</th></tr></thead><tbody>{arreglar}</tbody></table></div>

<footer>
<h2>De dónde sale cada cifra</h2>
<div class="tabla"><table><thead><tr><th>Cifra</th><th>Archivo</th><th>Cómo se calcula</th></tr></thead><tbody>{fuentes}</tbody></table></div>
<h2>Cómo se cruzaron las fuentes</h2>
<ul class="nota">
<li><b>Tienda ↔ catálogo, INVIMA, fichas e imagen gris:</b> por el código de bodega. Se toma el último tramo del Handle de Shopify (por ejemplo <code>…-hty071</code> → HTY071) y se acepta solo si existe en catalogo/productos.csv o catalogo/invima.csv; si no, se prueba el Variant SKU. Cruzaron {miles(n - len(r['sin_codigo']))} de {miles(n)}.</li>
<li><b>Sin código ({len(r['sin_codigo'])}):</b> {sin_codigo}. Su Handle termina en el id de Dropi y no traen SKU, así que quedan como «sin dato» en INVIMA y laboratorio. No se emparejaron por nombre para no adivinar.</li>
<li><b>Tienda ↔ selección de Juan:</b> por Handle ({len(r['juan'])} encontrados). El id de Dropi sale de la etiqueta <code>dropi-&lt;id&gt;</code> de Shopify; {r['sin_dropi']} productos no la tienen.</li>
<li><b>INVIMA sin dato ({miles(sin_dato_invima)}):</b> {miles(sin_dato_invima - len(r['sin_codigo']))} están como «sin verificar» en invima.csv ({r['invima_candidato']} de ellos con un registro candidato anotado pero no confirmado) y {len(r['sin_codigo'])} no tienen código.</li>
<li><b>Fichas en disco:</b> {miles(r['ficha_json'])} productos de la tienda tienen ficha verificada en catalogo/fichas; {r['ficha_json_sin_subir']} de ellos siguen sin ficha completa en la tienda.</li>
<li>No se usaron dropi_precios.csv ni productos_bodega.csv: traen precios de proveedor y de bodega, y el margen pedido es el de la tienda (precio − costo de Shopify).</li>
</ul>
</footer>
</main>
<script>
document.querySelectorAll('table.orden').forEach(function(t){{
  t.querySelectorAll('th').forEach(function(th,i){{
    th.addEventListener('click',function(){{
      var dir=th.dataset.dir==='-1'?1:-1, cuerpo=t.tBodies[0];
      t.querySelectorAll('th').forEach(function(o){{delete o.dataset.dir}});
      th.dataset.dir=dir;
      Array.from(cuerpo.rows).sort(function(a,b){{
        var x=a.cells[i].dataset.v, y=b.cells[i].dataset.v, num=/^-?\\d+(\\.\\d+)?$/;
        return dir*((num.test(x)&&num.test(y))?x-y:x.localeCompare(y,'es'));
      }}).forEach(function(f){{cuerpo.appendChild(f)}});
    }});
  }});
}});
</script>
</body></html>
'''


def main():
    ahora = datetime.datetime.now()
    r = resumen(cargar(ahora.date().isoformat()))
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(pagina(r, ahora), encoding='utf-8')
    print(f'{SALIDA}\n{r["total"]} productos · {r["listos"]} listos · {len(r["casi"])} a una cosa de estarlo')


if __name__ == '__main__':
    main()
