"""Downloads the CC0 models and surfaces scene.py uses, from Poly Haven. In an empty folder (passed to scene.py as --assets):
  python fetch_assets.py m painted_wooden_nightstand alarm_clock_01 potted_plant_04
  python fetch_assets.py t wood_floor_worn painted_plaster_wall rough_linen cotton_jersey smooth_concrete_floor"""
import json,os,sys,urllib.request,concurrent.futures as c
def g(u,p=None):
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read()
    if p: os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(r)
    return r
def model(i):
    f=json.loads(g('https://api.polyhaven.com/files/'+i))['gltf']['1k']['gltf'];g(f['url'],f'm/{i}/{i}.gltf')
    for k,v in f['include'].items(): g(v['url'],f'm/{i}/{k}')
    return i
def tex(i,res='2k'):
    f=json.loads(g('https://api.polyhaven.com/files/'+i))
    for a,b in(('Diffuse','d'),('nor_gl','n'),('Rough','r')):
        if a in f:g(f[a][res]['jpg']['url'],f't/{i}/{b}.jpg')
    return i
def thumb(i): g(f'https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=256&height=256',f'th/{i}.png');return i
if __name__=='__main__':
    fn={'m':model,'t':tex,'th':thumb}[sys.argv[1]]
    def s(i):
        try:return fn(i)
        except Exception as e:return f'FAIL {i} {e}'
    with c.ThreadPoolExecutor(6) as p:print(*p.map(s,sys.argv[2:]))
