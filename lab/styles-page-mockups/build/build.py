import json,sys,re
sys.path.insert(0,'.')
from data_inuse import INUSE
from cand import cand
from kit_sci import SCI
from kit_fern import FERN
base=json.load(open('styles.json'))
# Without the explainer-video clone cand() can't parse; reuse the last build's entry for that style.
import os
prev={x['name']:x for x in json.load(open('library.json'))} if os.path.exists('library.json') else {}
def cand_or_prev(name):
  try: return cand(name)
  except FileNotFoundError:
    if name in prev: return {k:v for k,v in prev[name].items() if k not in ('name','status','dim','slides','id')}
    raise
out=[]
for s in base:
  d=INUSE.get(s["name"]) or SCI.get(s["name"]) or FERN.get(s["name"]) or cand_or_prev(s['name'])
  s=dict(s,**d); s['id']=re.sub(r'[^a-z0-9]+','-',s['name'].lower()).strip('-'); out.append(s)
tpl=open('page.tpl.html').read()
open('../carousel/index.html','w').write(tpl.replace('__DATA__',json.dumps(out,ensure_ascii=False)))
print('built',len(out))
# The data Broadcast mirrors for its Styles tab (broadcast: node scripts/sync-styles-library.mjs ../video-editor).
open('library.json','w').write(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
