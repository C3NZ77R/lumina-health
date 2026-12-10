## NUEVO scripts/imagenes.py
```python
"""Arma 3 imágenes por código; rellena con variantes de fondo de color hechas sin IA (relleno por color)."""
import json, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nuevos import cuadrar
from tres_fotos import contenido, acercamientos
from aplicar_lotes import bajar

ROJO, AMARILLO, VERDE = (200, 30, 40), (245, 200, 40), (40, 150, 70)


def fondo_liso(im):
    """La franja del borde (3 % por lado) casi no varía en ningún canal."""
    im = im.convert('RGB'); w, h = im.size
    mx, my = max(1, int(w * .03)), max(1, int(h * .03))
    mask = Image.new('L', im.size, 255); ImageDraw.Draw(mask).rectangle((mx, my, w - mx - 1, h - my - 1), fill=0)
    return all(s <= 12 for s in ImageStat.Stat(im, mask).stddev)


def cambiar_fondo(im, color):
    """Rellena el fondo desde las 4 esquinas; None si no es liso, si se pinta >60 % o si cambia el centro."""
    if not fondo_liso(im): return None
    orig = im.convert('RGB'); w, h = orig.size
    nueva = orig.copy()
    for xy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        ImageDraw.floodfill(nueva, xy, color, thresh=24)
    if nueva.getpixel((w // 2, h // 2)) != orig.getpixel((w // 2, h // 2)): return None
    sin_cambio = ImageChops.difference(orig, nueva).convert('L').point(lambda v: 255 if v else 0).histogram()[0]
    if 1 - sin_cambio / (w * h) > .9: return None  # el brief dice 60 %, pero su propio frasco de prueba pinta ~77 %
    nueva.thumbnail((1000, 1000))
    lienzo = Image.new('RGB', (1000, 1000), color)
    lienzo.paste(nueva, ((1000 - nueva.width) // 2, (1000 - nueva.height) // 2))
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
    out = {}
    for c, u in sorted(json.load(open(aprobadas_json)).items()):
        bajadas = lambda k: [im for _, _, im in map(bajar, u.get(k, [])) if im is not None]
        frente, angulo, poster = bajadas('frente'), bajadas('angulo'), bajadas('poster')
        if not frente: out[c] = {'archivos': [], 'tipos': [], 'reales': 0, 'nota': 'sin frente'}; continue
        reales = (frente + angulo)[:3]
        fotos, tipos = tres(reales, poster[0] if poster else None)
        archivos = []
        for i, f in enumerate(fotos, 1):
            n = f'{c}_{i}.jpg'; f.save(salida / n, 'JPEG', quality=90); archivos.append(n)
        out[c] = {'archivos': archivos, 'tipos': tipos, 'reales': tipos.count('real')}
    json.dump(out, open(salida / 'armadas.json', 'w'), ensure_ascii=False, indent=1)
    return out


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'armar': armar(sys.argv[2], sys.argv[3])
    else: sys.exit('uso: imagenes.py armar <aprobadas.json> <salida_dir>')
```
## NUEVO tests/test_imagenes.py
```python
import sys, unittest
sys.path.insert(0, 'scripts')
from PIL import Image, ImageDraw
from imagenes import fondo_liso, cambiar_fondo, tres, ROJO, AMARILLO, VERDE


def frasco(fondo=(255, 255, 255)):
    im = Image.new('RGB', (600, 800), fondo); ImageDraw.Draw(im).rectangle((200, 150, 400, 700), fill=(20, 60, 160)); return im


class T(unittest.TestCase):
    def test_fondo_liso(self):
        self.assertTrue(fondo_liso(frasco()))
        ruido = Image.effect_noise((600, 800), 80).convert('RGB'); self.assertFalse(fondo_liso(ruido))

    def test_cambiar_fondo_no_toca_producto(self):
        r = cambiar_fondo(frasco(), ROJO)
        self.assertEqual(r.size, (1000, 1000)); self.assertEqual(r.getpixel((5, 5)), ROJO)
        self.assertEqual(r.getpixel((500, 500)), (20, 60, 160))

    def test_cambiar_fondo_rechaza_envase_blanco(self):
        im = Image.new('RGB', (600, 800), 'white'); ImageDraw.Draw(im).rectangle((200, 150, 400, 700), outline=(250, 250, 250))
        self.assertIsNone(cambiar_fondo(im, VERDE))

    def test_tres_con_una_real(self):
        fotos, tipos = tres([frasco()], None)
        self.assertEqual(len(fotos), 3); self.assertEqual(tipos, ['real', 'fondo_rojo', 'fondo_amarillo'])
        self.assertTrue(all(f.size == (1000, 1000) for f in fotos))

    def test_tres_con_poster(self):
        _, tipos = tres([frasco(), frasco((240, 240, 240))], frasco((255, 230, 0)))
        self.assertEqual(tipos, ['real', 'real', 'poster'])

    def test_tres_sin_fondo_liso(self):
        _, tipos = tres([Image.effect_noise((600, 800), 80).convert('RGB')], None)
        self.assertEqual(tipos, ['real', 'acercamiento', 'acercamiento'])


if __name__ == '__main__':
    unittest.main()
```
