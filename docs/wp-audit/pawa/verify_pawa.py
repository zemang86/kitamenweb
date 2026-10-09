#!/usr/bin/env python3
"""Gate the Pawa posts on what WordPress actually STORED and what the PUBLIC page serves.

    python3 verify_pawa.py --wave 1 [--net]

A build-time check proves nothing about the post: WordPress texturizes punctuation, the enhancer
rewrites the wrapper, attach_og edits the JSON-LD image, and wp-admin edits diverge from the
build. So the hard-no list is re-run here on stored text (style/script stripped, because the
enhancer's CSS legitimately contains '%'), and for published posts the PUBLIC page is fetched
with no auth to prove the article text is in the served HTML (AI retrieval bots run no JS).
--net also curls every pawa.world / outbound link.
"""
import base64
import html
import json
import os
import re
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bm_lint  # noqa: E402
import facts_pawa as F  # noqa: E402

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
WORKER = "https://wordpress.hazman-3ba.workers.dev"
# kitamen.my serves a JS bot-challenge ("One moment, please...") to curl, even for robots.txt and made-up URLs,
# so a plain 200 from it proves nothing. Public HTML is read through the Cloudflare worker (the real
# server-rendered page, no JS), and internal links are checked against the REST permalinks instead.
ARTS = json.load(open(os.path.join(HERE, "articles_pawa.json")))
IDS = json.load(open(os.path.join(HERE, "ids_pawa.json")))
_status_cache = {}


def req(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))


def visible(h):
    """Visible text: drop script/style/comments, decode entities."""
    h = re.sub(r"<!--[\s\S]*?-->", " ", h)
    h = re.sub(r"<(script|style|noscript)[\s\S]*?</\1>", " ", h, flags=re.I)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def status(u):
    if u not in _status_cache:
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-m", "25", "-L", "-A", "Mozilla/5.0",
                            "-w", "%{http_code}", u], capture_output=True, text=True)
        _status_cache[u] = r.stdout.strip()
    return _status_cache[u]


def check(k, pid, net):
    a = ARTS[k]
    p = req(f"{B}/posts/{pid}?context=edit&_fields=id,slug,status,title,content,meta,featured_media,"
            f"link,categories")
    raw = p["content"]["raw"]
    bad = []

    blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S)
    if not blocks:
        return [f"{k}: NO JSON-LD"], p
    ld = json.loads(blocks[0])

    onpage = [html.unescape(q) for q in re.findall(r"<h3>([^<]*\?)</h3>", raw)]
    names = [html.unescape(q["name"]) for q in ld["mainEntity"]]
    if onpage != names:
        bad.append(f"FAQ parity\n   page={onpage}\n   ld  ={names}")
    lang = a.get("lang", "ms")
    if ld.get("inLanguage") != lang:
        bad.append(f"inLanguage {ld.get('inLanguage')!r} != {lang!r}")
    if ld.get("author", {}).get("name") != "KITAMEN":
        bad.append("author not KITAMEN")
    if not str(ld.get("image", "")).endswith(f"{a['slug']}-og.png"):
        bad.append(f"JSON-LD image not synced ({ld.get('image')})")
    if ld.get("publisher", {}).get("logo", {}).get("url", "").endswith("-og.png"):
        bad.append("publisher logo clobbered by the OG image")
    if "Dataset" in json.dumps(ld):
        bad.append("a Dataset node crept in")
    if not p["featured_media"]:
        bad.append("no featured image")
    if p["categories"] != [551]:
        bad.append(f"categories {p['categories']} != [551]")
    if p["status"] == "publish" and p["link"].rstrip("/") != ld["mainEntityOfPage"].rstrip("/"):
        bad.append(f"permalink {p['link']} != schema {ld['mainEntityOfPage']}")

    md = p["meta"].get("_yoast_wpseo_metadesc", "")
    if not 140 <= len(md) <= 160:
        bad.append(f"metadesc {len(md)} chars")
    if p["meta"].get("_yoast_wpseo_focuskw") != a["kw"]:
        bad.append(f"focus kw {p['meta'].get('_yoast_wpseo_focuskw')!r} != {a['kw']!r}")

    # --- hard-no list, re-run on STORED text
    vis = visible(re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', "", raw))
    for label, snip in F.forbidden_hits(vis, lang):
        bad.append(f"FORBIDDEN [{label}]: ...{snip}...")
    if F.EMOJI.search(raw):
        bad.append("emoji")
    if lang == "ms" and bm_lint.scan(vis, bm_lint.STRONG):
        bad.append(f"Indonesian markers {list(bm_lint.scan(vis, bm_lint.STRONG))}")
    if re.search(r"\bedventure\b", raw, re.I):
        bad.append("mentions Edventure")

    # --- enhancer
    if raw.count('<script id="km-enhance">') != 1:
        bad.append("enhancer script block count != 1 (run enhance_post.py)")
    else:
        sc = re.search(r'<script id="km-enhance">.*?</script>', raw, re.S).group(0)
        if "<style" in sc:
            bad.append("enhancer script swallowed a style block (the injector bug)")
    if "km-enhanced" not in raw:
        bad.append("km-enhanced class missing")

    # --- links
    kit = set(re.findall(r'href="(https://kitamen\.my/[^"]+)"', raw))
    live_links = {q["link"].rstrip("/") for q in LIVE.values()}
    baked = {x["perma"].rstrip("/") for x in ARTS.values()}   # planned dated permalinks baked at build time
    for u in sorted(kit):
        un = u.rstrip("/")
        if un in live_links:
            continue                                         # a real, published cluster permalink
        if p["status"] != "publish" and un in baked:
            continue                                         # draft: the planned permalink; reconciled at publish
        if p["status"] == "publish":
            bad.append(f"internal link is not a published cluster permalink: {u}")
        else:
            bad.append(f"internal link is neither a planned nor a live cluster permalink (wrong date?): {u}")
    if len(kit) < 3:
        bad.append(f"{len(kit)} internal links (<3)")
    for u in re.findall(r'href="(https://pawa\.world[^"]*)"', raw):
        path = u[len("https://pawa.world"):] or "/"
        if "?" in u or path not in F.PAWA_PAGES or any(n in path for n in F.NEVER_LINK):
            bad.append(f"bad pawa link {u}")
    if net:
        for u in sorted(set(re.findall(r'href="(https?://[^"]+)"', raw)) - kit):
            u = html.unescape(u)
            if status(u) != "200":
                bad.append(f"link {status(u)}: {u}")

    # --- the PUBLIC page: is the article in the served HTML, without JS?
    pub = ""
    if p["status"] == "publish":
        r = subprocess.run(["curl", "-s", "-m", "60", "-L", "-A", "Mozilla/5.0",
                            p["link"].replace("https://kitamen.my", WORKER)], capture_output=True, text=True)
        page = r.stdout
        if "One moment, please" in page[:2000]:
            bad.append("PUBLIC page check hit the bot challenge even through the worker")
        pv = visible(page)
        intro_start = " ".join(plain_first(a["intro"][0]).split()[:10])
        if intro_start not in pv:
            bad.append("PUBLIC page: intro text not in served HTML")
        for q in names:
            if q not in pv:
                bad.append(f"PUBLIC page: FAQ question missing: {q}")
        if '"@type": ["BlogPosting", "FAQPage"]' not in page and '"FAQPage"' not in page:
            bad.append("PUBLIC page: FAQPage JSON-LD not served")
        pub = f" | public words {len(pv.split())}"

    print(f"{k:9s} #{pid} [{p['status']:7s}] {p['link']}")
    print(f"   FAQ {len(names)} | media {p['featured_media']} | metadesc {len(md)} | kw {a['kw']!r} | "
          f"internal {len(kit)}{pub}")
    return bad, p


def plain_first(s):
    return visible(s)


LIVE, ALLP = {}, {}


def load_state():
    for kk, pid in IDS.items():
        q = req(f"{B}/posts/{pid}?_fields=link,status")
        ALLP[kk] = q
        if q["status"] == "publish":
            LIVE[kk] = q


def main():
    load_state()
    net = "--net" in sys.argv
    wave = int(sys.argv[sys.argv.index("--wave") + 1]) if "--wave" in sys.argv else None
    allbad = []
    for k, pid in IDS.items():
        if wave is not None and ARTS[k]["wave"] != wave:
            continue
        bad, _ = check(k, pid, net)
        allbad += [f"{k}: {b}" for b in bad]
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
