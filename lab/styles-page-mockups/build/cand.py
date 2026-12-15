import json,re
R='/home/user/doorlessai/explainer-video/styles/'
IDS={'Machine cutaway':'machine-cutaway-3d','Model diorama':'hoog-3d-monolith','Product close-up 3D':'amerra-medical-3d','Architecture walk':'ancient-athens-3d','Stick-figure logic':'cgpgrey-stick-logic','Data poster':'kinetic-data-poster','Corkboard investigation':'magnates-corkboard'}
cjk=re.compile(r'[　-鿿]')
def strip(md): return re.sub(r'\*\*|`|\[([^\]]+)\]\([^)]+\)',lambda m:m.group(1) or '',md)
def cand(name):
  sid=IDS[name]; md=open(R+sid+'/STYLE.md').read(); js=json.load(open(R+sid+'/style.json'))
  lines=md.splitlines()
  paras=[l for l in lines if l.strip() and not l.startswith(('#','|','-','>','[')) and not cjk.search(l)]
  table=[];inside=False
  for l in lines:
    if l.startswith('|'):
      cells=[strip(c.strip()) for c in l.strip('|').split('|')]
      if set(''.join(cells))<=set('-: '): continue
      table.append(cells); inside=True
    elif inside: break
  bullets=[strip(l[2:]) for l in lines if l.startswith('- ') and not cjk.search(l)][:6]
  return dict(summary=js.get('taglineEn',''),suits=js.get('bestForEn',[]),avoid=[],signature='',failure='',failure_img=None,failure_note='',
    examples=[],
    made=dict(skill='explainer-video (doorlessai, MIT): not ported to our pipeline yet',pages=[f'styles/{sid}/STYLE.md',f'styles/{sid}/style.json','skills/explainer-video/references/director-playbook.md'],
       kit=['core/runtime/stage.js','core/runtime/physical-world.js','core/runtime/three-helpers.js'],tools=['three.js + Canvas in one HTML page','Headless Chrome frame capture','FFmpeg'],
       palette=js.get('palette',[])[:8],type='',light='',camera='',fps=f"{js.get('fps',30)} fps, {js.get('duration','?')} s demo",sound=f"Demo music bed: {js.get('bgm','—')}",cost='Not measured in our pipeline'),
    refs=[dict(img=None,title=f'explainer-video · {sid}',note='Upstream demo and STYLE.md; the frames on this card were captured from it at 9:16.',url=f'https://github.com/doorlessai/explainer-video/tree/main/styles/{sid}')],
    brief=strip(' '.join(paras[:2])), shotplan=table[:7], rules=bullets,
    versions=[],issues=[],lessons=['Candidate: port it by rendering our test brief in this style.'])
