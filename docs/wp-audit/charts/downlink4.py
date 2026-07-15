#!/usr/bin/env python3
"""Wire the pillar (#89651) down to the batch-3 spokes: contextual inline links + Related entries.

Anchors are matched against prose only. Each swap asserts a unique match so a chart's
<desc> or a table cell can never be edited by accident.
"""
import os, re, json, base64, urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
PID = 89651

A2 = "https://kitamen.my/2026/07/15/call-of-duty-mobile-tournament-malaysia-2026/"
A3 = "https://kitamen.my/2026/07/15/esports-prize-money-malaysia-2026/"
A9 = "https://kitamen.my/2026/07/15/when-are-esports-tournaments-malaysia-2026/"

SWAPS = [
    # A3 -- on the total prize money paragraph
    ("<p>Across the entire grassroots year, the total prize money on offer was <strong>RM932,046</strong> — less than a single mid-tier professional circuit pays out in a season.",
     f'<p>Across the entire grassroots year, the total prize money on offer was <strong>RM932,046</strong> — less than a single mid-tier professional circuit pays out in a season, and <a href="{A3}">distributed far more unevenly than that total suggests</a>.'),
    # A9 -- on the weekend paragraph
    ("<p>At the weekend, overwhelmingly. <strong>306 of 372 events — 82% — start between Friday and Sunday</strong>, with Saturday taking the single largest share. Roughly half are single-day events.</p>",
     f'<p>At the weekend, overwhelmingly. <strong>306 of 372 events — 82% — start between Friday and Sunday</strong>, with Saturday taking the single largest share — <a href="{A9}">159 tournaments on Saturdays alone</a>. Roughly half are single-day events.</p>'),
    # A2 -- on the zero-grassroots-titles paragraph (its exact thesis). Anchored in prose:
    # every other mention of these titles lives inside a chart's <desc>/SVG text.
    ("Free Fire is the starkest case of all: it looks enormous nationally, but across the whole of 2026 we found just <strong>two community events</strong> against six professional ones.</p>",
     "Free Fire is the starkest case of all: it looks enormous nationally, but across the whole of 2026 we found "
     f'just <strong>two community events</strong> against six professional ones — <a href="{A2}">the full sold-versus-played breakdown is here</a>.</p>'),
]

REL_OLD = '<h3>Related Knowledgebase Articles</h3>\n    <ul>\n      <li><a href="https://kitamen.my/2026/07/15/esports-by-state-malaysia-2026/">'
REL_NEW = ('<h3>Related Knowledgebase Articles</h3>\n    <ul>\n'
           f'      <li><a href="{A3}">The RM1,950 Scene: What Malaysian Esports Actually Pays</a></li>\n'
           f'      <li><a href="{A9}">The Weekend Sport: 82% of Malaysian Esports Runs Friday to Sunday</a></li>\n'
           f'      <li><a href="{A2}">Call of Duty Mobile, Free Fire and the Games Malaysia Is Sold but Never Plays</a></li>\n'
           '      <li><a href="https://kitamen.my/2026/07/15/esports-by-state-malaysia-2026/">')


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

    for old, rep in SWAPS:
        assert new.count(old) == 1, f"anchor not unique ({new.count(old)}x): {old[:70]!r}"
        new = new.replace(old, rep)

    assert new.count(REL_OLD) == 1, "Related list head not found"
    new = new.replace(REL_OLD, REL_NEW)

    for u in (A2, A3, A9):
        assert u in new, f"downlink missing: {u}"
    assert new.count('application/ld+json') == 2, "JSON-LD blocks must survive"
    for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S):
        json.loads(blk)
    assert "km-enhance" in new, "UI block must survive"

    req(f"{B}/posts/{PID}", data=json.dumps({"content": new, "status": status}).encode(), method="POST")

    v = req(f"{B}/posts/{PID}?context=edit&_fields=content")["content"]["raw"]
    print("\n--- verify pillar")
    for lab, u in (("A2", A2), ("A3", A3), ("A9", A9)):
        print(f"  {lab} linked: {v.count(u)}x")
    print("  ld+json:", v.count("application/ld+json"))


if __name__ == "__main__":
    main()
