"""Voice + light rain and a quiet street + lamp, paper and phone sounds, all timed from src/timeline.json. No music.
Sounds: CC0 recordings from library/sfx/cstack-cc0; the rain and paper are synthesized noise. Run: python3 sound/mix.py -> sound/work/mix.wav"""
import json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.abspath(f"{H}/../../../../../../library/sfx/cstack-cc0"); T = json.load(open(f"{H}/../src/timeline.json"))
# the same moments as scene.py
LAMP = T["that"]["at"] + .35; RUN, SIDES = T["running"]["at"] + .1, T["sides"]["at"] - .35; DAYS, DAYE = T["building"]["at"] + .3, T["ready"]["at"] - .3; BUZZ, CALL, D = T["sides"]["at"] + .75, T["ready"]["at"] + 1.0, T["total"]
#        time, source (file or paper length), gain dB, low-pass Hz
cues = [(LAMP - .03, "relay-click", -23, 4000), (BUZZ, "phone-vibrate-wood", -20, 3500), (T["cta"]["words"][3], "screen-tap", -14, 3000)]
cues += [(CALL + i * 1.8, "phone-vibrate-wood", -20 - 5 * (i > 0), 3500) for i in range(3)]
cues += [(.5 + 1.25 * i, .45, -31, 3200) for i in range(3)] + [(RUN + .25 + (i - 3) * (SIDES - RUN - .5) / 5, .28, -29, 1800) for i in range(3, 9)] + [(DAYS + .35 + i * (DAYE - DAYS - .6) / 9, .28, -29, 1800) for i in range(9)]
inp = ["-i", f"{H}/../../vo/vo.wav", "-f", "lavfi", "-t", str(D), "-i", "anoisesrc=color=pink:r=48000:a=0.5:seed=4", "-f", "lavfi", "-t", str(D), "-i", "anoisesrc=color=white:r=48000:a=0.5:seed=9"]
stop = f"afade=t=in:d=0.3,afade=t=out:st={DAYS}:d=1.6"
fl = ["[0:a]aformat=channel_layouts=stereo,highpass=f=75[v]", f"[1:a]aformat=channel_layouts=stereo,highpass=f=350,lowpass=f=3800,volume=-20dB,{stop}[r1]", f"[2:a]aformat=channel_layouts=stereo,highpass=f=3000,lowpass=f=9000,tremolo=f=7:d=0.4,volume=-33dB,{stop}[r2]"]
inp += ["-stream_loop", "-1", "-t", str(D), "-i", f"{L}/city-night.flac"]; fl.append(f"[3:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=90,lowpass=f=2500,volume=-26dB,afade=t=in:d=0.4,afade=t=out:st={D-1}:d=1[city]")   # a quiet street, all the way through
mix = "[v][r1][r2][city]"
for i, (t, s, g, lp) in enumerate(cues, 4):
    if isinstance(s, str): inp += ["-i", f"{L}/{s}.flac"]; shape = "atrim=0:1.3,afade=t=out:st=0.9:d=0.4"
    else: inp += ["-f", "lavfi", "-t", str(s), "-i", f"anoisesrc=color=pink:r=48000:a=0.6:seed={i}"]; shape = f"highpass=f=500,afade=t=in:d={s*.4},afade=t=out:st={s*.4}:d={s*.6}"
    fl.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,{shape},lowpass=f={lp},volume={g}dB,adelay={int(max(0,t)*1000)}:all=1[c{i}]"); mix += f"[c{i}]"
fl.append(f"{mix}amix=inputs={len(cues)+4}:normalize=0:duration=longest,atrim=0:{D}[o]")
os.makedirs(f"{H}/work", exist_ok=True); w = f"{H}/work/raw.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", ";".join(fl), "-map", "[o]", "-ar", "48000", w], check=True)
def I(f): return float([l for l in subprocess.run(["ffmpeg", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines() if "I:" in l][-1].split()[1])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", w, "-af", f"volume={-14-I(w)+.3}dB,aresample=192000,alimiter=limit=0.7:attack=5:release=80:level=false,aresample=48000", f"{H}/work/mix.wav"], check=True)
print("mix", I(f"{H}/work/mix.wav"), "LUFS", D, "s")
