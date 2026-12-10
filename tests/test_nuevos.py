import sys, unittest
sys.path.insert(0, 'scripts')
from nuevos import integrar


class Nuevos(unittest.TestCase):
    def test_integrar(self):
        b = [{'codigo': 'HTY001', 'descripcion': 'A', 'unidad': 'UNI', 'precio_bodega': '1'}]
        n = [{'codigo': 'PRO003', 'descripcion': 'MEGA PLEX MASS X1;3 LB', 'unidad': 'UNI', 'precio_bodega': '0', 'archivo': 'x', 'fecha_lista': 'y'}]
        out = integrar(b, n)
        self.assertEqual([r['codigo'] for r in out], ['HTY001', 'PRO003'])
        self.assertEqual(out[1]['descripcion'], 'MEGA PLEX MASS X1,3 LB'); self.assertNotIn('archivo', out[1])
        self.assertRaises(SystemExit, integrar, b, [b[0] | {'archivo': '', 'fecha_lista': ''}])


if __name__ == '__main__':
    unittest.main()


class TestVíaRápida(unittest.TestCase):
    def test_tandas_rechaza_listado_corto(self):
        from nuevos import cargar_listado
        self.assertRaises(SystemExit, cargar_listado, [{'sku': 'HTY001', 'id': '1', 'name': 'x'}] * 10, minimo=1092)

    def test_fila_rapida_valida(self):
        from nuevos import filas_rapidas
        P = {'PRO006': {'codigo': 'PRO006', 'nombre': 'BURNER STACK X 360GR', 'laboratorio': 'Proteínas (varias marcas)',
                        'precio_bodega': '50000', 'nuestro_precio': '56700', 'precio_sugerido': '72600'}}
        I = {'PRO006': {'estado': 'sin_verificar', 'registro': '', 'vence': '', 'tipo': ''}}
        filas, fuera = filas_rapidas(['PRO006'], P, I, set(), [])
        self.assertEqual(fuera, [])
        r = filas[0]
        self.assertEqual((r[5], r[7], r[9], r[10], len(r)), ('SI', 'PRO006', 300, 106996, 20))
        self.assertGreaterEqual(len(r[3]), 200); self.assertNotIn('Prote', r[3] + r[0]); self.assertIn('dummyimage', r[15])
        self.assertEqual(filas_rapidas(['PRO006'], P, I, {'PRO006'}, [])[1], [('PRO006', ['ya está en Dropi'])])

    def test_verificar(self):
        from nuevos import verificar
        p = {'id': '1', 'sku': 'LIS001', 'sale_price': '12800', 'stock': '300', 'is_private': 'true'}
        f = [{'sku': 'LIS001', 'precio': 12800}]
        self.assertEqual(verificar([p], f)[0][1], 'ok')
        self.assertEqual(verificar([p, p | {'id': '2'}], f)[0][1], 'repetido')
        self.assertEqual(verificar([], f)[0][1], 'falta')
        self.assertEqual(verificar([p | {'is_private': 'false'}], f)[0][1], 'distinto')
        self.assertEqual(verificar([p | {'stock': '0'}], f)[0][1], 'distinto')

    def test_foto_compartida_y_cuadrar(self):
        from nuevos import compartidas, cuadrar
        from PIL import Image
        self.assertEqual(compartidas({'LIS056': ['https://a/t.jpg'], 'LIS057': ['https://a/t.jpg'], 'LIS001': ['https://a/x.jpg']}), {'LIS056', 'LIS057'})
        self.assertEqual(cuadrar(Image.new('RGBA', (300, 600), 'red'), (0, 0, 100, 100)).size, (1000, 1000))
