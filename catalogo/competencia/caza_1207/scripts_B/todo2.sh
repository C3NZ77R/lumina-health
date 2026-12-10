cd "$(dirname "$0")"
while pgrep -f "^bash todo[.]sh" >/dev/null; do sleep 5; done
python3 baja.py "BOT039:0,1,3 BOT050:0 FUN022:0 FUN039:0,1 FUN080:1 HTY070:0,1,5 HTY120:0,1,2 PRO012:0,3,4 SIS087:0 SIS094:0 LIS046:0,1 LIS053:0 HRB029:0" res3.jsonl
python3 baja.py "HTY121:0,3,4 SIS108:1 SIS030:1,2,3 SIS003:0,2,3 NLB018:0,1"
python3 - <<'P'
import c,re,html,sys
sys.path.insert(0,'.'); import img
items=[]
for cod,sl in [('NLB052','vitamina-e'),('NLB020','colageno-hidrolizado-500ml')]:
    p='https://www.ntlabs.com.co/producto/'+sl; s,_,x=img.get(p)
    m=re.findall(r'og:image"[^>]*content="([^"]+)"',s) or re.findall(r'<img[^>]+src="(https://ntlabs[^"]+uploads[^"]+)"',s)
    if m: items.append((cod,m[0],p,'NT Labs oficial '+sl))
c.bajar(items)
P
python3 hojas.py e
echo FIN
