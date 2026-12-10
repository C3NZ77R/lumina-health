import img,re,time
for lab,urls in [('Lissia',['https://lissia.com.co/contacto/','https://lissia.com.co/']),('Naturals Herbeats',['https://tienda.naturalsherbeats.co/contact','https://www.naturalsherbeats.co/']),
 ('NT Labs',['https://www.ntlabs.com.co/support','https://www.ntlabs.com.co/tyc']),('Funat',['https://funat.co/contacto/','https://funat.co/']),('Biopronat',['https://biopronat.com/','https://www.biopronat.com.co/']),
 ('Nutramerican',['https://www.nutramerican.com/','https://www.nutramerican.com/contacto']),('Millenium Natural Systems',['https://naturalsystems.com.co/','https://milleniumnaturalsystems.com.co/'])]:
    for u in urls:
        s,_,c=img.get(u,['-L']); time.sleep(1)
        print(lab,c,u,sorted(set(e for e in re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+',s) if not re.search(r'\.(png|jpe?g|webp|js|css)$|sentry|example',e)))[:8], sorted(set(re.findall(r'(?:wa\.me/|phone=)(\d+)',s)))[:3])
