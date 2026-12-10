import csv, json, os, sys, unittest
sys.path.insert(0, 'scripts')
import precios, invima, catalogos, pendientes_foto, excel_dropi

PREFIJOS = {r['codigo'][:3] for r in csv.DictReader(open('productos_bodega.csv', encoding='utf-8'), delimiter=';')}
RUTA = 'catalogo/listas_nuevas/titulares.json'
TITULARES = json.load(open(RUTA, encoding='utf-8')) if os.path.exists(RUTA) else {}


class Prefijos(unittest.TestCase):
    def test_cada_prefijo_en_cada_tabla(self):
        for p in PREFIJOS | {'LIS', 'HRB', 'LED', 'EDV', 'PRO'}:
            for nombre, tabla in (('precios.LABS', precios.LABS), ('invima.LABS', invima.LABS), ('catalogos.MARCAS', catalogos.MARCAS),
                                  ('catalogos.FALABELLA', catalogos.FALABELLA), ('pendientes_foto.MARCA', pendientes_foto.MARCA)):
                self.assertIn(p, tabla, f'{p} falta en {nombre}')
            self.assertTrue(invima.LABS[p][1] or TITULARES.get(p, {}).get('nota'), f'{p} sin trozos de titular ni nota')

    def test_marca_en_expresion_de_excel(self):
        for p, ej in (('LIS', 'Lissia'), ('HRB', 'Herbeats'), ('LED', 'Arawak'), ('EDV', 'Edervit'), ('PRO', 'Mega Plex')):
            self.assertRegex(ej, '^' + excel_dropi.MARCA + '$', p)


if __name__ == '__main__':
    unittest.main()
