import sys,json
sys.path.insert(0,__file__.rsplit('/',1)[0])
import c
items=[]
for f,cod in [('datos/res3.jsonl','LIS053'),('datos/res.jsonl','FUN080')]:
    for l in open(f):
        d=json.loads(l)
        if d['c']==cod:
            r=d['r'][0]; items.append((cod,r[0],r[3],r[2]))
O=json.load(open('datos/ntwb.json'))
if 'ORIGEN.jpg' in O:
    u,t=O['ORIGEN.jpg']; items.append(('NLB036',f'https://web.archive.org/web/{t}im_/{u}',f'https://web.archive.org/web/{t}/{u}','NT Labs oficial archivado ORIGEN.jpg'))
items.append(('NLB036','https://web.archive.org/web/2025im_/https://www.ntlabs.com.co/wp-content/uploads/2025/07/ORIGEN.jpg','https://web.archive.org/web/2025/https://www.ntlabs.com.co/wp-content/uploads/2025/07/ORIGEN.jpg','NT Labs oficial archivado ORIGEN.jpg'))
c.bajar(items)
