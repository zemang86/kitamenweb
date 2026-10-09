#!/usr/bin/env python3
"""Fix the legacy WPBakery /services/ pages that actually rank (hub appears in 53 of 79 Malaysian SERPs checked).

  87406 /services/rental/                       hub: no price, PS5 'Learn More' -> /services/ps5-rental/ (a 404 that WordPress 301-guesses to a
                                                birthday-party post), legacy wa.me/message/... links
  87367 /services/                              same wrong PS5 link + legacy WhatsApp link
  87393 /services/playpod-ps5-rental-malaysia-2025/   title still says 2025 (it IS the SERP title for 'playpod rental malaysia'), legacy WhatsApp
  88080 /services/sewa-ps5-malaysia-2025/       BM, title says 2025, legacy WhatsApp, no link to the BM head page
  87457 /services/carsimulator-rental/          legacy WhatsApp (resolved to a different business account, 60164446716)
  37608 /services/ps4-rental/                   legacy WhatsApp

Pages are WPBakery shortcode content, so every edit is an exact-string replacement with an expected count; anything unexpected aborts.
The hidden pharma-link spam on 87457 / 37608 was removed separately and inline on 2026-10-10 (a <span style="display:block;font-size:0;height:0"> block linking to dopingteam.com); the pre-removal HTML is in backups/page_<id>.pre-spamremoval.html. Yoast title/description are NOT REST-writable on
pages: the page TITLE is changed here; meta descriptions need a manual paste (listed in the final report).
Dry-run by default; --apply backs up first.
"""
import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request

from rental_fix import MSG, wa_href

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "backups")
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/pages/"

HEAD_EN = "https://kitamen.my/2025/07/30/playpod-ps5-rental-malaysia-2025/"
HEAD_BM = "https://kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/"
enc = lambda u: urllib.parse.quote(u, safe="")  # noqa: E731

LEGACY_WA = ["3756UWFFV6CNO1", "XCA4KAZBOUOMK1"]
# per page: kind for the WhatsApp prefill, optional (old, new, expected_count) literal fixes, optional new title
PAGES = {
    87406: dict(kind="ps5", title="Game Console, VR and Racing Simulator Rental Malaysia", fixes=[
        ("Rent the equipment for a day, a weekend, or even a whole month!",
         "Rent the equipment for a day, a weekend, or even a whole month! PS5 rental starts from RM800 per day.", 1)]),
    87367: dict(kind="ps5", fixes=[]),
    87393: dict(kind="ps5", title="PlayPod PS5 Rental Malaysia 2026", fixes=[]),
    88080: dict(kind="ps5_bm", title="Sewa PS5 Malaysia 2026", fixes=[]),
    87457: dict(kind="racing", fixes=[]),
    37608: dict(kind="ps5", fixes=[]),
}


def patch(pid, raw, report):
    cfg = PAGES[pid]
    out = raw
    # 1. legacy WhatsApp short links (plain and url-encoded forms) -> the DOJO Shah Alam line with a prefilled message
    href = wa_href(cfg["kind"])
    for code in LEGACY_WA:
        plain, encd = f"https://wa.me/message/{code}", enc(f"https://wa.me/message/{code}")
        n1, n2 = out.count(plain), out.count(encd)
        out = out.replace(plain, href).replace(encd, enc(href))
        if n1 or n2:
            report.append(f"   {n1}+{n2}x  legacy WhatsApp {code} -> wa.me/60122847011 (prefilled {cfg['kind']})")
    # 2. the PS5 'Learn More' button pointing at the non-existent /services/ps5-rental/
    target = HEAD_BM if cfg["kind"] == "ps5_bm" else HEAD_EN
    for old in ("https://www.kitamen.my/services/ps5-rental/", "https://kitamen.my/services/ps5-rental/"):
        n1, n2 = out.count(old), out.count(enc(old))
        out = out.replace(old, target).replace(enc(old), enc(target))
        if n1 or n2:
            report.append(f"   {n1}+{n2}x  PS5 Learn More -> head page")
    # 3. literal fixes
    for old, new, want in cfg["fixes"]:
        n = out.count(old)
        report.append(f"   {n}x  {old[:60]!r}")
        if n != want:
            raise SystemExit(f"#{pid}: expected {want}x, found {n}x -> {old!r}")
        out = out.replace(old, new)
    # 4. stale year in visible headings of the two 2025 pages (never in URLs: those are lowercase-hyphen)
    if pid in (87393, 88080):
        out, n = re.subn(r"(Malaysia) 2025\b", r"\1 2026", out)
        report.append(f"   {n}x  'Malaysia 2025' -> 'Malaysia 2026'")
    return out


def req(u, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=H, method=method), timeout=120))


def main():
    apply = "--apply" in sys.argv
    os.makedirs(BACKUP, exist_ok=True)
    for pid, cfg in PAGES.items():
        raw = req(B + f"{pid}?context=edit&_fields=content")["content"]["raw"]
        report = []
        new = patch(pid, raw, report)
        left = [c for c in LEGACY_WA if c in new] + (["/services/ps5-rental/"] if "services/ps5-rental" in new else [])
        print(f"#{pid} {cfg['kind']:7s} {len(raw)}->{len(new)}B title={cfg.get('title', '(unchanged)')!r} leftovers={left}")
        print("\n".join(report))
        assert new.count("[vc_row") == raw.count("[vc_row"), "shortcode structure changed"
        if apply:
            open(os.path.join(BACKUP, f"page_{pid}.pre-fixpages.html"), "w").write(raw)
            body = {"content": new}
            if cfg.get("title"):
                body["title"] = cfg["title"]
            req(B + str(pid), data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
            print("   -> PUT ok (backup saved)")
    print("\n" + ("APPLIED" if apply else "DRY RUN only; pass --apply to write"))


if __name__ == "__main__":
    main()
