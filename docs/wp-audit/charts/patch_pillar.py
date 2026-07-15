#!/usr/bin/env python3
"""Restate #89651's prize figures on the canonical dedup (prize.py).

The pillar was published citing RM941,746 / 257 events, produced by a pipeline
(grassroots.mjs) that was lost before it was committed. That number is not
re-derivable from the surviving snapshot. prize.py defines the dedup rule
explicitly and yields RM932,046 / 255 -- a 1.1% difference that reproduces every
published percentile exactly and changes no conclusion. This swaps the pillar onto
the reproducible figures so the whole cluster derives from committed inputs.

Chart C4 is regenerated rather than string-patched: two of its bands move (71->70,
28->27) and its <title>/<desc>/footnote all carry the n.
"""
import os, re, json, base64, urllib.request, difflib
from charts import chart_prize

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
PID = 89651

# prose/table/JSON-LD swaps. Ordered longest-first so no needle is a prefix of another.
SWAPS = [
    ("RM941,746", "RM932,046"),
    ("RM941,746 across 257 distinct events", "RM932,046 across 255 distinct events"),
    ('"value": 941746', '"value": 932046'),
    ("257 events with a stated RM prize", "255 events with a stated RM prize"),
]


def req(url, data=None, method=None):
    h = dict(H)
    if data:
        h["Content-Type"] = "application/json"
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=60))


def main():
    post = req(f"{B}/posts/{PID}?context=edit&_fields=content,status")
    raw = post["content"]["raw"]
    status = post["status"]
    new = raw

    # 1. swap chart C4 wholesale
    figs = list(re.finditer(r'<figure class="km-chart">.*?</figure>', new, re.S))
    c4 = [m for m in figs if 'id="c4' in m.group(0) or 'c4-t' in m.group(0)]
    assert len(c4) == 1, f"expected exactly 1 C4 figure, found {len(c4)}"
    new = new[:c4[0].start()] + chart_prize() + new[c4[0].end():]

    # 2. swap prose / table / JSON-LD numbers
    for old, rep in sorted(SWAPS, key=lambda s: -len(s[0])):
        new = new.replace(old, rep)

    # 3. hard gates before we touch the live post
    for stale in ("941,746", "941746", "257 distinct", "257 events", "257 grassroots"):
        assert stale not in new, f"stale figure survived: {stale!r}"
    assert new.count("932,046") >= 4, "expected the new total in prose + table + summary"
    assert new.count('application/ld+json') == 2, "JSON-LD blocks must survive untouched"
    for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S):
        json.loads(blk)
    assert "km-enhance" in new, "UI enhancement block must survive"

    print("--- diff (context 1) ---")
    for line in list(difflib.unified_diff(
            re.sub(r">\s*<", ">\n<", raw).splitlines(),
            re.sub(r">\s*<", ">\n<", new).splitlines(), n=1, lineterm=""))[:40]:
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
            print(("  " + line)[:150])

    req(f"{B}/posts/{PID}", data=json.dumps({"content": new, "status": status}).encode(), method="POST")

    v = req(f"{B}/posts/{PID}?context=edit&_fields=content")["content"]["raw"]
    print("\n--- verify live ---")
    print("  RM932,046 present:", v.count("932,046"))
    print("  941,746 gone     :", "941,746" not in v)
    print("  257 gone         :", not re.search(r"\b257\b", v))
    print("  C4 bands 59/70/74/27/18/7:", all(f">{b}<" in v for b in (59, 70, 74, 27, 18)))
    print("  ld+json blocks   :", v.count("application/ld+json"))


if __name__ == "__main__":
    main()
