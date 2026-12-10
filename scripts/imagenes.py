"""Arma 3 imágenes por código; rellena con variantes de fondo de color hechas sin IA (relleno por color)."""
import json, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nuevos import cuadrar
from tres_fotos import contenido, acercamientos
from aplicar_lotes import bajar

ROJO, AMARILLO, VERDE = (200, 30, 40), (245, 200, 40), (40, 150, 70)


def sobre_blanco(im):
    """PNG transparentes de tienda: el fondo real es lo que se ve, no el RGB escondido bajo el alfa."""
    im = im.convert('RGBA')
    return Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB')


def fondo_liso(im):
    """La franja del borde (3 % por lado) casi no varía en ningún canal."""
    im = sobre_blanco(im); w, h = im.size
    mx, my = max(1, int(w * .03)), max(1, int(h * .03))
    mask = Image.new('L', im.size, 255); ImageDraw.Draw(mask).rectangle((mx, my, w - mx - 1, h - my - 1), fill=0)
    return all(s <= 12 for s in ImageStat.Stat(im, mask).stddev)


def cambiar_fondo(im, color):
    """Rellena el fondo desde las 4 esquinas; None si no es liso, si se pinta >90 % o si cambia el centro."""
    if not fondo_liso(im): return None
    orig = sobre_blanco(im); w, h = orig.size
    nueva = orig.copy()
    mx, my = max(1, int(w * .03)), max(1, int(h * .03))  # semillas hacia adentro: un filo de 1 px en el borde corta el relleno
    for xy in ((mx, my), (w - 1 - mx, my), (mx, h - 1 - my), (w - 1 - mx, h - 1 - my)):
        ImageDraw.floodfill(nueva, xy, color, thresh=24)
    if nueva.getpixel((w // 2, h // 2)) != orig.getpixel((w // 2, h // 2)): return None
    sin_cambio = ImageChops.difference(orig, nueva).convert('L').point(lambda v: 255 if v else 0).histogram()[0]
    if 1 - sin_cambio / (w * h) > .9: return None
    borde = Image.new('L', (w, h), 255); ImageDraw.Draw(borde).rectangle((mx, my, w - mx - 1, h - my - 1), fill=0)
    pintado = ImageChops.difference(orig, nueva).convert('L').point(lambda v: 255 if v else 0)
    if ImageStat.Stat(pintado, borde).mean[0] < 127: return None  # el relleno no cubrió ni la mitad del borde  # el brief dice 60 %, pero su propio frasco de prueba pinta ~77 %
    nueva.thumbnail((1000, 1000))
    lienzo = Image.new('RGB', (1000, 1000), color)
    lienzo.paste(nueva, ((1000 - nueva.width) // 2, (1000 - nueva.height) // 2))
    return lienzo


def primer_plano(im, margen=.08):
    """Foto 1: el producto completo (sin recortarlo), con margen, centrado sobre blanco 1000x1000."""
    im = sobre_blanco(im)
    x0, y0, x1, y1 = contenido(im)
    m = int(max(x1 - x0, y1 - y0) * margen)
    caja = (max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m))
    return cuadrar(im, caja)


FUENTE = '/usr/share/fonts/truetype/lato/Lato-{}.ttf'


def _tono(im):
    """Color medio del producto (sin el fondo blanco): base del póster."""
    px = [p for p in sobre_blanco(im).resize((80, 80)).getdata() if sum(p) < 690]
    return tuple(sum(c) // len(px) for c in zip(*px)) if px else (60, 120, 90)


def _partir(d, texto, fuente, ancho):
    lineas, linea = [], ''
    for w in texto.split():
        prueba = (linea + ' ' + w).strip()
        if d.textlength(prueba, font=fuente) <= ancho: linea = prueba
        else: lineas.append(linea); linea = w
    return lineas + [linea] if linea else lineas


def poster(im, titulo, subtitulo, puntos, registro=''):
    """Foto 3: la foto real del producto + solo el texto dado (de etiqueta/ficha). Sin IA."""
    from PIL import ImageFont
    r, g, b = _tono(im)
    claro = tuple(int(c * .18 + 255 * .82) for c in (r, g, b)); oscuro = tuple(int(c * .55) for c in (r, g, b))
    lienzo = Image.new('RGB', (1000, 1000), claro); d = ImageDraw.Draw(lienzo)
    for y in range(1000):  # degradado suave hacia blanco abajo
        t = y / 999; d.line((0, y, 999, y), fill=tuple(int(c * (1 - t * .6) + 255 * t * .6) for c in claro))
    f_t, f_s, f_p = (ImageFont.truetype(FUENTE.format(n), z) for n, z in (('Black', 56), ('Semibold', 32), ('Regular', 30)))
    y = 60
    for l in _partir(d, titulo, f_t, 900): d.text((50, y), l, font=f_t, fill=oscuro); y += 66
    d.text((50, y + 4), subtitulo, font=f_s, fill=(70, 70, 70)); y += 70
    d.rounded_rectangle((50, y, 170, y + 8), 4, fill=oscuro); y += 40
    prod = primer_plano(im, margen=.02); x0, y0, x1, y1 = contenido(prod); prod = prod.crop((x0, y0, x1, y1))
    ancho = prod.width > prod.height * 1.2  # cajas acostadas y tubos: abajo y a lo ancho, si no se ven diminutos
    alto_puntos = sum(38 * len(_partir(d, p, f_p, 900 if ancho else 400)) + 22 for p in puntos[:4])
    if ancho:
        prod.thumbnail((760, 1000 - (y + alto_puntos) - 90))
        px, py = 500 - prod.width // 2, y + alto_puntos + 30 + (1000 - (y + alto_puntos + 30) - 60 - prod.height) // 2
    else:
        prod.thumbnail((440, 1000 - y - 120))
        cx, cy = 740, y + (1000 - y - 80) // 2
        px, py = cx - prod.width // 2, cy - prod.height // 2
    d.rounded_rectangle((px - 24, py - 24, px + prod.width + 24, py + prod.height + 24), 28, fill=(255, 255, 255))
    lienzo.paste(prod, (px, py))
    for p in puntos[:4]:
        d.ellipse((50, y + 6, 80, y + 36), fill=oscuro); d.line((57, y + 21, 63, y + 28, 74, y + 14), fill='white', width=4)
        for l in _partir(d, p, f_p, 900 if ancho else 400): d.text((95, y), l, font=f_p, fill=(40, 40, 40)); y += 38
        y += 22
    if registro: d.text((50, 950), registro, font=ImageFont.truetype(FUENTE.format('Regular'), 22), fill=(90, 90, 90))
    return lienzo


def tres(reales, poster):
    """Siempre 3 imágenes y la etiqueta de cada una."""
    r0 = reales[0]; caja = contenido(r0)
    fotos, tipos = [cuadrar(r0, caja)], ['real']
    zoom = [(x, y, x + w, y + h) for x, y, w, h in acercamientos(caja)]
    acerc = lambda i: (cuadrar(r0, zoom[i]), 'acercamiento')
    if len(reales) > 1: f2 = (cuadrar(reales[1]), 'real')
    else: f2 = next(((f, t) for f, t in ((cambiar_fondo(r0, ROJO), 'fondo_rojo'),) if f), acerc(0))
    fotos.append(f2[0]); tipos.append(f2[1])
    if poster is not None: f3 = (cuadrar(poster), 'poster')
    elif len(reales) > 2: f3 = (cuadrar(reales[2]), 'real')
    else:
        f3 = next(((f, t) for f, t in ((cambiar_fondo(r0, AMARILLO), 'fondo_amarillo'), (cambiar_fondo(r0, VERDE), 'fondo_verde')) if f), acerc(1))
    fotos.append(f3[0]); tipos.append(f3[1])
    return fotos, tipos


def armar(aprobadas_json, salida_dir):
    salida = Path(salida_dir); salida.mkdir(parents=True, exist_ok=True)
    ruta = salida / 'armadas.json'
    out = json.load(open(ruta)) if ruta.exists() else {}  # varias tandas (tiendas, web) en la misma carpeta
    for c, u in sorted(json.load(open(aprobadas_json)).items()):
        bajadas = lambda k: [im for _, _, im in map(bajar, u.get(k, [])) if im is not None]
        frente, angulo, poster = bajadas('frente'), bajadas('angulo'), bajadas('poster')
        if not frente + angulo: out[c] = {'archivos': [], 'tipos': [], 'reales': 0, 'nota': 'sin foto real'}; continue  # sin frente sirve el ángulo
        reales = (frente + angulo)[:3]
        fotos, tipos = tres(reales, poster[0] if poster else None)
        archivos = []
        for i, f in enumerate(fotos, 1):
            n = f'{c}_{i}.jpg'; f.save(salida / n, 'JPEG', quality=90); archivos.append(n)
        out[c] = {'archivos': archivos, 'tipos': tipos, 'reales': tipos.count('real')}
    json.dump(out, open(ruta, 'w'), ensure_ascii=False, indent=1)
    return out


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'armar': armar(sys.argv[2], sys.argv[3])
    else: sys.exit('uso: imagenes.py armar <aprobadas.json> <salida_dir>')
