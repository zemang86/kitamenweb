#!/usr/bin/env python3
"""Fix the one stale venue paragraph patch_pillar5.py missed on #89651.

patch_pillar5 asserted `"44 were held in shopping malls" not in new` and passed -- but
this paragraph writes the same figures a different way ("Shopping malls (44) and
community halls (40) ... roughly 10%"), so the guard sailed straight past it and the
prose ended up contradicting the chart directly above it (56 / 28 / 14%).

Caught by rendering the live page and looking at it. The lesson is the guard: asserting
that one PHRASING is gone does not prove the FIGURE is gone. This script re-checks by
number, not by sentence -- see the assertions at the end.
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

OLD = ("<p><strong>Shopping malls (44) and community halls (40) together host 84 events — a third of all "
       "physical grassroots esports in Malaysia.</strong> Purpose-built esports hubs and gaming lounges "
       "account for roughly 10%. The logic is plain enough on both sides: malls want the footfall a "
       "tournament brings, and a <em>dewan</em> is cheap or free if you know the right people at the local "
       "council.</p>")

NEW = (f"<p><strong>Shopping malls ({VC['mall']}) and standalone community halls ({VC['dewan']}) together "
       f"host {C['mall_dewan']} events — a third of all physical grassroots esports in Malaysia.</strong> "
       f"Purpose-built esports hubs and gaming lounges account for {VC['esports']} ({C['built_pct']}%). The "
       "logic is plain enough on both sides: malls want the footfall a tournament brings, and a <em>dewan</em> "
       "is cheap or free if you know the right people at the local council.</p>")


def req(url, data=None, method=None):
    h = dict(H)
    if data:
        h["Content-Type"] = "application/json"
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=60))


def stale_figures(html):
    """Any surviving old venue figure, however it is phrased. Prose only -- the chart is derived."""
    prose = re.sub(r'<figure class="km-chart">.*?</figure>', "", html, flags=re.S)
    bad = []
    for pat in (r"malls \(44\)", r"halls \(40\)", r"44 were held", r"\b40 in community halls\b",
                r"roughly 10%", r"about 10 per cent", r"Categories overlap",
                r"66 of the 372", r"Malay-named events</td><td>66"):
        if re.search(pat, prose, re.I):
            bad.append(pat)
    return bad


def main():
    post = req(f"{B}/posts/{PID}?context=edit&_fields=content,status")
    raw, status = post["content"]["raw"], post["status"]

    assert raw.count(OLD) == 1, f"anchor found {raw.count(OLD)}x, expected 1"
    new = raw.replace(OLD, NEW)

    assert not stale_figures(new), f"stale figures survive: {stale_figures(new)}"
    assert new.count("application/ld+json") == 2, "JSON-LD blocks must survive"
    for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S):
        json.loads(blk)
    assert new.count('class="km-chart"') == raw.count('class="km-chart"'), "chart count changed"
    assert "km-enhance" in new, "UI block must survive"

    req(f"{B}/posts/{PID}", data=json.dumps({"content": new, "status": status}).encode(), method="POST")

    v = req(f"{B}/posts/{PID}?context=edit&_fields=content")["content"]["raw"]
    print("--- verify pillar prose")
    print(f"  malls ({VC['mall']}) / halls ({VC['dewan']}) stored:",
          f"Shopping malls ({VC['mall']})" in v and f"community halls ({VC['dewan']})" in v)
    print(f"  purpose-built {VC['esports']} ({C['built_pct']}%) stored:",
          f"account for {VC['esports']} ({C['built_pct']}%)" in v)
    print("  stale figures remaining:", stale_figures(v) or "NONE")
    print("  charts:", v.count('class="km-chart"'), "| ld+json:", v.count("application/ld+json"))


if __name__ == "__main__":
    main()
