#!/usr/bin/env python3
"""v.py : busca términos en tiendas VTEX (API pública de catálogo) -> datos/vtex.jsonl y los imprime"""
import json, time, subprocess, urllib.parse
D = ['www.drogueriascolsubsidio.com','www.locatelcolombia.com','www.larebajavirtual.com','www.olimpica.com','www.exito.com','www.farmatodo.com.co','www.farmaexpress.com']
T = ['ledmar','arawak','mineralin','freshly','edervit','fitocol','natural medy','jaquin','electrofort','linaza freshly','estevia freshly','esbelt','norpress','antol','forzamax','biofull','kinder vital','sure max','viprocal']
def get(u):
    time.sleep(0.9)
    r = subprocess.run(['curl','-sL','--max-filesize','8000000','-m','20','-A','Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36','-w','\n%{http_code}',u],capture_output=True).stdout.decode('utf-8','ignore')
    b,_,c = r.rpartition('\n'); return c, b
for d in D:
    for t in T:
        c, b = get(f'https://{d}/api/catalog_system/pub/products/search?ft={urllib.parse.quote(t)}&_from=0&_to=49')
        if c in ('403','429','000','404'): print('fuera', d, c, flush=True); break
        try: j = json.loads(b)
        except Exception: print('no json', d, c, flush=True); break
        for x in j:
            imgs = [i['imageUrl'] for i in x['items'][0].get('images', [])][:3]
            rec = {'d': d, 't': x['productName']+' ['+x.get('brand','')+']', 'u': x.get('link',''), 'i': imgs}
            open('datos/vtex.jsonl','a').write(json.dumps(rec)+'\n')
    print('listo', d, flush=True)
