#!/usr/bin/env python3
"""Pre-publish gate for the batch-4 drafts (A6/A8/A10). Reads what is actually stored, not what we meant.

Checks the things that have actually broken before on this cluster:
  - JSON-LD present, parses, and is not hollow (the f-string brace bug shipped empty schema once)
  - FAQ parity: every JSON-LD Question name has a matching visible <h3>
  - publisher logo not clobbered by the OG banner
  - charts survived WP's content filters
  - no stale prize figures, no emoji, no bare dafta.me
"""
import os, re, json, base64, urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
IDS = json.load(open("ids5.json"))
EXPECT_CHARTS = {"A6": 2, "A8": 2, "A10": 2}

fails = []
for k, pid in IDS.items():
    p = json.load(urllib.request.urlopen(urllib.request.Request(
        f"{B}/posts/{pid}?context=edit&_fields=title,content,status,slug,meta,featured_media", headers=H), timeout=60))
    raw = p["content"]["raw"]
    meta = p.get("meta") or {}
    r = {}
    r["status"] = p["status"]
    r["charts"] = raw.count('class="km-chart"')
    r["enhanced"] = "km-enhance" in raw
    r["logo_ok"] = LOGO in raw
    r["kw"] = meta.get("_yoast_wpseo_focuskw", "")
    md = meta.get("_yoast_wpseo_metadesc", "")
    r["metadesc_len"] = len(md)
    r["fm"] = p["featured_media"]
    r["emoji"] = bool(re.search(r"[\U0001F300-\U0001FAFF]", raw))
    r["bare_dafta"] = bool(re.search(r'href="https://dafta\.me/?"', raw))
    r["stale_prize"] = ("941,746" in raw) or bool(re.search(r"\b257 (distinct|events|grassroots)", raw))
    r["dataset_stub"] = '"@type": "Dataset"' in raw

    blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S)
    r["ldjson"] = len(blocks)
    parity = True
    for b in blocks:
        try:
            o = json.loads(b)
        except Exception as e:
            fails.append(f"{k}: JSON-LD does not parse: {e}")
            parity = False
            continue
        if not o.get("mainEntity"):
            fails.append(f"{k}: JSON-LD has no mainEntity (hollow schema)")
            parity = False
        for q in o.get("mainEntity", []):
            if f'<h3>{q["name"]}</h3>' not in raw:
                fails.append(f"{k}: FAQ parity broken -> {q['name'][:56]!r}")
                parity = False
        if "__IMG__" in b:
            fails.append(f"{k}: image placeholder never substituted")
    r["faq_parity"] = parity

    if r["charts"] != EXPECT_CHARTS[k]:
        fails.append(f"{k}: expected {EXPECT_CHARTS[k]} charts, stored has {r['charts']}")
    for cond, msg in ((not r["enhanced"], "UI enhancement missing"), (not r["logo_ok"], "publisher logo clobbered"),
                      (r["emoji"], "emoji present"), (r["bare_dafta"], "bare dafta.me link"),
                      (r["stale_prize"], "stale prize figure"), (not r["kw"], "focus keyword missing"),
                      (r["dataset_stub"], "nested Dataset stub - GSC fails it on `description`"),
                      (not (140 <= r["metadesc_len"] <= 160), f"metadesc {r['metadesc_len']} chars"),
                      (not r["fm"], "no featured image")):
        if cond:
            fails.append(f"{k}: {msg}")
    print(f"{k} #{pid} [{r['status']}] charts={r['charts']} ldjson={r['ldjson']} parity={r['faq_parity']} "
          f"enhanced={r['enhanced']} logo={r['logo_ok']} fm={r['fm']} md={r['metadesc_len']} kw={r['kw']!r}")

print()
print("FAILURES:" if fails else "ALL GATES PASS")
for f in fails:
    print("  -", f)
