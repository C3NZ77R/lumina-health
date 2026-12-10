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


class Transparente(unittest.TestCase):
    def test_png_transparente_con_rgb_ruidoso_bajo_el_alfa(self):
        from imagenes import cambiar_fondo, ROJO
        im = Image.effect_noise((600, 800), 80).convert('RGBA'); im.putalpha(0)
        ImageDraw.Draw(im).rectangle((200, 150, 400, 700), fill=(20, 60, 160, 255))
        r = cambiar_fondo(im, ROJO)
        self.assertIsNotNone(r); self.assertEqual(r.getpixel((5, 5)), ROJO); self.assertEqual(r.getpixel((500, 500)), (20, 60, 160))


class Filo(unittest.TestCase):
    def test_filo_gris_en_el_borde_no_corta_el_relleno(self):
        from imagenes import cambiar_fondo, ROJO
        im = Image.new('RGB', (600, 800), 'white'); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 599, 799), outline=(228, 228, 228)); d.rectangle((200, 150, 400, 700), fill=(20, 60, 160))
        r = cambiar_fondo(im, ROJO)
        self.assertIsNotNone(r); self.assertEqual(r.getpixel((300, 40)), ROJO)

    def test_relleno_que_no_cubre_el_borde_se_rechaza(self):
        from imagenes import cambiar_fondo, ROJO
        im = Image.new('RGB', (600, 800), 'white'); d = ImageDraw.Draw(im)
        for x in range(0, 600, 6): d.line((x, 0, x, 799), fill=(200, 200, 200))  # rayas: el fondo no es una sola región
        d.rectangle((200, 150, 400, 700), fill=(20, 60, 160))
        self.assertIsNone(cambiar_fondo(im, ROJO))


class PrimerPlano(unittest.TestCase):
    def test_producto_completo_centrado_sobre_blanco(self):
        from imagenes import primer_plano
        im = Image.new('RGB', (1200, 800), 'white'); ImageDraw.Draw(im).rectangle((100, 100, 300, 700), fill=(20, 60, 160))
        r = primer_plano(im)
        self.assertEqual(r.size, (1000, 1000)); self.assertEqual(r.getpixel((5, 5)), (255, 255, 255))
        self.assertEqual(r.getpixel((500, 500)), (20, 60, 160))
        azul = [x for x in range(1000) if r.getpixel((x, 500)) == (20, 60, 160)]
        self.assertGreater(min(azul), 100); self.assertLess(max(azul), 900)  # no toca los bordes: no está recortado


class Poster(unittest.TestCase):
    def test_poster_con_producto_y_texto(self):
        from imagenes import poster
        im = Image.new('RGB', (600, 800), 'white'); ImageDraw.Draw(im).rectangle((200, 150, 400, 700), fill=(200, 60, 40))
        r = poster(im, 'Vitamina C + Zinc Marca', 'Tarro x 500 g', ['Vitamina C y zinc', 'En polvo', '1 cucharada en agua'])
        self.assertEqual(r.size, (1000, 1000))
        self.assertIn((200, 60, 40), {r.getpixel((740, y)) for y in range(300, 800, 10)})  # el producto está a la derecha
