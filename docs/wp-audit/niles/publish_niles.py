#!/usr/bin/env python3
"""Publish the Niles sponsorship-pitch pair and assert the live permalink matches the JSON-LD.

The JSON-LD `mainEntityOfPage` was baked at build time as a dated permalink
(kitamen.my/2026/07/19/<slug>/). WordPress assigns the date segment at publish, so a post
published on a different day silently ends up with schema pointing at a URL that does not
exist -- the exact defect the spec calls out on the old #89076. Hence the assertion.
"""
import base64
import json
import os
import re
import sys
import urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def main():
    ids = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ids_niles.json")))
    bad = []
    for k, pid in ids.items():
        p = req(f"{B}/posts/{pid}", data=json.dumps({"status": "publish"}).encode(), method="POST")
        live = p["link"]
        raw = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S)
        schema = json.loads(blk.group(1))["mainEntityOfPage"]
        ok = live.rstrip("/") == schema.rstrip("/")
        print(f"{k:11s} #{pid} [{p['status']}] {live}")
        if not ok:
            bad.append(f"{k} #{pid}: live {live} != schema {schema}")
    print()
    if bad:
        print("PERMALINK MISMATCH -- schema points at URLs that do not exist:")
        for b in bad:
            print(" -", b)
        return 1
    print(f"all {len(ids)} published, permalinks match JSON-LD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
