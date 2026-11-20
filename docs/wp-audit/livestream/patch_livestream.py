#!/usr/bin/env python3
"""Patch one exact string in both stored DRAFTS, in place, keeping what attach_og.py and
enhance_post.py added (the banner, the JSON-LD image sync, the km-enhance block).

    python3 patch_livestream.py en "old" "new"   # each pair once per post; refuses anything live
    python3 patch_livestream.py bm "old" "new"

Rebuilding and re-creating would drop those additions, so a sentence change after creation goes
through here. build_livestream.py must carry the same change, so a rebuild matches what's stored.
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


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def main(lang, old, new):
    pid = json.load(open("ids_livestream.json"))[f"livestream_{lang}"]
    p = req(f"{B}/posts/{pid}?context=edit")
    assert p["status"] == "draft", f"#{pid} is {p['status']}: patch drafts only"
    raw = p["content"]["raw"]
    n = raw.count(old)
    assert n == 1, f"#{pid}: expected the old text once, found {n}"
    out = req(f"{B}/posts/{pid}", data=json.dumps({"content": raw.replace(old, new)}).encode(), method="POST")
    back = req(f"{B}/posts/{pid}?context=edit")["content"]["raw"]
    assert back.count(new) == 1 and back.count(old) == (1 if old in new else 0), f"#{pid}: stored text doesn't match"
    print(f"#{pid} [{out['status']}] patched")


if __name__ == "__main__":
    main(*sys.argv[1:4])
