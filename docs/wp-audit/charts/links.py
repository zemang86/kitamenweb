#!/usr/bin/env python3
"""Pull every live post (id, slug, link, title, focus keyword) once, to a local cache.

Two rules this exists to enforce:
  1. NEVER hand-type an internal URL. A plausible-looking permalink invented from
     memory shipped once and only a link check caught it. Resolve from here.
  2. NEVER reuse a live slug or focus keyword -- a create with an existing slug
     would collide with (or overwrite) a published post.
"""
import os, sys, json, base64, urllib.request, urllib.parse

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posts-cache.json")


def fetch():
    out, page = [], 1
    while True:
        url = (f"{B}/posts?context=edit&per_page=100&page={page}&status=publish,draft"
               f"&_fields=id,slug,link,title,meta")
        try:
            batch = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code == 400:
                break
            raise
        if not batch:
            break
        out += batch
        page += 1
    for p in out:
        p["kw"] = (p.get("meta") or {}).get("_yoast_wpseo_focuskw", "")
        p.pop("meta", None)
    json.dump(out, open(CACHE, "w"), ensure_ascii=False)
    return out


def load():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    return fetch()


def find(term, posts=None):
    """Search live posts by slug/title substring. Returns [(id, slug, link, title, kw)]."""
    posts = posts or load()
    t = term.lower()
    return [(p["id"], p["slug"], p["link"], p["title"]["raw"], p["kw"])
            for p in posts if t in p["slug"].lower() or t in p["title"]["raw"].lower()]


if __name__ == "__main__":
    posts = fetch() if "--refresh" in sys.argv else load()
    print(f"{len(posts)} live posts cached")
    for term in sys.argv[1:]:
        if term.startswith("--"):
            continue
        print(f"\n=== {term!r}")
        for i, s, l, t, kw in find(term, posts)[:12]:
            print(f"  #{i} [{kw or '-'}] {t[:64]}\n      {l}")
