import img,re,time,c
items=[]
for cod,sl in [('NLB018','calcio-magnesio-y-zinc-700gr'),('NLB020','colageno-hidrolizado-1-litro'),('NLB036','origen-curcuma-manzanilla-magnesio')]:
    p=f'https://web.archive.org/web/2024/https://www.ntlabs.com.co/product/{sl}/'
    s,_,x=img.get(p,['-L']); time.sleep(2)
    m=re.findall(r'og:image"\s+content="([^"]+)"',s) or re.findall(r'(https?://[^"\s]+/wp-content/uploads/[^"\s]+\.(?:jpg|png|webp))',s)
    print(cod,x,m[:4])
    if m:
        u=m[0] if '/web/' in m[0] else 'https://web.archive.org/web/2024im_/'+m[0]
        items.append((cod,u,p,'NT Labs (Wayback) '+sl))
s,_,x=img.get('http://web.archive.org/cdx/search/cdx?url=ntlabs.com.co/product/*&fl=original&collapse=urlkey')
print(' '.join(sorted({l.split('/product/')[1].strip('/').split('/')[0].split('?')[0] for l in s.split('\n') if '/product/' in l})))
c.bajar(items); print([k for k in c.load(c.META) if k[:6] in ('NLB018','NLB020','NLB036')])
