#!/usr/bin/env python3
"""Create the Pawa posts as DRAFTS, or refresh existing drafts (--update).

    python3 create_pawa.py --wave 1            # create drafts, writes/extends ids_pawa.json
    python3 create_pawa.py --wave 1 --update   # overwrite content of existing DRAFTS from articles_pawa.json

Refuses a live slug or a live focus keyword (same guard as the MEL26 / OATING batches: a colliding
create overwrote a published post once, and a colliding focus keyword cannibalises the owner).
--update refuses anything that is not a draft: a published post carries the enhancer, the featured
image and a reconciled permalink that a content overwrite would strip. If you must change a
published post, edit it surgically.

NOTE: --update replaces the whole body, so re-run attach (images) and enhance_post.py afterwards.
"""
import base64
import json
import os
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "charts"))
import links  # noqa: E402

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
IDS_FILE = os.path.join(HERE, "ids_pawa.json")


def req(url, data=None, method=None):
    """The worker/origin is occasionally slow; retry reads and writes (a create is not retried blindly:
    a timed-out POST may have succeeded, so creates check for the slug first via the collision guard)."""
    last = None
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(
                urllib.request.Request(url, data=data, headers=H, method=method), timeout=150))
        except Exception as e:
            last = e
            if method == "POST" and "/posts" in url and url.rstrip("/").endswith("/posts"):
                raise  # never auto-retry a create
            time.sleep(3 * (attempt + 1))
    raise last


def main():
    wave = None
    if "--wave" in sys.argv:
        wave = int(sys.argv[sys.argv.index("--wave") + 1])
    update = "--update" in sys.argv
    arts = json.load(open(os.path.join(HERE, "articles_pawa.json")))
    ids = json.load(open(IDS_FILE)) if os.path.exists(IDS_FILE) else {}
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    todo = {k: a for k, a in arts.items()
            if (wave is None or a["wave"] == wave) and (only is None or k in only)}

    if not update:
        live = links.fetch()          # always fresh: a stale cache would defeat the collision guard
        slugs = {p["slug"] for p in live}
        kws = {(p.get("kw") or "").lower() for p in live if p.get("kw")}
        for k, a in todo.items():
            assert k not in ids, f"{k}: already created as #{ids[k]} (use --update for drafts)"
            assert a["slug"] not in slugs, f"{k}: slug {a['slug']!r} ALREADY EXISTS - refusing"
            assert a["kw"].lower() not in kws, f"{k}: focus keyword {a['kw']!r} already owned - refusing"
        print(f"collision check clean for {len(todo)} slugs + keywords ({len(live)} live posts)")

    for k, a in todo.items():
        body = {"title": a["title"], "slug": a["slug"], "content": a["html"], "categories": [551],
                "excerpt": a["desc"],
                "meta": {"_yoast_wpseo_focuskw": a["kw"], "_yoast_wpseo_metadesc": a["desc"]}}
        if update:
            pid = ids[k]
            cur = req(f"{B}/posts/{pid}?context=edit&_fields=status")
            assert cur["status"] == "draft", f"{k} #{pid} is {cur['status']}, not draft - refusing to overwrite"
            p = req(f"{B}/posts/{pid}", data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
            print(f"{k:9s} UPDATED draft #{pid}  {a['slug']}  (re-run attach + enhance)")
        else:
            body["status"] = "draft"
            p = req(f"{B}/posts", data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
            ids[k] = p["id"]
            print(f"{k:9s} draft #{p['id']}  {a['slug']}")
    json.dump(ids, open(IDS_FILE, "w"), indent=1)
    print("\nids_pawa.json:", ids)


if __name__ == "__main__":
    main()
