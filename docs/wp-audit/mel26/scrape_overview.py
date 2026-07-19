#!/usr/bin/env python3
"""Pull the per-tournament overview tab for every MEL26 bracket -> mel26_overview.json.

The listing grid (scrape_mel26.py) gives game/date/prize/slots. The overview tab is where
the facts that actually matter to a player live: the registration WINDOW, the entry fee,
and the prize split. Run scrape_mel26.py first; this reads mel26.json for the tid list.

Endpoint: /tournament/<tid>/overview  (XHR fragment, no auth)

KNOWN PORTAL GAPS -- do not paper over these in prose:
  * /tournament/<tid>/prize returns HTTP 500. The only published split is whatever the
    overview renders (1st/2nd/3rd), which sums to LESS than the declared pool. The
    remainder is genuinely unpublished; never invent a 4th placing to make it balance.
  * /tournament/<tid>/rule renders boilerplate plus "TBC" -- the real ruleset is not out.
"""
import json
import re
import sys
import time
import urllib.request
from html import unescape

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
      "X-Requested-With": "XMLHttpRequest"}

# The overview is a flat label/value cascade, so it is read as a line stream rather than
# by CSS position -- the portal reflows this markup between tabs but keeps the labels.
MONEY = re.compile(r"MYR\s*([\d,]+)")


def lines(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S)
    t = unescape(re.sub(r"<[^>]+>", "\n", t))
    return [l.strip() for l in t.split("\n") if l.strip()]


def after(ls, label, n=1):
    """The n-th line following `label`, or None if the label is absent."""
    try:
        return ls[ls.index(label) + n]
    except (ValueError, IndexError):
        return None


def parse_overview(html, tid):
    ls = lines(html)

    def window(label):
        """A `Schedule` row renders as: label / start / '-' / end."""
        i = ls.index(label) if label in ls else None
        if i is None:
            return None, None
        return ls[i + 1], ls[i + 3]

    reg_open, reg_close = window("Online Registration Period")
    comp_start, comp_end = window("Competition date")

    pool = after(ls, "Total Prize Pool")
    placings = []
    for ord_ in ("1st", "2nd", "3rd", "4th", "5th"):
        if ord_ in ls:
            m = MONEY.match(after(ls, ord_) or "")
            if m:
                placings.append({"place": ord_, "amount": int(m.group(1).replace(",", ""))})

    return {
        "tid": tid,
        "fee": after(ls, "Registration Fee"),
        "pool": int(MONEY.match(pool).group(1).replace(",", "")) if pool and MONEY.match(pool) else None,
        "placings": placings,
        "mode": after(ls, "Mode"),
        "slots": after(ls, "Available"),
        "reg_open": reg_open, "reg_close": reg_close,
        "comp_start": comp_start, "comp_end": comp_end,
        "registered": after(ls, "Registered"),
    }


def main():
    listing = json.load(open("mel26.json"))
    out = []
    for i, row in enumerate(listing["rows"], 1):
        tid = row["tid"]
        url = f"https://www.esukan.gg/tournament/{tid}/overview"
        html = urllib.request.urlopen(
            urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")
        ov = parse_overview(html, tid)
        ov["title"] = row["title"]
        ov["league"] = row["league"]
        ov["state"] = row["state"]
        ov["game"] = row["game"]
        out.append(ov)
        print(f"  [{i}/{len(listing['rows'])}] {tid} {row['title'][:46]:46} "
              f"fee={ov['fee']} pool={ov['pool']} reg={ov['reg_open']}->{ov['reg_close']}")
        time.sleep(0.3)

    doc = {"scraped_at": listing["scraped_at"], "n": len(out), "rows": out}
    json.dump(doc, open("mel26_overview.json", "w"), indent=1, ensure_ascii=False)
    print(f"\nwrote mel26_overview.json ({len(out)} brackets)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
