import c,json,re,unicodedata
H=[json.loads(l) for l in open('datos/harvest.jsonl')]
def h(cod,pat,dom='hebevital'):
    for x in H:
        if dom in x['d'] and re.search(pat,x['t'],re.I): return [(cod,x['i'][0],x['u'],x['t'])]
    print('sin',cod,pat); return []
items=h('HTY120','Gotu Kola.*60 soft')+h('HTY121','Coconut Oil 3000')+h('HTY070','Colostrum Complete')
items.append(('HTY002','https://armonianaturaldietshop.com/wp-content/uploads/2021/04/alluren-healthy-america-1.png','https://armonianaturaldietshop.com/product/alluren-colageno-hidrolizadohealthy-america/','Alluren colageno hidrolizado Healthy America'))
items+=h('BOT022','Autoestima Gotas','verdeynatural')
c.bajar(items)
m=c.load(c.META); m['LIS082_90']=m['LIS078_3']; c.META.write_text(json.dumps(m,ensure_ascii=False))
