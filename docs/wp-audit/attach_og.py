#!/usr/bin/env python3
"""Upload a banner, set it as featured image + alt, and sync the in-content JSON-LD `image`.
Usage: attach_og.py POST_ID FILE.png FILENAME.png "ALT TEXT"

JSON-LD sync rule (learned the hard way): NEVER blind-replace the first LOGO occurrence -
on posts without a top-level "image" that string IS publisher.logo.url and you clobber the
logo. Parse the ld+json, set `image` only on BlogPosting/Article/NewsArticle/WebPage nodes
(@type may be a list), and restore any publisher logo that got overwritten with an -og.png.
"""
import os, sys, json, base64, re, urllib.request, time

USER = os.environ["WP_API_USERNAME"]
PWD = os.environ["WP_API_PASSWORD"]
A = base64.b64encode(f"{USER}:{PWD}".encode()).decode()
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
ART = {"BlogPosting", "Article", "NewsArticle", "WebPage"}
H = {"Authorization": f"Basic {A}", "User-Agent": UA, "Accept": "application/json"}


def req(url, data=None, headers=None, method=None):
    h = dict(H)
    if headers:
        h.update(headers)
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(r, timeout=60))
        except Exception as e:
            if attempt == 3:
                raise
            time.sleep(2)


def main():
    pid, path, fname, alt = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    blob = open(path, "rb").read()

    media = req(f"{B}/media", data=blob, method="POST", headers={
        "Content-Type": "image/png",
        "Content-Disposition": f'attachment; filename="{fname}"'})
    mid, url = media["id"], media["source_url"]
    req(f"{B}/media/{mid}", data=json.dumps({"alt_text": alt}).encode(), method="POST",
        headers={"Content-Type": "application/json"})

    post = req(f"{B}/posts/{pid}?context=edit&_fields=content,status")
    raw = post["content"]["raw"]
    status = post["status"]   # preserve draft/publish — never force-publish a draft

    def fix(m):
        block = m.group(1)
        try:
            obj = json.loads(block)
        except Exception:
            return m.group(0)

        def walk(o):
            if isinstance(o, dict):
                t = o.get("@type")
                types = t if isinstance(t, list) else [t]
                if any(x in ART for x in types if x):
                    o["image"] = url
                # never let the publisher logo become an og banner
                pl = o.get("publisher", {})
                if isinstance(pl, dict):
                    lg = pl.get("logo")
                    if isinstance(lg, dict) and str(lg.get("url", "")).endswith("-og.png"):
                        lg["url"] = LOGO
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(obj)
        return m.group(0).replace(block, json.dumps(obj, ensure_ascii=False, indent=2))

    new = re.sub(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', fix, raw, flags=re.S)

    req(f"{B}/posts/{pid}", data=json.dumps(
        {"content": new, "featured_media": mid, "status": status}).encode(),
        method="POST", headers={"Content-Type": "application/json"})

    v = req(f"{B}/posts/{pid}?context=edit&_fields=content,featured_media")
    vr = v["content"]["raw"]
    img_ok = url in vr
    logo_ok = LOGO in vr
    print(f"#{pid} media={mid} status={status} fm_ok={v['featured_media']==mid} img_ok={img_ok} logo_ok={logo_ok}")
    print("url:", url)


if __name__ == "__main__":
    main()
