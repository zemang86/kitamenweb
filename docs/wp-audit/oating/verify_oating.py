#!/usr/bin/env python3
"""Gate the OATING cluster on what WordPress actually STORED, not on the local build.

Verifying the builder's output proves nothing about the post: WordPress texturizes
punctuation, the enhancer rewrites the wrapper, and attach_og edits the JSON-LD image.
Every check here re-reads the post over REST.

The quarantine and proximity gates are repeated here deliberately. build_oating.py checks
the markup it generated; this checks the markup that is actually live. Those diverge the
moment anyone edits a post in wp-admin, and the quarantine is the one gate where a
divergence would publish a false claim about a named third-party business.
"""
import base64
import html
import json
import os
import re
import sys
import urllib.request

from facts_oating import PROXIMITY, QUARANTINE

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
IDS = json.load(open("ids_oating.json"))
ARTS = json.load(open("articles_oating.json"))


def req(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))


def check(k, pid):
    a = ARTS[k]
    p = req(f"{B}/posts/{pid}?context=edit&_fields=id,slug,status,title,content,meta,featured_media,link")
    h = p["content"]["raw"]
    bad = []

    blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
    if not blocks:
        return [f"{k}: NO JSON-LD"], p
    ld = json.loads(blocks[0])

    # FAQ parity against STORED markup, entity-decoded (wptexturize curls the visible
    # heading but never the JSON-LD, which is exactly how parity silently breaks).
    onpage = [html.unescape(q) for q in re.findall(r"<h3>([^<]*\?)</h3>", h)]
    names = [html.unescape(q["name"]) for q in ld["mainEntity"]]
    if onpage != names:
        bad.append(f"{k}: FAQ parity\n  page={onpage}\n  ld  ={names}")

    if ld.get("inLanguage") != a["lang"]:
        bad.append(f"{k}: inLanguage {ld.get('inLanguage')!r} != {a['lang']!r}")
    if not str(ld.get("image", "")).endswith("-og.png"):
        bad.append(f"{k}: JSON-LD image not synced ({ld.get('image')})")
    if ld.get("publisher", {}).get("logo", {}).get("url", "").endswith("-og.png"):
        bad.append(f"{k}: publisher logo clobbered by the OG image")
    if "Dataset" in json.dumps(ld):
        bad.append(f"{k}: a Dataset node crept in (GSC flagged this before)")
    if not p["featured_media"]:
        bad.append(f"{k}: no featured image")

    # ItemList posts must carry a valid, separate second block.
    if a.get("itemlist"):
        if len(blocks) != 2:
            bad.append(f"{k}: expected 2 JSON-LD blocks, got {len(blocks)}")
        else:
            lst = json.loads(blocks[1])
            if lst.get("@type") != "ItemList":
                bad.append(f"{k}: second block is {lst.get('@type')!r}, not ItemList")
            else:
                want = len(a["itemlist"][1])
                got = len(lst.get("itemListElement", []))
                if got != want:
                    bad.append(f"{k}: ItemList has {got} items, expected {want}")

    md = p["meta"].get("_yoast_wpseo_metadesc", "")
    if not 140 <= len(md) <= 160:
        bad.append(f"{k}: metadesc {len(md)} chars")
    if not p["meta"].get("_yoast_wpseo_focuskw"):
        bad.append(f"{k}: no focus keyword")

    # --- the quarantine, re-checked on stored prose
    low = h.lower()
    for cat, markers in QUARANTINE.items():
        for m in markers:
            if m.lower() in low:
                bad.append(f"{k}: QUARANTINED {cat} claim live -> {m!r}")
    for rule in PROXIMITY:
        for term in rule["terms"]:
            hit = False
            for m in re.finditer(re.escape(term), low):
                ctx = low[max(0, m.start() - rule["window"]):m.end() + rule["window"]]
                if rule["near"] in ctx:
                    bad.append(f"{k}: {term!r} within {rule['window']} chars of the brand name")
                    hit = True
                    break
            if hit:
                break

    # --- the disclosure must survive on the speculative posts
    if "whatif" in k:
        if "Serenitilabs" not in h:
            bad.append(f"{k}: disclosure missing")
        if "has not announced" not in h and "belum mengumumkan" not in h:
            bad.append(f"{k}: speculative framing missing")

    if re.search(r"[\U0001F300-\U0001FAFF]", h):
        bad.append(f"{k}: emoji")
    if "km-enhance" not in h:
        bad.append(f"{k}: enhancer missing")
    if h.count('<script id="km-enhance">') != 1:
        bad.append(f"{k}: enhancer script block count != 1")
    if "<style" in re.search(r'<script id="km-enhance">.*?</script>', h, re.S).group(0):
        bad.append(f"{k}: enhancer script swallowed a style block (the injector bug)")
    if len(re.findall(r'href="https://kitamen\.my/', h)) < 3:
        bad.append(f"{k}: <3 internal links")

    print(f"{k:11s} #{pid} [{p['status']:7s}] {p['link']}")
    print(f"   FAQ {len(names)} | lang {ld.get('inLanguage')} | media {p['featured_media']} "
          f"| ld-blocks {len(blocks)} | metadesc {len(md)} | kw {p['meta'].get('_yoast_wpseo_focuskw')!r}")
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
