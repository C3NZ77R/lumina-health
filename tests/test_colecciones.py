import csv, sys, unittest
sys.path.insert(0, 'scripts')
import colecciones as C

FUENTE = C.leer_fuente()
FILAS = C.filas_clasificadas(FUENTE)
POR_HANDLE = {f['Handle']: f['colecciones'].split('|') for f in FILAS}
TAGS = {c['tag'] for c in C.COLECCIONES}


def tags(titulo, tipo='Vitaminas y suplementos', body=''):
    return [t for t, _ in C.clasificar(titulo, body, tipo)]


class Colecciones(unittest.TestCase):
    def test_filas_y_handles_iguales_a_la_fuente(self):
        self.assertEqual(len(FILAS), 1355)
        self.assertEqual([f['Handle'] for f in FILAS], [p['Handle'] for p in FUENTE])
        self.assertEqual(len(POR_HANDLE), 1355)

    def test_csv_escrito_coincide(self):
        with open(C.SALIDA / 'colecciones.csv', encoding='utf-8', newline='') as f:
            escritas = list(csv.DictReader(f))
        self.assertEqual(list(escritas[0]), ['Handle', 'Title', 'Type', 'colecciones', 'motivo'])
        self.assertEqual(escritas, FILAS)

    def test_entre_10_y_14_colecciones_y_tags_validos(self):
        self.assertTrue(10 <= len(C.COLECCIONES) <= 14)
        for f in FILAS:
            cs = [t for t in f['colecciones'].split('|') if t]
            self.assertLessEqual(len(cs), 3)
            self.assertTrue(set(cs) <= TAGS, f)
            self.assertEqual(len(cs), len([m for m in f['motivo'].split('|') if m]), f)

    def test_ninguna_coleccion_con_menos_de_12(self):
        for tag in TAGS:
            self.assertGreaterEqual(sum(tag in cs for cs in POR_HANDLE.values()), 12, tag)

    def test_menu_maximo_7(self):
        self.assertLessEqual(len(C.MENU), 7)
        self.assertEqual({t for _, ts in C.MENU for t in ts}, TAGS)

    def test_productos_concretos(self):
        esperado = {
            'creatina-monohidratada-micronizad-3000mg-2359288': 'nec-gym',
            'melatonina-10mg-b6-nat-systems-x100-sis036': 'nec-sueno',
            'crema-acido-hialuronico-lissia-x-410-ml-lis124': 'nec-piel',
            'colageno-pept-1500mg-h-america-x60-sg-hty109': 'nec-colageno',
            'gomitas-probioticos-funat-x45-fun053': 'nec-digestion',
            'te-matcha-freshly-lulo-200g-fre247': 'nec-infusiones',
            'vitaton-kids-x60-gomas-h-america-hty101': 'nec-ninos',
            'max-for-men-h-america-x-60-tab-hty052': 'nec-ellos',
            'bisgly-magnesio-polvo-300-g-jaquin-jqn101': 'nec-vitaminas',
            'chancapiedra-fitocol-x60-capsulas-fit021': 'nec-plantas',
            'aceite-de-romero-lissia-115-ml-lis114': 'nec-cabello',
            'jabon-aloe-vera-freshly-90-g-fre103': 'nec-higiene',
        }
        for handle, tag in esperado.items():
            self.assertIn(tag, POR_HANDLE[handle], handle)

    def test_falsos_positivos_corregidos(self):
        self.assertNotIn('nec-infusiones', tags('Veggie Proteina Vegana x1050g N.Systems'))  # «té» en proteína
        self.assertNotIn('nec-plantas', tags('Balsamo Ajo Biotina x425ml Lissia', 'Cuidado capilar'))  # ajo en champú
        self.assertEqual(tags('Bajo Peso Jarabe x360 ml', 'Jarabes y tónicos'), [])  # «ajo» dentro de «bajo»
        self.assertNotIn('nec-vitaminas', tags('Melatonina 3 mg Healthy America'))  # «mg» no es magnesio
        self.assertIn('nec-vitaminas', tags('Vit D3 2000 UI + Mg Mineralin 60 cáps'))
        self.assertEqual(tags('Vita Francesa Estuche x 4 Edervit'), [])  # «Vita» no es vitamina A
        self.assertNotIn('nec-digestion', tags('Esencia Bon Relax Freshly 25ml', 'Gotas y esencias'))  # «lax» en relax
        self.assertNotIn('nec-piel', tags('Bi Pro Classic Cookies Cream x 3 lb', 'Proteínas y nutrición deportiva'))
        self.assertNotIn('nec-piel', tags('Crema Peinar Ajo y Biotina 290 ml', 'Cuidado capilar'))
        self.assertNotIn('nec-colageno', tags('Shampoo Keratina Colágeno Sábila 425ml', 'Cuidado capilar'))
        self.assertNotIn('nec-ninos', tags('Colageno Bnp Jrb x360 ml Herbeats', 'Jarabes y tónicos'))  # «Jrb» no es Jr
        self.assertNotIn('nec-ellos', tags('Aceite Esencial Menta x10ml Botanitas', 'Cuidado personal'))  # «men» en menta

    def test_cosmetico_con_type_de_suplemento(self):
        # Sérum en twist caps: Type «Vitaminas y suplementos», pero la ficha dice que es de uso tópico.
        cs = POR_HANDLE[next(p['Handle'] for p in FUENTE if p['Title'] == 'Radiant Skin Vit C MNS x30 Caps')]
        self.assertEqual(cs, ['nec-piel'])

    def test_no_asigna_necesidad_por_ingrediente(self):
        self.assertEqual(tags('Biotina 900mcg Funat x60 Softgels'), ['nec-vitaminas'])
        self.assertEqual(tags('Valeriana Gotas Funat x 60 ml', 'Gotas y esencias'), ['nec-plantas'])
        body = '<p>Valeriana en gotas.</p><p>Advertencias: manténgase fuera del alcance de los niños.</p>'
        self.assertEqual(tags('Valeriana Gotas x30ml', 'Gotas y esencias', body), ['nec-plantas'])


if __name__ == '__main__':
    unittest.main()
