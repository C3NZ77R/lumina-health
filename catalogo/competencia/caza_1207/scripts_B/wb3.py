import img,re
s,_,x=img.get('http://web.archive.org/cdx/search/cdx?url=ntlabs.com.co/wp-content/uploads/*&fl=original,timestamp&collapse=urlkey&limit=20000',['-m','90'])
L=[l.split(' ') for l in s.split('\n') if l]
orig={}
for u,t in L:
    if not re.search(r'-\d+x\d+\.',u) and re.search(r'\.(jpe?g|png|webp)$',u,re.I): orig[u.rsplit('/',1)[1]]=(u,t)
print(x,len(L),len(orig)); print(' '.join(sorted(orig)))
import json; json.dump(orig,open('datos/ntwb.json','w'))
