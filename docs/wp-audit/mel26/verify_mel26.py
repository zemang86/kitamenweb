#!/usr/bin/env python3
"""Gate the MEL26 drafts on what WordPress actually STORED, not on the local build.

Verifying the builder's output proves nothing about the post: WordPress texturizes
punctuation, the enhancer rewrites the wrapper, and attach_og edits the JSON-LD image.
Every check here re-reads the post over REST.
"""
import base64
import html
import json
import os
import re
import sys
import urllib.request

from cuts_mel26 import O as C

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
IDS = json.load(open("ids_mel26.json"))
LANG = {"en": "en", "bm": "ms"}


def req(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))


def check(k, pid):
    p = req(f"{B}/posts/{pid}?context=edit&_fields=id,slug,status,title,content,meta,featured_media,link")
    h = p["content"]["raw"]
    bad = []

    blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
    if not blk:
        return [f"{k}: NO JSON-LD"], p
    ld = json.loads(blk.group(1))

    # FAQ parity against the STORED markup, entity-decoded (wptexturize curls the visible
    # heading but never the JSON-LD, which is exactly how parity silently breaks).
    onpage = [html.unescape(q) for q in re.findall(r"<h3>([^<]*\?)</h3>", h)]
    names = [q["name"] for q in ld["mainEntity"]]
    if onpage != names:
        bad.append(f"{k}: FAQ parity\n  page={onpage}\n  ld  ={names}")

    if ld.get("inLanguage") != LANG[k]:
        bad.append(f"{k}: inLanguage {ld.get('inLanguage')!r} != {LANG[k]!r}")
    if not str(ld.get("image", "")).endswith("-og.png"):
        bad.append(f"{k}: JSON-LD image not synced ({ld.get('image')})")
    if "Dataset" in json.dumps(ld):
        bad.append(f"{k}: a Dataset node crept in (GSC flagged this before)")
    if not p["featured_media"]:
        bad.append(f"{k}: no featured image")

    md = p["meta"].get("_yoast_wpseo_metadesc", "")
    if not 140 <= len(md) <= 160:
        bad.append(f"{k}: metadesc {len(md)} chars")
    if not p["meta"].get("_yoast_wpseo_focuskw"):
        bad.append(f"{k}: no focus keyword")

    # Claims discipline, re-checked on stored prose.
    if "RM0" in h:
        bad.append(f"{k}: RM0 rendered")
    QUAL = ("state-league", "state league", "peringkat negeri", "liga negeri")
    for m in re.finditer(re.escape(f"RM{C['state_total']:,}"), h):
        ctx = h[max(0, m.start() - 260):m.end() + 260].lower()
        if not any(q in ctx for q in QUAL):
            bad.append(f"{k}: RM{C['state_total']:,} without a state-league qualifier")
            break
    if re.search(r"[\U0001F300-\U0001FAFF]", h):
        bad.append(f"{k}: emoji")
    if "km-enhance" not in h:
        bad.append(f"{k}: enhancer missing")
    if len(re.findall(r'href="https://kitamen\.my/', h)) < 3:
        bad.append(f"{k}: <3 internal links")

    print(f"{k} #{pid} [{p['status']}] {p['link']}")
    print(f"   FAQ {len(names)} | lang {ld.get('inLanguage')} | media {p['featured_media']} "
          f"| metadesc {len(md)} | kw {p['meta'].get('_yoast_wpseo_focuskw')!r}")
    return bad, p


def main():
    allbad = []
    for k, pid in IDS.items():
        bad, _ = check(k, pid)
        allbad += bad
    print()
    if allbad:
        print("FAILURES:")
        for b in allbad:
            print(" -", b)
        return 1
    print("ALL GATES PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
