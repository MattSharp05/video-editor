#!/usr/bin/env bash
# Physika trial (2026-12-17): bake the same 20,175-piece tower with Blender's solver and with
# Physika, render both, make a side-by-side, and log how long every step took.
# Run on the Mac mini from the video-editor repo root:   bash lab/physika-test/run.sh
# Options (env): BLENDER=/path/to/Blender  TINY=1 (4-frame smoke test)  SCENE=tower-split
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/out"                      # git-ignored (lab/*/out/)
SRC="$OUT/physika-src"
COMMIT=3839fdf5ff4355f6e8565391acdcc2ee122d8af1   # physika 0.2.1, read on 2026-12-17
SCENE="${SCENE:-tower-split}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"  # app binary, not the symlink
LOG="$OUT/timing.jsonl"
mkdir -p "$OUT"

command -v uvx >/dev/null || { echo "Needs uv (brew install uv)"; exit 1; }
command -v ffmpeg >/dev/null || { echo "Needs ffmpeg (brew install ffmpeg)"; exit 1; }
[ -x "$BLENDER" ] || { echo "Blender not found at $BLENDER; set BLENDER=..."; exit 1; }

step() {  # step NAME CMD... : run, time, append one JSON line
  local name="$1"; shift
  echo "== $name"
  local t0=$(python3 -c 'import time;print(time.time())')
  local status=0
  "$@" 2>&1 | tee "$OUT/$name.log" || status=$?
  local t1=$(python3 -c 'import time;print(time.time())')
  python3 -c "import json,sys;print(json.dumps({'step':sys.argv[1],'seconds':round(float(sys.argv[3])-float(sys.argv[2]),1),'exit':int(sys.argv[4])}))" \
    "$name" "$t0" "$t1" "$status" | tee -a "$LOG"
  return $status
}

# Machine record
python3 - "$BLENDER" > "$OUT/machine.json" <<'PY'
import json, platform, subprocess, sys, os
v = subprocess.run([sys.argv[1], "--version"], capture_output=True, text=True).stdout.splitlines()[0]
cpu = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
print(json.dumps({"blender": v, "cpu": cpu, "cores": os.cpu_count(), "os": platform.platform()}, indent=1))
PY
cat "$OUT/machine.json"

[ -d "$SRC" ] || git clone https://github.com/voyager-so/physika "$SRC"
git -C "$SRC" checkout -q "$COMMIT"

step install uvx physika@0.2.1 install-blender --blender "$BLENDER"
step doctor uvx physika@0.2.1 doctor --blender "$BLENDER" --json

TINYFLAG=(); [ "${TINY:-0}" = 1 ] && TINYFLAG=(--tiny)
RENDERS="$OUT/renders"
cd "$SRC"
for engine in blender physika; do
  rm -rf "$RENDERS/$SCENE/$engine"
  step "bake-$engine" "$BLENDER" -b --disable-autoexec --python-exit-code 1 \
    -P examples/run.py -- "$SCENE" "$engine" --output "$RENDERS" "${TINYFLAG[@]}"
done
[ "${TINY:-0}" = 1 ] && { echo "Tiny run done; results in $RENDERS"; exit 0; }

export BLENDER
for engine in blender physika; do
  step "film-$engine" python3 examples/film.py "$RENDERS/$SCENE/$engine"
done
step split python3 examples/split.py "$RENDERS/$SCENE"

echo; echo "Timings:"; cat "$LOG"
echo "Bake results:"; for e in blender physika; do echo "$e: $(cat "$RENDERS/$SCENE/$e/result.json")"; done
echo "Video: $(ls "$RENDERS/$SCENE"/*.mp4 2>/dev/null)"
