#!/usr/bin/env python3
"""Move both stored DRAFTS from one baked publish date to another, in place.

    python3 redate_livestream.py 2026-12-16 2026-11-20

Rewrites exactly what the date drives (build_livestream.py render + jsonld): the three ISO dates
(itemprop datePublished, JSON-LD datePublished and dateModified), the dated permalink in
mainEntityOfPage, and the byline month. Asserts each count first, so anything unexpected stops
it. Keeps the banner, image sync and enhancement. Rebuild with the same PUBLISH_DATE so
articles_livestream.json matches what's stored.
"""
import base64
import json
import os
import sys
import urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
      "October", "November", "December"]
MS = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September", "Oktober",
      "November", "Disember"]


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def month(iso, names):
    y, m, _ = iso.split("-")
    return f"&#8226; {names[int(m) - 1]} {y}"


def main(old, new):
    ids = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ids_livestream.json")))
    for k, pid in ids.items():
        names = MS if k.endswith("_bm") else EN
        p = req(f"{B}/posts/{pid}?context=edit")
        assert p["status"] == "draft", f"#{pid} is {p['status']}: redate drafts only"
        raw = p["content"]["raw"]
        swaps = [(old, new, 3), (old.replace("-", "/") + "/", new.replace("-", "/") + "/", 1),
                 (month(old, names), month(new, names), 1)]
        for o, n, want in swaps:
            got = raw.count(o)
            assert got == want, f"#{pid}: {o!r} x{got}, expected {want}"
            raw = raw.replace(o, n)
        req(f"{B}/posts/{pid}", data=json.dumps({"content": raw}).encode(), method="POST")
        back = req(f"{B}/posts/{pid}?context=edit")["content"]["raw"]
        assert old not in back and back.count(new) == 3, f"#{pid}: stored text doesn't match"
        print(f"#{pid} [draft] {old} -> {new}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
