import json
S=[];seen={}
for f in ('catalogos.json','catalogos_ronda2.json'):
    for x in json.load(open('/home/camilo/Escritorio/lumina health/catalogo/fuentes/'+f)):
        if x['lab']=='3QS' and x['url'] not in seen: seen[x['url']]=1; S.append(x)
for p in '3QS002:39,13 3QS010:38 3QS013:36,37 3QS023:58 3QS025:34,10,18 3QS027:13,15 3QS028:21 3QS029:45 3QS031:56 3QS040:31,28 3QS045:44,50'.split():
    c,ks=p.split(':')
    for k in ks.split(','):
        x=S[int(k)-1]; print(c,x['imagenes'][0],x['url'],x['titulo'],sep='\t')
