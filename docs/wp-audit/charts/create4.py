#!/usr/bin/env python3
"""Create A2/A3/A9 as DRAFT posts. Refuses to write onto an existing slug.

The slug guard is not paranoia: a create that collides with a live slug has
overwritten a published post before.
"""
import os, sys, json, base64, urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def main():
    arts = json.load(open("articles4.json"))
    import links
    live = links.load()
    slugs = {p["slug"] for p in live}
    kws = {p["kw"].lower() for p in live if p["kw"]}

    for k, a in arts.items():
        assert a["slug"] not in slugs, f"{k}: slug {a['slug']!r} ALREADY EXISTS - refusing to create"
        assert a["kw"].lower() not in kws, f"{k}: focus keyword {a['kw']!r} already owned - refusing"

    out = {}
    for k, a in arts.items():
        body = {"title": a["title"], "slug": a["slug"], "content": a["html"],
                "status": "draft", "categories": [a["cat"]], "excerpt": a["desc"],
                "meta": {"_yoast_wpseo_focuskw": a["kw"], "_yoast_wpseo_metadesc": a["desc"]}}
        p = req(f"{B}/posts", data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
        out[k] = p["id"]
        print(f"{k}: created draft #{p['id']}  {a['slug']}")
    json.dump(out, open("ids4.json", "w"))
    print("wrote ids4.json:", out)


if __name__ == "__main__":
    main()
