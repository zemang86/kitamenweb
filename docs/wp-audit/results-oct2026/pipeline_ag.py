#!/usr/bin/env python3
"""Sprint A pipeline over articles_ag.json.  Usage: pipeline_ag.py <step>

  squad    rewrite live #93615/#93616 in place (backup first), set metadesc, run the enhancer
  create   create the 4 NEW posts as DRAFTS (refuses a live slug or focus keyword; pins the post date to
           2026-10-09 so the permalink baked into the JSON-LD cannot drift if publishing slips a day)
  banners  render the 4 OG banners
  attach   upload banners, set featured image, sync the JSON-LD image
  enhance  run enhance_post.py over the new drafts
  verify   gate on what WordPress actually STORED (all 6)
  publish  flip the 4 new posts to publish and assert permalink == JSON-LD

Run order: squad, create, banners, attach, enhance, verify, (human review), publish.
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
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
ARTS = json.load(open(os.path.join(HERE, "articles_ag.json")))
IDS_F = os.path.join(HERE, "ids_ag.json")
NEW = ["bronze_en", "bronze_ms", "haul_en", "haul_ms"]
REWRITE = ["squad_en", "squad_ms"]

BANNERS = {
    "bronze_en": ("ASIAN GAMES 2026", "Malaysia Wins MLBB Bronze", "Topped Group B, lost the semi-final to Myanmar", "MLBB x NEWS"),
    "bronze_ms": ("SUKAN ASIA 2026", "Malaysia Raih Gangsa MLBB", "Mendahului Kumpulan B, tewas kepada Myanmar di separuh akhir", "MLBB x BERITA"),
    "haul_en": ("ASIAN GAMES 2026", "1 Gold, 2 Silver, 2 Bronze", "Malaysia's best esports haul at an Asian Games", "ESPORTS MEDALS"),
    "haul_ms": ("SUKAN ASIA 2026", "1 Emas, 2 Perak, 2 Gangsa", "Rekod terbaik pingat esukan Malaysia di Sukan Asia", "PINGAT ESUKAN"),
}


def req(u, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=H, method=method), timeout=120))


def ids():
    return json.load(open(IDS_F)) if os.path.exists(IDS_F) else {}


def step_squad():
    for k in REWRITE:
        art = ARTS[k]
        pid = art["pid"]
        old = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        os.makedirs(os.path.join(HERE, "backups"), exist_ok=True)
        open(os.path.join(HERE, "backups", f"{pid}.pre-rewrite.html"), "w").write(old)
        req(f"{B}/posts/{pid}", data=json.dumps({"content": art["html"], "excerpt": art["desc"],
            "meta": {"_yoast_wpseo_metadesc": art["desc"]}}, ensure_ascii=False).encode(), method="POST")
        subprocess.run([sys.executable, os.path.join(WPA, "enhance_post.py"), str(pid)], check=True)
        print(f"{k}: #{pid} rewritten in place")


def step_create():
    sys.path.insert(0, os.path.join(WPA, "charts"))
    import links
    live = links.fetch()  # fresh, never the stale cache
    slugs = {p["slug"] for p in live}
    kws = {(p.get("kw") or "").lower() for p in live if p.get("kw")}
    for k in NEW:
        assert ARTS[k]["slug"] not in slugs, f"{k}: slug {ARTS[k]['slug']!r} ALREADY EXISTS - refusing"
        assert ARTS[k]["kw"].lower() not in kws, f"{k}: focus keyword {ARTS[k]['kw']!r} already owned - refusing"
    print("collision check clean")
    out = ids()
    for k in NEW:
        art = ARTS[k]
        body = {"title": art["title"], "slug": art["slug"], "content": art["html"], "status": "draft",
                "date": "2026-10-09T10:00:00", "categories": [art["cat"]], "excerpt": art["desc"],
                "meta": {"_yoast_wpseo_focuskw": art["kw"], "_yoast_wpseo_metadesc": art["desc"]}}
        p = req(f"{B}/posts", data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
        out[k] = p["id"]
        print(f"{k:10s} draft #{p['id']}  {art['slug']}")
    json.dump(out, open(IDS_F, "w"), indent=1)


def step_banners():
    os.makedirs(os.path.join(HERE, "banners"), exist_ok=True)
    for k, (eyebrow, head, sub, tag) in BANNERS.items():
        out = os.path.join(HERE, "banners", f"{ARTS[k]['slug']}-og.png")
        subprocess.run([sys.executable, os.path.join(WPA, "og_gen.py"), out, eyebrow, head, sub, tag], check=True)
        print("banner", out)


def step_attach():
    for k, pid in ids().items():
        slug = ARTS[k]["slug"]
        subprocess.run([sys.executable, os.path.join(WPA, "attach_og.py"), str(pid),
                        os.path.join(HERE, "banners", f"{slug}-og.png"), f"{slug}-og.png", ARTS[k]["title"]], check=True)


def step_enhance():
    subprocess.run([sys.executable, os.path.join(WPA, "enhance_post.py")] + [str(p) for p in ids().values()], check=True)


def stored(pid):
    return req(f"{B}/posts/{pid}?context=edit&_fields=id,slug,status,content,meta,featured_media,link,title,categories,date")


def verify_one(k, pid):
    art = ARTS[k]
    p = stored(pid)
    h = p["content"]["raw"]
    bad = []
    blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
    if len(blocks) != 1:
        return [f"{k}: {len(blocks)} JSON-LD blocks"], p
    ld = json.loads(blocks[0])
    qs = [html.unescape(x) for x in re.findall(r"<h3>([^<]*\?)</h3>", h)]
    ans = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"</h3>\s*<p>(.*?)</p>", h, re.S)]
    if qs != [q["name"] for q in ld["mainEntity"]]:
        bad.append(f"{k}: FAQ question parity")
    if ans != [q["acceptedAnswer"]["text"] for q in ld["mainEntity"]]:
        bad.append(f"{k}: FAQ answer parity")
    if ld["inLanguage"] != art["lang"]:
        bad.append(f"{k}: inLanguage")
    if ld["author"]["name"] != "KITAMEN" or "Sdn" in h:
        bad.append(f"{k}: legal entity name")
    if ld["publisher"]["logo"]["url"].endswith("-og.png"):
        bad.append(f"{k}: publisher logo clobbered")
    if "Dataset" in json.dumps(ld):
        bad.append(f"{k}: Dataset node")
    if k in NEW and not str(ld["image"]).endswith("-og.png"):
        bad.append(f"{k}: JSON-LD image not synced")
    if not p["featured_media"]:
        bad.append(f"{k}: no featured image")
    md = p["meta"].get("_yoast_wpseo_metadesc", "")
    if not 140 <= len(md) <= 160:
        bad.append(f"{k}: metadesc {len(md)}")
    if not p["meta"].get("_yoast_wpseo_focuskw"):
        bad.append(f"{k}: no focus kw")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h):
        bad.append(f"{k}: emoji")
    if h.count('<script id="km-enhance">') != 1 or h.count('<style id="km-enhance-css">') != 1:
        bad.append(f"{k}: enhancer blocks")
    elif "<style" in re.search(r'<script id="km-enhance">.*?</script>', h, re.S).group(0):
        bad.append(f"{k}: injector bug")
    if "km-enhanced" not in h:
        bad.append(f"{k}: km-enhanced class")
    if len(re.findall(r'href="https://kitamen\.my/', h)) < 3:
        bad.append(f"{k}: <3 internal links")
    mp = ld["mainEntityOfPage"]
    if p["link"].rstrip("/") != mp.rstrip("/") and p["status"] == "publish":
        bad.append(f"{k}: permalink {p['link']} != schema {mp}")
    # every internal link must resolve to a LIVE post (published), or be one of our own new drafts' future URL
    print(f"{k:10s} #{pid} [{p['status']:7s}] faq={len(qs)} media={p['featured_media']} metadesc={len(md)} lang={ld['inLanguage']}")
    return bad, p


def step_verify():
    allbad = []
    targets = {**{k: ids()[k] for k in NEW if k in ids()}, "squad_en": ARTS["squad_en"]["pid"], "squad_ms": ARTS["squad_ms"]["pid"]}
    for k, pid in targets.items():
        bad, _ = verify_one(k, pid)
        allbad += bad
    # bm_lint on the BM posts (+ the BM callouts patched into the pre-event pages)
    bm = [str(ids()[k]) for k in ("bronze_ms", "haul_ms") if k in ids()] + [str(ARTS["squad_ms"]["pid"]), "93614", "93618", "93620"]
    r = subprocess.run([sys.executable, os.path.join(WPA, "bm_lint.py")] + bm, capture_output=True, text=True)
    print(r.stdout[-1500:])
    if r.returncode != 0:
        allbad.append("bm_lint found STRONG Indonesian markers")
    print("\n" + ("FAILURES:\n - " + "\n - ".join(allbad) if allbad else "ALL GATES PASS"))
    return 1 if allbad else 0


def step_publish():
    bad = []
    for k, pid in ids().items():
        p = req(f"{B}/posts/{pid}", data=json.dumps({"status": "publish"}).encode(), method="POST")
        raw = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        schema = json.loads(re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S).group(1))["mainEntityOfPage"]
        ok = p["link"].rstrip("/") == schema.rstrip("/")
        print(f"{k:10s} #{pid} [{p['status']}] {p['link']} {'OK' if ok else 'MISMATCH vs ' + schema}")
        if not ok:
            bad.append(k)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(globals()["step_" + sys.argv[1]]() or 0)
