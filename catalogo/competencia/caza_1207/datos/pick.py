import json,sys,re
H=[]
for f in ('datos/listas.jsonl','datos/harvest.jsonl'):
    H+=[json.loads(l) for l in open(f)]
for a in open(sys.argv[1]):
    c,d,t=a.rstrip('\n').split('|',2)
    m=[x for x in H if d in x['d'] and x['t'].startswith(t)]
    if not m: print('NO',a,file=sys.stderr); continue
    x=m[0]; i=x['i'][0]
    i=re.sub(r'/resize/\d+/\d+','',i).replace('home_default','large_default').replace('-300x300.','.').replace('-100x100.','.')
    print(c,i,x['u'].split('#')[0],x['t'].replace(' []',''),sep='\t')
