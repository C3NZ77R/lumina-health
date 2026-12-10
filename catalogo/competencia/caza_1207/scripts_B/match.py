import json,re,unicodedata,sys
sys.path.insert(0,'.')
from pathlib import Path
norm=lambda s: unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
H=[json.loads(l) for l in open('datos/harvest.jsonl')]
R=json.load(open('../resultado_B.json'))
# cod -> regex sobre el titulo (todas las partes deben aparecer)
Q={'BOT022':'autoestima','BOT039':'botanit.*urea|urea.*botanit','BOT040':'urea.*(sachet|sobre)','BOT046':'botanit.*(solar|bloquea)|(solar|bloquea).*botanit','BOT050':'tonico.*(capilar|regener)','BOT051':'reforce','BOT060':'glicol','BOT063':'botanit.*aceite|aceite.*botanit','BOT070':'menta.*botanit|botanit.*menta','BOT071':'protector.*botanit|botanit.*protector','BOT012':'x',
'FUN022':'ging?k?o.*soft','FUN039':'funat.*vina|vina.*funat','FUN042':'hepanat.*60','FUN080':'bisglicinato.*funat','HRB002':'pulpenat|all.?cer','HRB003':'amarg|sulfur','HRB005':'bio.?mega','HRB024':'\\bfems','HRB028':'multi.?plex','HRB032':'multi.?calcin','HRB037':'nutri.?child','HRB046':'\\bvit.*herbeat','HRB029':'multib',
'HTY002':'alluren','HTY070':'colostrum.*healthy|healthy.*colostrum|polypep','HTY120':'gotu.*(60|healthy)','HTY121':'coconut.*healthy',
'NLB014':'red.?c.*zinc','NLB015':'torovit','NLB016':'colag.?mix','NLB018':'calcio.*zinc.*nt','NLB022':'fibra azul','NLB036':'origen.*nt','NLB038':'ultrate.*ash|ash.*ultrate','NLB041':'bisglicinato.*(nt|ultrate)','NLB043':'createch','NLB048':'psyl+ium.*200','NLB052':'vitamina e.*(nt|1000)','NLB055':'gom.*oregano',
'PRO012':'tri.?carb','SIS030':'glucosamin.*fusion','SIS070':'formula.*(millen|natural system)','SIS094':'klb','SIS117':'immune.*booster',
'LIS019':'jabon.*lissia|lissia.*jabon|jabon liquido antibac','LIS053':'6-74','LIS104':'antiedad|anti edad|anti-edad','LIS115':'espuma.*(facial|limpia)','LIS046':'6-1\\b','LIS047':'6-2\\b'}
for c,q in Q.items():
    hits=[h for h in H if re.search(q,norm(h['t']+' '+h['u']))]
    if hits:
        print('##',c,'(ya)' if c in R else '')
        for h in hits[:5]: print('   ',h['t'][:90],h['d'])
