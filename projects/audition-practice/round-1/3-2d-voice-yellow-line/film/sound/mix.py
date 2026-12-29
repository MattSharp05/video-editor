"""Voice + soft room + a few paper and lamp sounds, all timed from src/timeline.json. No music.
Sounds: CC0 recordings from library/sfx/cstack-cc0; the room and paper slides are synthesized noise. Run: python3 sound/mix.py -> sound/work/mix.wav"""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.abspath(f"{H}/../../../../../../library/sfx/cstack-cc0"); T = json.load(open(f"{H}/../src/timeline.json"))
cut, back, logo, D = T["cut"]["at"] - .04, T["again"]["at"] + .15, T["name"]["at"] - .35, T["total"]
#        time, source (file or paper-slide length), gain dB, low-pass Hz
cues = [(0.0, .7, -24, 2600), (.12, "relay-click", -19, 2600), (cut - .02, "rubber-stamp", -9, 2200), (cut, "impact-deep", -15, 900), (cut + .05, "wing-flutter", -20, 2600),
        (back, .6, -24, 2400), (back + .35, "relay-click", -22, 2000), (logo, .7, -23, 2400), (logo + .75, "pop-soft", -20, 2000), (T["cta"]["words"][3], "screen-tap", -14, 3000)]
inp, fl = ["-i", f"{H}/../../vo/vo.wav"], ["[0:a]aformat=channel_layouts=stereo,highpass=f=75[v]"]
inp += ["-f", "lavfi", "-t", str(D), "-i", "anoisesrc=color=brown:r=48000:a=0.5:seed=4"]
fl.append(f"[1:a]aformat=channel_layouts=stereo,highpass=f=60,lowpass=f=520,volume=-27dB,afade=t=in:d=0.4,afade=t=out:st={D-.8}:d=0.8[room]")
mix = "[v][room]"
for i, (t, s, g, lp) in enumerate(cues, 2):
    if isinstance(s, str): inp += ["-i", f"{L}/{s}.flac"]; shape = "atrim=0:1.4,afade=t=out:st=1.0:d=0.4"
    else: inp += ["-f", "lavfi", "-t", str(s), "-i", f"anoisesrc=color=pink:r=48000:a=0.6:seed={i}"]; shape = f"highpass=f=500,afade=t=in:d={s*.4},afade=t=out:st={s*.4}:d={s*.6}"
    fl.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,{shape},lowpass=f={lp},volume={g}dB,adelay={int(max(0,t)*1000)}:all=1[c{i}]"); mix += f"[c{i}]"
fl.append(f"{mix}amix=inputs={len(cues)+2}:normalize=0:duration=longest,atrim=0:{D}[o]")
os.makedirs(f"{H}/work", exist_ok=True); w = f"{H}/work/raw.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fl), "-map", "[o]", "-ar", "48000", w], check=True)
def I(f): return float([l for l in subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if "I:" in l][-1].split()[1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", w, "-af", f"volume={-14-I(w)+.3}dB,aresample=192000,alimiter=limit=0.7:attack=5:release=80:level=false,aresample=48000", f"{H}/work/mix.wav"], check=True)
print("mix", I(f"{H}/work/mix.wav"), "LUFS", D, "s")
