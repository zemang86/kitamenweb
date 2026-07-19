#!/usr/bin/env python3
"""Insert an em dash between the run-in heading and its sentence in the two listicle posts.

Done as a SURGICAL in-place edit rather than a rebuild-and-replace. A full content replace
would strip the km-enhance block and force another attach_og run, and attach_og uploads a
fresh media object every time -- so the "cosmetic" fix would have left two orphaned
attachments per post behind it.

Every swap carries an expected count. A regex that silently matches 0 or 40 times is how a
formatting patch turns into a content incident.
"""
import base64
import json
import os
import re
import urllib.request

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"

# Only the numbered run-in headings inside the listicle body. The bolded lead-ins in the
# what-if posts ("Step one is supply...") are full sentences and must NOT be touched.
PAT = re.compile(r"(<p><strong>\d+\. [^<]+</strong>) ")
EXPECT = 10


def req(url, data=None, method=None):
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=H, method=method), timeout=90))


def main():
    ids = json.load(open("ids_oating.json"))
    for k in ("menu_en", "menu_bm"):
        pid = ids[k]
        raw = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        if "</strong> &#8212; " in raw:
            print(f"{k} #{pid}: already patched, skipping")
            continue
        new, n = PAT.subn(r"\1 &#8212; ", raw)
        assert n == EXPECT, f"{k}: expected {EXPECT} run-in headings, matched {n}"
        req(f"{B}/posts/{pid}", data=json.dumps({"content": new}, ensure_ascii=False).encode(),
            method="POST")
        chk = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
        assert chk.count("</strong> &#8212; ") == EXPECT, f"{k}: patch did not persist"
        assert "km-enhance" in chk, f"{k}: enhancer lost"
        print(f"{k} #{pid}: patched {n} run-in headings, enhancer intact")


if __name__ == "__main__":
    main()
