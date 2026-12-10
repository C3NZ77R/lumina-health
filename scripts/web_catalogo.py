#!/usr/bin/env python3
"""Genera web/assets/productos.json y las fotos de la tienda web.
Uso: python3 scripts/web_catalogo.py [export_dropi.json]
Entran los productos públicos de Dropi con SKU, ficha y registro INVIMA.
Precio web = mayor entre el sugerido y proveedor + GANANCIA, terminado en 900."""
import csv, datetime, io, json, math, os, sys, urllib.request

GANANCIA = 32000  # ganancia mínima por producto sobre el precio proveedor (dueño, 30/11/2026)
EXPORT = 'catalogo/auditoria/dropi_2026-11-28.json'
TIPOS = {'suplemento': 'Suplemento dietario', 'fitoterapeutico': 'Producto fitoterapéutico',
         'cosmetico': 'Cosmético', 'alimento': 'Alimento'}

c900 = lambda v: math.ceil((round(v) + 100) / 1000) * 1000 - 100


def precio_web(proveedor, sugerido=0):
    return c900(max(sugerido, proveedor + GANANCIA))


assert precio_web(41300, 52900) == 73900
assert precio_web(10000, 90000) == 90900  # el sugerido manda si ya deja más de 32.000
assert all(precio_web(p) - p >= GANANCIA for p in range(5000, 200000, 700))


def foto(url, destino):
    from PIL import Image
    chica = destino.replace('.webp', '-320.webp')  # miniatura para tarjetas (srcset)
    if os.path.exists(destino):
        if not os.path.exists(chica):
            im = Image.open(destino); im.thumbnail((320, 320)); im.save(chica, 'WEBP', quality=80)
        return True
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'catalogo-web'}), timeout=30) as r:
            im = Image.open(io.BytesIO(r.read()))
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA')
            fondo = Image.new('RGB', im.size, 'white')
            fondo.paste(im, mask=im.split()[-1])
            im = fondo
        im = im.convert('RGB')
        im.thumbnail((640, 640))
        im.save(destino, 'WEBP', quality=80)
        im.thumbnail((320, 320)); im.save(chica, 'WEBP', quality=80)
        return True
    except Exception as e:  # sin foto: la tarjeta muestra el marcador de la marca
        print('  sin foto', os.path.basename(destino), e)
        return False


if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    export = sys.argv[1] if len(sys.argv) > 1 else EXPORT
    rd = lambda f: {r['codigo']: r for r in csv.DictReader(open(f, encoding='utf-8-sig'), delimiter=';')}
    prod, inv = rd('catalogo/productos.csv'), rd('catalogo/invima.csv')
    os.makedirs('web/assets/img', exist_ok=True)
    out, fuera, vencen = [], [], []
    hoy = datetime.date.today().isoformat()
    for x in json.load(open(export, encoding='utf-8')):
        sku = x['sku']
        if x['is_private'] != 'false':
            continue
        ficha = f'catalogo/fichas/{sku}.json'
        if not sku or sku not in prod or not os.path.exists(ficha) or inv.get(sku, {}).get('estado') != 'con':
            fuera.append(x['name'])
            continue
        f, p, i = json.load(open(ficha, encoding='utf-8')), prod[sku], inv[sku]
        if not i['registro'] or (i['vence'] and i['vence'] < hoy):   # registro vencido o vacío: no se publica
            fuera.append(x['name'] + ' (registro vencido o vacío)')
            continue
        if i['vence'] and i['vence'] < (datetime.date.today() + datetime.timedelta(days=60)).isoformat():
            vencen.append(f"{sku} {x['name']} vence {i['vence']}")
        proveedor = int(p['nuestro_precio'] or 0) or int(float(x['sale_price']))
        precio = precio_web(proveedor, int(p['precio_sugerido'] or 0))
        assert precio - proveedor >= GANANCIA, sku
        img = f'assets/img/{sku}.webp'
        out.append({'sku': sku, 'nombre': x['name'], 'lab': p['laboratorio'],
                    'presentacion': f.get('presentacion', ''), 'tipo': TIPOS.get(i['tipo'], ''),
                    'registro': i['registro'], 'precio': precio,
                    'descripcion': f.get('descripcion', ''),
                    'img': img if x['fotos'] and foto(x['fotos'][0], 'web/' + img) else ''})
    if not out:   # export con otro formato: mejor fallar que dejar la tienda vacía
        sys.exit('Ningún producto público en el export: no se tocó productos.json')
    out.sort(key=lambda r: (r['lab'], r['nombre']))
    json.dump(out, open('web/assets/productos.json.tmp', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    os.replace('web/assets/productos.json.tmp', 'web/assets/productos.json')
    gan = [r['precio'] - (int(prod[r['sku']]['nuestro_precio'])) for r in out]
    print(f'{len(out)} productos, ganancia mínima {min(gan)}, máxima {max(gan)}, sin foto {sum(not r["img"] for r in out)}')
    if vencen:
        print('REGISTRO POR VENCER (menos de 60 días):', '; '.join(vencen))
    if fuera:
        print('fuera (sin SKU, ficha o INVIMA):', '; '.join(fuera))
