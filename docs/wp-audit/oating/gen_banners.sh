#!/bin/bash
# Regenerate the six OATING cluster OG banners. Run from docs/wp-audit/.
#
# og_gen.py takes: OUT.png EYEBROW HEADLINE SUBLINE TAG
# The 5th argument is a TAG, not a domain -- the footer already prints "kitamen.my" next to
# the wordmark, so passing a domain or "#KITAMEN" there renders the brand twice.
#
# Keep headlines to roughly two lines. The layout auto-fits up to three, but a third line
# consumes the subline's vertical space and the subline silently disappears.
#
# The tag must also differ from the eyebrow, or the banner prints the same phrase twice.
set -e
O=oating/banners
mkdir -p "$O"

python3 og_gen.py $O/what-if-oating-malaysian-esports-2026-og.png \
  "THOUGHT EXPERIMENT" "What If OATING Entered Esports?" \
  "An oat milk brand's route in — via the counter, not the jersey" "F&B x ESPORTS"

python3 og_gen.py $O/bagaimana-jika-oating-esukan-malaysia-2026-og.png \
  "EKSPERIMEN PEMIKIRAN" "Bagaimana Jika OATING Masuk Esukan?" \
  "Laluan jenama susu oat — melalui kaunter, bukan jersi" "F&B x ESUKAN"

python3 og_gen.py $O/esports-energy-drinks-malaysia-2026-og.png \
  "INDUSTRY INSIGHTS" "The Energy Drink Default" \
  "What Malaysian esports venues actually pour in 2026" "F&B x ESPORTS"

python3 og_gen.py $O/minuman-tenaga-esukan-malaysia-2026-og.png \
  "ANALISIS INDUSTRI" "Tetapan Lalai Minuman Tenaga" \
  "Apa yang venue esukan Malaysia sebenarnya hidang" "F&B x ESUKAN"

python3 og_gen.py $O/esports-venue-drinks-menu-malaysia-2026-og.png \
  "VENUE OPERATIONS" "The Venue Drinks Menu" \
  "10 things to get right in Malaysia, 2026" "F&B x ESPORTS"

python3 og_gen.py $O/menu-minuman-venue-esukan-malaysia-2026-og.png \
  "OPERASI VENUE" "Menu Minuman Venue Esukan" \
  "10 perkara perlu betul di Malaysia, 2026" "F&B x ESUKAN"

echo "done -> $O"
