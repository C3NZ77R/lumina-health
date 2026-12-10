import c,json,shutil
H=[json.loads(l) for l in open('datos/harvest.jsonl')]
def h(cod,t,d):
    x=next(x for x in H if d in x['d'] and t in x['t']); return (cod,x['i'][0],x['u'],x['t'])
items=[h('HRB024','Toralip Fems','naturalemp'),
 ('LIS126',*[(r[0],r[3],r[2]) for l in open('datos/res4.jsonl') for j in [json.loads(l)] if j['c']=='LIS126' for r in [j['r'][4]]][0]),
 ('LIS097','','',''),]
items=items[:2]
for c_,idx in [('BOT060',[0]),('NLB041',[0,1]),('FUN080',[1]),('LIS097',[1])]:
    for l in open('datos/res4.jsonl'):
        j=json.loads(l)
        if j['c']==c_: items+=[(c_,j['r'][i][0],j['r'][i][3],j['r'][i][2]) for i in idx]
for l in open('datos/res3.jsonl'):
    j=json.loads(l)
    if j['c']=='LIS053': items+=[('LIS053',j['r'][0][0],j['r'][0][3],j['r'][0][2])]
c.bajar(items)
exec(open('wb5.py').read())
