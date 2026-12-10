import img,re,time
names=set()
for p in ['https://www.ntlabs.com.co/product-category/fibras/','https://www.ntlabs.com.co/product-category/colageno/','https://www.ntlabs.com.co/tienda/','https://www.ntlabs.com.co/','https://www.ntlabs.com.co/product/colageno-hidrolizado-en-polvo-450gr/']:
    for yr in ('2022','2024'):
        s,_,x=img.get(f'https://web.archive.org/web/{yr}/{p}',['-L','-m','40'])
        n={m for m in re.findall(r'wp-content/uploads/(\d{4}/\d\d/[^"\' ,?&]+?\.(?:jpe?g|png|webp))',s) if not re.search(r'-\d+x\d+\.',m)}
        print(p,yr,x,len(n-names)); names|=n; time.sleep(2)
print(' '.join(sorted(names)))
