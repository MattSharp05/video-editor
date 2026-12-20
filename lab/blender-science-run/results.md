# Blender science run: results (2026-12-16)

Three 60 s 3D science shorts, pictures rendered in Blender 5.3.1 on the Mac (M5 Pro, 16 GPU cores), made without
approvals. Nothing was posted and nothing was paid for. **Nobody has listened to any of them yet**: Claude checks sound by
measurement only.

## Side by side

| | Popcorn | Frozen lake | Geyser |
|---|---|---|---|
| Project | `sci-popcorn-pop` | `sci-lake-freeze` | `sci-geyser-blast` |
| Branch | `claude/brave-fermat-iqadwk` | `claude/sci-lake-freeze` | `claude/sci-geyser-blast` |
| Length | 61.8 s | 61.8 s | 61.5 s |
| Final rendering | 92 min (3 shots twice) | 83 min (5 shots twice) | 105 min |
| Seconds a frame | 2.65 | 2.3 | 3.23 |
| Cycles samples | 32 | 16 | 32, and 16 in steam shots |
| Start to finish | about 4.5 h, including the shared tools | about 4 h 40 min, sharing the GPU | about 3.5 h, sharing the GPU |
| Loudness / true peak | -14.1 LUFS / -1.9 dBTP | -14.1 / -1.6 | -14.1 / -1.8 |
| Technique | Light passing into the shell and starch; geometry-nodes foam; a hull that bursts in 13 pieces | Refraction in ice and glass; moving sunlight on the lake bed; branching ice | Simulated steam (Mantaflow) lit as a volume; thousands of droplets; one cutaway set for 31 shots |
| Sound-off test, full cut | Nothing marked must fix | Nothing marked must fix | Nothing marked must fix |
| Render `qa.py` | 17 pass, 4 warn, 2 fail | 17 pass, 4 warn, 3 fail | 17 pass, 5 warn, 2 fail |

The films' briefs explain each `qa.py` fail. All three share one false caption match. The one worth an ear is the lake's: six
sounds sit up to 17 frames from their word, because they follow the picture. The lake and geyser films had a few shots
changed after the sound-off test; those were checked on stills only. The geyser's board scored 8/14 before its fixes and was not scored again.

## What worked

- **Popcorn:** the cutaway looks like food, not plastic, and the foam grows as one body.
- **Lake:** the clearest use of light. The slab of ice, the glass of water and the sun on the lake bed all come from one renderer.
- **Geyser:** the eruption is the most convincing single picture of the run, and the one hardest to get from three.js.
- **In all three:** motion written as functions of time and cued by spoken words, so one shot re-renders alone; a
  quarter-size draft of every frame before the full render; fresh judges in place of approvals. All stayed under the 3 h budget.

## What didn't

- **Popcorn:** the popped flake hovers above the pan at about 42 s; the kernel is smooth again at 38 s; some flakes overlap; it ends mid-burst.
- **Lake:** the ice branches at 4.7-6.5 s look a bit like roots; the heat streaks are stylised; the ice cube has a yellowish
  edge; line 8 (30-34 s) may be misheard. The sinking frozen oil rests on one home experiment, and is labelled that way.
- **Geyser:** the "NORMAL BOILING" label (about 20.5-23 s) is small and pale; the steam drop at 40 s looks like a flame; the side streams at
  52 s look like tubes.
- **Physically correct was often worse to look at:** real glass edges went black, cut ice showed seams, and glowing rock read as lava.
- **Planned but not used:** hull fracture by physics, liquid simulation and underwater volumes. Simpler versions did the job.

## Recommendation for the animated-video skill

No three.js version of these topics was made, so this is a judgement from three films, not a measured comparison.

**Add now, as the Blender route for 3D science shorts:**

1. Cycles on the Mac's GPU, 16 samples plus the denoiser; 32 where light passes into a material. Allow about 1.5 h of rendering for 60 s.
   EEVEE was 3-4x faster in two test scenes but looked flatter: use it for drafts.
2. The shared tools in this folder (`bsci.py`, `voice.py`, `assemble.py`, `mixlib.py`) and the order draft, sound-off test, full render.
3. Light passing into materials for food, skin and ice, with the fast (Burley) method. The default method took the popcorn estimate from 1.7 h to 4.9 h.
4. Geometry nodes for growing foam and for droplets on calculated paths: no bake, and any frame renders alone.
5. One reusable cutaway set per film, with water level, heat and foam as functions of time.

**Use only when the shot is about it:**

6. Simulated steam or smoke. The main column took 9.5 min to bake and 4.6 GB. Turn motion blur off in those shots (it
   roughly tripled the render), and tilt gravity for lean, since a wind field stopped the jet.
7. Real refraction, for a hero piece of ice or water. Use thin non-refracting glass and a painted cut face elsewhere.

**Leave out:** volumes for small puffs (layered soft shells are cheaper and whiter) and for underwater haze (distance haze in the material is enough).

**Checklist lines to add:** drop objects from their true lowest point; hide helper lights from reflections; time test
frames with the film's own motion blur; use amber for hot water, because AgX turns red-orange glow coral; look at the first
shot at full size before the full render.

The skill itself has not been changed. The three branches have not been merged.

# Run 2: gecko, Bluetooth keyboard, thunder (2026-12-17)

Scripts and hooks came from the Explainer Playbook pages of `video-script`; brief in `run2.md`. Free tools only, nothing posted.
**Nobody has listened to these either.**

> **Licence problem, gecko film:** its gecko model (DigitalLife3D, Sketchfab) is CC BY-NC 4.0, non-commercial only. The brief allowed only CC0
> and CC BY. Don't use the film on a monetised or promotional account until the model is replaced or licensed.

| | Gecko | Bluetooth keyboard | Thunder |
|---|---|---|---|
| Project and branch | `sci-gecko-grip`, `claude/sci-gecko-grip` | `sci-bluetooth-keyboard`, `claude/sci-bluetooth-keyboard` | `sci-thunder-boom`, `claude/sci-thunder-boom` |
| Length | 61.9 s | 63.5 s (aim was 62 at most) | 63.4 s (aim was 62 at most) |
| Logged rendering, repeats included | 75 min | 104 min | 170 min |
| Seconds a frame | 2.42 | 2.90 | 3.45 |
| Loudness / peak | -14.0 LUFS / -1.7 dB | -14.1 / -1.7 | -14.0 / -1.9 |
| Hook technique (judge's score) | `contradiction` (11/12) | `counter-intuitive` (11/12) | `contradiction` (10) |
| Structure | `question-investigation-mechanism` | `unexpected-fact-cause-implication` | `mystery-explanation-payoff` |
| Technique | Thousands of branched hairs; one dive from toe to hairs; gold light computed from contact | Cut-open keys and switch, circuit board, waves that light what they pass | Thousands of beads of air, a shock wave over a landscape, a steady bolt that passes the flashing check |
| Showpieces, by fresh judges | The dive: yes. The other three: partly, then reworked | 6-8 out of 10 | Two of four confirmed; the others reworked and not judged again |
| Sound-off test, full cut | Story followed, nothing blocking | Takeaway right; small fix afterwards | Whole chain recalled; three shots fixed afterwards |
| Render `qa.py` | 13 pass, 7 warn, 4 fail | 2 fail | 20 pass, 3 warn, 1 fail |

The briefs explain each fail. One is real: the gecko's lines 1 and 10 are spoken faster than the limit (179 and 200 words a minute, limit 180).

## What worked
- **The book's script pages:** each film has a different structure and an opening that sets two facts against each other. In every film a viewer without sound could say the main idea back.
- **The retelling check:** the thunder script's first version lost the 12-year-old reader in five lines, which were rewritten.
- **Light that carries the meaning:** gold where the gecko grips, green for the signal, gold for the push of air.

## What didn't
- **Gecko:** hairs can look like flowers (18-20 s, 36-38 s); the slip on the pan is slow to read; it ends on "lets go" with all four feet gripping.
- **Keyboard:** the French list swap (49.5-53 s) is hard to follow without sound; hard-edged colour patches where waves cross keys (31-37 s).
- **Thunder:** the tube of beads (27.5-29.5 s) is the hardest shot to follow; the thunder is synthesized; "millionths" may be heard as "millions".
- **The run:** the gecko session waited about 3.5 h on a permission prompt for deleting temporary files. One GPU shared by three films made each wait.

## Additions to the recommendation
1. Compute meaning from the scene where possible (glow from real contact, waves that light surfaces). It shows up wrong poses; glows placed by hand were wrong three times.
2. Geometry-nodes instances for hair, beads and parts: thousands of pieces at 1-4 s for most frames.
3. Judge showpieces at full size before the full render: drafts hid faceted bends, rock-like clouds and a mangled foot.
4. Avoid close-up clouds. Many small puffs work at a distance; a volume was a blurry slab and a single mesh looked like rock.
5. Check a model's licence against the brief before building on it.
6. For unattended runs, don't put file deletions in commands, and render in batches well under two hours.

# Run 3: the stone arch film, with Physika (2026-12-17/18)

Brief: `run3.md`. Made in the Physika trial session (session_01HgAyCopazxkCcy4fXtbxsq) right after the trial, on `claude/sci-stone-arch` (delivery commit 7a4bc0f).

| | Stone arch |
|---|---|
| Film | `projects/sci-stone-arch/renders/sci-stone-arch_v1.mp4`, 60.73 s, 41.8 MB, -14.1 LUFS, peak -1.8 dBFS |
| Time (git) | first commit 23:00 on 17 Dec, delivery commit 03:42 on 18 Dec: 4 h 42 min, of which 2 h 01 min was a stop on the account usage limit (01:12-03:13) |
| Cost | $29.44 at list price for the whole session, Physika trial included; the session doesn't split the two |
| Hook | H3, a gap in what you know: "This stone arch has no glue. So why doesn't it fall down?" (scored 11 against 10 and 7) |
| Physika | Every fall and break is one seeded bake (13 loose wedge stones, 8 pieces a stone); bakes 1.9-2.7 s. The arch stands by itself, the five side pulls fall, the top pull re-locks, the thin ring falls. Blender's own solver, untuned, sagged 71 mm in the first second and fell |
| Showpieces, fresh judges at full size | 5/4/5/7, then 6/6/7/7 after reshoots; none reached 8, so "three showpieces" is not met. Last reshoot of s20 and s23 not judged again |
| Sound-off test | First borderline fail; labels added; a second viewer passed it, just. A "STILL STANDS!" label at 47.4 s was added after that and not retested |
| Outside models | None: every model built in Blender. Music CC BY 4.0, credited |

**Open flaws:** 5-11 s hard to follow without sound; 22.9-25.5 s overlapping inner edges in the glass stones; 28-29 s no arrow for "PUSHES OUT"; 37.1-39.2 s stones float wide of the end blocks while the arch assembles; blotchy end-block texture at full size; from 47.1 s a V-notch at the closed joint (what the simulation gave). `qa.py`: 2 fails, both false alarms; warnings for 6.8 sound effects per 10 s (limit 5), a 0.87 s shot, three lines at 171-173 wpm.

**Listen for:** lines 4 (14.7 s) and 7 (26.8 s), which speech recognition heard differently; the thuds and "Crash!" near 41 s; music under the voice; whether the effects are too busy.

**Lessons:** Physika earns its place for stack, fall and break shots: real behaviour on the first try and bakes in seconds. It doesn't make rendering faster. The film shows the cost of an honest simulation: three of four set-ups didn't show the line they were meant to, and choosing between them took longer than the bakes.

# Run 4: iPhone camera, door lock, watch, game controller (2026-12-18)

Brief: `run4.md`. Four sessions in parallel on one GPU from 00:00, with the stone arch film (run 3) still rendering until 03:42.
Every figure below comes from a log: `mark.py` phases, `gpu.py` render calls, the 10-second Mac sampler, the sessions' own last
`result` events, git. Nothing is estimated. All four are on the private page "Blender science shorts, part 2".

## The films

| | iPhone camera | Door lock | Watch | Game controller |
|---|---|---|---|---|
| Branch | `claude/sci-iphone-camera` | `claude/sci-door-lock` | `claude/sci-watch-tick` | `claude/sci-game-controller` |
| Length | 61.30 s | 61.93 s | 60.73 s | 61.77 s |
| Hook | "Your iPhone takes color photos. But its camera chip can't see color!" | "Your lock has no brain, but it knows your key." | "This watch hand stops five times a second. Those stops help the watch keep time." | "Your controller shakes when you crash in a game. But it never feels the crash." |
| Flaws found / fixed / left | 106 / 59 / 47 | 87 / 63 / 24 | 48 / 30 / 18 | 66 / 43 / 23 |
| "Must" flaws left | 3 of 24 | 0 | 2 (29.4-29.8 s, the catch) | 1 (7.65 s, milky palm for 3 frames) |
| Outside models | rubber duck, Poly Haven, CC0 | none | none | hands, Blender Studio Human Base Meshes, CC0 |
| Speech recognition on final mix | every word | every word | every word | 0 differences in 158 words |

## Time (exact, from the logs)

| | Start | Done | Total | Longest phases (min, from phase marks) |
|---|---|---|---|---|
| iPhone camera | 00:00:20 | 12:29:13 | 12 h 28 min | render 254, build 201, checks 177 |
| Door lock | 00:00:25 | 13:30:56 | 13 h 30 min | render 251, build 199, fixes 130 |
| Watch | 00:00:31 | 16:26:27 | 16 h 25 min | render 504, fixes 202, voice 158 |
| Game controller | 00:00:37 | 16:19:43 | 16 h 19 min | render 514, fixes 215, build 181 |

- **Usage-limit stop:** all four sessions went quiet at 00:41-00:43 (last session activity) and were resumed by message at 03:11-03:12, about 2 h 30 min each. That time sits inside the phase that was open (build for camera and controller, voice for the watch, build for the lock), so those phase figures include it.
- The script steps (research to voice) took 25-42 minutes of marked time per film; building, rendering and fixing took the rest.

## GPU (from `gpu.py`)

| | Calls | Rendering | Waiting for the GPU | Failed calls | Peak memory |
|---|---|---|---|---|---|
| iPhone camera | 59 | 2 h 51 min | 6 h 11 min | 0 | 2.8 GB |
| Door lock | 84 | 2 h 22 min | 8 h 26 min | 1 | 2.0 GB |
| Watch | 90 | 3 h 43 min | 7 h 50 min | 5 | 1.8 GB |
| Game controller | 85 | 3 h 28 min | 7 h 41 min | 0 | 2.8 GB |
| **All four** | 318 | **12 h 26 min** | **30 h 08 min** | 6 | |

The GPU was rendering for 76% of the 16 h 26 min window (more with the stone arch's unlogged renders until 03:42). Each film spent about
2.5 times as long waiting for the GPU as rendering on it: **four films in parallel on one GPU roughly tripled each film's render phase.**
Not logged: the iPhone session ran nine small test renders outside `gpu.py`, the controller six (about 20 s in all).

## Tokens and cost (list price, from each session's last `result` event)

| | Opus output | Opus cache read | Opus cache write | Haiku in / out | Cost |
|---|---|---|---|---|---|
| iPhone camera | 429,746 | 75,032,256 | 2,187,098 | 423,366 / 30,303 | $38.58 |
| Door lock | 461,760 | 89,952,294 | 2,503,282 | 292,605 / 17,998 | $44.28 |
| Watch | 431,836 | 91,191,277 | 2,568,071 | 355,264 / 23,167 | $44.02 |
| Game controller | 477,005 | 109,422,251 | 2,207,361 | 437,107 / 31,186 | $46.84 |
| **All four** | 1,800,347 | 365,598,078 | 9,465,812 | | **$173.72** |

List price is not what the plan charges. Opus uncached input was 4,739-8,827 tokens a film: nearly all input is cache reads. The planning session's own cost isn't included.

## The Mac mini (sampler, 00:00:20-16:26:27)

- **Energy: 0.707 kWh for the whole Mac** over 16 h 26 min (mean 43.0 W, peak 113 W). The GPU's share was 0.249 kWh. This includes the stone arch film and idle time and can't be split by film. During the usage-limit stop the Mac drew 7.1 W.
- GPU busy 76% of samples on average; load average peaked at 15.7 (15 cores); memory peaked at 57.6 of 64 GB; free disk went from 718 to 638 GB (80 GB of frames and renders).

## Problems in the run
- Usage-limit stop for about 2 h 30 min (above).
- Two first full-render loops (door lock, watch) hit the 2-hour background limit, mostly because of time spent waiting for the GPU; both sessions resumed by shot.
- The watch session deleted two folders of its own test stills, against the brief. Nothing outside its worktree was touched.
- Two sessions changed shots after their last fresh viewer (door lock s06, controller last shot): checked only by the sessions themselves.
- Three films have one line at 171-172 words a minute (limit 170), left because the fix meant re-rendering hours of shots.

## Compared with earlier films
- Cost rose: run 2 films were $20-30 each at list price; these were $38.58-46.84. The larger flaw ledgers and three fresh-viewer rounds account for the extra review work.
- Brighter, as asked: none of the four uses a dark set, against two of three in run 2.
- More flaws were caught and fixed (30-63 a film, logged) than in any earlier run, but every film still ships with some known flaws, each with a time and a reason.

## Lessons for the next run
1. Run films one at a time, or give each its own GPU time slot: the queue, not rendering, was the biggest single cost in wall time.
2. Keep each locked batch short and resumable; a batch's 2-hour limit counts its waiting time too.
3. A fix made after the last fresh viewer should go to one more viewer, even if it means a fourth round.

# Run 5: ten films over a weekend, one at a time (2026-12-18 onwards)

Brief: `run5.md`. One film at a time with the GPU to itself. Figures from the same logs as run 4; costs from each session's usage at list price.
Films are on the private page "Blender science shorts, part 3".

| # | Film | Start | Done | Total | Rendering / waiting | Mac energy | Cost | Flaws found / fixed / left |
|---|---|---|---|---|---|---|---|---|
| 1 | Microwave (`claude/sci-microwave-heat`), 61.3 s | Fri 16:31 | Fri 21:10 | 4 h 39 min | 211 / 0 min | 0.171 kWh | $31.08 | 64 / 48 / 16 (none "must") |
| 2 | Toilet flush (`claude/sci-toilet-flush`), 60.7 s | Fri 21:38 | Sat 03:43 | 6 h 04 min | 308 / 7 min | 0.245 kWh | $33.29 | 79 / 48 / 31 (3 "must": 1.5, 9.5, 14.5 s) |

- **One at a time works:** the microwave took 4 h 39 min against 12-16 h for each run 4 film, with no time waiting for the GPU.
- **Lost time:** the planning session was paused from Fri 21:40 to Sun 16:41 (most likely the usage limit), so film 3 started 37 h after film 2 ended and the Mac sat idle in between.
- **Permission prompt:** the microwave session asked to message the planning session after it had finished and waited on that prompt; nobody approved it. Later films end with their report instead.
- Not listened to: microwave "opposite ways" at 41 s (speech recognition heard "waves" under the music); toilet splash, gurgle and refill sounds.
