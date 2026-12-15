"""Propuesta de nombres de vitrina y textos neutros para la tienda Shopify.

Lee shopify/productos_shopify.csv (no lo toca) y escribe
salida/vitrina_2026-12-14/propuesta_vitrina.csv con:
Handle, titulo_actual, titulo_nuevo, cambio_titulo, body_nuevo, duda.

Regla: no se inventa nada. Lo que no se sabe qué significa se deja como está y se anota en «duda».
Uso: python3 scripts/vitrina.py
"""
import csv, json, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = os.path.join(RAIZ, 'shopify', 'productos_shopify.csv')
CATALOGO = os.path.join(RAIZ, 'catalogo', 'productos.csv')
FICHAS = os.path.join(RAIZ, 'catalogo', 'fichas')
SALIDA = os.path.join(RAIZ, 'salida', 'vitrina_2026-12-14', 'propuesta_vitrina.csv')
COLUMNAS = ['Handle', 'titulo_actual', 'titulo_nuevo', 'cambio_titulo', 'body_nuevo', 'duda']
CIERRE = '¿Dudas sobre este producto? Escríbenos por WhatsApp y te contamos.'

# Una ficha solo aporta nombre y descripción si pasó la revisión.
ESTADOS_NOMBRE = ('ficha_lista', 'sin_imagenes', 'venta_bajo_formula', 'sin_fuente')  # «revisar» = cruce rechazado
ESTADOS_DESCRIPCION = ('ficha_lista', 'sin_imagenes')

# ---------------------------------------------------------------- marcas
# Por prefijo del código: (marca bien escrita, alias que aparecen en la lista)
MARCAS = {
    'HTY': ('Healthy America', r'healthy\s+america|h\.\s?america|h\.a\.?'),
    'SIS': ('Natural Systems', r'millenium\s+natural\s+systems|natural\s+systems|natural\s+sys\b|n\.\s?systems|n\.s\b\.?|mns|system'),
    'FRE': ('Natural Freshly', r'natural\s+freshly|nat\.\s?freshly|n\.\s?freshly|freshly|fr+esly|fres|nf'),
    'NMD': ('Natural Medy', r'natural\s+medy|n\.\s?medy|medy'),
    'NLB': ('NT Labs', r'nt\s+b?labs|nt$'),
    'HRB': ('Herbeats', r'herbeats|herbeas|herb|n\.h\b\.?'),
    'MRL': ('Mineralin', r'mineralin|mineralim|minralim|mireralim|minerl|minr|mnr|mrl|mineral$'),
    'BOT': ('Botanitas', r'botanitas|botanit|botan$|bot$'),
    'FUN': ('Funat', r'funat|fun'),
    'JQN': ('Jaquin', r'jaquin\s+de\s+francia|jaquin|jqn'),
    'LIS': ('Lissia', r'lissia|lis'),
    'BIO': ('Biopronat', r'biopronat|biopron|biopro$'),
    'NTF': ('Naturfar', r'naturfar|nfar|nf'),
    '3QS': ('3Q', r'3q'),
    'LED': ('Ledmar', r'ledmar'),
    'EDV': ('Edervit', r'edervit'),
    'FIT': ('Fitocol', r'fitocol'),
    'PRO': ('', r'$^'),
}
# Líneas que ya son la marca visible: se quedan donde están y no se añade el laboratorio.
LINEAS = [(r'^ara\b', 'Arawak'), (r'\barawak\b', 'Arawak'), (r'\bsundark\b', 'Sundark'), (r'\b1up\b', '1UP'),
          (r'\bmega plex\b', 'Mega Plex'), (r'\bbi pro\b', 'Bi Pro'), (r'\bnitro tech\b', 'Nitro Tech')]
POR_VENDOR = {m: p for p, (m, _) in MARCAS.items() if m}

# ---------------------------------------------------------------- unidades
DOSIS = {'mg': 'mg', 'mcg': 'mcg', 'ui': 'UI', 'iu': 'UI'}
TAMANO = {'ml': 'ml', 'cc': 'ml', 'gr': 'g', 'grs': 'g', 'g': 'g', 'kg': 'kg', 'lb': 'lb', 'lbs': 'lb', 'libras': 'lb',
          'oz': 'oz', 'l': 'L'}
CONTEO = {'sof': 'softgels', 'sofgel': 'softgels', 'softgel': 'softgels', 'softgels': 'softgels', 'sg': 'softgels',
          'cap': 'cápsulas', 'caps': 'cápsulas', 'cáps': 'cápsulas', 'capsulas': 'cápsulas', 'cápsulas': 'cápsulas', 'cápsulas blandas': 'cápsulas blandas', 'capsulas blandas': 'cápsulas blandas',
          'tab': 'tabletas', 'tabs': 'tabletas', 'tabletas': 'tabletas',
          'sob': 'sobres', 'sobres': 'sobres', 'sachet': 'sachets', 'sachets': 'sachets',
          'amp': 'ampollas', 'ampollas': 'ampollas', 'tiz': 'tisanas', 'tisanas': 'tisanas',
          'gomas': 'gomas', 'gomitas': 'gomitas', 'unid': 'unidades', 'unidades': 'unidades', 'und': 'unidades',
          'aplic': 'aplicaciones', 'aplicaciones': 'aplicaciones', 'twist': 'twist caps'}
ENVASES = {'caja': 'caja', 'frasco': 'frasco', 'fco': 'frasco', 'pote': 'pote', 'bolsa': 'bolsa', 'blister': 'blíster',
           'blíster': 'blíster', 'blist': 'blíster', 'tarro': 'tarro', 'tubo': 'tubo', 'barra': 'barra',
           'estuche': 'estuche', 'bombonera': 'bombonera', 'hojalata': 'lata', 'plastico': 'envase plástico',
           'sobre': 'sobre', 'sachet': 'sachet', 'envase': 'envase', 'empaque': 'empaque'}
SUELTAS = {k: v for k, v in {**DOSIS, **TAMANO}.items() if k not in ('cc', 'l')}
_U = '|'.join(sorted((re.escape(u).replace(r'\ ', r'\s+') for u in list(DOSIS) + list(TAMANO) + list(CONTEO)), key=len, reverse=True))
CANTIDAD = re.compile(r'(?i)(?<![\w+,.%%-])(x\s*)?(\d+(?:[.,]\d+)?)\s*(?:(%s)(?![\wáéíóúñ]))?' % _U)

# ---------------------------------------------------------------- diccionario
# Abreviaturas seguras (palabra de la lista -> palabra de vitrina).
ABREV = {
    'jrb': 'jarabe', 'jrbe': 'jarabe', 'jbe': 'jarabe', 'jbb': 'jarabe', 'got': 'gotas', 'liq': 'líquido',
    'fco': 'frasco', 'acond': 'Acondicionador', 'acondic': 'Acondicionador', 'shampo': 'Shampoo',
    'tratam': 'Tratamiento', 'desod': 'Desodorante', 'antibac': 'Antibacterial', 'despig': 'Despigmentante',
    'limp': 'Limpieza', 'blist': 'blíster', 'prom': 'Promoción', 'corp': 'Corporal', 'adu': 'Adulto',
    'micronizad': 'Micronizada', 'biot': 'Biotina', 'chond': 'Condroitina', 'glcos': 'Glucosamina',
    'kerat': 'Keratina', 'ker': 'Keratina', 'colg': 'Colágeno', 'sab': 'Sábila', 'sofgel': 'softgels',
    'hm': 'Hombre', 'probiot': 'Probióticos', 'prebiot': 'Prebióticos', 'regen': 'Regenerador',
    'estim': 'Estimulante', 'prot': 'Protector', 'ac': 'Ácido', 'sol': 'Solución', 'c.asiatica': 'Centella Asiática',
    't.arbol': 'Tomate de Árbol',
    # erratas de la lista
    'bebeda': 'Bebida', 'vigotizante': 'Vigorizante', 'alcachfa': 'Alcachofa', 'magenesio': 'Magnesio',
    'recino': 'Ricino', 'gingo': 'Ginkgo', 'canabis': 'Cannabis', 'ashawanda': 'Ashwagandha',
    'lactobacilus': 'Lactobacillus', 'arndano': 'Arándano', 'castano': 'Castaño', 'regenadora': 'Regeneradora',
    'palmeto': 'Palmetto', 'antstres': 'Antiestrés', 'jenjibre': 'Jengibre', 'amp': 'ampollas',
}
# Tildes y eñes que la lista en mayúsculas no trae.
TILDES = {
    'colageno': 'Colágeno', 'liquido': 'líquido', 'peptidos': 'Péptidos', 'calendula': 'Caléndula',
    'propoleo': 'Propóleo', 'tonico': 'Tónico', 'solucion': 'Solución', 'topico': 'Tópico', 'jabon': 'Jabón',
    'sabila': 'Sábila', 'acido': 'Ácido', 'glicolico': 'Glicólico', 'locion': 'Loción',
    'multivitaminico': 'Multivitamínico', 'probioticos': 'Probióticos', 'prebioticos': 'Prebióticos',
    'acne': 'Acné', 'arandano': 'Arándano', 'limon': 'Limón', 'dia': 'Día', 'accion': 'Acción', 'serum': 'Sérum',
    'cartilago': 'Cartílago', 'tiburon': 'Tiburón', 'cascara': 'Cáscara', 'leon': 'León', 'muerdago': 'Muérdago',
    'depresion': 'Depresión', 'azucar': 'Azúcar', 'carbon': 'Carbón', 'balsamo': 'Bálsamo',
    'anticaida': 'Anticaída', 'caida': 'Caída', 'proteina': 'Proteína', 'formula': 'Fórmula',
    'promocion': 'Promoción', 'aplicacion': 'Aplicación', 'antiartritico': 'Antiartrítico',
    'diabeticos': 'Diabéticos', 'oregano': 'Orégano', 'anis': 'Anís', 'vision': 'Visión', 'blister': 'blíster',
    'suspension': 'Suspensión', 'curcuma': 'Cúrcuma', 'asiatica': 'Asiática', 'pina': 'Piña', 'sueno': 'Sueño',
    'ninos': 'Niños', 'plastico': 'Plástico', 'organico': 'Orgánico', 'equinacea': 'Equinácea',
    'cafe': 'Café', 'biocolageno': 'Biocolágeno', 'arbol': 'Árbol', "d'or": "D'Or", 'jengibre': 'Jengibre', 'hidratacion': 'Hidratación', 'energia': 'Energía',
}
MINUSCULAS = {'de', 'del', 'y', 'en', 'con', 'para', 'sin', 'x'}
FORMAS = {'jarabe', 'gotas', 'líquido', 'polvo', 'spray', 'ampollas', 'softgels'}  # en minúscula si cierran el nombre
MAYUSCULAS = {'MSM', 'SPF', 'BB', 'CC', 'UI', 'NAD', 'DHEA', 'BNP', 'RD', 'OK', 'XL-S', 'RQ7', 'NT', 'DM', 'II', 'III',
              'SHN', 'BHSN', 'MNS', 'GR23', 'VTL', 'CLG-100', 'SH100', 'KLB6', 'COQ10'}
# Frases que la lista escribe sin preposición.
FRASES = [
    (r'\bcitrato magnesio\b', 'Citrato de Magnesio'), (r'\bcloruro magnesio\b', 'Cloruro de Magnesio'),
    (r'\bbisglicinato magnesio\b', 'Bisglicinato de Magnesio'), (r'\baceite coco\b', 'Aceite de Coco'),
    (r'\baceite lavanda\b', 'Aceite de Lavanda'), (r'\baceite linaza\b', 'Aceite de Linaza'),
    (r'\baceite palo santo\b', 'Aceite de Palo Santo'), (r'\baceite ricino\b', 'Aceite de Ricino'),
    (r'\baceite esencial menta\b', 'Aceite Esencial de Menta'), (r'\blevadura cerveza\b', 'Levadura de Cerveza'),
    (r'\bvinagre manzana\b', 'Vinagre de Manzana'), (r'\bcart[ií]lago tibur[oó]n\b', 'Cartílago de Tiburón'),
    (r'\bjab[oó]n (coco|ruda|s[aá]bila|tierra|manzanilla)\b', r'Jabón de \1'),
    (r'\bdiente le[oó]n\b', 'Diente de León'), (r'\bpomada cal[eé]ndula\b', 'Pomada de Caléndula'),
    (r'\bcrema urea\b', 'Crema de Urea'), (r'\bcrema azucena\b', 'Crema de Azucena'),
    (r'\bgomitas (creatina|melatonina|ashwagandha|resveratrol)\b', r'Gomitas de \1'),
    (r'\bgomitas aceite or[eé]gano\b', 'Gomitas de Aceite de Orégano'),
    (r'\bcontorno ojos\b', 'Contorno de Ojos'), (r'\bte (verde|rojo|negro|amarillo|blanco|matcha)\b', r'Té \1'),
    (r'\bvit(?:amin)? ?([acdek])\b(?= ?(?:\+|\d|1000|y |con |$))', r'Vitamina \1'),
    (r'\bcolageno \+ vit\b', 'Colágeno + Vitamina'), (r'\brol on\b', 'Roll-on'), (r'\banti acn[eé]\b', 'Antiacné'),
    (r'\bpag ?(\d+) llev ?(\d+)\b', r'Pague \1 Lleve \2'), (r'\bpague ?(\d+) lleve ?(\d+)\b', r'Pague \1 Lleve \2'),
    (r'\bcalcio mag-zinc\b', 'Calcio Magnesio Zinc'), (r'\bkerat-colg-sab\b', 'Keratina, Colágeno y Sábila'),
    (r'\bker-colg-sab\b', 'Keratina, Colágeno y Sábila'), (r'\bcolageno\+biot\+zinc\b', 'Colágeno + Biotina + Zinc'),
    (r'\bmsm\+glcos\b', 'MSM + Glucosamina'), (r'\bprot solar\b', 'Protector Solar'),
    (r'^ara\b', 'Arawak'), (r'\btomate arbol\b', 'Tomate de Árbol'), (r'\(2x1\)', '(2x1)'),
    (r'\bsaw palmeto\b', 'Saw Palmetto'), (r'\bmax ?forte\b', 'Max Forte'),
]
# Lo que NO se sabe: palabra (en minúscula) -> sospecha. Se deja tal cual y se avisa.
DUDOSAS = {
    'col': '¿colágeno líquido?', 'psy': '¿psyllium?', 'spir': '¿spirulina?', 'gink': '¿ginkgo?', 'co': '',
    'organ': '¿orgánico?', 's400': '', 'clo3q': '¿clorofila?',
    'ft': '¿Fitoartril?', 'artrl': '¿Fitoartril?', 'ceb': '¿cebolla o Cebrina?', 'amarg': '', 'sulf': '',
    'chanc': '¿chancapiedra?', 'pas.': '', 'prol': '', 'mei': '', 'ener': '', 'sil': '', 'vina': '¿vinagre?', 'shn': '', 'esp': '¿espinaca?',
    'calos': '¿calostro?', 'bomb': '¿bombonera?', 'medicine': '¿línea Natural Medicine?',
    'cal-ech-salv-ment': '¿caléndula, echinacea, salvia y menta?', 'vtl': '', 'bnp': '', 'oid': '',
    'bid': '', 'mrl': '', 'depurcim': '', 'dm': '', 'amon': '¿amoníaco?',
}
DUDOSAS_FRASE = [(r'\bgot k\b', '«Got K» ¿gotu kola?'), (r'\bcal organ\b', '«Cal Organ»'), (r'\bf g\b', '«F g»'),
                 (r'\baceite m$', '«Aceite M» (nombre cortado)'), (r'^de$', 'nombre cortado en la lista («De»)'),
                 (r'^vit$', '«Vit» sin más datos'), (r'^ok\b(?! sure)', '«Ok» ¿OK Sure?'), (r'^ok\b.*\bval$', '«Val» ¿vainilla?'), (r'^ok\b.*\bfre$', '«Fre» ¿fresa?'),
                 (r'\bval pass?\b', '«Val Pas» ¿valeriana y pasiflora?'), (r'^formula$', 'nombre incompleto en la lista: «Fórmula»'),
                 (r'\bhi got\b', '«Hi»'), (r'\bte roro\b', '«Te Roro» ¿té rojo?'),
                 (r'^moringa$', ''), (r'\ball cer\b', '«All Cer»'), (r'\bcc crem\b', '«CC Crem» ¿CC Cream?')]


def _sin_tildes(s):
    return s.translate(str.maketrans('áéíóúñÁÉÍÓÚÑ', 'aeiounAEIOUN'))


def cargar_catalogo():
    with open(CATALOGO, encoding='utf-8') as f:
        return {r['codigo']: r for r in csv.DictReader(f, delimiter=';')}


def cargar_ficha(codigo):
    ruta = os.path.join(FICHAS, f'{codigo}.json')
    if not codigo or not os.path.exists(ruta): return None
    with open(ruta, encoding='utf-8') as f:
        return json.load(f)


def codigo_de(handle, sku, catalogo):
    """El código va en el SKU; si falta, al final del Handle (…-fit021 -> FIT021)."""
    if sku: return sku.strip().upper()
    cola = handle.rsplit('-', 1)[-1].upper()
    return cola if cola in catalogo else ''


def marca_de(codigo, vendor, texto):
    """(marca a mostrar al final, patrón de alias a quitar del nombre)."""
    pref = codigo[:3] if codigo else POR_VENDOR.get(vendor, '')
    marca, alias = MARCAS.get(pref, ('', r'$^'))
    for patron, _linea in LINEAS:
        if re.search(patron, texto.lower()): return '', alias
    return marca, alias


def _palabra(p, de_lista):
    """Una palabra del nombre ya separada: expande abreviaturas, pone tildes y mayúsculas."""
    nucleo = p.strip('(),;:')
    if not nucleo: return ''
    pre, post = p[:len(p) - len(p.lstrip('(,;:'))], p[len(p.rstrip('),;:')):]
    clave = nucleo.lower()
    if clave in ABREV: return pre + ABREV[clave] + post
    if clave in SUELTAS: return pre + SUELTAS[clave] + post
    if not de_lista: return p
    if clave in ENVASES and clave not in ('sobre',): nucleo = ENVASES[clave]; clave = nucleo
    if _sin_tildes(clave) in TILDES: return pre + TILDES[_sin_tildes(clave)] + post
    if nucleo.upper() in MAYUSCULAS: return pre + nucleo.upper() + post
    if clave in MINUSCULAS: return pre + clave + post
    if re.search(r'\d', nucleo): return pre + (nucleo.upper() if len(nucleo) <= 7 else nucleo.capitalize()) + post
    partes = re.split(r'([-+/])', nucleo)
    if len(partes) > 1:
        return pre + ''.join(x if x in '-+/' else _palabra(x, True) for x in partes) + post
    return pre + nucleo.capitalize() + post


def _cantidad(m, pistas=''):
    """Texto normal de una cantidad y su tipo: dosis, tamano, conteo o suelta.

    pistas: otros textos del mismo producto (presentación de la ficha, título actual) donde buscar la unidad
    de un «x 100» que viene sin ella.
    """
    num, uni = m.group(2), ' '.join((m.group(3) or '').lower().split())
    if uni in DOSIS: return f'{num} {DOSIS[uni]}', 'dosis'
    if uni in TAMANO: return f'{num} {TAMANO[uni]}', 'tamano'
    if uni in CONTEO: return f'{num} {CONTEO[uni]}', 'conteo'
    if m.group(1):
        f = re.search(r'(?i)(?<!\d)%s\s*(%s)(?![\wáéíóúñ])' % (re.escape(num), _U), pistas or '')
        if f:
            u = ' '.join(f.group(1).lower().split())
            if u in CONTEO: return f'{num} {CONTEO[u]}', 'conteo'
            if u in TAMANO: return f'{num} {TAMANO[u]}', 'tamano'
        return f'x {num}', 'suelta'
    return num, None


INTOCABLES = [r'\bgot k\b', r'\bcc crem\b', r'\bf g\b', r'\bte roro\b', r'\bte 100\b']  # no se expanden
FORMA_UNIDAD = [(r'\bgomitas\b', 'gomitas', False), (r'\bgomas\b', 'gomas', False), (r'\btisanas\b', 'tisanas', True),
                (r'\bsof(?:t)?gels?\b', 'softgels', True)]  # «Gomitas … x 90» = 90 gomitas


def _fija(s):
    """Presentaciones que no son «número + unidad»: devuelve (texto sin ella, presentación)."""
    m = re.search(r'(?i)(?:\bx\s*)?\b(\d+)\s*\+\s*(\d+)\s*(%s)(?![\wáéíóúñ])' % _U, s)  # «360+170ml», «30+30 Tab»
    if m:
        u = ' '.join(m.group(3).lower().split()); u = TAMANO.get(u) or CONTEO.get(u) or DOSIS[u]
        if u not in DOSIS.values(): return s[:m.start()] + ' ' + s[m.end():], f'{m.group(1)} {u} + {m.group(2)} {u}'
    m = re.search(r'(?i)\bpague\s*(\d+)\s*lleve\s*(\d+)\s*(%s)(?![\wáéíóúñ])' % _U, s)
    if m:
        u = m.group(3).lower()
        return s[:m.start()] + ' ' + s[m.end():], f'pague {m.group(1)} lleve {m.group(2)} {CONTEO.get(u, u)}'
    m = re.search(r'(?i)\bx\s*unidad\b', s)
    if m: return s[:m.start()] + ' ' + s[m.end():], 'unidad'
    return s, ''


def vitrina(base, marca='', alias=r'$^', de_lista=False, pistas=''):
    """Devuelve (título de vitrina, presentación, dudas[]) a partir de un nombre.

    base: nombre limpio de la ficha o nombre de la lista (de_lista=True, en mayúsculas y con jerga).
    El título queda como «nombre + marca + presentación».
    """
    dudas = []
    s = ' ' + base.replace('*', ' x ') + ' '
    s = re.sub(r'(?i)\bfco\s*x?\s*(?=\d)', 'Frasco x ', s)
    s = re.sub(r'(?i)(?<=[a-záéíóúñ])-(?=blist\b)', ' ', s)
    s = re.sub(r'\s-\s', ' ', s)
    raro = re.search(r'(?i)\d{3,}m(?![\wáéíóúñ])', s)
    if raro:
        dudas.append(f'«{raro.group(0)}» leído como ml')
        s = re.sub(r'(?i)(\d{3,})m(?![\wáéíóúñ])', r'\1 ml', s)
    if alias != r'$^':  # la marca sale del nombre: se escribe una sola vez, al final
        for _ in (1, 2):
            s = ' '.join(re.sub(r'(?i)(?<![\wáéíóúñ.])(?:%s)(?![\wáéíóúñ])' % alias, ' ', ' '.join(s.split())).split())
    if de_lista:
        for patron, nuevo in FRASES:
            s = re.sub('(?i)' + patron, nuevo, s)
    s, presentacion = _fija(s)

    # cantidades: las dosis se quedan en el nombre; la última de tamaño o conteo es la presentación
    hallazgos = [(m, *_cantidad(m, pistas)) for m in CANTIDAD.finditer(s)]
    pres = None if presentacion else next((h for h in reversed(hallazgos) if h[2] in ('tamano', 'conteo', 'suelta')), None)
    ini = fin = None
    if pres:
        ini, fin, texto, tipo = pres[0].start(), pres[0].end(), pres[1], pres[2]
        i = hallazgos.index(pres)
        if i and hallazgos[i - 1][2] == 'conteo' and tipo == 'tamano' and \
                s[hallazgos[i - 1][0].end():ini].strip().lower() in ('de', 'x'):  # «30 sobres de 5 g»
            ini, texto, tipo = hallazgos[i - 1][0].start(), f'{hallazgos[i - 1][1]} de {texto}', 'conteo'
            hallazgos.pop(i - 1)
        antes, despues = s[:ini].split(), s[fin:].split()
        envases = []
        while len(antes) > 1 and antes[-1].lower() in ENVASES:
            envases.insert(0, ENVASES[antes.pop().lower()])
        if not envases and despues and despues[0].lower() in ENVASES and antes:
            envases.append(ENVASES[despues.pop(0).lower()])
        if tipo == 'suelta':
            resto = ' '.join(antes + despues)
            for patron, unidad, quitar in FORMA_UNIDAD:
                if re.search('(?i)' + patron, resto):
                    texto, tipo = f'{pres[0].group(2)} {unidad}', 'conteo'
                    if quitar:
                        antes = re.sub('(?i)' + patron, ' ', ' '.join(antes)).split()
                        despues = re.sub('(?i)' + patron, ' ', ' '.join(despues)).split()
                    break
        if tipo == 'suelta': dudas.append(f'cantidad «{texto}» sin unidad en la lista')
        presentacion = ' '.join(envases + ([] if tipo == 'suelta' or not envases else ['de']) + [texto])
        izq, der = ' '.join(antes), ' '.join(despues)
    else:
        izq, der = s, ''

    def _normaliza(trozo):  # dosis y demás cantidades que se quedan en el nombre
        def cambia(m):
            texto, tipo = _cantidad(m)
            return m.group(0) if tipo in (None, 'suelta') else f' {texto} '
        return CANTIDAD.sub(cambia, ' ' + trozo + ' ')
    nombre = ' '.join((_normaliza(izq) + ' ' + _normaliza(der)).split())
    nombre = re.sub(r'\s+x$|^x\s+', '', nombre).strip(' -,')
    nombre = re.sub(r'(?<!\d)\s*\+$', '', nombre)

    # lo que no se sabe se deja y se avisa
    protegidas = []
    if de_lista:
        plano = _sin_tildes(nombre.lower())
        for patron, nota in DUDOSAS_FRASE:
            if re.search(patron, plano) and nota: dudas.append(nota)
        for p in plano.split():
            p = p.strip('(),;:')
            if p in DUDOSAS: dudas.append(f'«{p}»' + (f' {DUDOSAS[p]}' if DUDOSAS[p] else ''))
        if len(plano.replace(' ', '')) <= 4 and not any('«' in d or 'cortado' in d for d in dudas):
            dudas.append(f'nombre muy corto en la lista: «{nombre}»')
        if not presentacion and not re.search(r'(?i)\bkit\b|promo', nombre): dudas.append('la lista no trae presentación')
        for patron in INTOCABLES:
            m = re.search('(?i)' + patron, nombre)
            if m:
                protegidas.append(m.group(0).title().replace('Cc ', 'CC '))
                nombre = nombre[:m.start()] + f'§{len(protegidas) - 1}§' + nombre[m.end():]

    palabras = [p if p.startswith('§') else _palabra(p, de_lista) for p in nombre.split()]
    palabras = [p for p in palabras if p]
    if len(palabras) > 1 and palabras[-1].lower() in FORMAS: palabras[-1] = palabras[-1].lower()
    nombre = ' '.join(palabras)
    if de_lista:
        for patron, nuevo in FRASES:  # otra pasada: las tildes ya están puestas
            nombre = re.sub('(?i)' + patron, nuevo, nombre)
        nombre = re.sub(r'(?<=[^\W\d])\s*\+\s*(?=[^\W\d])', ' + ', nombre)
        nombre = re.sub(r'\b(Vitamina|Vitamin|Complejo) ([a-z])\b', lambda m: f'{m.group(1)} {m.group(2).upper()}', nombre)
    for i, prot in enumerate(protegidas):
        nombre = nombre.replace(f'§{i}§', prot)
    if nombre: nombre = nombre[0].upper() + nombre[1:]
    titulo = ' '.join(x for x in (nombre, marca, presentacion) if x)
    vistos = []
    for d in dudas:
        if d not in vistos: vistos.append(d)
    return ' '.join(titulo.split()), presentacion, vistos


def proponer(fila, catalogo):
    """Propuesta para una fila del CSV de Shopify."""
    handle, titulo, vendor = fila['Handle'], fila['Title'].strip(), fila['Vendor'].strip()
    codigo = codigo_de(handle, fila.get('Variant SKU', ''), catalogo)
    ficha = cargar_ficha(codigo)
    cat = catalogo.get(codigo)
    en_obra = 'construcci' in fila['Body (HTML)'].lower()
    pistas = titulo + ' | ' + (cat or {}).get('nombre', '')
    if ficha and ficha.get('nombre', '').strip() and ficha.get('estado') in ESTADOS_NOMBRE:
        base, de_lista = ficha['nombre'].strip(), False
        if ficha.get('estado') in ESTADOS_DESCRIPCION: pistas = ficha.get('presentacion', '') + ' | ' + pistas
    elif cat and cat.get('nombre', '').strip():
        base, de_lista = cat['nombre'].strip(), True
    else:
        base, de_lista = titulo, True
    marca, alias = marca_de(codigo, vendor, base)
    nuevo, presentacion, dudas = vitrina(base, marca, alias, de_lista, pistas)
    if not nuevo: nuevo, dudas = titulo, dudas + ['no se pudo armar el nombre']

    body, origen = '', ''
    if en_obra:
        desc = (ficha or {}).get('descripcion', '').strip() if ficha and ficha.get('estado') in ESTADOS_DESCRIPCION else ''
        if desc:
            parrafos = [p.strip() for p in desc.split('\n') if p.strip()]
            origen = 'ficha'
        else:
            parrafos = [f'<strong>{nuevo}</strong>']
            visible = marca or next((l for p, l in LINEAS if re.search(p, base.lower())), '')
            if visible: parrafos.append(f'Marca: {visible}.')
            if presentacion and not presentacion.startswith('x '): parrafos.append(f'Presentación: {presentacion}.')
            origen = 'plantilla'
        body = ''.join(f'<p>{p}</p>' for p in parrafos + [CIERRE])
    return {'Handle': handle, 'titulo_actual': titulo, 'titulo_nuevo': nuevo,
            'cambio_titulo': 'si' if nuevo != titulo else 'no', 'body_nuevo': body,
            'duda': '; '.join(dudas), '_origen_body': origen}


def generar():
    catalogo = cargar_catalogo()
    with open(FUENTE, encoding='utf-8', newline='') as f:
        filas = list(csv.DictReader(f))
    return [proponer(f, catalogo) for f in filas]


def main():
    propuestas = generar()
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, extrasaction='ignore')
        w.writeheader(); w.writerows(propuestas)
    n = len(propuestas)
    print(f'{n} productos -> {os.path.relpath(SALIDA, RAIZ)}')
    print(f"títulos que cambian: {sum(p['cambio_titulo'] == 'si' for p in propuestas)}")
    print(f"con duda: {sum(bool(p['duda']) for p in propuestas)}")
    print(f"body_nuevo: {sum(bool(p['body_nuevo']) for p in propuestas)} "
          f"(de ficha: {sum(p['_origen_body'] == 'ficha' for p in propuestas)}, "
          f"plantilla: {sum(p['_origen_body'] == 'plantilla' for p in propuestas)})")


if __name__ == '__main__':
    sys.exit(main())
