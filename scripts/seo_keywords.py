"""Búsquedas reales de Google (autocompletar, Colombia) por producto publicado.

Lee shopify/productos_shopify_v2.csv y el sitemap de productos; no toca nada más.
Escribe salida/seo_2026-12-16/keywords.json: por Handle, las consultas probadas y
lo que Google sugiere para cada una. Se puede cortar y volver a correr: retoma.

Uso: python3 scripts/seo_keywords.py <sitemap_productos.xml>
"""
import csv, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'salida', 'seo_2026-12-16', 'keywords.json')
PRESENTACION = re.compile(
    r'\s+(x\s*)?\d[\d.,]*\s*(g|gr|grs|gramos|ml|mg|kg|l|oz|lb|c[aá]psulas?|caps|tabletas?|tabs|'
    r'softgels?|sobres?|und|unidades|porciones|gomas|comprimidos)\b.*$', re.I)


def plano(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))).strip()


def consultas(titulo, marca):
    base = plano(PRESENTACION.sub('', titulo))
    sin_marca = ' '.join(p for p in base.split() if p not in plano(marca).split()) or base
    return list(dict.fromkeys([base, sin_marca]))


def sugerir(q):
    url = 'https://suggestqueries.google.com/complete/search?client=firefox&hl=es&gl=co&q=' + urllib.parse.quote(q + ' ')
    with urllib.request.urlopen(url, timeout=15) as r:
        return json.loads(r.read().decode('latin-1'))[1]


if __name__ == '__main__':
    assert consultas('Colágeno Hidrolizado Healthy America 500 g', 'Healthy America') == [
        'colageno hidrolizado healthy america', 'colageno hidrolizado']
    vivos = set(re.findall(r'/products/([^<]+)</loc>', open(sys.argv[1], encoding='utf-8').read()))
    datos = json.load(open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}
    cache = {q: s for d in datos.values() for q, s in d.items()}
    filas = [f for f in csv.DictReader(open(os.path.join(RAIZ, 'shopify', 'productos_shopify_v2.csv'), encoding='utf-8-sig'))
             if f['Title'] and f['Handle'] in vivos]
    for i, f in enumerate(filas):
        if f['Handle'] in datos:
            continue
        d = {}
        for q in consultas(f['Title'], f['Vendor']):
            if q not in cache:
                try:
                    cache[q] = sugerir(q)
                except Exception as e:  # sin red o bloqueo: se guarda lo hecho y se sale
                    json.dump(datos, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False)
                    sys.exit(f'corte en {i}: {e}')
                time.sleep(0.3)
            d[q] = cache[q]
        datos[f['Handle']] = d
        if i % 50 == 0:
            json.dump(datos, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False)
            print(i, len(filas), flush=True)
    json.dump(datos, open(SALIDA, 'w', encoding='utf-8'), ensure_ascii=False)
    print('listo', len(datos))
