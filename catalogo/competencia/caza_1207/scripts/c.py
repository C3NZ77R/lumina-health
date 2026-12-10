#!/usr/bin/env python3
"""c.py bajar lista.tsv (cod\turl_img\tpagina\ttitulo) -> datos/stg (original) + hojas de contacto
   c.py ok CLAVE[=d:problema | =b:problema] ... -> img/ y resultado_A.json (b=buena por defecto, d=dudosa)"""
import sys, json, io, time, shutil, subprocess, urllib.parse
from pathlib import Path
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent.parent
STG = BASE/'datos'/'stg'; STG.mkdir(parents=True, exist_ok=True)
RES, META = BASE/'resultado_A.json', STG/'meta.json'
load = lambda p: json.loads(p.read_text()) if p.exists() else {}
ult = {}
def get(u):
    h = urllib.parse.urlsplit(u).netloc
    time.sleep(max(0, 0.9 - (time.time() - ult.get(h, 0)))); ult[h] = time.time()
    u = urllib.parse.quote(u, safe=':/?&=%+,;@!~*()-._#')
    return subprocess.run(['curl','-sL','--max-filesize','25000000','-m','20','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36',u],capture_output=True).stdout
def bajar(f):
    meta = load(META); nuevos = []
    for l in open(f):
        if not l.strip(): continue
        cod, img, pag, tit = l.rstrip('\n').split('\t')[:4]
        i = 1
        while f'{cod}_{i}' in meta: i += 1
        k = f'{cod}_{i}'
        try:
            b = get(img); im = Image.open(io.BytesIO(b)); im.load()
            if max(im.size) < 100: print(k, 'minima', im.size); continue
        except Exception as e:
            print(k, 'fallo', img, type(e).__name__, flush=True); continue
        ext = {'JPEG':'jpg'}.get(im.format, im.format.lower())
        (STG/f'{k}.{ext}').write_bytes(b)
        meta[k] = {'url': img, 'pagina': pag, 'titulo': tit, 'ext': ext, 'px': list(im.size)}; nuevos.append(k)
        META.write_text(json.dumps(meta, ensure_ascii=False))
    hoja(nuevos, meta)
def hoja(ks, meta):
    for s in range(0, len(ks), 12):
        h = Image.new('RGB', (1600, 430*((len(ks[s:s+12])+3)//4)), '#888'); d = ImageDraw.Draw(h)
        for j, k in enumerate(ks[s:s+12]):
            x, y = (j % 4)*400, (j//4)*430
            im = Image.open(STG/f"{k}.{meta[k]['ext']}").convert('RGB'); im.thumbnail((396,396)); h.paste(im, (x+2, y+2))
            d.rectangle([x, y+398, x+398, y+428], fill='white'); d.text((x+3, y+401), f"{k} {meta[k]['px']}", fill='black'); d.text((x+3, y+414), meta[k]['titulo'][:62], fill='black')
        p = STG/f'hoja_{int(time.time()*10)}.jpg'; h.save(p, quality=85); print(p)
def ok(args):
    meta = load(META)
    for a in args:
        k, _, extra = a.partition('=')
        est, _, prob = extra.partition(':')
        cod = k.split('_')[0]; m = meta[k]; dst = BASE/'img'/f"{k}.{m['ext']}"
        res = load(RES)
        shutil.copy(STG/f"{k}.{m['ext']}", dst)
        res[cod] = {'archivo': str(dst), 'url': m['url'], 'pagina': m['pagina'], 'titulo': m['titulo'],
                    'estado': 'dudosa' if est == 'd' else 'buena', 'problema': prob}
        RES.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    r = load(RES); print('total', len(r), 'buenas', sum(v['estado']=='buena' for v in r.values()))
{'bajar': lambda a: bajar(a[0]), 'ok': ok, 'hoja': lambda a: hoja([k for k in load(META) if k.split('_')[0] in a], load(META))}[sys.argv[1]](sys.argv[2:])
