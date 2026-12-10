#!/usr/bin/env python3
"""m.py PREF [n] [--solo-harvest]: candidatos por código pendiente (catálogos viejos + harvest). Escribe datos/cand.json"""
import sys, json, re, unicodedata
from pathlib import Path
B = Path(__file__).resolve().parent.parent
CAT = B.parent.parent/'fuentes'
def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'(\d)\s*(ml|gr|g|mg|cap|caps|sob|amp|tab|sof)\b', r'\1 \2', s)
    return re.findall(r'[a-z0-9]+', s)
STOP = set('x de y la el con para n 3q ml gr g jrb jbe jarabe natural naturales freshly ledmar jaquin francia mineralin edervit naturfar medy fitocol caja fco frasco pote bolsa tarro unidad spray got gotas cap caps sob tab sof amp polvo'.split())
MARCA = {'3QS':r'\b3q\b','EDV':r'edervit','FIT':r'fitocol','FRE':r'fres[h]?ly|biopron','JQN':r'jaquin|fbh','LED':r'ledmar|arawak|sundark|pronabell','MRL':r'mineral[ií]','NMD':r'natural ?medy|n\.? ?medy','NTF':r'naturfar'}
items = {}
def add(t, u, i):
    if i and u not in items: items[u] = (t, u, i)
if '--solo-harvest' not in sys.argv:
    for f in ('catalogos.json','catalogos_ronda2.json','catalogos_ronda1.json'):
        for x in json.load(open(CAT/f)):
            add(x['titulo'] + ' {' + x['lab'] + '}', x['url'], x['imagenes'])
for f in (B/'datos').glob('*.jsonl'):
    for l in open(f):
        x = json.loads(l); add(x['t'], x['u'], x['i'])
res = json.load(open(B/'resultado_A.json')) if (B/'resultado_A.json').exists() else {}
pref = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
pre = [(t, u, i, set(norm(t))) for t, u, i in items.values()]
out = {}
for l in open(B/'objetivos_A.txt'):
    c, nom = l.rstrip('\n').split('\t')
    if not c.startswith(pref) or c in res: continue
    q = [w for w in norm(nom) if w not in STOP and not w.isdigit()]
    nums = {w for w in norm(nom) if w.isdigit()}
    cands = []
    for t, u, i, tk in pre:
        marca = bool(re.search(MARCA[c[:3]], t, re.I)) or ('{' + c[:3] + '}') in t or any(re.search(MARCA[c[:3]], z, re.I) for z in (u,))
        hit = [w for w in q if w in tk or (len(w) >= 5 and any(z.startswith(w[:5]) for z in tk))]
        if not hit: continue
        sc = sum(len(w) for w in hit) / max(1, sum(len(w) for w in q)) + (0.6 if marca else 0) + 0.1*len(nums & tk)
        if sc >= 0.85: cands.append((round(sc, 2), t, u, i))
    cands.sort(key=lambda z: -z[0])
    print(c, nom)
    for k, (sc, t, u, i) in enumerate(cands[:n]): print(f'   {k} {sc} {t[:90]} <{u.split("/")[2][:30]}>')
    out[c] = cands[:n]
old = json.load(open(B/'datos'/'cand.json')) if (B/'datos'/'cand.json').exists() else {}
old.update(out); json.dump(old, open(B/'datos'/'cand.json','w'))
