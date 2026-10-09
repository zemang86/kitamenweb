#!/usr/bin/env python3
"""Write the three rebuilt head pages (articles_head.json) to WordPress, one PUT each, then banners where missing, then verify.

Writes are slow on this host (~1 min each), so the enhancer (style + script) is built INTO the single content PUT instead of a second
enhance_post.py pass. Usage:  apply_head.py write | banners | verify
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
WPA = os.path.join(HERE, "..")
sys.path.insert(0, WPA)
import enhance_post as enh  # noqa: E402  (STYLE / SCRIPT, comment-stripped extraction -- the fixed injector)

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/posts/"
ARTS = json.load(open(os.path.join(HERE, "articles_head.json")))
BACKUP = os.path.join(HERE, "backups")

BANNERS = {
    "head_en": ("PS5 RENTAL MALAYSIA", "PS5 Rental from RM800 a Day", "Console, 2 controllers and games. Delivered and set up", "EVENTS AND PARTIES"),
    "price_en": ("PS5 RENTAL PRICE", "What PS5 Rental Costs", "Home delivery vs event setup, Malaysia 2026", "PRICE GUIDE 2026"),
    "head_bm": ("SEWA PS5 MALAYSIA", "Sewa PS5 Dari RM800 Sehari", "Untuk majlis, pejabat dan acara", "PAKEJ ACARA"),
}


def req(u, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=H, method=method), timeout=300))


def write():
    os.makedirs(BACKUP, exist_ok=True)
    sys.path.insert(0, os.path.join(WPA, "charts"))
    import links
    others = {(p.get("kw") or "").lower(): p["id"] for p in links.load()}
    for k, art in ARTS.items():
        pid = art["pid"]
        owner = others.get(art["kw"].lower())
        assert owner in (None, pid), f"{k}: focus keyword {art['kw']!r} already owned by #{owner}"
        old = req(B + f"{pid}?context=edit&_fields=content")["content"]["raw"]
        open(os.path.join(BACKUP, f"{pid}.pre-head.html"), "w").write(old)
        content = enh.STYLE + "\n" + art["html"].strip() + "\n" + enh.SCRIPT
        body = {"title": art["title"], "content": content, "excerpt": art["desc"],
                "meta": {"_yoast_wpseo_title": art["yoast_title"], "_yoast_wpseo_metadesc": art["desc"],
                         "_yoast_wpseo_focuskw": art["kw"]}}
        req(B + str(pid), data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
        print(f"{k}: #{pid} written ({len(content)}B), backup saved", flush=True)


def banners():
    os.makedirs(os.path.join(HERE, "banners"), exist_ok=True)
    for k, art in ARTS.items():
        pid = art["pid"]
        if req(B + f"{pid}?_fields=featured_media")["featured_media"]:
            print(f"{k}: #{pid} already has a featured image, skipped", flush=True)
            continue
        png = os.path.join(HERE, "banners", f"{art['slug']}-og.png")
        eyebrow, head, sub, tag = BANNERS[k]
        subprocess.run([sys.executable, os.path.join(WPA, "og_gen.py"), png, eyebrow, head, sub, tag], check=True, capture_output=True)
        subprocess.run([sys.executable, os.path.join(WPA, "attach_og.py"), str(pid), png, f"{art['slug']}-og.png", art["title"]], check=True)
        print(f"{k}: #{pid} banner attached", flush=True)


def verify():
    bad = []
    for k, art in ARTS.items():
        pid = art["pid"]
        p = req(B + f"{pid}?context=edit&_fields=content,meta,featured_media,link,title,status")
        h = p["content"]["raw"]
        blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
        lds = [json.loads(b) for b in blocks]
        main = lds[0]
        qs = [html.unescape(x) for x in re.findall(r"<h3>([^<]*\?)</h3>", h)]
        ans = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"</h3>\s*<p>(.*?)</p>", h, re.S)]
        if qs != [q["name"] for q in main["mainEntity"]]:
            bad.append(f"{k}: FAQ question parity")
        if ans != [q["acceptedAnswer"]["text"] for q in main["mainEntity"]]:
            bad.append(f"{k}: FAQ answer parity")
        if main["author"]["name"] != "KITAMEN":
            bad.append(f"{k}: author")
        if art.get("service") and not any(x.get("@type") == "Service" for x in lds):
            bad.append(f"{k}: Service schema missing")
        m = p["meta"]
        if m.get("_yoast_wpseo_title") != art["yoast_title"] or len(m.get("_yoast_wpseo_title", "")) > 60:
            bad.append(f"{k}: yoast title {m.get('_yoast_wpseo_title')!r}")
        if m.get("_yoast_wpseo_metadesc") != art["desc"] or not 140 <= len(art["desc"]) <= 160:
            bad.append(f"{k}: metadesc")
        if m.get("_yoast_wpseo_focuskw") != art["kw"]:
            bad.append(f"{k}: focus kw")
        if h.count('<script id="km-enhance">') != 1 or "<style" in re.search(r'<script id="km-enhance">.*?</script>', h, re.S).group(0):
            bad.append(f"{k}: enhancer")
        if re.search(r"RM ?150|refundable|free delivery|percuma|Sdn|leading premium", h, re.I):
            bad.append(f"{k}: leftover claim")
        if "wa.me/60122847011?text=" not in h:
            bad.append(f"{k}: prefilled WhatsApp missing")
        if not p["featured_media"]:
            bad.append(f"{k}: no featured image")
        print(f"{k:9s} #{pid} [{p['status']}] faq={len(qs)} ld-blocks={len(lds)} title={m.get('_yoast_wpseo_title')!r} media={p['featured_media']}")
    print("\n" + ("FAILURES:\n - " + "\n - ".join(bad) if bad else "ALL GATES PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit({"write": write, "banners": banners, "verify": verify}[sys.argv[1]]() or 0)
