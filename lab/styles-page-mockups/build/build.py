import json,sys,re
sys.path.insert(0,'.')
from data_inuse import INUSE
from cand import cand
from kit_sci import SCI
base=json.load(open('styles.json'))
out=[]
for s in base:
  d=INUSE.get(s["name"]) or SCI.get(s["name"]) or cand(s['name'])
  s=dict(s,**d); s['id']=re.sub(r'[^a-z0-9]+','-',s['name'].lower()).strip('-'); out.append(s)
tpl=open('page.tpl.html').read()
open('../carousel/index.html','w').write(tpl.replace('__DATA__',json.dumps(out,ensure_ascii=False)))
print('built',len(out))
# The data Broadcast mirrors for its Styles tab (broadcast: node scripts/sync-styles-library.mjs ../video-editor).
open('library.json','w').write(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
