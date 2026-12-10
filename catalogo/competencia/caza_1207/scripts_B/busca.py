#!/usr/bin/env python3
"""busca.py consultas.tsv (cod<TAB>consulta) -> datos/res.jsonl: candidatos de DDG+Bing que mencionan la marca"""
import sys, json, re, time, unicodedata
sys.path.insert(0, __file__.rsplit('/',1)[0]); import img
from pathlib import Path
M = {'HRB':r'herbeats?|\bbnp\b', 'BOT':r'botanit|medick|kosmaderm', 'FUN':r'funat', 'HTY':r'healthy.?america|h\.america', 'LIS':r'lis+ia', 'NLB':r'nt.?labs|nutrition.?tech|ultratech?k?',
     'PRO':r'nutramerican|mega.?plex|1.?up|tri.?carb', 'SIS':r'natural.?systems?|mil+en+ium', 'BIO':r'bio.?pronat'}
norm = lambda s: unicodedata.normalize('NFKD', s or '').encode('ascii','ignore').decode().lower()
nombres = dict(l.rstrip('\n').split('\t') for l in open(Path(__file__).parent.parent/'objetivos_B.txt'))
GEN = set('x gr ml g sof cap caja tab sobre jrb botanitas botanit herbeats funat lissia america healthy labs nt systems crema de la el en y'.split())
toks = lambda s: {t for t in re.findall(r'[a-z0-9]+', norm(s)) if t not in GEN and len(t) > 1}
OUT = Path(__file__).parent/'datos'/(sys.argv[2] if len(sys.argv)>2 else 'res.jsonl')
for l in open(sys.argv[1]):
    cod, q = l.rstrip('\n').split('\t')
    cands = {}
    for f in (img.bing,):
        try: code, r = f(q)
        except Exception as e: code, r = type(e).__name__, []
        if str(code) in ('403','429'): print(f.__name__, 'bloqueo', code)
        for x in r:
            txt = norm(f"{x.get('t')} {x.get('purl')} {x.get('murl')}")
            if re.search(M[cod[:3]], txt) and x.get('murl'):
                s = len((toks(q)|toks(nombres[cod])) & toks(txt))
                cands.setdefault(x['murl'], (s, x.get('t') or '', x.get('purl') or ''))
        time.sleep(1.2)
    top = sorted(cands.items(), key=lambda kv: -kv[1][0])[:8]
    with open(OUT, 'a') as fo: fo.write(json.dumps({'c': cod, 'q': q, 'r': [[u, s, t, p] for u, (s, t, p) in top]}, ensure_ascii=False) + '\n')
    print(cod, len(cands), top[0][1][1][:60] if top else '', flush=True)
