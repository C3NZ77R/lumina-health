## scripts/precios.py
--- catalogo/respaldos/precios.py.antes_nuevos_20261128-1936	2026-11-28 12:32:25.714369491 -0500
+++ scripts/precios.py	2026-11-28 19:42:20.362584496 -0500
@@ -6,17 +6,19 @@
 PISO = 3000      # ganancia mínima en pesos
 CUT = 0.03       # bajar vs. proveedor Dropi más barato
 MARGEN = 0.20    # margen sin competencia
 FLETE = 15000    # flete + margen del dropshipper
 EMBALAJE = 1700  # papel burbuja + vinipel por pedido (dueño, 28/11): se suma al precio y al sugerido
 LABS = {'HTY': ('Healthy America', 1.45), 'SIS': ('Natural System', 1.55), 'JQN': ('Jaquin', 1.5),
         'NMD': ('Natural Medy', 1.9), 'BOT': ('Botanitas', 1.45), 'NLB': ('NT Labs', 1.7),
         'FUN': ('Funat', 1.45), 'MRL': ('Mineralin', 1.8), 'BIO': ('Biopronat', 1.45),
-        '3QS': ('3Q', 1.45), 'FRE': ('Natural Freshly', 1.5), 'FIT': ('Fitocol', 1.6), 'NTF': ('Naturfar', 1.55)}
+        '3QS': ('3Q', 1.45), 'FRE': ('Natural Freshly', 1.5), 'FIT': ('Fitocol', 1.6), 'NTF': ('Naturfar', 1.55),
+        'LIS': ('Lissia', 1.5), 'HRB': ('Herbeas', 1.5), 'LED': ('Ledmar', 1.5), 'EDV': ('Edervit', 1.5),
+        'PRO': ('Proteínas (varias marcas)', 1.5)}
 CAMPOS = ['codigo', 'nombre', 'laboratorio', 'presentacion', 'precio_bodega', 'nuestro_precio', 'ganancia',
           'precio_sugerido', 'regla_precio', 'descripcion', 'fuentes_descripcion', 'n_imagenes',
           'estado_invima', 'estado', 'id_dropi', 'nota']
 CALC = ['precio_bodega', 'nuestro_precio', 'ganancia', 'precio_sugerido', 'regla_precio']
 
 up = lambda v, m: math.ceil(round(v) / m) * m
 c900 = lambda v: math.ceil((round(v) + 100) / 1000) * 1000 - 100
 
## scripts/invima.py
--- catalogo/respaldos/invima.py.antes_nuevos_20261128-1936	2026-11-26 19:55:59.067375974 -0500
+++ scripts/invima.py	2026-11-28 19:42:25.639490063 -0500
@@ -1,12 +1,13 @@
 #!/usr/bin/env python3
 """Tabla INVIMA: arma, valida, cruza y exporta catalogo/invima.csv.
 
   init                 crea el maestro (una fila por código de productos_bodega.csv)
+  agregar              añade al maestro los códigos de productos_bodega.csv que faltan
   check                valida el maestro; sale con error si rompe una regla
   descargar            baja de datos.gov.co los registros de los titulares conocidos
   cruzar <archivo>     propone coincidencias en catalogo/propuestas.csv (no toca el maestro)
   aplicar              pasa al maestro las propuestas con aceptar=si
   export               escribe salida/con_invima.csv, sin_invima.csv, pendientes_bodega.csv, invima.html
   test                 autoprueba de las reglas de check
 """
 import csv, datetime, difflib, html, json, re, sys, unicodedata, urllib.parse, urllib.request
@@ -36,16 +37,17 @@
     "NLB": ("NT Labs", ["NT LABS"]),
     "FUN": ("Funat", ["LABORATORIOS FUNAT"]),
     "MRL": ("Mineralin", ["MINERALIN"]),
     "BIO": ("Biopronat", ["BIOPRONAT"]),
     "3QS": ("3Q", ["3Q S.A.S", "3Q SAS"]),
     "FRE": ("Natural Freshly", ["FRESHLY"]),
     "FIT": ("Fitocol", ["FITOCOL"]),
     "NTF": ("Naturfar", ["NATURFAR"]),
+    "LIS": ("Lissia", []), "HRB": ("Herbeas", []), "LED": ("Ledmar", []), "EDV": ("Edervit", []), "PRO": ("Proteínas", []),  # trozos: titulares.json
 }
 
 FORMATOS = [re.compile(p) for p in (
     r"SD\d{4}-\d{5,7}(-R\d)?",               # suplemento dietario
     r"(RSA|PSA|NSA)-\d{4,7}-\d{4}",          # alimentos (registro, permiso, notificación)
     r"(RSi?A|PSA|NSA)[A-Z]?\d{2,3}[A-Z]\d+", # alimentos, formato antiguo (RSAD16I43210)
     r"NSO[A-Z]\d{4,6}-\d{2}CO[A-Z]?",        # cosméticos y aseo
     r"NSC\d{4}CO\d{3,6}",                    # cosméticos, serie previa
@@ -108,28 +110,39 @@
     for lab in dict.fromkeys(f["laboratorio"] for f in filas):
         n = Counter(f["estado"] for f in filas if f["laboratorio"] == lab)
         print(f"  {lab:<16} {n['con']:>4} con · {n['sin']:>4} sin · {n['sin_verificar']:>4} sin_verificar")
 
 
 def cmd_init():
     if MAESTRO.exists():
         sys.exit(f"{MAESTRO} ya existe; no lo sobrescribo (bórralo a mano si de verdad quieres empezar de cero)")
-    filas = []
-    for p in leer(BODEGA):
-        c = p["codigo"]
-        f = dict.fromkeys(COLS, "")
-        f.update(codigo=c, descripcion=p["descripcion"], laboratorio=LABS[c[:3]][0], tipo="desconocido", estado="sin_verificar")
-        if c in FIJOS:
-            f.update(estado="sin", nota=FIJOS[c])
-        filas.append(f)
+    filas = [fila_nueva(p) for p in leer(BODEGA)]
     escribir(MAESTRO, filas, COLS)
     print(resumen(filas))
 
 
+def fila_nueva(p):
+    c = p["codigo"]
+    f = dict.fromkeys(COLS, "")
+    f.update(codigo=c, descripcion=p["descripcion"], laboratorio=LABS[c[:3]][0], tipo="desconocido", estado="sin_verificar")
+    if c in FIJOS:
+        f.update(estado="sin", nota=FIJOS[c])
+    return f
+
+
+def cmd_agregar():
+    """Añade al maestro los códigos de productos_bodega.csv que le faltan; no toca las filas existentes."""
+    filas = leer(MAESTRO)
+    hay = {f["codigo"] for f in filas}
+    nuevas = [fila_nueva(p) for p in leer(BODEGA) if p["codigo"] not in hay]
+    escribir(MAESTRO, filas + nuevas, COLS)
+    print(f"{len(nuevas)} códigos agregados · " + resumen(filas + nuevas))
+
+
 def cmd_check():
     filas = leer(MAESTRO)
     e = errores(filas, {p["codigo"] for p in leer(BODEGA)})
     for x in e: print("ERROR", x)
     print(resumen(filas), "·", "OK" if not e else f"{len(e)} errores")
     por_laboratorio(filas)
     sys.exit(1 if e else 0)
 
@@ -386,12 +399,12 @@
         pagina = pagina.replace(k, html.escape(str(v)))
     pagina = pagina.replace("__DATOS__", json.dumps(filas, ensure_ascii=False).replace("</", "<\\/"))
     (SALIDA / "invima.html").write_text(pagina, encoding="utf-8")
     print(f"con_invima.csv {len(con)} · sin_invima.csv {len(resto)} (de ellas {len(pend)} sin verificar -> pendientes_bodega.csv) · invima.html")
 
 
 if __name__ == "__main__":
     cmds = {"init": cmd_init, "check": cmd_check, "test": cmd_test, "descargar": cmd_descargar,
-            "cruzar": cmd_cruzar, "aplicar": cmd_aplicar, "export": cmd_export}
+            "agregar": cmd_agregar, "cruzar": cmd_cruzar, "aplicar": cmd_aplicar, "export": cmd_export}
     if len(sys.argv) < 2 or sys.argv[1] not in cmds:
         sys.exit(__doc__)
     cmds[sys.argv[1]](*sys.argv[2:])
## scripts/catalogos.py
--- catalogo/respaldos/catalogos.py.antes_nuevos_20261128-1936	2026-11-27 19:50:20.668060759 -0500
+++ scripts/catalogos.py	2026-11-28 19:42:20.367483868 -0500
@@ -6,28 +6,31 @@
 import csv, html, json, re, sys, time, urllib.parse, urllib.request
 from concurrent.futures import ThreadPoolExecutor
 from pathlib import Path
 from invima import norm, puntaje, leer, FORMATOS, FUENTES, MAESTRO, RAIZ
 
 SALIDA = FUENTES / 'catalogos.json'
 TIENDAS = FUENTES / 'tiendas.json'     # [{"url_base", "tipo": "shopify|woo|vtex", "marca": prefijo si la tienda es de una sola}]
 FALABELLA = {'HTY': 'HEALTHY AMERICA', 'SIS': 'NATURAL SYSTEM', 'JQN': 'JAQUIN DE FRANCIA', 'NMD': 'NATURAL MEDY', 'BOT': 'BOTANITAS',
-             'NLB': 'NT LABS', 'FUN': 'FUNAT', 'MRL': 'MINERALIN', 'BIO': 'BIOPRONAT', '3QS': '3Q', 'FRE': 'NATURAL FRESHLY', 'FIT': 'FITOCOL', 'NTF': 'NATURFAR'}
+             'NLB': 'NT LABS', 'FUN': 'FUNAT', 'MRL': 'MINERALIN', 'BIO': 'BIOPRONAT', '3QS': '3Q', 'FRE': 'NATURAL FRESHLY', 'FIT': 'FITOCOL', 'NTF': 'NATURFAR',
+             'LIS': 'LISSIA', 'HRB': 'HERBEATS', 'LED': 'LEDMAR', 'EDV': 'EDERVIT', 'PRO': 'BI PRO'}
 AGENTE = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'
 LOTES = RAIZ / 'catalogo' / 'lotes'
 SHOPIFY = {'HTY': 'https://healthy-america.com.co', 'BOT': 'https://botanitas.com'}
 WOO = {'SIS': 'https://tienda.sistemanatural.com', 'NMD': 'https://naturalmedy.com', 'MRL': 'https://tu.mineralin.com.co'}
 VTEX = ['https://www.locatelcolombia.com', 'https://www.carulla.com', 'https://www.larebajavirtual.com', 'https://www.drogueriascafam.com.co']
 # prefijo -> (búsqueda en droguerías, formas aceptadas de la marca)
 MARCAS = {'HTY': ('healthy america', ['healthyamerica']), 'SIS': ('natural systems', ['naturalsystem', 'sistemanatural', 'millenium', 'milenium']),
           'JQN': ('jaquin', ['jaquin']), 'NMD': ('natural medy', ['naturalmedy']), 'BOT': ('botanitas', ['botanit']),
           'NLB': ('nt labs', ['ntlabs']), 'FUN': ('funat', ['funat']), 'MRL': ('mineralin', ['mineralin', 'mineralim']),
           'BIO': ('biopronat', ['biopronat']), '3QS': ('3q', ['3q']), 'FRE': ('freshly', ['freshly', 'fresly']),
-          'FIT': ('fitocol', ['fitocol']), 'NTF': ('naturfar', ['naturfar'])}
+          'FIT': ('fitocol', ['fitocol']), 'NTF': ('naturfar', ['naturfar']),
+          'LIS': ('lissia', ['lissia']), 'HRB': ('herbeats', ['herbeat', 'herbeas']), 'LED': ('ledmar', ['ledmar', 'arawak', 'sundark']),
+          'EDV': ('edervit', ['edervit']), 'PRO': ('bi pro', ['bipro', 'megaplex', 'nitrotech', '1up'])}
 
 
 def get(url, crudo=False):
     req = urllib.request.Request(url, headers={'User-Agent': AGENTE, 'Accept': 'text/html' if crudo else 'application/json', 'Accept-Language': 'es-CO'})
     for intento in (1, 2, 3):
         time.sleep(0.8)  # las ráfagas ya causaron un bloqueo a la conexión del usuario
         try:
             with urllib.request.urlopen(req, timeout=40) as r:
@@ -77,17 +80,17 @@
         yield from lote
         if len(lote) < tam: return
 
 
 def marcas_en(texto):
     """Prefijos de las marcas nombradas en el texto."""
     t = re.sub(r'[^a-z0-9 ]', '', texto.lower())
     junto = t.replace(' ', '')
-    return [l for l, (_, formas) in MARCAS.items() if any((re.search(r'\b3q\b', t) if f == '3q' else f in junto) for f in formas)]
+    return [l for l, (_, formas) in MARCAS.items() if any((re.search(rf'\b{f}\b', t) if len(f) < 4 else f in junto) for f in formas)]
 
 
 assert marcas_en('Ok Sure 3Q 1000 gr') == ['3QS'] and marcas_en('Jarabe NT Labs') == ['NLB'] and marcas_en('Omega 3 x3qt') == []
 
 
 def multimarca(tipo, base):
     """Una tienda que vende varias marcas: cada publicación se asigna a la marca que nombra."""
     if tipo == 'shopify':
## scripts/pendientes_foto.py
--- catalogo/respaldos/pendientes_foto.py.antes_nuevos_20261128-1936	2026-11-27 20:06:37.047045357 -0500
+++ scripts/pendientes_foto.py	2026-11-28 19:43:28.654487850 -0500
@@ -1,44 +1,51 @@
 #!/usr/bin/env python3
 """Tanda con TODOS los que faltan (pedido del usuario 27/11): privados, con imagen «FOTO PENDIENTE» y solo datos de la lista de bodega
 (o la ficha ya revisada si existe). No entran: sin precio, NLB040 (alerta INVIMA) ni los códigos «B» que no son de la bodega.
 Salida: salida/TANDA_11_*.xlsx. Uso: python3 scripts/pendientes_foto.py"""
 import csv, glob, html, json, os, re, shutil, zipfile, collections
 from catalogos import cantidades
+from marcas import marca as marca_de
 from excel_dropi import errores, fila, xlsx, nombres, COLS, NOMBRE_MAX
 
 FOTOS = [f'https://dummyimage.com/800x800/eeeeee/333333.png&text=FOTO+PENDIENTE{n}&.png' for n in ('', '+', '++')]
 MARCA = {'HTY': 'H.America', 'SIS': 'N.Systems', 'JQN': 'Jaquin', 'NMD': 'N.Medy', 'BOT': 'Botanitas', 'NLB': 'NT Labs', 'FUN': 'Funat',
-         'MRL': 'Mineralin', 'BIO': 'Biopronat', '3QS': '3Q', 'FRE': 'Freshly', 'FIT': 'Fitocol', 'NTF': 'Naturfar'}
-SIGLAS = r'(?i)\b(H\.?A|N\.?S|NF|MNR|FRESLY|FRRESLY|FRESHLY|BOTANITAS|BOTANIT|FUNAT|NATURFAR|BIOPRONAT|MINERALIM|MINERALIN|JAQUIN|FITOCOL|NT LABS|NT BLABS|SYSTEM|MEDY)\b'
+         'MRL': 'Mineralin', 'BIO': 'Biopronat', '3QS': '3Q', 'FRE': 'Freshly', 'FIT': 'Fitocol', 'NTF': 'Naturfar',
+         'LIS': 'Lissia', 'HRB': 'Herbeats', 'LED': 'Ledmar', 'EDV': 'Edervit', 'PRO': ''}  # PRO y LED: marcas.marca decide por nombre
+SIGLAS = r'(?i)\b(H\.?A|N\.?S|NF|MNR|FRESLY|FRRESLY|FRESHLY|BOTANITAS|BOTANIT|FUNAT|NATURFAR|BIOPRONAT|MINERALIM|MINERALIN|JAQUIN|FITOCOL|NT LABS|NT BLABS|SYSTEM|MEDY|N\.?H|LISSIA|LIS|HERBEATS|HERB|LEDMAR|EDERVIT)\b'
 
 
 def bonito(s):
     out = []
     for p in s.replace('*', ' x').split():
         m = re.fullmatch(r'(?i)(x?)(\d+(?:[.,]\d+)?)(mg|mcg|ml|gr|g|ui|iu|kg|oz)?', p)
         if m: out.append(('x' if m.group(1) else '') + m.group(2) + (m.group(3) or '').lower().replace('iu', 'UI').replace('ui', 'UI'))
         elif p.upper() in ('UI', 'IU'): out.append('UI')
         elif p.upper() in ('DE', 'CON', 'Y', 'X', 'ML', 'MG', 'GR', 'G', 'EN', 'LA'): out.append(p.lower())
         else: out.append(p.capitalize())
     return ' '.join(out)
 
 
 def nombre_corto(codigo, bodega):
     """Nombre de la bodega legible + marca, <= NOMBRE_MAX, sin perder cantidades."""
-    marca = MARCA[codigo[:3]]
+    marca = marca_de(codigo, bodega)
     limpio = ' '.join(re.sub(SIGLAS, ' ', bodega).split())
     palabras = bonito(limpio).split()
     q = cantidades(bodega)
-    while len(' '.join(palabras + [marca])) > NOMBRE_MAX:
+    extra = [marca] if marca else []
+    if marca and codigo[:3] in ('LIS', 'HRB', 'LED', 'EDV', 'PRO'):  # solo prefijos nuevos (los 38 de 3QS ya publicados no cambian); la marca ya dicha en el nombre no se repite al final; queda con la grafía de marcas.marca
+        pat = r'(?i)\b' + r'\s*'.join(map(re.escape, marca.replace(' ', ''))) + r'\b'
+        if re.search(pat, ' '.join(palabras)):
+            palabras = re.sub(pat, marca, ' '.join(palabras)).split(); extra = []
+    while len(' '.join(palabras + extra)) > NOMBRE_MAX:
         quitables = [i for i, p in enumerate(palabras) if not re.search(r'\d', p) and p.lower() not in ('ml', 'mg', 'g', 'gr') and i > 0]
         if not quitables: break
         palabras.pop(quitables[-1])
-    n = ' '.join(palabras + [marca])
+    n = ' '.join(palabras + extra)
     if len(n) > NOMBRE_MAX or not all(q[k] <= cantidades(n).get(k, set()) for k in q):
         n = bonito(limpio)[:NOMBRE_MAX - len(codigo) - 1].rstrip() + ' ' + codigo  # el código identifica lo que el recorte pierde
     return n[:NOMBRE_MAX]
 
 
 def medidas(bodega):
     q = cantidades(bodega)
     ml, g = max(q.get('ml', {0})), max(q.get('g', {0}))
## scripts/excel_dropi.py
--- catalogo/respaldos/excel_dropi.py.antes_nuevos_20261128-1936	2026-11-27 19:48:57.227928326 -0500
+++ scripts/excel_dropi.py	2026-11-28 19:42:20.370996949 -0500
@@ -53,17 +53,17 @@
     for k in ('peso_kg', 'largo_cm', 'ancho_cm', 'alto_cm'):
         if not f.get(k): e.append('falta ' + k); break
     return e
 
 
 ABREVIA = [(r'Millenium Natural Systems|Natural Systems', 'N.Systems'), (r'Healthy America', 'H.America'),
            (r'Natural Freshly', 'Freshly'), (r'Natural Medy', 'Medy'), (r'(?:Twist )?C[aá]psulas(?: Blandas)?|Twist Caps|Caps\b', 'Cap'),
            (r'Softgels', 'Sof'), (r'Tabletas', 'Tab'), (r'Soluci[oó]n Oral', 'Jarabe'), (r'Extracto |Caja |Frasco |Sobre ', '')]
-MARCA = r'(?:N\.Systems|H\.America|Freshly|Medy|Funat|Naturfar|Botanitas|Mineralin)'
+MARCA = r'(?:N\.Systems|H\.America|Freshly|Medy|Funat|Naturfar|Botanitas|Mineralin|Lissia|Herbeats|Ledmar|Arawak|Sundark|Edervit|Bi Pro|Mega Plex|Nitro Tech|1UP)'
 
 
 def corto(nombre):
     """Cabe en NOMBRE_MAX sin perder marca ni cantidad: se recortan las palabras del producto."""
     if len(nombre) <= NOMBRE_MAX: return nombre
     for patron, nuevo in ABREVIA: nombre = re.sub('(?i)' + patron, nuevo, nombre)
     if len(nombre) <= NOMBRE_MAX: return nombre
     m = re.search(rf'(?i)\s((?:{MARCA}\s+)?(?:x\s?)?[\d.]+\s?(?:ml|g|oz|Cap|Sof|Tab)\b.*|{MARCA}\s+x\s?[\d.]+.*)$', nombre)
## NUEVO scripts/nuevos.py
```python
#!/usr/bin/env python3
"""Integra los códigos de catalogo/listas_nuevas/nuevos.csv a productos_bodega.csv.
  python3 scripts/nuevos.py respaldar <archivo>   copia a catalogo/respaldos/<archivo>.<fecha-hora>
  python3 scripts/nuevos.py integrar              respalda y escribe productos_bodega.csv (bodega + nuevos)"""
import csv, datetime, shutil, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BODEGA = RAIZ / 'productos_bodega.csv'
NUEVOS = RAIZ / 'catalogo' / 'listas_nuevas' / 'nuevos.csv'
COLS = ['codigo', 'descripcion', 'unidad', 'precio_bodega']


def leer(ruta):
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def respaldar(ruta):
    ruta = Path(ruta)
    destino = RAIZ / 'catalogo' / 'respaldos' / f'{ruta.name}.{datetime.datetime.now():%Y%m%d-%H%M%S}'
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ruta, destino)
    return destino


def integrar(bodega, nuevos):
    hay = {r['codigo'] for r in bodega}
    out = [{k: r[k] for k in COLS} for r in bodega]
    for r in nuevos:
        if r['codigo'] in hay: sys.exit(f"{r['codigo']} ya está en la bodega; no lo duplico")
        hay.add(r['codigo'])
        out.append({k: r[k].replace(';', ',') if k == 'descripcion' else r[k] for k in COLS})
    return out


def cmd_integrar():
    out = integrar(leer(BODEGA), leer(NUEVOS))
    print('respaldo:', respaldar(BODEGA))
    with open(BODEGA, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS, delimiter=';', lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print(f'{len(out)} filas en {BODEGA.name}')


if __name__ == '__main__':
    cmds = {'respaldar': lambda a: print(respaldar(a)), 'integrar': cmd_integrar}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds: sys.exit(__doc__)
    cmds[sys.argv[1]](*sys.argv[2:])
```
## NUEVO scripts/marcas.py
```python
"""Marca visible de un producto. LED y PRO mezclan marcas: salen del nombre; los demás prefijos, de pendientes_foto.MARCA."""
import re

POR_NOMBRE = {
    'PRO': ([(r'BI PRO', 'Bi Pro'), (r'MEGA PLEX', 'Mega Plex'), (r'NITRO TECH', 'Nitro Tech'), (r'1UP', '1UP')], ''),
    'LED': ([(r'ARAWAK|^ARA ', 'Arawak'), (r'SUNDARK', 'Sundark')], 'Ledmar'),
}


def marca(codigo, nombre):
    from pendientes_foto import MARCA
    if codigo[:3] not in POR_NOMBRE: return MARCA[codigo[:3]]
    reglas, resto = POR_NOMBRE[codigo[:3]]
    return next((m for r, m in reglas if re.search(r, nombre.upper())), resto)
```
## NUEVO tests/test_marcas.py
```python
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
```
## NUEVO tests/test_nuevos.py
```python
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
```
## NUEVO tests/test_prefijos.py
```python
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
```
## Datos
292
PRO003;MEGA PLEX MASS X1,3 LB;UNI;0
PRO006;BURNER STACK X 360GR;UNI;105000
PRO018;MEGA PLEX CREATIN * 10 libras;Proteínas;desconocido;;sin_verificar;;;;;
PRO019;PROTEIN PANCAKE TRADICIONAL 1.65 LB;Proteínas;desconocido;;sin_verificar;;;;;
PRO020;BI PRO MASS VAINILLA *3 lb;Proteínas;desconocido;;sin_verificar;;;;;
