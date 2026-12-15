import csv, sys, unittest
sys.path.insert(0, 'scripts')
import vitrina


def titulo(codigo, nombre):
    marca, alias = vitrina.marca_de(codigo, '', nombre)
    return vitrina.vitrina(nombre, marca, alias, de_lista=True)


class Titulos(unittest.TestCase):
    def test_nombres_de_la_lista(self):
        casos = [('HTY079', 'SAW PALMETTO 320MG X60 SOF H.A', 'Saw Palmetto 320 mg Healthy America 60 softgels'),
                 ('3QS040', 'COLAGENO LIQUIDO JRBE *1000ml 3Q', 'Colágeno líquido jarabe 3Q 1000 ml'),
                 ('FRE037', 'COLICORT blister x12Cap 500mg', 'Colicort 500 mg Natural Freshly blíster de 12 cápsulas'),
                 ('LIS079', 'ACOND KERAT-COLG-SAB X 425ML', 'Acondicionador Keratina, Colágeno y Sábila Lissia 425 ml'),
                 ('NTF012', 'CLORURO DE MAGENESIO X90CAP NF', 'Cloruro de Magnesio Naturfar 90 cápsulas'),
                 ('FRE035', 'COLAGENO FRESLY POLVO X500 GR', 'Colágeno polvo Natural Freshly 500 g'),
                 ('LED004', 'ARAWAK ANTIEDAD X12 SACHET', 'Arawak Antiedad 12 sachets'),
                 ('EDV008', 'VITA FRANCESA X 10AMP', 'Vita Francesa Edervit 10 ampollas'),
                 ('FUN005', 'ANTAX PROMOCION 360+170ML', 'Antax Promoción Funat 360 ml + 170 ml')]
        for codigo, nombre, esperado in casos:
            t, _, dudas = titulo(codigo, nombre)
            self.assertEqual(t, esperado); self.assertEqual(dudas, [])

    def test_lo_dudoso_no_se_inventa(self):
        t, _, dudas = titulo('3QS020', 'COL *500ML')
        self.assertEqual(t, 'Col 3Q 500 ml'); self.assertIn('col', dudas[0])
        t, _, dudas = titulo('HTY120', 'GOT K 400MG X60 CAP')
        self.assertTrue(t.startswith('Got K 400 mg')); self.assertTrue(dudas)
        t, _, dudas = titulo('LIS084', 'ACONDIC SABILA LISSIA X 425')
        self.assertEqual(t, 'Acondicionador Sábila Lissia x 425'); self.assertIn('sin unidad', dudas[0])

    def test_nombre_de_ficha(self):
        t, pres, _ = vitrina.vitrina('Omega 3 1200 mg Healthy America x 100 Softgels', 'Healthy America', vitrina.MARCAS['HTY'][1])
        self.assertEqual(t, 'Omega 3 1200 mg Healthy America 100 softgels'); self.assertEqual(pres, '100 softgels')
        t, _, _ = vitrina.vitrina('Melena de León con Magnesio Botanitas x 30 Sobres de 5 g', 'Botanitas', vitrina.MARCAS['BOT'][1])
        self.assertEqual(t, 'Melena de León con Magnesio Botanitas 30 sobres de 5 g')


class Propuesta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = vitrina.generar()
        with open(vitrina.FUENTE, encoding='utf-8', newline='') as f:
            cls.fuente = list(csv.DictReader(f))

    def test_filas_y_handles(self):
        self.assertEqual(len(self.p), 1355)
        handles = [x['Handle'] for x in self.p]
        self.assertEqual(len(set(handles)), 1355)
        self.assertEqual(handles, [x['Handle'] for x in self.fuente])
        self.assertTrue(all(x['titulo_nuevo'].strip() for x in self.p))

    def test_body_solo_en_construccion_y_limpio(self):
        en_obra = {x['Handle'] for x in self.fuente if 'construcci' in x['Body (HTML)']}
        self.assertEqual(len(en_obra), 610)
        self.assertEqual({x['Handle'] for x in self.p if x['body_nuevo']}, en_obra)
        for x in self.p:
            b = x['body_nuevo'].lower()
            for mala in ('construcción', 'construccion', 'pendiente', 'bodega', 'referencia'):
                self.assertNotIn(mala, b, x['Handle'])
            if b: self.assertTrue(b.endswith(vitrina.CIERRE.lower() + '</p>'))


if __name__ == '__main__':
    unittest.main()
