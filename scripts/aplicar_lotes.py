#!/usr/bin/env python3
"""Convierte catalogo/lotes/revisado_NN.json en fichas: descarga y filtra imágenes y confirma registros.
Uso: python3 scripts/aplicar_lotes.py     (no pisa una ficha que ya estaba lista o retenida)"""
import io, json, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from invima import leer, escribir, COLS, LABS, MAESTRO, RAIZ, FUENTES, API, GRUPO_TIPO
from excel_dropi import LEY_SD

LOTES, FICHAS, IMAGENES = RAIZ / 'catalogo' / 'lotes', RAIZ / 'catalogo' / 'fichas', RAIZ / 'catalogo' / 'imagenes'
LEY_MEDICAMENTO = 'Es un medicamento. No exceder su consumo. Leer indicaciones y contraindicaciones. Si los síntomas persisten, consultar al médico.'


def huella(im):
    """dHash de 256 bits: la misma foto reescalada o recomprimida queda a pocos bits."""
    p = list(im.convert('L').resize((17, 16)).tobytes())
    return sum(1 << i for i, (y, x) in enumerate((y, x) for y in range(16) for x in range(16)) if p[y * 17 + x] > p[y * 17 + x + 1])


def bajar(url):
    u = urllib.parse.quote(url, safe=':/?&=%#,')
    for espera in (0, 3, 10):  # las tiendas cortan las ráfagas
        time.sleep(espera)
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40) as r:
                datos = r.read()
            im = Image.open(io.BytesIO(datos)); im.load()
            return url, datos, im
        except Exception:
            pass
    return url, None, None


def imagenes(codigo, urls, pagina):
    """Hasta 6 imágenes distintas con lado menor >= 600 px, guardadas en disco."""
    ok, vistas = [], []
    for url, datos, im in map(bajar, urls[:16]):
        if im is None or min(im.size) < 600 or im.format not in ('JPEG', 'PNG', 'WEBP', 'GIF'): continue
        h = huella(im)
        if any(bin(h ^ v).count('1') <= 10 for v in vistas): continue
        vistas.append(h)
        d = IMAGENES / codigo; d.mkdir(parents=True, exist_ok=True)
        archivo = f'{len(ok) + 1}.{ {"JPEG": "jpg"}.get(im.format, im.format.lower()) }'
        (d / archivo).write_bytes(datos)
        ok.append({'archivo': archivo, 'url': url, 'pagina': pagina[url]})
        if len(ok) == 6: break
    return ok


def registro_probado(codigo, registro, oficial):
    """La ficha oficial si el registro está vigente y es del laboratorio del código; si no, None."""
    r = oficial.get(registro or '')
    if not r or not r['estado_invima'].lower().startswith(('vigente', 'en tr')): return None
    return r if any(re.search(r'(^|\W)' + re.escape(t), r['titular'].upper()) for t in LABS[codigo[:3]][1]) else None


def descripcion(cuerpo, registro, tipo):
    lineas = [l for l in cuerpo.strip().split('\n') if not re.search(r'(?i)invima|registro sanitario|notificaci[oó]n sanitaria|no es un medicamento', l)]
    d = '\n'.join(lineas).strip()
    if registro:
        d += f"\n\n{'Notificación' if registro.startswith('NS') else 'Registro'} sanitario INVIMA: {registro}"
    if registro.startswith(('INVIMA', 'PFM', 'PFT')) or (not registro and tipo in ('medicamento', 'fitoterapeutico')):
        d += '\n\n' + LEY_MEDICAMENTO
    elif registro.startswith('SD') or (not registro and tipo == 'suplemento'):
        d += '\n\n' + LEY_SD
    return d


assert 'INVIMA' not in descripcion('Polvo.\nRegistro sanitario INVIMA: X', '', 'desconocido')
assert descripcion('Polvo.', 'SD2021-0000001', 'suplemento').endswith(LEY_SD)
assert registro_probado('HTY001', 'SD1', {'SD1': {'estado_invima': 'Vencido', 'titular': 'HEALTHY AMERICA'}}) is None
assert registro_probado('HTY001', 'SD1', {'SD1': {'estado_invima': 'Vigente', 'titular': 'OTRO LAB'}}) is None


def main():
    cat = {(r['url'], r['titulo']): r for r in json.loads((FUENTES / 'catalogos.json').read_text(encoding='utf-8'))}
    oficial = {}
    for ruta in sorted(FUENTES.glob('invima_rs_nso_*.csv')):
        for r in leer(ruta): oficial[r['registro']] = r
    maestro = leer(MAESTRO); inv = {f['codigo']: f for f in maestro}
    trabajos = []
    for rev in sorted(LOTES.glob('revisado_*.json')):
        lote = {i['codigo']: i for i in json.loads((LOTES / rev.name.replace('revisado', 'lote')).read_text(encoding='utf-8'))}
        trabajos += [(x, lote[x['codigo']]) for x in json.loads(rev.read_text(encoding='utf-8'))
                     if x.get('incluir') and x.get('aprobado') and x.get('codigo') in lote]

    def una(t):
        x, l = t; c = x['codigo']
        previa = FICHAS / f'{c}.json'
        if previa.exists() and json.loads(previa.read_text(encoding='utf-8') or '{}').get('estado') != 'sin_imagenes': return None
        antes = json.loads(previa.read_text(encoding='utf-8')).get('imagenes', []) if previa.exists() else []
        fuera = set(x.get('imagenes_excluir') or [])
        pagina = {i['url']: i.get('pagina', i['url']) for i in antes  # fotos de la ficha incompleta que el revisor no excluyó
                  if i.get('archivo') not in fuera and i['url'].rsplit('/', 1)[-1][:80] not in fuera}
        urls = list(pagina)
        for i in x.get('candidatos', []):
            k = l['candidatos'][i]
            for u in cat[(k['url'], k['titulo'])]['imagenes']:
                if u.rsplit('/', 1)[-1][:80] not in fuera and u not in pagina:
                    urls.append(u); pagina[u] = k['url']
        return x, l, imagenes(c, urls, pagina)

    nuevas, registros = {}, 0
    notas = {r: (RAIZ / 'catalogo' / r) for r in ('privados.txt', 'nombres_dropi.txt')}
    tiene = {r: {l.split('\t')[0] for l in p.read_text(encoding='utf-8').splitlines()} if p.exists() else set() for r, p in notas.items()}

    def anotar(archivo, codigo, valor):
        if valor and codigo not in tiene[archivo]:
            with open(notas[archivo], 'a', encoding='utf-8') as fh:
                fh.write(f'{codigo}\t{" ".join(str(valor).split())}\n')
            tiene[archivo].add(codigo)
    with ThreadPoolExecutor(6) as ex:
        for res in ex.map(una, trabajos):
            if res is None: continue
            x, l, imgs = res; c = x['codigo']; f = inv[c]
            r = registro_probado(c, x.get('registro'), oficial)
            if f['estado'] == 'sin_verificar' and r and not (x.get('retener_privado') or x.get('ficha_corta')):  # registro con reparos no sube a «con»
                f.update(registro=r['registro'], estado='con', vence=r['vence'] if '1901' < r['vence'] < '2999' else '', titular=r['titular'],
                         fuente=f"{API}?expediente={r['expediente']}", nivel_prueba='marca', tipo=GRUPO_TIPO.get(r['grupo'], 'desconocido'),
                         nota='registro publicado en la ficha de la tienda y cruzado con datos.gov.co (workflow 27/11)')
                registros += 1
            reg = f['registro'] if f['estado'] == 'con' else ''
            estado = 'venta_bajo_formula' if x.get('venta_formula') else 'ficha_lista' if len(imgs) >= 3 else 'sin_imagenes'
            ficha = {'codigo': c, 'nombre': x['nombre'], 'presentacion': x.get('presentacion', ''), 'tipo': x.get('tipo', 'desconocido'),
                     'registro': reg, 'descripcion': descripcion(x['descripcion'], reg, x.get('tipo')), 'ficha_corta': bool(x.get('ficha_corta')),
                     'fuentes_descripcion': list(dict.fromkeys(l['candidatos'][i]['url'] for i in x['candidatos'])), 'imagenes': imgs,
                     **{k: x.get(k) for k in ('peso_kg', 'largo_cm', 'ancho_cm', 'alto_cm')}, 'estado': estado, 'nota': 'desde catálogo (workflow)'}
            (FICHAS / f'{c}.json').write_text(json.dumps(ficha, ensure_ascii=False, indent=2), encoding='utf-8')
            nuevas[estado] = nuevas.get(estado, 0) + 1
            anotar('privados.txt', c, x.get('retener_privado') or (x.get('ficha_corta') and 'ficha corta: sin composición confirmada'))
            corto = ' '.join(str(x.get('nombre_corto') or '').split())
            anotar('nombres_dropi.txt', c, corto if 0 < len(corto) <= 39 else None)
    escribir(MAESTRO, maestro, COLS)
    print(f'{len(trabajos)} aprobadas por el revisor · fichas escritas: {nuevas} · registros INVIMA nuevos: {registros}')


if __name__ == '__main__':
    main()
