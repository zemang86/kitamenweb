#!/usr/bin/env python3
"""Inject the scoped UI enhancement (assets/article-enhance.html) into a post's body.
Idempotent: re-running replaces the existing block. Stored markup is untouched, so FAQ schema parity holds.
Usage: export WP_API_USERNAME/WP_API_PASSWORD, then: python3 enhance_post.py <post_id> [<post_id> ...]
"""
import os, sys, re, json, base64, urllib.request, urllib.error

USER = os.environ["WP_API_USERNAME"]
PWD  = os.environ["WP_API_PASSWORD"]
A = base64.b64encode(f"{USER}:{PWD}".encode()).decode()
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
H = {"Authorization": f"Basic {A}", "Content-Type": "application/json", "Accept": "application/json", "User-Agent": UA}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
D = os.path.dirname(os.path.abspath(__file__))

asset = open(f"{D}/assets/article-enhance.html").read()

# Strip HTML comments BEFORE extracting. The asset's own header comment quotes the string
# `<script id="km-enhance">` while describing itself, so a naive search matched inside the
# comment and captured [comment tail + the whole <style> block + the real script] as the
# "script". Result: a <script> whose body starts with CSS, so the JS never parsed -- no FAQ
# accordions, no mobile table wrapping, no BM toggle -- on every post ever enhanced. The
# CSS still worked only because STYLE is extracted and prepended separately.
_clean = re.sub(r"<!--.*?-->", "", asset, flags=re.S)
STYLE = re.search(r"(<style id=\"km-enhance-css\">.*?</style>)", _clean, re.S).group(1)
SCRIPT = re.search(r"(<script id=\"km-enhance\">.*?</script>)", _clean, re.S).group(1)

# Cheap guards against that whole class of mis-capture ever returning.
assert "<style" not in SCRIPT, "SCRIPT captured a <style> block - extraction is mis-anchored"
assert "<script" not in STYLE, "STYLE captured a <script> block - extraction is mis-anchored"
assert SCRIPT.count("<script") == 1 and SCRIPT.rstrip().endswith("</script>"), "SCRIPT malformed"

def get_raw(pid):
    r = urllib.request.Request(f"{B}/posts/{pid}?context=edit&_fields=content", headers=H)
    return json.load(urllib.request.urlopen(r, timeout=30))["content"]["raw"]

def put(pid, content):
    r = urllib.request.Request(f"{B}/posts/{pid}", data=json.dumps({"content": content}).encode(), method="POST", headers=H)
    urllib.request.urlopen(r, timeout=45).read()

def enhance(pid):
    raw = get_raw(pid)
    # strip any previous enhancement block (idempotent)
    raw = re.sub(r"<style id=\"km-enhance-css\">.*?</style>\s*", "", raw, flags=re.S)
    raw = re.sub(r"<script id=\"km-enhance\">.*?</script>\s*", "", raw, flags=re.S)
    # ensure the article carries the km-enhanced class
    if "km-enhanced" not in raw:
        raw = raw.replace('class="kitamen-article"', 'class="kitamen-article km-enhanced"', 1)
    if "km-enhanced" not in raw:
        print(f"  #{pid}: WARN no .kitamen-article wrapper found; injecting wrapper class skipped")
    new = STYLE + "\n" + raw.strip() + "\n" + SCRIPT
    put(pid, new)
    # verify persisted
    chk = get_raw(pid)
    ok = ('km-enhance-css' in chk) and ('id="km-enhance"' in chk) and ('km-enhanced' in chk)
    print(f"  #{pid}: {'OK' if ok else 'FAILED'} (style={'km-enhance-css' in chk}, script={'id=\"km-enhance\"' in chk}, class={'km-enhanced' in chk})")
    return ok

if __name__ == "__main__":
    ids = sys.argv[1:]
    if not ids:
        print("usage: python3 enhance_post.py <post_id> [...]"); sys.exit(1)
    for pid in ids:
        enhance(pid)
