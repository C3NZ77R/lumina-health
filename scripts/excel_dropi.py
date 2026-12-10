#!/usr/bin/env python3
"""Valida las fichas y arma el Excel de carga masiva de Dropi.
Uso: python3 scripts/excel_dropi.py [PREFIJO_O_CODIGOS...] [--privado] [--lote N] [--tanda N] [--salida archivo.xlsx]
--tanda N: un solo archivo con N filas (públicas primero) y la lista de SKU al lado.
INVIMA «con» -> público · «sin_verificar» -> PRIVADO y sin mencionar registro · «sin» -> no entra.
Los códigos de catalogo/subidos.txt se saltan (evita duplicados en Dropi).
También van PRIVADOS los de catalogo/privados.txt y los medicamentos (registro «INVIMA 20xxM»), que suelen exigir fórmula.
Ej.: python3 scripts/excel_dropi.py HTY          -> salida/dropi_HTY.xlsx
     python3 scripts/excel_dropi.py HTY009 --privado
Solo entran fichas que pasan todas las reglas; las demás salen listadas con su motivo."""
import csv, json, os, re, sys, zipfile
from xml.sax.saxutils import escape

STOCK = 300
BODEGA = 106996          # Lumina Health
CATEGORIA = 'Salud'
PISO = 3000
NOMBRE_MAX = 39          # el panel dice 40, pero la carga falló con dos nombres de 40 y pasó al acortarlos
FOTOS = 3                # shortcut: máximo no documentado; 3 es el mínimo pedido y no dio error
COLS = ['PRODUCTO (NOMBRE)', 'PRECIO', 'PRECIO SUGERIDO', 'DESCRIPCION', 'CATEGORIA', 'PRIVADO (SI/NO)',
        'TIPO DE PRODUCTO', 'SKU', 'SKU PADRE', 'STOCK', 'ID BODEGA', 'ATRIBUTO 1', 'ATRIBUTO 2', 'ATRIBUTO 3',
        'COMBINACIONES', 'IMAGENES', 'PESO (KG)', 'LONGITUD (CM)', 'ANCHO (CM)', 'ALTO (CM)']
PROHIBIDAS = ['cura', 'curar', 'trata', 'tratar', 'tratamiento', 'previene', 'prevenir', 'elimina', 'combate',
              'adelgaza', 'baja de peso', 'bajar de peso', 'quema grasa', '100%', 'garantizado', 'milagro',
              'milagroso', 'sin efectos secundarios', 'sin contraindicaciones']
LEY_SD = 'Este producto es un suplemento dietario, no es un medicamento y no suple una alimentación equilibrada.'
LEY_MED = 'Es un medicamento.'


def errores(f, p, inv):
    """-> lista de motivos por los que la ficha f NO se puede subir (vacía = OK)."""
    e = []
    d = f.get('descripcion', '')
    if f.get('estado') != 'ficha_lista': e.append('estado ' + str(f.get('estado')))
    if not inv or inv['estado'] == 'sin': e.append('sin registro INVIMA')
    elif inv['estado'] != 'con' and re.search(r'(?i)invima|registro sanitario', d): e.append('menciona un registro sin verificar')
    if f['codigo'] == 'NLB040': e.append('alerta INVIMA')
    if re.search(r'\dB$', f['codigo']): e.append('el sufijo B no es un código de la bodega: confirmar el real')
    if len(fotos(f)) < FOTOS: e.append('menos de 3 imágenes con enlace .jpg/.png/.webp')
    if not f.get('fuentes_descripcion'): e.append('sin fuentes de descripción')
    if not (150 if f.get('ficha_corta') else 300) <= len(d) <= 2500: e.append(f'descripción de {len(d)} caracteres')
    for w in PROHIBIDAS:
        if re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', d, re.I): e.append(f'palabra prohibida «{w}»')
    reg = inv['registro'] if inv and inv['estado'] == 'con' else ''
    if reg and reg not in d: e.append('registro INVIMA no aparece en la descripción')
    med = reg.startswith(('INVIMA', 'PFM', 'PFT'))
    if reg.startswith('SD') and not d.rstrip().endswith(LEY_SD): e.append('falta leyenda de suplemento')
    if med and LEY_MED not in d: e.append('falta leyenda de medicamento')
    for i in f.get('imagenes', []):
        if not str(i.get('url', '')).startswith('http'): e.append('imagen sin URL'); break
    if not p or not int(p['precio_bodega'] or 0): e.append('sin precio de bodega')
    elif int(p['nuestro_precio']) - int(p['precio_bodega']) < PISO: e.append('ganancia < 3000')
    for k in ('peso_kg', 'largo_cm', 'ancho_cm', 'alto_cm'):
        if not f.get(k): e.append('falta ' + k); break
    return e


ABREVIA = [(r'Millenium Natural Systems|Natural Systems', 'N.Systems'), (r'Healthy America', 'H.America'),
           (r'Natural Freshly', 'Freshly'), (r'Natural Medy', 'Medy'), (r'(?:Twist )?C[aá]psulas(?: Blandas)?|Twist Caps|Caps\b', 'Cap'),
           (r'Softgels', 'Sof'), (r'Tabletas', 'Tab'), (r'Soluci[oó]n Oral', 'Jarabe'), (r'Extracto |Caja |Frasco |Sobre ', '')]
MARCA = r'(?:N\.Systems|H\.America|Freshly|Medy|Funat|Naturfar|Botanitas|Mineralin|Lissia|Herbeats|Ledmar|Arawak|Sundark|Edervit|Bi Pro|Mega Plex|Nitro Tech|1UP)'


def corto(nombre):
    """Cabe en NOMBRE_MAX sin perder marca ni cantidad: se recortan las palabras del producto."""
    if len(nombre) <= NOMBRE_MAX: return nombre
    for patron, nuevo in ABREVIA: nombre = re.sub('(?i)' + patron, nuevo, nombre)
    if len(nombre) <= NOMBRE_MAX: return nombre
    m = re.search(rf'(?i)\s((?:{MARCA}\s+)?(?:x\s?)?[\d.]+\s?(?:ml|g|oz|Cap|Sof|Tab)\b.*|{MARCA}\s+x\s?[\d.]+.*)$', nombre)
    cabeza, cola = (nombre[:m.start()], re.sub(r'\s*\(.*?\)', '', m.group(1))) if m else (nombre, '')
    marca = re.search('(?i)' + MARCA, cabeza)
    if marca:
        cabeza, cola = cabeza.replace(marca.group(0), ''), f'{marca.group(0)} {cola}'.strip()
    palabras = cabeza.split()
    while len(palabras) > 1 and len(' '.join(palabras + [cola]).strip()) > NOMBRE_MAX: palabras.pop()
    while len(palabras) > 1 and palabras[-1].lower() in ('de', 'con', '+', 'y', 'en', '&', 'sabor', 'with', 'a'): palabras.pop()
    return ' '.join(palabras + [cola]).strip()[:NOMBRE_MAX]


def enlace(url):
    """Dropi exige que el enlace termine en extensión: Shopify/VTEX sirven sin ?v=; Falabella acepta «f=.jpg» como variante de imagen."""
    base = url.split('?')[0]
    return re.sub(r'^(https://media\.falabella\.com(?:\.co)?/falabellaCO/[^/]+)(/[^/]*)?$', r'\1/f=.jpg', base)


def fotos(f):
    """Primeras FOTOS enlaces distintos que terminan en una extensión aceptada por Dropi."""
    urls = [enlace(i.get('url', '')) for i in f.get('imagenes', [])]
    return list(dict.fromkeys(u for u in urls if re.search(r'(?i)\.(jpe?g|png|webp|gif)$', u) and ',' not in u))[:FOTOS]  # la coma separa imágenes


def es_privado(codigo, inv, retenidos):
    return inv['estado'] != 'con' or codigo in retenidos or inv['registro'].startswith('INVIMA')


def nombres():
    """catalogo/nombres_dropi.txt: nombre corto escrito a mano (CODIGO<tab>nombre); manda sobre el recorte."""
    ruta = 'catalogo/nombres_dropi.txt'
    return dict(l.rstrip('\n').split('\t') for l in open(ruta, encoding='utf-8') if l.strip()) if os.path.exists(ruta) else {}


def fila(f, p, privado):
    return [corto(nombres().get(f['codigo'], f['nombre'])), int(p['nuestro_precio']), int(p['precio_sugerido']), f['descripcion'], CATEGORIA,
            'SI' if privado else 'NO', 'SIMPLE', f['codigo'], '', STOCK, BODEGA, '', '', '', '',
            ','.join(fotos(f)), f['peso_kg'], f['largo_cm'], f['ancho_cm'], f['alto_cm']]


def xlsx(ruta, filas):
    """xlsx mínimo de una hoja ('Worksheet', como la plantilla) sin dependencias."""
    def col(i):
        s = ''
        while i >= 0: s, i = chr(65 + i % 26) + s, i // 26 - 1
        return s
    def celda(r, c, v):
        ref = f'{col(c)}{r}'
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return f'<c r="{ref}"><v>{v}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(str(v))}</t></is></c>' if v != '' else ''
    rows = ''.join(f'<row r="{r}">' + ''.join(celda(r, c, v) for c, v in enumerate(fl)) + '</row>'
                   for r, fl in enumerate(filas, 1))
    ns = 'http://schemas.openxmlformats.org'
    with zipfile.ZipFile(ruta, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', f'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="{ns}/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        z.writestr('_rels/.rels', f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{ns}/package/2006/relationships"><Relationship Id="rId1" Type="{ns}/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', f'<?xml version="1.0" encoding="UTF-8"?><workbook xmlns="{ns}/spreadsheetml/2006/main" xmlns:r="{ns}/officeDocument/2006/relationships"><sheets><sheet name="Worksheet" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{ns}/package/2006/relationships"><Relationship Id="rId1" Type="{ns}/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr('xl/worksheets/sheet1.xml', f'<?xml version="1.0" encoding="UTF-8"?><worksheet xmlns="{ns}/spreadsheetml/2006/main"><sheetData>{rows}</sheetData></worksheet>')


# --- autocomprobación ---
_p = {'precio_bodega': '10000', 'nuestro_precio': '13000', 'precio_sugerido': '28900'}
_i = {'estado': 'con', 'registro': 'SD2021-0004574'}
_ok = {'codigo': 'HTY009', 'nombre': 'x', 'estado': 'ficha_lista', 'fuentes_descripcion': ['https://a'],
       'imagenes': [{'url': f'https://a/{n}.jpg'} for n in range(3)], 'peso_kg': .2, 'largo_cm': 7, 'ancho_cm': 7, 'alto_cm': 13,
       'descripcion': 'Suplemento dietario. ' * 15 + 'Registro sanitario INVIMA: SD2021-0004574. ' + LEY_SD}
assert errores(_ok, _p, _i) == [], errores(_ok, _p, _i)
_sv = {'estado': 'sin_verificar', 'registro': ''}
assert 'menciona un registro sin verificar' in errores(_ok, _p, _sv)
assert errores(_ok | {'descripcion': 'Polvo. ' * 60}, _p, _sv) == []
assert any('sufijo B' in x for x in errores(_ok | {'codigo': 'FRE173B'}, _p, _i))
assert not any('caracteres' in x for x in errores(_ok | {'ficha_corta': True, 'descripcion': 'Polvo. ' * 25}, _p, _sv))
assert 'sin registro INVIMA' in errores(_ok, _p, {'estado': 'sin', 'registro': ''})
assert fotos({'imagenes': [{'url': 'https://a/w=1500'}, {'url': 'https://a/1.JPG?v=2'}]}) == ['https://a/1.JPG']
assert enlace('https://media.falabella.com/falabellaCO/12_01/public') == 'https://media.falabella.com/falabellaCO/12_01/f=.jpg'
assert fotos({'imagenes': [{'url': 'https://a/x,y.jpg'}]}) == []
assert enlace('https://media.falabella.com/falabellaCO/12_01') == enlace('https://media.falabella.com/falabellaCO/12_01/w=1500')
assert len(corto('palabra ' * 20)) <= NOMBRE_MAX
_n = corto('Omega 3 Fish Oil Concentrado Premium Healthy America x 100 softgels')
assert len(_n) <= NOMBRE_MAX and _n.endswith('H.America x 100 Sof'), _n
assert es_privado('A', _sv, set()) and es_privado('A', _i, {'A'}) and not es_privado('A', _i, set())
assert es_privado('A', {'estado': 'con', 'registro': 'INVIMA 2015M-0016375'}, set())
assert 'menos de 3 imágenes con enlace .jpg/.png/.webp' in errores(_ok | {'imagenes': _ok['imagenes'][:2]}, _p, _i)
assert any('cura' in x for x in errores(_ok | {'descripcion': 'Esto cura. ' + _ok['descripcion']}, _p, _i))
assert not any('cura' in x for x in errores(_ok | {'descripcion': 'Curcuma. ' + _ok['descripcion']}, _p, _i))
assert 'falta leyenda de suplemento' in errores(_ok | {'descripcion': _ok['descripcion'].replace(LEY_SD, '')}, _p, _i)
_cos = _ok | {'descripcion': 'Crema cosmética. ' * 20 + 'Notificación sanitaria INVIMA: NSOC40268-25CO.'}
assert errores(_cos, _p, _i | {'registro': 'NSOC40268-25CO'}) == []
assert 'ganancia < 3000' in errores(_ok, _p | {'nuestro_precio': '12000'}, _i)

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    a = sys.argv[1:]
    privado = '--privado' in a
    salida = a[a.index('--salida') + 1] if '--salida' in a else None
    tam = int(a[a.index('--lote') + 1]) if '--lote' in a else 0
    tanda = int(a[a.index('--tanda') + 1]) if '--tanda' in a else 0
    filtros = [x.upper() for i, x in enumerate(a) if not x.startswith('--') and x != salida and a[i - 1:i] not in (['--lote'], ['--tanda'])]
    rd = lambda f, enc='utf-8': {r['codigo']: r for r in csv.DictReader(open(f, encoding=enc), delimiter=';')}
    P, I = rd('catalogo/productos.csv'), rd('catalogo/invima.csv', 'utf-8-sig')
    subidos = set(open('catalogo/subidos.txt').read().split()) if os.path.exists('catalogo/subidos.txt') else set()
    retenidos = {l.split()[0] for l in open('catalogo/privados.txt', encoding='utf-8') if l.strip()} if os.path.exists('catalogo/privados.txt') else set()
    ok, malas = [], []
    for fn in sorted(os.listdir('catalogo/fichas')):
        if not fn.endswith('.json'): continue
        try:
            f = json.load(open('catalogo/fichas/' + fn, encoding='utf-8'))
        except ValueError:  # ficha a medio escribir por un agente
            malas.append((fn[:-5], ['JSON inválido o vacío'])); continue
        if filtros and not any(f['codigo'].startswith(x) for x in filtros): continue
        if f['codigo'] in subidos: continue
        e = errores(f, P.get(f['codigo']), I.get(f['codigo']))
        if e: malas.append((f['codigo'], e)); continue
        ok.append(fila(f, P[f['codigo']], privado or es_privado(f['codigo'], I[f['codigo']], retenidos)))
    os.makedirs('salida', exist_ok=True)
    vistos, unicas = set(), []
    for r in ok:
        if r[0].lower() in vistos: malas.append((r[7], [f'nombre repetido «{r[0]}»'])); continue
        vistos.add(r[0].lower()); unicas.append(r)
    ok = unicas
    if tanda:
        parte = sorted(ok, key=lambda r: r[5])[:tanda]  # 'NO' (públicas) antes que 'SI'
        ruta = salida or 'salida/TANDA.xlsx'
        xlsx(ruta, [COLS] + parte)
        open(ruta.replace('.xlsx', '.txt'), 'w').write(''.join(f'{r[7]}\n' for r in parte))
        print(f'{ruta}: {len(parte)} filas ({sum(r[5] == "NO" for r in parte)} públicas)')
        sys.exit()
    privadas = sum(r[5] == 'SI' for r in ok)
    for clase, marca in (('publicos', 'NO'), ('privados', 'SI')):
        filas = [r for r in ok if r[5] == marca]
        base = salida or f"salida/dropi_{'_'.join(filtros) or 'todo'}_{clase}.xlsx"
        if salida and filas and len(filas) < len(ok): base = salida.replace('.xlsx', f'_{clase}.xlsx')
        t = tam or len(filas) or 1
        partes = [filas[k:k + t] for k in range(0, len(filas), t)]
        for n, parte in enumerate(partes, 1):
            ruta = base if len(partes) == 1 else base.replace('.xlsx', f'_{n:02d}.xlsx')
            xlsx(ruta, [COLS] + parte); print(f'  {ruta}: {len(parte)}')
    print(f'{len(ok)} listas ({len(ok) - privadas} públicas, {privadas} privadas) · {len(malas)} rechazadas')
    for c, e in malas: print(f'  {c}: ' + '; '.join(e))
