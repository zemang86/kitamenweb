#!/bin/bash
# Re-push the reviewed text of every DRAFT (wave 3 + wave 4), create any new draft, attach banners to new ones,
# restore JSON-LD images, re-apply the enhancer and verify stored state + public HTML. Published posts are never touched.
set -euo pipefail
cd "$(dirname "$0")"
export PAWA_DATE_W1="${PAWA_DATE_W1:-2026-10-09}" PAWA_DATE_W2="${PAWA_DATE_W2:-2026-10-09}" PAWA_DATE_W3="${PAWA_DATE_W3:-2026-10-09}" PAWA_DATE_W4="${PAWA_DATE_W4:-2026-10-09}"
echo "== build";    python3 build_pawa.py > /tmp/pawa_build.log; tail -1 /tmp/pawa_build.log
echo "== banners";  bash gen_banners.sh > /tmp/pawa_banners.log; tail -1 /tmp/pawa_banners.log
echo "== update w3"; python3 create_pawa.py --wave 3 --update > /tmp/pawa_u3.log; grep -c UPDATED /tmp/pawa_u3.log
MISSING=$(python3 - <<'PY'
import json
a=json.load(open('articles_pawa.json')); i=json.load(open('ids_pawa.json'))
print(','.join(k for k,v in a.items() if v['wave']==4 and k not in i))
PY
)
if [ -n "$MISSING" ]; then
  echo "== create new ($MISSING)"; python3 create_pawa.py --wave 4 --only "$MISSING" > /tmp/pawa_c4.log; tail -2 /tmp/pawa_c4.log
  echo "== attach new";           python3 attach_pawa.py --wave 4 --only "$MISSING" > /tmp/pawa_a4.log; grep -c "fm_ok=True" /tmp/pawa_a4.log
fi
echo "== update w4"; python3 create_pawa.py --wave 4 --update > /tmp/pawa_u4.log; grep -c UPDATED /tmp/pawa_u4.log
echo "== resync";   python3 resync_pawa.py > /tmp/pawa_resync.log; grep -c "image ->" /tmp/pawa_resync.log
IDS=$(python3 - <<'PY'
import json
a=json.load(open('articles_pawa.json')); i=json.load(open('ids_pawa.json'))
print(' '.join(str(v) for k,v in i.items() if a[k]['wave'] in (3,4)))
PY
)
echo "== enhance";  python3 ../enhance_post.py $IDS > /tmp/pawa_enhance.log; grep -c "OK (" /tmp/pawa_enhance.log
echo "== verify w3"; python3 verify_pawa.py --wave 3 --net > /tmp/pawa_v3.log; tail -2 /tmp/pawa_v3.log
echo "== verify w4"; python3 verify_pawa.py --wave 4 --net > /tmp/pawa_v4.log; tail -2 /tmp/pawa_v4.log
echo "RESTAGE COMPLETE"
