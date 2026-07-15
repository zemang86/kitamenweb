#!/usr/bin/env python3
"""Fix the invalid nested Dataset stub in the spokes' JSON-LD.

Reported by Google Search Console as a CRITICAL "Missing field 'description'" on a
Dataset item. Cause: every spoke emitted

    "isBasedOn": {"@type": "Dataset", "name": "...", "url": "<pillar>"}

Google sees a SECOND Dataset item on the page and validates it as a Dataset rich
result; with only name+url it fails the required `description` field (and warns on
the optional creator/license). The pillar's own Dataset node is complete and fine --
this stub was never meant to be a dataset declaration, only a citation.

Fix: schema.org isBasedOn accepts a URL, so emit the pillar's URL as a plain string.
Nothing typed, nothing for Google to validate, citation preserved.

Rewrites the JSON-LD by parsing it -- no blind string replacement -- and preserves
post status.
"""
import os, json, base64, re, urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
PILLAR = "https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/"
IDS = [94031, 94032, 94033, 94057, 94058, 94059]


def req(url, data=None, method=None):
    h = dict(H)
    if data:
        h["Content-Type"] = "application/json"
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=60))


def main():
    for pid in IDS:
        post = req(f"{B}/posts/{pid}?context=edit&_fields=content,status,slug")
        raw, status, slug = post["content"]["raw"], post["status"], post["slug"]
        changed = [False]

        def fix(m):
            block = m.group(1)
            try:
                o = json.loads(block)
            except Exception:
                return m.group(0)
            ib = o.get("isBasedOn")
            if isinstance(ib, dict) and "Dataset" in str(ib.get("@type")):
                o["isBasedOn"] = ib.get("url", PILLAR)
                changed[0] = True
                return m.group(0).replace(block, json.dumps(o, ensure_ascii=False, indent=2))
            return m.group(0)

        new = re.sub(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', fix, raw, flags=re.S)

        if not changed[0]:
            print(f"#{pid} {slug[:40]:40s} no stub found - skipped")
            continue

        # gates
        for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S):
            o = json.loads(blk)
            assert isinstance(o.get("isBasedOn"), str), "isBasedOn must now be a plain URL string"
            assert o.get("mainEntity"), "FAQ mainEntity must survive"
            for q in o["mainEntity"]:
                assert f'<h3>{q["name"]}</h3>' in new, f"FAQ parity broken: {q['name'][:40]}"
        assert '"@type": "Dataset"' not in new, "a typed Dataset stub survived"
        assert "km-enhance" in new, "UI block must survive"
        assert new.count('class="km-chart"') == raw.count('class="km-chart"'), "chart count changed"

        req(f"{B}/posts/{pid}", data=json.dumps({"content": new, "status": status}).encode(), method="POST")
        v = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        ok = '"@type": "Dataset"' not in v and f'"isBasedOn": "{PILLAR}"' in v
        print(f"#{pid} {slug[:40]:40s} [{status}] fixed={ok}")


if __name__ == "__main__":
    main()
