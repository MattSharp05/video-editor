#!/bin/zsh
# draft.sh SCALE SAMPLES OUT [shots...]: every shot, one logged GPU call each, resumable
cd ${0:h}
sc=$1; sa=$2; out=$3; shift 3
shots=(${@:-$(python3 -c "import json;print(' '.join(r['id'] for r in json.load(open('shots.json'))['shots']))")})
for s in $shots; do ./b.sh draft scenes.py $s all $sc $sa $out --resume; done
