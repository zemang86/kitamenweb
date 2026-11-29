#!/bin/zsh
# Screenshot a lab page's 3D stage in several states, then stitch a contact sheet.
#
#   stage-shots.sh <route> <out-dir> <tag> <cols> <query> [<query> ...]
#
#   stage-shots.sh /lab/controller /tmp/shots form 2 \
#     "finish=white" "finish=white&yaw=0.6&pitch=0.95" "finish=white&p=1" "finish=black&wire=1"
#
# Each query is one state (the lab page reads its state from the URL). The stage element
# (class "lab-stage") is stretched over the whole viewport, so every frame is the 3D view only.
# Writes <out-dir>/<tag>-<n>.png and the contact sheet <out-dir>/<tag>.png. Prints console errors.
#
# Env: VW/VH viewport (default 1100x760), CELL contact-sheet cell width (default 760),
#      STAGE the stage selector (default .lab-stage), WAIT ms after load (default 2200),
#      PLAYWRIGHT_DIR if Playwright is not in the default place (see scripts/qa/shot.mjs).
# Needs the dev server on :3000. Run from anywhere; it uses the repo's scripts/qa helpers.
set -e
repo=${0:A:h:h:h:h:h}   # .claude/skills/device-3d/scripts -> repo root
route=$1; out=$2; tag=$3; cols=$4; shift 4
stage=${STAGE:-.lab-stage}
mkdir -p $out
jobs="["; n=0; files=()
for q in "$@"; do
  n=$((n+1)); f="$out/$tag-$n.png"; files+=($f)
  [[ $n -gt 1 ]] && jobs+=","
  jobs+="{\"url\":\"$route?$q\",\"w\":${VW:-1100},\"h\":${VH:-760},\"settle\":3000,\"css\":\"$stage{position:fixed!important;inset:0!important;height:100vh!important;z-index:9999;border:0!important;border-radius:0!important}$stage p{display:none}\",\"shots\":[{\"y\":0,\"out\":\"$f\",\"wait\":${WAIT:-2200}}]}"
done
jobs+="]"
cd $repo && node scripts/qa/shot.mjs "$jobs" && node scripts/qa/montage.mjs $out/$tag.png $cols ${CELL:-760} $files
echo "contact sheet: $out/$tag.png"
