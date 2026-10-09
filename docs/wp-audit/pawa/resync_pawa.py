#!/usr/bin/env python3
"""After create_pawa.py --update (which rewrites the whole body), restore the JSON-LD `image` from each
post's EXISTING featured media. Avoids re-uploading the banners. Run before enhance_post.py.

    python3 resync_pawa.py
"""
import base64, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
ART = {"BlogPosting", "Article", "NewsArticle", "WebPage"}
ids = json.load(open(os.path.join(HERE, "ids_pawa.json")))


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


for k, pid in ids.items():
    p = req(f"{B}/posts/{pid}?context=edit&_fields=content,featured_media,status")
    if p["status"] == "publish":
        print(f"{k}: published, skipped"); continue
    if not p["featured_media"]:
        print(f"{k}: no featured media, skipping"); continue
    url = req(f"{B}/media/{p['featured_media']}?_fields=source_url")["source_url"]
    raw = p["content"]["raw"]

    def fix(m):
        obj = json.loads(m.group(1))
        types = obj.get("@type"); types = types if isinstance(types, list) else [types]
        if any(t in ART for t in types):
            obj["image"] = url
        return m.group(0).replace(m.group(1), json.dumps(obj, ensure_ascii=False, indent=2))

    new = re.sub(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', fix, raw, flags=re.S)
    if new != raw:
        req(f"{B}/posts/{pid}", data=json.dumps({"content": new}).encode(), method="POST")
    print(f"{k:11s} #{pid} image -> {url.rsplit('/', 1)[-1]}")
