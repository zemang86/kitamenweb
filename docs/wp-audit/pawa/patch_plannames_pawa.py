#!/usr/bin/env python3
"""One-off, idempotent: replace the stale plan names in the PUBLISHED hub post (#apa_itu) with neutral descriptions.
Pawa renamed its plans on 2026-08-16 (Pawa On / Pawa Up / Pawa Up Tahunan) but its prerendered JSON-LD still says
Pawa Keluarga / Pawa Tahunan, so the posts describe plans by price and number of children instead.

    python3 patch_plannames_pawa.py
"""
import base64, json, os, re, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
ids = json.load(open(os.path.join(HERE, "ids_pawa.json")))
SWAPS = [("Pawa Keluarga (bulanan)", "Bulanan, sehingga 3 anak"), ("Pawa (bulanan)", "Bulanan, 1 anak"),
         ("Pawa Tahunan", "Tahunan, sehingga 3 anak")]


def req(url, data=None, method=None):
    last = None
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=H, method=method), timeout=150))
        except Exception as e:
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


for k, pid in ids.items():
    p = req(f"{B}/posts/{pid}?context=edit&_fields=content,status")
    if p["status"] != "publish":
        continue          # drafts are refreshed from the spec by create_pawa.py --update
    raw = p["content"]["raw"]
    new = raw
    for old, rep in SWAPS:
        new = new.replace(old, rep)
    if new == raw:
        continue
    req(f"{B}/posts/{pid}", data=json.dumps({"content": new}, ensure_ascii=False).encode(), method="POST")
    chk = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
    left = [o for o, _ in SWAPS if o in chk]
    print(f"{k:11s} #{pid} patched, stale names left: {left}")
print("done")
