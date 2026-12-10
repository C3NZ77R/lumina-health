import sys, unittest
sys.path.insert(0, 'scripts')
import catalogos, pendientes_foto
from marcas import marca


class Marcas(unittest.TestCase):
    def test_marca_por_nombre(self):
        self.assertEqual(marca('PRO010', '1UP WHEY X 2 LB'), '1UP')
        self.assertEqual(marca('PRO002', 'MEGA PLEX CREATIN X2 LB'), 'Mega Plex')
        self.assertEqual(marca('PRO006', 'BURNER STACK X 360GR'), '')
        self.assertEqual(marca('LED004', 'ARAWAK ANTIEDAD X12 SACHET'), 'Arawak')
        self.assertEqual(marca('LED014', 'CLORURO MAGNESIO LEDMAR X30 CAP'), 'Ledmar')
        self.assertEqual(marca('HTY001', 'ALIVE X60 SOF H.A'), 'H.America')

    def test_marcas_en(self):
        self.assertEqual(catalogos.marcas_en('1UP Whey x 2 lb'), ['PRO'])
        self.assertEqual(catalogos.marcas_en('Shampoo Cebolla Lissia 425 ml'), ['LIS'])
        self.assertEqual(catalogos.marcas_en('Omega 3 x3qt'), [])

    def test_nombre_corto_sin_marca_inventada(self):
        n = pendientes_foto.nombre_corto('PRO006', 'BURNER STACK X 360GR')
        self.assertLessEqual(len(n), 39); self.assertNotIn('Prote', n); self.assertIn('360', n)

    def test_nombre_corto_no_repite_marca(self):
        self.assertEqual(pendientes_foto.nombre_corto('LED004', 'ARAWAK ANTIEDAD X12 SACHET').count('Arawak'), 1)
        n = pendientes_foto.nombre_corto('PRO010', '1UP WHEY X 2 LB')
        self.assertEqual(n.lower().count('1up'), 1); self.assertIn('1UP', n)


if __name__ == '__main__':
    unittest.main()
