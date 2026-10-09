#!/usr/bin/env python3
"""Phase 1 of the rentals SEO push: make the rental cluster say ONE true thing.

Fixes (all evidence in research-rental-audit.md / research-rental-competitors.md):
  * Price contradiction. Seven posts said a standard PS5 is "RM150-RM250/day" sourced to a "KITAMEN provider comparison".
    That was a market range, not KITAMEN's rate. KITAMEN's own published rate is from RM800/day (console + 2 controllers +
    selected games) and from RM1,500/day with a 4K TV (the PlayPod page / #88057). Hazman confirmed "from RM800" 2026-10-09.
  * Unsourced / unverifiable claims removed: "over 30% of cheap rentals failed" (88495), "dwell time +35%" (88501),
    "Mixed customer reviews" about a named competitor (88498), "hidden costs are common" (88498).
  * "A refundable deposit is standard" appeared on four pages but KITAMEN has no published deposit policy. Replaced with
    "terms are stated in your quote".
  * WhatsApp CTA: same number (wa.me/60122847011, the DOJO Shah Alam line) but with a prefilled message per product/language.
  * Yoast title override (<=60 chars, brand-last) -- every rental title was >60 chars and ended in the site tagline.
  * JSON-LD author -> KITAMEN, dateModified -> today (was frozen at 2026-06-18).

NOT touched here: 88057 / 91206 / 91532 are fully rewritten by build_head.py (they get their WhatsApp/title there).
Every text fix is applied to the whole raw string BEFORE the JSON-LD is parsed, so the on-page FAQ and the schema receive
the identical edit. Dry-run by default; --apply backs up each post first.
"""
import base64
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "backups")
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/posts/"
WA = "https://wa.me/60122847011"

MSG = {
    "ps5": "Hi KITAMEN, I would like a quote for PS5 rental.\nDate: \nVenue / area: \nEvent type: \nNumber of guests: ",
    "ps5_bm": "Hai KITAMEN, saya ingin tanya harga sewa PS5.\nTarikh: \nLokasi: \nJenis acara: \nBilangan tetamu: ",
    "racing": "Hi KITAMEN, I would like a quote for racing simulator rental.\nDate: \nVenue / area: \nEvent type: \nNumber of rigs: ",
    "vr": "Hi KITAMEN, I would like a quote for VR rental.\nDate: \nVenue / area: \nEvent type: ",
    "switch": "Hi KITAMEN, I would like a quote for Nintendo Switch / party console rental.\nDate: \nVenue / area: \nEvent type: ",
    "pc": "Hi KITAMEN, I would like a quote for gaming PC / LAN rig rental.\nDate: \nVenue / area: \nNumber of seats: ",
}
KIND = {**{i: "ps5" for i in (88492, 88495, 88498, 88501, 90765, 91204, 91205, 91207, 91226, 91636, 91637)},
        **{i: "ps5_bm" for i in (88082, 91533, 91534, 91642)},
        **{i: "racing" for i in (91283, 91284, 91285, 91286, 91299, 91638)},
        91639: "vr", 91640: "switch", 91641: "pc"}


def wa_href(kind):
    return f'{WA}?text={urllib.parse.quote(MSG[kind], safe="")}'


# Yoast title overrides (<=60 incl. brand). Posts with RM800 in the body may carry it in the title.
TITLE = {
    88492: "PS5 Rental Providers in Malaysia Compared (2026) | KITAMEN",
    88495: "Why Cheap PS5 Rentals Cost More: Malaysia 2026 | KITAMEN",
    88498: "PS5 Rental Packages Malaysia: Event Options | KITAMEN",
    88501: "PS5 Rental for Corporate Events in Malaysia | KITAMEN",
    90765: "PS5 Rental KL & Klang Valley from RM800/Day | KITAMEN",
    91204: "Rent or Buy a PS5 in Malaysia? Cost Compared | KITAMEN",
    91205: "PS5 Rental for Birthday Parties in Malaysia | KITAMEN",
    91207: "Monthly PS5 Rental Malaysia for Offices & Cafes | KITAMEN",
    91226: "How to Rent a PS5 in Malaysia, Step by Step | KITAMEN",
    91636: "PS5 Rental Penang: Delivery & Event Setup | KITAMEN",
    91637: "PS5 Rental Johor Bahru: Delivery & Setup | KITAMEN",
    88082: "Sewa PlayPod PS5 Malaysia: Acara & Majlis | KITAMEN",
    91533: "Sewa PS5 KL & Lembah Klang untuk Acara | KITAMEN",
    91534: "Sewa PS5 Majlis Hari Jadi & Acara | KITAMEN",
    91642: "Sewa PS5 Pulau Pinang & Johor Bahru | KITAMEN",
    91283: "Racing Simulator Rental Malaysia for Events | KITAMEN",
    91284: "Racing Simulator Rental KL & Klang Valley | KITAMEN",
    91285: "Racing Simulator Rental for Corporate Events | KITAMEN",
    91286: "Racing Simulator Rental Price Malaysia | KITAMEN",
    91299: "Sim Racing Wheel Brands: Fanatec vs Logitech | KITAMEN",
    91638: "Racing Simulator Rental Penang & Johor Bahru | KITAMEN",
    91639: "VR Rental Malaysia for Events | KITAMEN",
    91640: "Nintendo Switch & Party Console Rental Malaysia | KITAMEN",
    91641: "Gaming PC & LAN Rig Rental for Tournaments | KITAMEN",
}
METADESC = {
    90765: "PS5 rental in Kuala Lumpur and the Klang Valley from RM800 a day: KITAMEN delivers and sets up the console, controllers and games for events and parties.",
}

KITAMEN_PRICE = ("KITAMEN’s PS5 rental starts from RM800 per day for a console, two controllers and selected games, and from "
                 "RM1,500 per day with a 4K TV. Final quotes depend on duration, location and add-ons. Home-delivery rental "
                 "listings advertise lower daily rates, but those are a console dropped at your door, not an event setup with "
                 "technical support.")
RANGE_SENT = ("PS5 rentals in Malaysia vary from budget packages at RM150–RM250 per day to premium PlayPod experiences from "
              "KITAMEN offering full setups and support.")
DEPOSIT_PS5 = ("Deposit and payment terms depend on the package and the number of units, and they are stated in your quote "
               "before you confirm. Ask us on WhatsApp for the terms that apply to your booking.")

FIXES = {
    88492: [(RANGE_SENT, KITAMEN_PRICE)],
    88495: [(RANGE_SENT, KITAMEN_PRICE),
            ("Reports from local rental clients in 2024 show over 30% of cheap rentals failed to deliver as promised "
             "(source: RentSmartAsia data reviews).", "")],
    88498: [("Mixed customer reviews", "Peer-to-peer marketplace"),
            ("advertise budget packages, but hidden costs are common.",
             "advertise budget packages, so check what is included (delivery, controllers, TV and deposit) before you book.")],
    88501: [(RANGE_SENT, KITAMEN_PRICE),
            ("Studies show that gaming booths at exhibitions increase visitor dwell time by 35%. KITAMEN PlayPods take this "
             "further by adding:", "A gaming booth gives visitors a reason to stop, play and stay. KITAMEN PlayPods add:")],
    90765: [("<td>Typical PS5 day rental, standard setup</td><td>From RM150–RM250 per day</td><td>KITAMEN provider comparison</td>",
             "<td>PS5 rental per day (console, 2 controllers, selected games)</td><td>From RM800</td><td>KITAMEN</td>"),
            ("PS5 rental in Kuala Lumpur generally starts from around RM150 to RM250 per day for standard setups, while "
             "premium PlayPod packages with large screens, multiple controllers and on-site support cost more",
             "KITAMEN’s PS5 rental in Kuala Lumpur starts from RM800 per day for a console, two controllers and selected "
             "games, with 4K TV packages from RM1,500 per day. Final quotes depend on date, duration and add-ons")],
    91205: [("<td>Typical party PS5 day rental</td><td>From RM150-RM250 per day</td><td>KITAMEN provider comparison</td>",
             "<td>PS5 rental for a party or event, per day</td><td>From RM800 (console, 2 controllers, selected games)</td><td>KITAMEN</td>")],
    91226: [("<td>Typical standard PS5 day rental</td><td>From RM150-RM250 per day</td><td>KITAMEN provider comparison</td>",
             "<td>PS5 rental per day (console, 2 controllers, selected games)</td><td>From RM800</td><td>KITAMEN</td>"),
            ("<strong>Book and place the deposit.</strong> A refundable deposit locks your dates and covers the equipment.",
             "<strong>Confirm your quote.</strong> Once the package, dates and venue are agreed you confirm the booking; payment "
             "and deposit terms are stated in your quote."),
            ("then book with a refundable deposit. KITAMEN delivers", "then confirm your quote and book. KITAMEN delivers")],
}
REGEX_FIXES = {  # (pattern, replacement) -- used where the sentence tail varies between HTML and JSON-LD
    91226: [(r"Yes, a refundable deposit is standard to cover the equipment, and it is returned after the gear is collected in "
             r"good condition\. [^<\"]*", DEPOSIT_PS5)],
    91286: [(r"Yes, a refundable deposit is standard for racing simulator rentals to cover the equipment, returned after the "
             r"rigs are collected in good condition\. [^<\"]*",
             "Deposit and payment terms depend on the number and specification of the rigs, and they are stated in your quote "
             "before you confirm.")],
}
ALL_IDS = sorted(set(KIND) | set(TITLE))


def faq_parity(raw):
    names = [html.unescape(x) for x in re.findall(r"<h3>([^<]*\?)</h3>", raw)]
    m = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S)
    if not m:
        return None
    try:
        ld = json.loads(m.group(1))
    except ValueError:
        return None
    ans = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"</h3>\s*<p>(.*?)</p>", raw, re.S)]
    return (names == [q["name"] for q in ld.get("mainEntity", [])],
            ans == [q["acceptedAnswer"]["text"] for q in ld.get("mainEntity", [])])


def patch(pid, raw, report):
    out = raw
    for old, new in FIXES.get(pid, []):
        n = out.count(old)
        report.append(f"   {n}x  {old[:72]!r}")
        if n == 0:
            raise SystemExit(f"#{pid}: pattern not found -> {old!r}")
        out = out.replace(old, new)
    for pat, new in REGEX_FIXES.get(pid, []):
        out, n = re.subn(pat, new, out)
        report.append(f"   {n}x  regex {pat[:60]!r}")
        if n == 0:
            raise SystemExit(f"#{pid}: regex not found -> {pat!r}")
    if pid in KIND:
        out, n = re.subn(r'href="https://wa\.me/60122847011(?:\?[^"]*)?"', lambda m: f'href="{wa_href(KIND[pid])}"', out)
        report.append(f"   {n}x  WhatsApp href -> prefilled ({KIND[pid]})")
    # schema: author, dateModified (the first JSON-LD block is the BlogPosting/FAQPage)
    m = re.search(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', out, re.S)
    if m:
        ld = json.loads(m.group(2))
        if isinstance(ld.get("author"), dict):
            ld["author"]["name"] = "KITAMEN"
        ld["dateModified"] = "2026-10-09"
        out = out[:m.start(2)] + json.dumps(ld, ensure_ascii=False) + out[m.end(2):]
    return out


def req(u, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=H, method=method), timeout=90))


def main():
    apply = "--apply" in sys.argv
    only = [int(x) for x in sys.argv[1:] if x.isdigit()]
    os.makedirs(BACKUP, exist_ok=True)
    for pid in (only or ALL_IDS):
        raw = req(B + f"{pid}?context=edit&_fields=content")["content"]["raw"]
        report = []
        new = patch(pid, raw, report)
        p0, p1 = faq_parity(raw), faq_parity(new)
        if p0 and p0 == (True, True) and p1 != (True, True):
            raise SystemExit(f"#{pid}: FAQ parity BROKE (was {p0}, now {p1})")
        meta = {}
        if pid in TITLE:
            assert len(TITLE[pid]) <= 60, (pid, len(TITLE[pid]))
            meta["_yoast_wpseo_title"] = TITLE[pid]
        if pid in METADESC:
            assert 140 <= len(METADESC[pid]) <= 160, (pid, len(METADESC[pid]))
            meta["_yoast_wpseo_metadesc"] = METADESC[pid]
        left = len(re.findall(r"RM ?150", new))
        print(f"#{pid} {KIND.get(pid, '-'):7s} parity {p0}->{p1} | RM150 left={left} | {len(raw)}->{len(new)}B | title={meta.get('_yoast_wpseo_title', '-')!r}")
        print("\n".join(report))
        if apply:
            open(os.path.join(BACKUP, f"{pid}.pre-rentalfix.html"), "w").write(raw)
            body = {"content": new}
            if meta:
                body["meta"] = meta
            req(B + str(pid), data=json.dumps(body, ensure_ascii=False).encode(), method="POST")
            print("   -> PUT ok (backup saved)")
    print("\n" + ("APPLIED" if apply else "DRY RUN only; pass --apply to write"))


if __name__ == "__main__":
    main()
