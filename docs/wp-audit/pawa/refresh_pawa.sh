#!/bin/bash
# Rebuild and push ALL Pawa drafts, then re-apply images + enhancer and verify on stored state.
# Fails loudly (set -e, no pipes). WordPress is sometimes slow, so create_pawa.py retries each write.
#   PAWA_DATE_W1=2026-10-14 PAWA_DATE_W2=2026-10-19 bash refresh_pawa.sh
set -euo pipefail
cd "$(dirname "$0")"
export PAWA_DATE_W1="${PAWA_DATE_W1:-2026-10-14}" PAWA_DATE_W2="${PAWA_DATE_W2:-2026-10-19}"
echo "== build";   python3 build_pawa.py --links > /tmp/pawa_build.log; tail -1 /tmp/pawa_build.log
echo "== update";  python3 create_pawa.py --update > /tmp/pawa_update.log; grep -c UPDATED /tmp/pawa_update.log
echo "== resync";  python3 resync_pawa.py > /tmp/pawa_resync.log; wc -l < /tmp/pawa_resync.log
echo "== enhance"
IDS=$(python3 -c "import json;print(' '.join(str(v) for v in json.load(open('ids_pawa.json')).values()))")
python3 ../enhance_post.py $IDS > /tmp/pawa_enhance.log; grep -c "OK (" /tmp/pawa_enhance.log
echo "== verify";  python3 verify_pawa.py --net > /tmp/pawa_verify.log; tail -3 /tmp/pawa_verify.log
echo "REFRESH COMPLETE"
