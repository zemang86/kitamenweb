#!/usr/bin/env python3
"""Surgical edits to PUBLISHED Pawa posts (create_pawa.py --update refuses non-drafts on purpose):
  1. insert the early 'Cuba terus' link after the intro bullets (from articles_pawa.json lead_cta), idempotent;
  2. set the Yoast SEO title to the plain headline, so the page title no longer ends with the site-wide
     "Malaysia Esports Company" suffix (a kids' learning article should not announce an esports company).

    python3 patch_live_pawa.py [--only key,key]
"""
import base64, html, json, os, re, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
arts = json.load(open(os.path.join(HERE, "articles_pawa.json")))
ids = json.load(open(os.path.join(HERE, "ids_pawa.json")))
only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None


def req(url, data=None, method=None):
    last = None
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=H, method=method), timeout=150))
        except Exception as e:
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


for k, pid in ids.items():
    if only and k not in only:
        continue
    a = arts[k]
    p = req(f"{B}/posts/{pid}?context=edit&_fields=content,status,meta")
    assert p["status"] == "publish", f"{k} is {p['status']}"
    raw = p["content"]["raw"]
    body = {}
    if a.get("lead_cta") and "km-lead-cta" not in raw:
        cta = f'    <p class="km-lead-cta"><strong>Cuba terus:</strong> {a["lead_cta"]}</p>\n'
        m = re.search(r"(    </ul>\n)(  </section>)", raw)
        assert m, f"{k}: intro list not found"
        body["content"] = raw[:m.end(1)] + cta + raw[m.start(2):]
    title = html.unescape(a["title"])
    if p["meta"].get("_yoast_wpseo_title") != title:
        body["meta"] = {"_yoast_wpseo_title": title}
    if body:
        req(f"{B}/posts/{pid}", data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
    chk = req(f"{B}/posts/{pid}?context=edit&_fields=content,meta")
    print(f"{k:11s} #{pid} cta={'km-lead-cta' in chk['content']['raw']} yoast_title_set={chk['meta'].get('_yoast_wpseo_title') == title}"
          f"{'' if body else ' (already patched)'}")
