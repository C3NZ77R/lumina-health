import img,re,time
for q in ['tienda.naturalsherbeats.co/p/*','naturalsherbeats.co/*','botanitas.com/producto*','botanitas.com/products/*','ntlabs.com.co/product/*','funat.co/producto/*bisgli*']:
    s,_,c=img.get('http://web.archive.org/cdx/search/cdx?url='+q+'&fl=original&collapse=urlkey&limit=3000')
    L=[x for x in s.split('\n') if x]
    print('##',q,c,len(L))
    for x in L:
        if re.search(r'multi|calc|mega|nutri|pulpe|cer\b|amarg|sulf|fems|autoest|solar|reforce|glicol|menta|aceite|colag|fibra|origen|red-?c|toro|oregano|ashw|psyl|magnes',x,re.I): print('  ',x[:130])
    time.sleep(2)
