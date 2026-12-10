#!/usr/bin/env python3
"""bi.py consultas.txt (COD|consulta) -> Bing imagenes a datos/bing.jsonl; imprime titulos que contienen la 1a palabra clave"""
import sys, re, json, html, time, subprocess, urllib.parse
for l in open(sys.argv[1]):
    if '|' not in l: continue
    cod, q = l.strip().split('|', 1)
    u = 'https://www.bing.com/images/search?q=' + urllib.parse.quote(q) + '&form=HDRSC2&first=1&cc=co&setlang=es'
    r = subprocess.run(['curl','-sL','-m','20','-w','\n%{http_code}','-A','Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0','-H','Accept-Language: es-CO,es',u],capture_output=True,text=True,errors='replace').stdout
    body, _, st = r.rpartition('\n')
    if st in ('403','429') or 'captcha' in body[:5000].lower(): print('fuera', st); break
    res = []
    for m in re.finditer(r'class="iusc"[^>]*? m="([^"]+)"', body):
        d = json.loads(html.unescape(m.group(1)))
        res.append({'t': d.get('t',''), 'i': d.get('murl',''), 'u': d.get('purl',''), 'th': d.get('turl','')})
    keys = [w for w in re.findall(r'\w+', q.lower()) if len(w) > 3]
    sc = lambda x: sum(k in (x['t']+' '+x['u']+' '+x['i']).lower() for k in keys)
    res.sort(key=sc, reverse=True)
    res = res[:6]
    with open('datos/bing.jsonl','a') as f: f.write(json.dumps({'cod':cod,'q':q,'r':res})+'\n')
    print('##', cod, q, st)
    for n, x in enumerate(res):
        if sc(x) >= 2: print(f'  {n} [{sc(x)}] {x["t"][:70]} | {urllib.parse.urlsplit(x["u"]).netloc}')
    time.sleep(1.5)
