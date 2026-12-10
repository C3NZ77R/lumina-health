#!/usr/bin/env python3
"""c.py bajar lista.tsv (cod url_img pagina titulo) -> stg + hojas
   c.py ok K[:d:problema] ...  -> copia original a ../img y anota en ../resultado_B.json (d = dudosa)"""
import sys, json, io, time, shutil, subprocess, urllib.parse
from pathlib import Path
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent.parent
STG = BASE/'scripts_B'/'stg'; STG.mkdir(exist_ok=True)
RES, META = BASE/'resultado_B.json', STG/'meta.json'
load = lambda p: json.loads(p.read_text()) if p.exists() else {}
ult = {}
def get(u):
    h = urllib.parse.urlsplit(u).netloc
    if h.removeprefix('www.') in ('botanitas.com','healthy-america.com.co','duckduckgo.com'): return b''  # dieron 429/403
    time.sleep(max(0, 0.9 - (time.time() - ult.get(h, 0)))); ult[h] = time.time()
    u = urllib.parse.quote(u, safe=':/?&=%+,;@!~*()-._#')
    return subprocess.run(['curl','-sL','--proto','=http,https','--max-filesize','20000000','--connect-timeout','8','-m',('60' if 'web.archive' in u else '15'),'-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36',u],capture_output=True).stdout
def bajar(items):
    meta = load(META); nuevos = []
    vistos = {(k.split('_')[0], v['url']) for k, v in meta.items()}
    for cod, img, pag, tit in items:
        if (cod, img) in vistos: continue
        vistos.add((cod, img)); i = 1
        while f'{cod}_{i}' in meta: i += 1
        k = f'{cod}_{i}'
        try:
            raw = get(img); im = Image.open(io.BytesIO(raw)); im.load()
            if max(im.size) < 100: continue
        except Exception: continue
        ext = {'JPEG':'jpg','PNG':'png','WEBP':'webp','GIF':'gif','AVIF':'avif','MPO':'jpg'}.get(im.format, 'jpg')
        (STG/f'{k}.{ext}').write_bytes(raw)
        meta[k] = {'url': img, 'pagina': pag, 'titulo': tit, 'f': f'{k}.{ext}'}; nuevos.append(k)
        META.write_text(json.dumps(meta, ensure_ascii=False))
    hoja(nuevos)
def hoja(ks, nombre=None):
    meta = load(META)
    for s in range(0, len(ks), 20):
        h = Image.new('RGB', (1600, 1650), '#888'); d = ImageDraw.Draw(h)
        for j, k in enumerate(ks[s:s+20]):
            x, y = (j % 4)*400, (j//4)*330
            im = Image.open(STG/meta[k]['f']); tam = im.size; im = im.convert('RGBA'); im.thumbnail((396,296)); h.paste(im, (x+2, y+2), im)
            d.rectangle([x, y+300, x+398, y+328], fill='white'); d.text((x+3, y+301), f'{k} {tam[0]}x{tam[1]}', fill='black'); d.text((x+3, y+314), meta[k]['titulo'][:64], fill='black')
        h.crop((0,0,1600,330*((len(ks[s:s+20])+3)//4))).save(STG/f'hoja_{nombre or int(time.time())}_{s//20}.jpg', quality=85); print(STG/f'hoja_{nombre or int(time.time())}_{s//20}.jpg')
def ok(args):
    meta, res = load(META), load(RES)
    for a in args:
        k, d, prob = (a.split(':', 2) + ['', ''])[:3]
        cod = k.split('_')[0]; m = meta[k]; dst = BASE/'img'/m['f']
        shutil.copy(STG/m['f'], dst)
        res[cod] = {'archivo': str(dst), 'url': m['url'], 'pagina': m['pagina'], 'titulo': m['titulo'], 'estado': 'dudosa' if d == 'd' else 'buena', 'problema': prob}
    RES.write_text(json.dumps(res, ensure_ascii=False, indent=1)); print('total', len(res))
if __name__ == '__main__':
    if sys.argv[1] == 'bajar': bajar([l.rstrip('\n').split('\t') for l in open(sys.argv[2]) if l.strip()])
    else: ok(sys.argv[2:])
