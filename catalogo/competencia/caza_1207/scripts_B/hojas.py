import json,c,sys
m=c.load(c.META); H=c.STG/'hechas.json'; done=json.loads(H.read_text()) if H.exists() else []
ks=sorted(k for k in m if k not in done and (c.STG/m[k]['f']).exists())
c.hoja(ks, sys.argv[1]); H.write_text(json.dumps(done+ks)); print(len(ks))
