#!/bin/zsh
# sheets.sh [FRAMES_DIR]: five stills a row (bigger cells than the shared sheet), in pages for reading
cd ${0:h}; ../../../.venv/py311/bin/python - ${1:-out/board} <<'P'
import sys,glob,json,os
from PIL import Image,ImageDraw
d=sys.argv[1]; W,H=200,356
ids=[s["id"] for s in json.load(open("shots.json"))["shots"]]
for pg in range(0,len(ids),6):
    im=Image.new("RGB",(W*10+10,H*3))
    for k,i in enumerate(ids[pg:pg+6]):
        fs=sorted(glob.glob(f"{d}/{i}/*.png"))
        fs=[fs[round(j*(len(fs)-1)/4)] for j in range(5)] if len(fs)>5 else fs
        for j,f in enumerate(fs):
            q=Image.open(f).convert("RGB").resize((W,H)); ImageDraw.Draw(q).text((4,3),f"{i} {os.path.basename(f)[:4]}",fill="white")
            im.paste(q,((k%2)*(W*5+10)+j*W,k//2*H))
    im.save(f"out/page{pg//6+1}.jpg",quality=88)
P
