## scripts/catalogos.py (vs antes_T6)
--- catalogo/respaldos/catalogos.py.antes_T6	2026-11-28 19:44:58.442072360 -0500
+++ scripts/catalogos.py	2026-11-28 19:45:09.386865508 -0500
@@ -1,11 +1,11 @@
 #!/usr/bin/env python3
 """Baja en bloque los catálogos de marcas y droguerías y propone candidatos por código de bodega.
-  python3 scripts/catalogos.py bajar [lista.json]  -> catalogo/fuentes/catalogos.json (suma a lo ya bajado; con lista, solo esas tiendas)
+  python3 scripts/catalogos.py bajar [lista.json] [--prefijos LIS,HRB]  -> catalogo/fuentes/catalogos.json (suma a lo ya bajado; con lista, solo esas tiendas)
   python3 scripts/catalogos.py cruzar [tamaño] [min_fotos]  -> catalogo/lotes/lote_NN.json (sin ficha o incompletas; salta lo ya evaluado)
 """
 import csv, html, json, re, sys, time, urllib.parse, urllib.request
 from concurrent.futures import ThreadPoolExecutor
 from pathlib import Path
 from invima import norm, puntaje, leer, FORMATOS, FUENTES, MAESTRO, RAIZ
 
 SALIDA = FUENTES / 'catalogos.json'
@@ -164,26 +164,27 @@
                     out.append(rec(lab, x['productName'], x.get('link', base), [i['imageUrl'] for i in x['items'][0].get('images', [])], x.get('description')))
             if len(d) < 50: break
         return out
     except Exception as e:  # una tienda caída no tumba las demás; se informa
         print(f'  {tipo} {lab} {base}: {type(e).__name__} {str(e)[:70]}', file=sys.stderr)
         return []
 
 
-def bajar(lista=None):
-    fuentes = [('shopify', l, b) for l, b in SHOPIFY.items()] + [('woo', l, b) for l, b in WOO.items()]
-    fuentes += [('vtex', l, b) for l in MARCAS for b in VTEX]
+def bajar(lista=None, prefijos=None):
+    labs = [l for l in MARCAS if prefijos is None or l in prefijos]  # con prefijos solo VTEX y Falabella de esas marcas
+    fuentes = [] if prefijos is not None else [('shopify', l, b) for l, b in SHOPIFY.items()] + [('woo', l, b) for l, b in WOO.items()]
+    fuentes += [('vtex', l, b) for l in labs for b in VTEX]
     if lista: fuentes = []
     origen = Path(lista) if lista else TIENDAS
-    for t in json.loads(origen.read_text(encoding='utf-8')) if origen.exists() else []:
+    for t in json.loads(origen.read_text(encoding='utf-8')) if origen.exists() and (prefijos is None or lista) else []:
         base = t['url_base'].rstrip('/')
         if t['tipo'] == 'html': fuentes.append(('html', (t['listas'], t['patron']), base))
         else: fuentes += [('vtex', l, base) for l in MARCAS] if t['tipo'] == 'vtex' else [(t['tipo'], t.get('marca'), base)]
-    if not lista: fuentes += [('falabella', l, 'https://www.falabella.com.co') for l in FALABELLA]
+    if not lista: fuentes += [('falabella', l, 'https://www.falabella.com.co') for l in FALABELLA if l in labs]
     with ThreadPoolExecutor(4) as ex:
         todo = [r for lote in ex.map(bajar_fuente, fuentes) for r in lote]
     previos = [r for f in sorted(FUENTES.glob('catalogos*.json')) for r in json.loads(f.read_text(encoding='utf-8'))]  # una tienda que hoy falla no borra lo ya bajado
     todo = list({(r['lab'], r['url'], r['titulo']): r | {'imagenes': [i for i in r['imagenes'] if not IA.search(i)]} for r in previos + todo}.values())
     FUENTES.mkdir(parents=True, exist_ok=True)
     SALIDA.write_text(json.dumps(todo, ensure_ascii=False), encoding='utf-8')
     for lab in MARCAS:
         l = [r for r in todo if r['lab'] == lab]
@@ -280,11 +281,15 @@
     for viejo in LOTES.glob('lote_*.json'): viejo.unlink()
     for n in range(0, len(items), tam):
         (LOTES / f'lote_{n // tam + 1:02d}.json').write_text(json.dumps(items[n:n + tam], ensure_ascii=False, indent=1), encoding='utf-8')
     from collections import Counter
     print(f'{len(items)} códigos con candidatos en {len(list(LOTES.glob("lote_*.json")))} lotes ·', dict(Counter(i['codigo'][:3] for i in items)))
 
 
 if __name__ == '__main__':
-    if sys.argv[1:2] == ['bajar']: bajar(*sys.argv[2:3])
+    if sys.argv[1:2] == ['bajar']:
+        a = sys.argv[2:]
+        pre = {x for v in a[a.index('--prefijos') + 1:a.index('--prefijos') + 2] for x in v.split(',')} if '--prefijos' in a else None
+        if pre is not None: a = a[:a.index('--prefijos')] + a[a.index('--prefijos') + 2:]
+        bajar(a[0] if a else None, pre)
     elif sys.argv[1:2] == ['cruzar']: cruzar(*map(int, sys.argv[2:3]))
     else: sys.exit(__doc__)
## NUEVO tests/test_catalogos.py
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
