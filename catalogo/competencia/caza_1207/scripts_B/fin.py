import json,csv,os
from pathlib import Path
B=Path(__file__).resolve().parent.parent
res=json.loads((B/'resultado_B.json').read_text())
obj=[l.rstrip('\n').split('\t') for l in open(B/'objetivos_B.txt') if l.strip()]
lab={'HRB':'Naturals Herbeats/BNP','LIS':'Lissia','FRE':'Natural Freshly','BOT':'Botanitas','LED':'Ledmar','3QS':'3Q','JQN':'Jaquin','EDV':'Edervit','NLB':'NT Labs','NMD':'Natural Medy','FUN':'Funat','MRL':'Mineralin','SIS':'Millenium Natural Systems','HTY':'Healthy America','PRO':'Nutramerican','FIT':'Fitocol','NTF':'Naturfar','BIO':'Biopronat'}
base='Bing imagenes; WebSearch; tiendas naturistas y droguerias (catalogos Shopify/Woo)'
extra={'HRB':'tienda.naturalsherbeats.co; ','LIS':'lissia.com.co; ','NLB':'ntlabs.com.co; Wayback de la tienda antigua; ','SIS':'sistemanatural.com; ','BOT':'botanitas.com bloqueado (429); ','FUN':'funat.co bloqueado (anti-bot); aliados.funat.co no descargo; '}
nota={'BOT022':'solo aparece una esencia Autoestima de Mineralin (otra marca): revisar la marca en la lista',
'BOT051':'solo existe Botanitas Shampoo Revitalizador (nombre distinto)',
'SIS030':'solo otras glucosaminas Millenium','SIS070':'nombre ambiguo (Neur/Vi/Pros/Menop Formula)',
'FUN080':'hay Mindglicinato 200 g y Glicinato de Magnesio 300 g en paginas Funat; la imagen no se pudo bajar',
'LIS053':'ficha en old.almacensandra.com.co (kit tinte 6-74 x 60 g); la imagen no se pudo bajar',
'NLB015':'ALERTA INVIMA 46 de 2017: TOROVITAE declarado fraudulento, venta ilegal https://intranet.invima.gov.co/biblioteca/preview/102421',
'NLB036':'hay referencia a ORIGEN.jpg en Wayback (2025/07) pero no se pudo bajar'}
falta=[(c,n) for c,n in obj if c not in res]
with open(B/'no_encontrados_B.csv','w',newline='') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['codigo','nombre','laboratorio','fuentes_revisadas'])
    for c,n in falta: w.writerow([c,n,lab[c[:3]],extra.get(c[:3],'')+base+('. '+nota[c] if c in nota else '')])
e=[v['estado'] for v in res.values()]
print(len(obj),len(res),e.count('buena'),e.count('dudosa'),len(falta))
print('sin archivo',[k for k,v in res.items() if not os.path.exists(v['archivo'])],'fuera de lista',set(res)-{c for c,_ in obj})
print(' '.join(c for c,_ in falta))
