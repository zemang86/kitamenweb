#!/usr/bin/env python3
"""Rewrite each PUBLISHED Pawa post's Related block to the final cross-link map (REL_FINAL),
using the REAL permalinks. Run after a later wave goes live so earlier posts link forward.

    python3 relate_pawa.py            # dry run: shows what would change
    python3 relate_pawa.py --apply
"""
import base64
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_pawa as BP  # noqa: E402  (builds ARTS; prints nothing on import)

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
BLOCK = re.compile(r"(<h3>(?:Artikel Berkaitan|Related Articles)</h3>\s*<ul>)(.*?)(</ul>)", re.S)


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def main():
    apply = "--apply" in sys.argv
    ids = json.load(open(os.path.join(HERE, "ids_pawa.json")))
    live = {}
    for k, pid in ids.items():
        q = req(f"{B}/posts/{pid}?_fields=link,status")
        if q["status"] == "publish":
            live[k] = q["link"]
    print("published:", sorted(live))
    for k in live:
        want = [x for x in BP.REL_FINAL[k] if x in live][:16 if k == "apa_itu" else 5]
        lis = "\n".join(f'      <li><a href="{live[x]}">{BP.ARTS[x]["rel_title"]}</a></li>' for x in want)
        raw = req(f"{B}/posts/{ids[k]}?context=edit&_fields=content")["content"]["raw"]
        m = BLOCK.search(raw)
        assert m, f"{k}: no Related block"
        new = raw[:m.start(2)] + "\n" + lis + "\n    " + raw[m.end(2):]
        changed = new != raw
        print(f"{k:11s} related -> {want}  {'(changed)' if changed else '(same)'}")
        if apply and changed:
            req(f"{B}/posts/{ids[k]}", data=json.dumps({"content": new}).encode(), method="POST")
    if not apply:
        print("\ndry run; pass --apply to write")


if __name__ == "__main__":
    main()
