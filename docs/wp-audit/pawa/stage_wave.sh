#!/bin/bash
# Create a wave as PRIVATE drafts, attach banners, apply the enhancer and verify stored state.
#   PAWA_DATE_W3=2026-10-09 bash stage_wave.sh 3
set -euo pipefail
cd "$(dirname "$0")"
W="${1:?wave number}"
export PAWA_DATE_W1="${PAWA_DATE_W1:-2026-10-09}" PAWA_DATE_W2="${PAWA_DATE_W2:-2026-10-09}" PAWA_DATE_W3="${PAWA_DATE_W3:-2026-10-09}" PAWA_DATE_W4="${PAWA_DATE_W4:-2026-10-09}"
echo "== build";   python3 build_pawa.py > /tmp/pawa_build.log; tail -1 /tmp/pawa_build.log
echo "== create";  python3 create_pawa.py --wave "$W" > /tmp/pawa_create.log; grep -c "draft #" /tmp/pawa_create.log
echo "== attach";  python3 attach_pawa.py --wave "$W" > /tmp/pawa_attach.log; grep -c "fm_ok=True" /tmp/pawa_attach.log
IDS=$(python3 - <<PY
import json
a=json.load(open('articles_pawa.json')); i=json.load(open('ids_pawa.json'))
print(' '.join(str(v) for k,v in i.items() if a[k]['wave']==$W))
PY
)
echo "== enhance"; python3 ../enhance_post.py $IDS > /tmp/pawa_enhance.log; grep -c "OK (" /tmp/pawa_enhance.log
echo "== verify";  python3 verify_pawa.py --wave "$W" --net > /tmp/pawa_verify.log; tail -3 /tmp/pawa_verify.log
echo "STAGED wave $W"
