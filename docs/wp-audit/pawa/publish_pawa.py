#!/usr/bin/env python3
"""Publish a wave of Pawa posts and reconcile the dated permalinks.

    python3 publish_pawa.py --wave 1 --yes

Refuses to run without --yes: publishing is the owner's call, never automatic.

WHY THE RECONCILE STEP: the JSON-LD `mainEntityOfPage`, the Related links and the datePublished
fields were baked at build time against PAWA_DATE. WordPress assigns the date segment of the
permalink at publish time (site timezone), so a post published on another day, or across
midnight, would ship schema pointing at URLs that do not exist (the exact defect POST-STRUCTURE
calls out on the old #89076). After publishing we read each post's REAL link/date, rewrite the
baked permalinks, dates and month label to match, and assert live == schema.
"""
import base64
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
MONTHS = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September",
          "Oktober", "November", "Disember"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]


def req(url, data=None, method=None):
    """Publishing and content rewrites are idempotent, so a timed-out request is safely retried."""
    last = None
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(
                urllib.request.Request(url, data=data, headers=H, method=method), timeout=150))
        except Exception as e:
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


def relink(raw, actual, own_date):
    """Point every cluster permalink at its real URL; set this post's own dates."""
    for slug, link in actual.items():
        raw = re.sub(r"https://kitamen\.my/\d{4}/\d{2}/\d{2}/" + re.escape(slug) + "/", link, raw)
    raw = re.sub(r'("datePublished": ")\d{4}-\d{2}-\d{2}', r"\g<1>" + own_date, raw)
    raw = re.sub(r'("dateModified": ")\d{4}-\d{2}-\d{2}', r"\g<1>" + own_date, raw)
    raw = re.sub(r'(itemprop="datePublished" content=")\d{4}-\d{2}-\d{2}', r"\g<1>" + own_date, raw)
    y, m, _ = own_date.split("-")
    raw = re.sub(r"(Oleh KITAMEN &#8226; )[A-Za-z]+ \d{4}", r"\g<1>" + f"{MONTHS[int(m) - 1]} {y}", raw)
    raw = re.sub(r"(By KITAMEN &#8226; )[A-Za-z]+ \d{4}", r"\g<1>" + f"{MONTHS_EN[int(m) - 1]} {y}", raw)
    return raw


def main():
    if "--yes" not in sys.argv:
        print("Refusing to publish without --yes (owner approval required).")
        return 2
    wave = int(sys.argv[sys.argv.index("--wave") + 1]) if "--wave" in sys.argv else None
    arts = json.load(open(os.path.join(HERE, "articles_pawa.json")))
    ids = json.load(open(os.path.join(HERE, "ids_pawa.json")))
    keys = [k for k in ids if wave is None or arts[k]["wave"] == wave]

    actual, dates = {}, {}
    for k in keys:
        p = req(f"{B}/posts/{ids[k]}", data=json.dumps({"status": "publish"}).encode(), method="POST")
        actual[arts[k]["slug"]] = p["link"]
        dates[k] = p["date"][:10]
        print(f"{k:9s} #{ids[k]} [{p['status']}] {p['link']}")

    # also fold in previously published cluster members so cross-wave links stay correct
    for k, pid in ids.items():
        if k not in keys:
            q = req(f"{B}/posts/{pid}?_fields=link,status")
            if q["status"] == "publish":
                actual[arts[k]["slug"]] = q["link"]

    bad = []
    for k in keys:
        pid = ids[k]
        raw = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        new = relink(raw, actual, dates[k])
        if new != raw:
            req(f"{B}/posts/{pid}", data=json.dumps({"content": new}).encode(), method="POST")
            print(f"{k:9s} permalinks/dates reconciled")
        stored = req(f"{B}/posts/{pid}?context=edit&_fields=content,link")
        blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
                        stored["content"]["raw"], re.S)
        schema = json.loads(blk.group(1))["mainEntityOfPage"]
        if stored["link"].rstrip("/") != schema.rstrip("/"):
            bad.append(f"{k} #{pid}: live {stored['link']} != schema {schema}")

    print()
    if bad:
        print("PERMALINK MISMATCH:")
        for b in bad:
            print(" -", b)
        return 1
    print(f"{len(keys)} published; every JSON-LD mainEntityOfPage == live permalink")
    return 0


if __name__ == "__main__":
    sys.exit(main())
