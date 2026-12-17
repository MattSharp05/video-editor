"""Match each research quote in its live page (text only). python3 film/check_quotes.py"""
import json,re,subprocess,html
d=json.load(open('research.raw.json')); cache={}
def page(u):
    if u not in cache:
        t=subprocess.run(['curl','-sL','-m','30','-A','Mozilla/5.0','--compressed',u],capture_output=True).stdout.decode('utf8','replace')
        cache[u]=re.sub(r'\W+','',html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)))).lower()
    return cache[u]
for c in d['claims']:
    u=re.search(r'https?://\S+',c['source'])[0].rstrip(').,')
    a=re.sub(r'\W+','',c['quote']).lower() in page(u); s=c.get('second_source') or {}
    b=s.get('url') and re.sub(r'\W+','',s['quote']).lower() in page(s['url'])
    print(c['id'],a,b,len(page(u)))
