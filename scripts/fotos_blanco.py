"""Normaliza fotos de producto: JPEG 1600x1600, fondo #ffffff, producto centrado ocupando el 82 % del lado.
Mismo enfoque que recortar_fotos_giro.py (rembg + recorte al bbox del alfa). No toca las fotos de origen.

Uso: python3 scripts/fotos_blanco.py LISTA.csv [SALIDA=salida/fotos_blanco_2026-12-14]
LISTA.csv: handle,codigo,id_dropi,origen[,modelo,revision,nota]
  origen    foto real de entrada; vacío = «sin foto»
  modelo    u2net (por defecto) o isnet-general-use
  revision  veredicto a ojo tras mirar la hoja («ok» o «recorte dudoso»); manda sobre el automático
Escribe SALIDA/<handle>.jpg, INDICE.csv y _hoja.jpg. Va en serie, con una sola sesión de rembg viva (equipo con poca RAM).
SALIDA/_alfa/ guarda el recorte de rembg de cada foto para no repetirlo; se puede borrar."""
import csv, gc, hashlib, pathlib, sys
from PIL import Image, ImageDraw

LADO, OCUPA, MINIMO = 1600, 0.82, 500
lista = pathlib.Path(sys.argv[1])
SALIDA = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'salida/fotos_blanco_2026-12-14')
ALFA = SALIDA / '_alfa'; ALFA.mkdir(parents=True, exist_ok=True)
sesiones = {}


def sin_fondo(origen, modelo):
    cache = ALFA / f'{hashlib.md5(origen.encode()).hexdigest()[:12]}_{modelo}.png'
    if cache.exists() and cache.stat().st_mtime > pathlib.Path(origen).stat().st_mtime:
        return Image.open(cache)
    from rembg import remove, new_session
    if modelo not in sesiones:
        sesiones.clear(); gc.collect()            # nunca dos modelos cargados a la vez
        sesiones[modelo] = new_session(modelo)
    im = remove(Image.open(origen).convert('RGB'), session=sesiones[modelo], alpha_matting=False)
    im.save(cache)
    return im


def componer(rgba):
    """Devuelve (lienzo, toca_borde); lienzo es None si rembg no dejó nada."""
    caja = rgba.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
    if not caja:
        return None, False
    # si el producto llega al borde de la foto de origen, viene cortado desde el origen (o quedó fondo pegado)
    toca = caja[0] <= 1 or caja[1] <= 1 or caja[2] >= rgba.width - 1 or caja[3] >= rgba.height - 1
    im = rgba.crop(caja); k = LADO * OCUPA / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    lienzo = Image.new('RGB', (LADO, LADO), '#ffffff')
    lienzo.paste(im, ((LADO - im.width) // 2, (LADO - im.height) // 2), im)
    return lienzo, toca


filas = []
for f in csv.DictReader(lista.open(encoding='utf-8')):
    origen, nota = (f.get('origen') or '').strip(), (f.get('nota') or '').strip()
    r = dict(handle=f['handle'], codigo=f.get('codigo', ''), id_dropi=f.get('id_dropi', ''), origen=origen,
             salida='', ancho_origen='', alto_origen='', estado='sin foto', nota=nota)
    filas.append(r)
    destino = SALIDA / f"{f['handle']}.jpg"
    if not origen or not pathlib.Path(origen).is_file():
        destino.unlink(missing_ok=True); continue
    with Image.open(origen) as im:
        r['ancho_origen'], r['alto_origen'] = im.size
    if min(r['ancho_origen'], r['alto_origen']) < MINIMO:      # no se agranda una foto pequeña
        r['estado'] = 'origen pequeño'; destino.unlink(missing_ok=True); continue
    lienzo, toca = componer(sin_fondo(origen, (f.get('modelo') or '').strip() or 'u2net'))
    if lienzo is None:
        r['estado'], r['nota'] = 'recorte dudoso', (nota + ' rembg no encontró producto').strip()
        destino.unlink(missing_ok=True); continue
    lienzo.save(destino, 'JPEG', quality=90)
    r['salida'] = str(destino)
    r['estado'] = (f.get('revision') or '').strip() or ('recorte dudoso' if toca else 'ok')
    if toca and 'borde' not in nota:
        r['nota'] = (nota + ' el producto toca el borde de la foto de origen').strip()
    print(r['estado'], destino.name, flush=True)

with (SALIDA / 'INDICE.csv').open('w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)

# Hoja de contacto: todas las filas, con borde gris para que se vea el margen blanco
COLS, T, PIE = 8, 300, 34
hoja = Image.new('RGB', (COLS * T, -(-len(filas) // COLS) * (T + PIE)), '#9aa0a6'); d = ImageDraw.Draw(hoja)
for i, r in enumerate(filas):
    x, y = i % COLS * T, i // COLS * (T + PIE)
    if r['salida']:
        hoja.paste(Image.open(r['salida']).resize((T - 4, T - 4), Image.LANCZOS), (x + 2, y + 2))
    d.text((x + 4, y + T), f"{i + 1}. {r['handle'][:44]}", fill='#000')
    d.text((x + 4, y + T + 14), f"{r['codigo'] or r['id_dropi']} · {r['estado']}", fill='#000' if r['estado'] == 'ok' else '#8b0000')
hoja.save(SALIDA / '_hoja.jpg', 'JPEG', quality=88)

# Comprobación: toda salida «ok» mide 1600x1600 y tiene las cuatro esquinas en blanco puro
for r in filas:
    if r['estado'] == 'ok':
        im = Image.open(r['salida']).convert('RGB')
        assert im.size == (LADO, LADO), (r['salida'], im.size)
        assert all(im.getpixel(p) == (255, 255, 255) for p in ((0, 0), (LADO - 1, 0), (0, LADO - 1), (LADO - 1, LADO - 1))), r['salida']
cuenta = {}
for r in filas:
    cuenta[r['estado']] = cuenta.get(r['estado'], 0) + 1
print(len(filas), 'productos:', cuenta)
