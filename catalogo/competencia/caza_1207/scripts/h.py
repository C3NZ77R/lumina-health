#!/usr/bin/env python3
"""h.py dom1 dom2 ... [--todo]  -> agrega a harvest.jsonl (Shopify o WooCommerce). Un proceso, 0.9 s por petición."""
import sys, json, re, time, subprocess, urllib.parse, html
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/'datos'/'harvest.jsonl'
TERM = ['herbeats','bnp','lissia','freshly','botanitas','ledmar','arawak','sundark','3q','jaquin','edervit','nt labs','natural medy','funat','mineralin','natural systems','healthy america','naturfar','biopronat','fitocol']
class Fuera(Exception): pass
def get(u):
    time.sleep(0.9)
    r = subprocess.run(['curl','-sL','--max-filesize','15000000','-m','25','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf-8','ignore')
    body, _, code = r.rpartition('\n')
    if code in ('403','429','000',''): raise Fuera(code)
    try: return json.loads(body)
    except Exception: return None
def shop(d):
    for p in range(1, 15):
        j = get(f'https://{d}/products.json?limit=250&page={p}')
        if not isinstance(j, dict) or 'products' not in j: return False if p == 1 else True
        for x in j['products']:
            yield_(d, f"{x['title']} [{x.get('vendor','')}]", f"https://{d}/products/{x['handle']}", [i['src'] for i in x.get('images', [])])
        if len(j['products']) < 250: return True
    return True
def yield_(d, t, u, imgs):
    if imgs: f.write(json.dumps({'d': d, 't': html.unescape(t), 'u': u, 'i': imgs[:5]}, ensure_ascii=False) + '\n'); cuenta[d] += 1
def vtex(d):
    for q in ['ledmar','arawak','natural freshly','jaquin','natural medy','mineralin','naturfar','edervit','fitocol','3q']:
        j = get(f'https://{d}/api/catalog_system/pub/products/search?ft={urllib.parse.quote(q)}&_from=0&_to=49')
        if not isinstance(j, list): return False
        for x in j:
            yield_(d, x['productName'] + ' [' + x.get('brand','') + ']', x['link'], [i['imageUrl'] for i in x['items'][0].get('images', [])])
    return True
def woo(d, todo):
    base = f'https://{d}/wp-json/wc/store/v1/products?per_page=100'
    vistos = set()
    for q in ([''] if todo else TERM):
        for p in range(1, 15 if todo else 4):
            j = get(base + f'&page={p}' + (f'&search={urllib.parse.quote(q)}' if q else ''))
            if not isinstance(j, list): return False
            for x in j:
                if x['id'] not in vistos:
                    vistos.add(x['id']); yield_(d, x['name'] + ' [' + ','.join(b['name'] for b in x.get('brands', [])) + ']', x['permalink'], [i['src'] for i in x.get('images', [])])
            if len(j) < 100: break
    return True
cuenta = {}
todo = '--todo' in sys.argv
with open(OUT, 'a') as f:
    for d in [a for a in sys.argv[1:] if a != '--todo']:
        cuenta[d] = 0
        try:
            tipo = 'shopify' if shop(d) else ('woo' if woo(d, todo) else ('vtex' if vtex(d) else 'nada'))
        except Fuera as e: tipo = f'fuera {e}'
        f.flush(); print(d, tipo, cuenta[d], flush=True)
