#!/usr/bin/env bash
# Make a working copy of the 3D science shorts kit with our blocks registered.
# The vendored kit stays untouched. Usage: ours/install.sh DEST   (then run the kit's scripts from DEST)
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; kit="$here/../3d-science-shorts"; dest="${1:?destination folder}"
rm -rf "$dest"; cp -r "$kit" "$dest"; rm -rf "$dest/scripts/__pycache__"
cp "$here"/blocks/*.js "$dest/renderer/blocks/"
stage="$dest/renderer/blocks/stage.js"
sed -i "s#import \* as clinic from './clinic.js';#import * as clinic from './clinic.js';\nimport * as savanna from './giraffe.js';#" "$stage"
sed -i "s#registry(\[coast,crew,machines,clinic\])#registry([coast,crew,machines,clinic,savanna])#" "$stage"
grep -q "savanna" "$stage" && echo "Kit with our blocks at $dest"
