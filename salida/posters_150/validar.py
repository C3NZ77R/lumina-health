"""Valida lista.json de los 150 pósters. Uso: python3 validar.py  (sale con código 1 si algo falla)."""
import csv, json, re, sys, unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
LEY = {'suplemento': 'Suplemento dietario. No es un medicamento.',
       'cosmetico': 'Cosmético. Úsese según indicaciones del empaque.',
       'alimento': 'Producto alimenticio. No es un medicamento.'}
MAX = {'nombre': 28, 'marca': 22, 'linea': 38}
PROHIBIDAS = ['cura', 'trata', 'previene', 'alivia', 'combate', 'enfermedad', 'adelgaza', 'quema',
              'detox', 'desintox', 'sexual', 'garantiza', 'milagro', '100%']

def plano(t):  # sin tildes ni mayúsculas, para que "Cúra" o "TRATA" tampoco pasen
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')

csv_img = {}
for r in csv.DictReader(open(RAIZ / 'shopify/productos_shopify.csv', encoding='utf-8')):
    if r['Title']:
        csv_img[r['Handle']] = r['Image Src']

lista = json.load(open(AQUI / 'lista.json', encoding='utf-8'))
excl = {x['handle'] for x in json.load(open(AQUI / 'lista_excluidos.json', encoding='utf-8'))}
err = []
if len(lista) != 150: err.append(f'hay {len(lista)} objetos, no 150')
handles = [x['handle'] for x in lista]
for h in {h for h in handles if handles.count(h) > 1}: err.append(f'handle repetido: {h}')
for x in lista:
    h = x['handle']
    if h not in csv_img: err.append(f'{h}: no está en productos_shopify.csv'); continue
    if h in excl: err.append(f'{h}: también está en lista_excluidos.json')
    if not x['img'] or x['img'] != csv_img[h]: err.append(f'{h}: img vacía o distinta del CSV')
    for k, n in MAX.items():
        if not x[k] or len(x[k]) > n: err.append(f'{h}: {k} vacío o > {n} ({len(x[k])}): {x[k]}')
    b = x['beneficios']
    if len(b) != 3: err.append(f'{h}: {len(b)} beneficios')
    for f in b:
        if len(f) > 26: err.append(f'{h}: beneficio > 26 ({len(f)}): {f}')
        if f.endswith('.') or not (f[0].isupper() or f[0].isdigit()): err.append(f'{h}: formato de beneficio: {f}')
    if not 2 <= len(x["linea"].split()) <= 5: err.append(f'{h}: linea de {len(x["linea"].split())} palabras')
    if x['categoria_legal'] not in LEY: err.append(f'{h}: categoria_legal inválida')
    elif x['leyenda'] != LEY[x['categoria_legal']]: err.append(f'{h}: leyenda no corresponde')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', x['acento']): err.append(f'{h}: acento no es hex')
    if not x['escena'].strip() or re.search(r'[áéíóúñ]', x['escena']): err.append(f'{h}: escena vacía o no en inglés')
    texto = plano(' '.join([x['nombre'], x['linea'], *b]))
    for p in PROHIBIDAS:
        if p in texto: err.append(f'{h}: palabra prohibida "{p}"')

print('\n'.join(err) or f'OK: {len(lista)} pósters válidos')
sys.exit(1 if err else 0)
