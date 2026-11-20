#!/usr/bin/env python3
"""Create the esports agencies pair as DRAFTS. Refuses a live slug or a live focus keyword.

Same guard as the MEL26 and esports-data batches: a create that collides with a live slug
has overwritten a published post before, and a colliding focus keyword cannibalises the
post that already owns it.
"""
import base64
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "charts"))

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def main():
    arts = json.load(open("articles_agencies.json"))
    import links
    live = links.load()
    slugs = {p["slug"] for p in live}
    kws = {(p.get("kw") or "").lower() for p in live if p.get("kw")}

    for k, a in arts.items():
        assert a["slug"] not in slugs, f"{k}: slug {a['slug']!r} ALREADY EXISTS - refusing"
        assert a["kw"].lower() not in kws, f"{k}: focus keyword {a['kw']!r} already owned - refusing"
    print(f"collision check clean for {len(arts)} slugs + keywords")

    out = {}
    for k, a in arts.items():
        body = {"title": a["title"], "slug": a["slug"], "content": a["html"],
                "status": "draft", "categories": [a["cat"]], "excerpt": a["desc"],
                "meta": {"_yoast_wpseo_focuskw": a["kw"], "_yoast_wpseo_metadesc": a["desc"]}}
        p = req(f"{B}/posts", data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
        out[k] = p["id"]
        print(f"{k:11s} draft #{p['id']}  {a['slug']}")
    json.dump(out, open("ids_agencies.json", "w"), indent=1)
    print("\nwrote ids_agencies.json:", out)


if __name__ == "__main__":
    main()
