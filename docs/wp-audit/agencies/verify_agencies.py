#!/usr/bin/env python3
"""Gate the agencies pair on what WordPress STORED (texturize, enhancer and attach_og all rewrite it)."""
import base64, html, json, os, re, sys, urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
D = os.path.dirname(os.path.abspath(__file__))
IDS = json.load(open(f"{D}/ids_agencies.json"))
ARTS = json.load(open(f"{D}/articles_agencies.json"))


def req(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))


fails = 0
for k, pid in IDS.items():
    a = ARTS[k]
    p = req(f"{B}/posts/{pid}?context=edit&_fields=id,slug,status,content,meta,featured_media,categories")
    raw = p["content"]["raw"]
    shown = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["rendered"]
    bad = []
    if p["meta"].get("_yoast_wpseo_metadesc") != a["desc"]: bad.append("metadesc not persisted")
    if p["meta"].get("_yoast_wpseo_focuskw") != a["kw"]: bad.append("focus kw not persisted")
    if not p["featured_media"]: bad.append("no featured image")
    if p["categories"] != [a["cat"]]: bad.append(f"categories {p['categories']}")
    blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S)]
    ld = next(b for b in blocks if "FAQPage" in b.get("@type", []))
    lst = next(b for b in blocks if b.get("@type") == "ItemList")
    if not ld.get("image", "").endswith("-og.png"): bad.append("JSON-LD image not synced")
    onpage = [html.unescape(q) for q in re.findall(r"<h3>([^<]*\?)</h3>", shown)]
    if onpage != [q["name"] for q in ld["mainEntity"]]: bad.append(f"FAQ parity: {onpage}")
    ranked = " ".join(i["name"] for i in lst["itemListElement"]).lower()
    if lst["numberOfItems"] != 10 or "naga" in ranked or "dragonfly" in ranked: bad.append("ItemList wrong")
    if raw.count('href="https://dragonflystudio.io') != 1: bad.append("dragonfly link count")
    for need in ('id="km-enhance-css"', 'id="km-enhance"', "km-enhanced"):
        if need not in raw: bad.append(f"missing {need}")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", raw): bad.append("emoji")
    print(f"{k:12s} #{pid} [{p['status']}] " + ("OK" if not bad else "FAIL: " + "; ".join(bad)))
    fails += bool(bad)
sys.exit(1 if fails else 0)
