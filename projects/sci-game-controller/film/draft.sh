#!/bin/zsh
# draft.sh [SHOTS...]: the whole film at third size, one lock turn per shot, resumable (finished frames kept)
cd ${0:h}
S=(${@:-$(python3 -c "import json;print(' '.join(s['id'] for s in json.load(open('shots.json'))['shots']))")})
for s in $S; do ./r.sh "draft $s" --shot $s --frames all --scale 33 --samples 10 --resume --out ${OUT:-out/draft}; done
