import c,json
O=json.load(open('datos/ntwb.json'))
items=[]
for cod,n in [('NLB014','RED-C-1.jpg'),('NLB018','CALCIO-1.jpg'),('NLB020','COLAGENO-MIX_LITRO.png'),('NLB016','COLA-G-1.jpg'),('NLB014','VITAMINA-C.png')]:
    u,t=O[n]; items.append((cod,f'https://web.archive.org/web/{t}im_/{u}',f'https://web.archive.org/web/{t}/{u}','NT Labs oficial archivado '+n))
c.bajar(items)
