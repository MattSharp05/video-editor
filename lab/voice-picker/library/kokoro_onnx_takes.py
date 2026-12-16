# Raw Kokoro takes for one stock voice, in tone_samples.py's layout (work/tones/<key>/<line>-<take>.raw.wav),
# made with kokoro-onnx (the same Kokoro v1.0 weights the 3D science shorts kit narrates with).
import json,os,sys
from pathlib import Path
import soundfile as sf
from kokoro_onnx import Kokoro
lib,key=Path(sys.argv[1]),sys.argv[2]
cache=Path.home()/'.cache'/'portrait-voice'
k=Kokoro(str(cache/'kokoro-v1.0.onnx'),str(cache/'voices-v1.0.bin'))
work=lib.parent/'work'/'tones'/key;work.mkdir(parents=True,exist_ok=True)
for l in json.load(open(lib/'sample-script.json'))['lines']:
    a,sr=k.create(l['text'],voice=key,speed=1.0,lang='en-us')
    for take in ('today','directed'):
        f=work/f"{l['id']}-{take}.raw.wav";sf.write(f,a,sr)
        json.dump({'speed':1.0,'runtime':'kokoro-onnx'},open(str(f)+'.json','w'))
    print(key,l['id'],round(len(a)/sr,2),'s')
