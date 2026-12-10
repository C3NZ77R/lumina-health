#!/usr/bin/env python3
"""l.py url... : páginas de listado -> pares (alt, img) a datos/listas.jsonl. Imprime enlaces de marca vistos con --links"""
import sys, re, time, subprocess, html, json, urllib.parse
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/'datos'/'listas.jsonl'
links = '--links' in sys.argv
for u in [a for a in sys.argv[1:] if a != '--links']:
    time.sleep(0.9)
    r = subprocess.run(['curl','-sL','--max-filesize','8000000','-m','20','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf-8','ignore')
    b, _, code = r.rpartition('\n'); n = 0
    with open(OUT, 'a') as f:
        for tag in re.findall(r'<img\b[^>]*>', b):
            at = dict(re.findall(r'([\w-]+)\s*=\s*"([^"]*)"', tag))
            alt = html.unescape(at.get('alt') or at.get('title') or '').strip()
            src = at.get('data-full-size-image-url') or at.get('data-src') or at.get('data-lazy-src') or at.get('src') or ''
            if len(alt) < 6 or not src or src.startswith('data:') or re.search('logo|banner|icon', src, re.I): continue
            src = urllib.parse.urljoin(u, html.unescape(src))
            f.write(json.dumps({'d': u.split('/')[2], 't': alt, 'u': u + '#' + str(n), 'i': [src]}, ensure_ascii=False) + '\n'); n += 1
    print(u, code, n, flush=True)
    if links: print(sorted(set(re.findall(r'href="([^"]*(?:brand|marca|manufacturer|laboratorio)[^"]*)"', b, re.I)))[:60])
