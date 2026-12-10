#!/usr/bin/env python3
"""og.py datos/paginas.txt  (COD url por línea) -> tsv a stdout con og:image / imagen principal"""
import sys, re, time, subprocess, html, urllib.parse
for l in open(sys.argv[1]):
    if not l.strip(): continue
    c, u = l.split()[:2]; time.sleep(0.9)
    r = subprocess.run(['curl','-sL','--max-filesize','8000000','-m','20','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf-8','ignore')
    b, _, code = r.rpartition('\n')
    m = lambda p: re.search(r'<meta[^>]+(?:property|name)=["\']'+p+r'["\'][^>]+content=["\']([^"\']+)', b) or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']'+p+r'["\']', b)
    img = m('og:image') or m('twitter:image') or re.search(r'"image"\s*:\s*\[?\s*"(https?:[^"]+)"', b) or re.search(r'<img[^>]+itemprop="image"[^>]+src="([^"]+)"', b)
    tit = m('og:title') or re.search(r'<title[^>]*>([^<]+)', b)
    if code != '200' or not img: print(c, 'SIN', code, u, file=sys.stderr, flush=True); continue
    print(c, urllib.parse.urljoin(u, html.unescape(img[1]).replace('\\/','/')), u, ' '.join(html.unescape(tit[1] if tit else '').split()), sep='\t', flush=True)
