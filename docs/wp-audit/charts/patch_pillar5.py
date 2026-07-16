#!/usr/bin/env python3
"""Restate the pillar's venue + language figures (#89651) to the reproducible ones.

WHY
---
§5.5/§5.7 of the handoff doc -- and the numbers the pillar published from them -- came
from grassroots.mjs, which was lost before it was committed. No principled rule
reproduces them:

  venues:  the published "44 malls / 40 dewan" is not reachable by any keyword rule
           (candidates land at 36/43/48/59 purely on word choice). venues.py replaces
           the guesswork with a curated 243-venue map, one category each, classified by
           the HOST that lent the room -> 56 malls / 28 standalone dewan. The headline
           is untouched: malls + dewan = 84 = a third of the 265 physical events.
  language: the doc's own five markers give 51, not 66. language.py counts an event as
           Malay-named when its TOURNAMENT-TYPE NOUN is Malay -> 77 (21%), immune to the
           "Negeri Sembilan" place-name trap that inflates naive matching to 98.

Same policy as the prize restatement: never leave an unreproducible number load-bearing.
No conclusion changes anywhere.

Every swap asserts a unique match against prose, so a chart's <desc> or a table cell can
never be edited by accident. Post status is preserved.
"""
import base64
import json
import os
import re
import urllib.request

from cuts5 import O as C

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
PID = 89651

VC = {k: n for k, n, _p in C["venue_counts"]}
A6 = "https://kitamen.my/2026/07/15/esports-venue-malaysia-2026/"
A8 = "https://kitamen.my/2026/07/15/kejohanan-esukan-bahasa-malaysia-2026/"
A10 = "https://kitamen.my/2026/07/15/women-esports-malaysia-2026/"

# (anchor, replacement, expected_count). The venue FAQ answer appears TWICE -- once in the
# visible <h3>/<p> and once in the JSON-LD mainEntity answer. Both must move together or
# FAQ parity breaks, so the count is explicit rather than assumed to be 1.
SWAPS = [
    # --- the FAQ answer carrying the venue split (visible + JSON-LD)
    ("Mostly in borrowed rooms. Of 265 physical events, 44 were held in shopping malls and 40 in "
     "community halls (dewan) — together a third of the scene. Purpose-built esports hubs hosted "
     "about 10 per cent, university campuses 24 events",
     f"Mostly in borrowed rooms. Of {C['phys_n']} physical events, {VC['mall']} were held in shopping "
     f"malls and {VC['dewan']} in standalone community halls (dewan) — {C['mall_dewan']} together, a "
     f"third of the scene. Purpose-built esports hubs hosted {VC['esports']} ({C['built_pct']} per cent), "
     f"university and college campuses {VC['campus']} events", 2),
    # --- the Malay-language stat line
    ("<strong>66 of the 372 grassroots events — 18% — are named in Bahasa Malaysia</strong>",
     f"<strong>{C['malay_n']} of the {C['grass_n']} grassroots events — {C['malay_pct']}% — are named "
     f"in Bahasa Malaysia</strong>", 1),
    # --- the stat table row
    ("<tr><td>Malay-named events</td><td>66 (18%)</td><td>name-pattern match</td></tr>",
     f"<tr><td>Malay-named events</td><td>{C['malay_n']} ({C['malay_pct']}%)</td>"
     "<td>name-pattern match</td></tr>", 1),
]

# Contextual downlinks to the three new spokes, anchored in prose.
LINKS = [
    # A6 -- on the venue section's prose, not the chart caption (which C6 regenerates)
    ("In borrowed rooms. Of the 265 physical events, the two biggest venue categories are not "
     "esports venues at all.",
     f'In borrowed rooms. Of the {C["phys_n"]} physical events, the two biggest venue categories are '
     f'not esports venues at all — and <a href="{A6}">the long tail runs through car showrooms, cafes '
     'and three mosques</a>.', 1),
    # A10 -- on the women's stat line
    ("<strong>Women-specific events: 8 of 372, or 2.2%</strong>",
     f'<strong>Women-specific events: <a href="{A10}">8 of 372, or 2.2%</a></strong>', 1),
    # A8 -- on the Malay-language section's own thesis sentence
    ("This is a whole parallel tier that English-only coverage never sees:",
     f'This is <a href="{A8}">a whole parallel tier that English-only coverage never sees</a>:', 1),
]

REL_OLD = ('<h3>Related Knowledgebase Articles</h3>\n    <ul>\n'
           '      <li><a href="https://kitamen.my/2026/07/15/esports-prize-money-malaysia-2026/">')
REL_NEW = ('<h3>Related Knowledgebase Articles</h3>\n    <ul>\n'
           f'      <li><a href="{A6}">Where Malaysia Plays: Malls, Dewan, and the Venue Problem</a></li>\n'
           f'      <li><a href="{A8}">Kejohanan, Piala, Liga: Separuh Esukan Malaysia yang Berbahasa Melayu</a></li>\n'
           f'      <li><a href="{A10}">8 Women\'s Events out of 372</a></li>\n'
           '      <li><a href="https://kitamen.my/2026/07/15/esports-prize-money-malaysia-2026/">')


def req(url, data=None, method=None):
    h = dict(H)
    if data:
        h["Content-Type"] = "application/json"
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=60))


def main():
    post = req(f"{B}/posts/{PID}?context=edit&_fields=content,status")
    raw, status = post["content"]["raw"], post["status"]
    new = raw

    for old, rep, want in SWAPS + LINKS:
        assert new.count(old) == want, f"anchor found {new.count(old)}x, expected {want}: {old[:70]!r}"
        new = new.replace(old, rep)

    # C6 is regenerated wholesale from venues.py -- the old figure had 44/40 baked into its
    # bars, labels and <desc>, so patching prose alone would leave the chart contradicting it.
    import charts
    old_fig = re.search(r'<figure class="km-chart">(?:(?!</figure>).)*?by venue type, 2026.*?</figure>',
                        new, re.S)
    assert old_fig, "venue chart (C6) not found on the pillar"
    new = new.replace(old_fig.group(0), charts.chart_venue())

    assert new.count(REL_OLD) == 1, "Related list head not found"
    new = new.replace(REL_OLD, REL_NEW)

    # the Malay-language paragraph must now agree with the spoke
    assert "66 of the 372" not in new and "66 (18%)" not in new, "a stale Malay figure survived"
    assert "44 were held in shopping malls" not in new, "the stale mall figure survived"
    for u in (A6, A8, A10):
        assert u in new, f"downlink missing: {u}"
    assert "Categories overlap" not in new, "the old overlapping-categories caveat survived"
    assert f"{VC['mall']} were held in shopping malls" in new, "new mall figure missing"
    assert new.count("application/ld+json") == 2, "JSON-LD blocks must survive"
    for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S):
        json.loads(blk)
    assert "km-enhance" in new, "UI block must survive"
    assert new.count('class="km-chart"') == raw.count('class="km-chart"'), "chart count changed"

    req(f"{B}/posts/{PID}", data=json.dumps({"content": new, "status": status}).encode(), method="POST")

    v = req(f"{B}/posts/{PID}?context=edit&_fields=content")["content"]["raw"]
    print("--- verify pillar")
    print(f"  malls {VC['mall']} / dewan {VC['dewan']} stored:",
          f"{VC['mall']} were held in shopping malls" in v)
    print(f"  malay {C['malay_n']} ({C['malay_pct']}%) stored:", f"{C['malay_n']} of the {C['grass_n']}" in v)
    print("  stale 44/66 gone:", "44 were held" not in v and "66 of the 372" not in v)
    for lab, u in (("A6", A6), ("A8", A8), ("A10", A10)):
        print(f"  {lab} linked: {v.count(u)}x")
    print("  ld+json:", v.count("application/ld+json"), "| charts:", v.count('class="km-chart"'))


if __name__ == "__main__":
    main()
