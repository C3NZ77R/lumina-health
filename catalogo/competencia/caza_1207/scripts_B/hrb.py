import re,time,c,sys
sys.path.insert(0,__file__.rsplit('/',1)[0]); import img
items=[]
for cod,sl in [('HRB029','multibul-x-500ml'),('HRB031','chankpedra-x-360ml'),('HRB058','placenta-oid-x-10ml'),('HRB061','te-verde-y-alcachofa-x-360-ml'),('HRB008','bioforpat-canadian-750g'),('HRB045','vitakal-d-mayores-x-400g')]:
    p='https://tienda.naturalsherbeats.co/p/'+sl
    s,_,code=img.get(p); time.sleep(1)
    u=re.findall(r'https://tienda\.naturalsherbeats\.co/storage/images/products/thumbnails1200/\w+\.\w+',s)
    items+=[(cod,x,p,sl) for x in list(dict.fromkeys(u))[:1]]
c.bajar(items)
