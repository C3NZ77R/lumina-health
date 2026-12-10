import sys,re,html,json,subprocess,urllib.parse as u,time
UA='Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
def get(url,h=[]):
    return subprocess.run(['curl','-s','--compressed','-m','20','-A',UA,*h,'-w','\n%{http_code}',url],capture_output=True).stdout.decode('utf-8','ignore').rpartition('\n')
def bing(q):
    s,_,c=get('https://www.bing.com/images/async?q='+u.quote_plus(q)+'&mmasync=1')
    return c,[json.loads(html.unescape(m)) for m in re.findall(r'm="(\{[^"]+\})"',s)]
def ddg(q):
    s,_,c=get('https://duckduckgo.com/?q='+u.quote_plus(q)+'&iax=images&ia=images')
    m=re.search(r'vqd=["\']?([\d-]+)',s)
    if not m: return c,[]
    time.sleep(1)
    s,_,c=get('https://duckduckgo.com/i.js?l=wt-wt&o=json&q='+u.quote_plus(q)+'&vqd='+m[1]+'&f=,,,&p=1',['-H','Referer: https://duckduckgo.com/'])
    try: return c,[{'t':r['title'],'purl':r['url'],'murl':r['image']} for r in json.loads(s)['results']]
    except Exception: return c,[]
def yahoo(q):
    s,_,c=get('https://images.search.yahoo.com/search/images?p='+u.quote_plus(q))
    out=[]
    for m in re.findall(r"data='(\{[^']+\})'",s):
        try:
            j=json.loads(html.unescape(m)); out.append({'t':html.unescape(j.get('alt','')),'purl':j.get('rurl'),'murl':j.get('iurl')})
        except Exception: pass
    return c,out
