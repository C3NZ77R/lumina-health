import sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, 'scripts')
import catalogos


class Bajar(unittest.TestCase):
    def pedidas(self, **kw):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(catalogos, 'FUENTES', Path(d)), \
             mock.patch.object(catalogos, 'SALIDA', Path(d) / 'catalogos.json'), mock.patch.object(catalogos, 'TIENDAS', Path(d) / 'no.json'), \
             mock.patch.object(catalogos, 'bajar_fuente', return_value=[]) as bf:
            catalogos.bajar(**kw)
        return [c.args[0] for c in bf.call_args_list]

    def test_prefijos_solo_vtex_y_falabella_de_esas_marcas(self):
        p = self.pedidas(prefijos={'LIS'})
        self.assertTrue(p)
        self.assertEqual({f[0] for f in p}, {'vtex', 'falabella'})
        self.assertEqual({f[1] for f in p}, {'LIS'})
        self.assertEqual(len(p), len(catalogos.VTEX) + 1)

    def test_sin_prefijos_pide_todo(self):
        self.assertEqual({f[0] for f in self.pedidas()}, {'shopify', 'woo', 'vtex', 'falabella'})


if __name__ == '__main__':
    unittest.main()
