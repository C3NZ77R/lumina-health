"""baja.py "COD:0,1,2 COD:0" -> descarga esos candidatos de datos/res.jsonl (ultimo registro por codigo)"""
import sys,json,c,time
R={}
for l in open(c.BASE/'scripts_B/datos'/(sys.argv[2] if len(sys.argv)>2 else 'res.jsonl')):
    j=json.loads(l); R[j['c']]=j['r']
t0=time.time(); items=[]
for tok in sys.argv[1].split():
    cod,idx=tok.split(':')
    items+=[(cod,R[cod][int(i)][0],R[cod][int(i)][3],R[cod][int(i)][2]) for i in idx.split(',') if int(i)<len(R[cod])]
c.bajar(items)
