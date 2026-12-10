import json,c
H={}
for l in open(c.BASE/'scripts_B/datos/harvest.jsonl'):
    j=json.loads(l)
    if 'lissia' in j['d']: H[j['t'].replace(' []','').strip()]=j
want={'LIS003':'Aceite Mano de Res','LIS012':'Crema Para Peinar Ácido Hialuronico','LIS022':'Kit Biosil','LIS043':'Tinte en Crema Caoba 5-5','LIS047':'Tinte Sin Amoniaco Rubio Oscuro Mate 6-2',
'LIS057':'Tinte en Crema Rubio Avellana Brillante 7-3','LIS072':'Kit Biosil','LIS074':'Mascarilla Capilar Cebolla y Biotina','LIS081':'Repolarizante En Frio','LIS097':'Tratamiento Capilar Fusión Ancestral','LIS098':'Aceite de Cebolla y biotina','LIS106':'Aceite de ricino',
'LIS112':'Acondicionador La Bomba de Vitaminas – 425 ml','LIS123':'Crema con Ácido Hialuronico','LIS126':'Tinte en Crema Rubio Muy Claro Natural 9-0','LIS127':'Crema Perfumada Pantenol'}
items=[(k,i,H[t]['u'],t) for k,t in want.items() if t in H for i in H[t]['i'][:3]]
print([t for t in want.values() if t not in H])
c.bajar(items)
