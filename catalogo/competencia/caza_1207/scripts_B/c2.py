import img,re,time
for lab,urls in [('Biopronat',['https://laboratoriosbiopronat.com/','https://laboratoriosbiopronat.com/contacto/']),('Funat',['https://aliados.funat.co/','https://funat.co/politica-de-tratamiento-de-datos/']),
 ('Lissia',['https://lissia.com.co/politica-de-privacidad/','https://lissia.com.co/contactenos/']),('Natural Systems',['https://www.sistemanatural.com/','https://www.sistemanatural.com/contacto']),('Botanitas/Medick',['https://www.laboratoriosmedick.com/','https://laboratoriosmedick.com/contacto/']),('Nutramerican',['https://www.nutramerican.com/policies/privacy-policy'])]:
    for u in urls:
        s,_,c=img.get(u,['-L']); time.sleep(1)
        print(lab,c,len(s),u,sorted(set(e for e in re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+',s) if not re.search(r'\.(png|jpe?g|webp|js|css)$|sentry|example',e)))[:8], sorted(set(re.findall(r'(?:wa\.me/|phone=)(\d+)',s)))[:3])
