#!/usr/bin/env python3
"""Report where the superseded prize figures still appear in the live cluster."""
import os, sys, json, base64, urllib.request, re

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
IDS = [89651, 94031, 94032, 94033]
NEEDLES = ["941,746", "941746", "RM941", "257", "1,108,746"]

for pid in IDS:
    r = urllib.request.Request(f"{B}/posts/{pid}?context=edit&_fields=title,content,link", headers=H)
    p = json.load(urllib.request.urlopen(r, timeout=60))
    raw = p["content"]["raw"]
    print(f"\n=== #{pid} {p['title']['raw'][:60]}")
    for n in NEEDLES:
        hits = [m.start() for m in re.finditer(re.escape(n), raw)]
        if hits:
            print(f"  {n!r}: {len(hits)} hit(s)")
            for h in hits[:6]:
                ctx = re.sub(r"\s+", " ", raw[max(0, h - 90):h + 60])
                print(f"      ...{ctx}...")
