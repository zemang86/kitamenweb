#!/usr/bin/env python3
"""Scrape the official MEL26 registration listing at esukan.gg/mel26 -> mel26.json.

WHY THIS EXISTS
---------------
ESI announced MEL26 registration with a Facebook post carrying no details at all: no
games, no dates, no prize pool. Every concrete number we publish therefore comes from
the registration portal itself, and it must stay re-derivable -- same policy as the
prize/venue restatements in the esports-data cluster. Never hand-type a figure from
this portal into an article; read it out of mel26.json.

The listing has TWO competition types with DIFFERENT shapes -- this is the single most
important thing to know about the portal:

  * State League  -- per state. /mel26?country_state_id=<1..16>&league=state_series_game
  * Women's Open Series -- NATIONAL, one bracket for the whole country. The state picker
    disappears on this tab and every state id returns the SAME two tournaments
    (tid 20621/20622). Fetching it per state and concatenating would report 32 women's
    events where there are 2.

Prize values of 0 mean "not published on the portal yet", NOT "no prize". The women's
brackets currently render 0. Never publish a 0 as RM0.

SNAPSHOT, NOT A CONSTANT
------------------------
`confirmed` (the n/128 counter) moves as entries are processed. It is captured with a
`scraped_at` stamp and must only ever be published as "as of <date>". Prize, game,
format, slots and date are stable facts; the entrant counters are not.
"""
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from html import unescape as html_unescape

BASE = "https://www.esukan.gg/mel26"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
LEAGUES = {"state": "state_series_game", "women": "women_series_game"}
MYT = timezone(timedelta(hours=8))

# The portal keys states by opaque id; this is the on-page label order, verified by
# reading the `state-btn active` label back out of each fetched page (see check below).
STATES = {1: "Johor", 2: "Kedah", 3: "Kelantan", 4: "Kuala Lumpur", 5: "Labuan",
          6: "Melaka", 7: "Negeri Sembilan", 8: "Pahang", 9: "Perak", 10: "Perlis",
          11: "Pulau Pinang", 12: "Putrajaya", 13: "Sabah", 14: "Sarawak",
          15: "Selangor", 16: "Terengganu"}

# Cards are split out FIRST, then each block is parsed with anchored one-field regexes.
# A single monolithic pattern chaining `.*?` across the whole 54KB page backtracks
# catastrophically the moment one field is missing -- the first version of this file
# pegged a core for 3 minutes because it looked for `fa-users` when the portal emits
# `fa-user-friends`. Per-block parsing makes a wrong field name a loud KeyError instead.
SPLIT = re.compile(r'<a href="https://www\.esukan\.gg/tournament/\d+" class="tournament-card-link">')
TID = re.compile(r'tournament/(\d+)" class="tournament-card-link"')
HEAD = re.compile(r'<div class="small-info">\s*([^/<]+?)\s*/\s*([\d:]+)\s*/\s*([^<]+?)\s*</div>')
TITLE = re.compile(r'<div class="tournament-title">\s*([^<]+?)\s*</div>')
PRIZE = re.compile(r'fa-coins[^>]*></i>\s*([\d,]+)')
FORMAT = re.compile(r'fa-gamepad[^>]*></i>\s*([^<]+?)\s*</span>')
# The listing card's "n/128" counter is CONFIRMED entrants, not registered ones. The
# overview tab reports both and they differ a lot early on (eFootball Selangor read
# registered=74, confirmed=0 on day 2). Named `confirmed` so no downstream prose can
# quietly turn it into "teams registered" -- see scrape_overview.py for the real figure.
SEATS = re.compile(r'fa-user-friends[^>]*></i>\s*(\d+)\s*/\s*(\d+)')

ACTIVE_STATE = re.compile(r'class="state-btn active">\s*([^<]+?)\s*</a>', re.S)


def fetch(url, expect_state=None, tries=4):
    """GET a listing page, retrying responses that come back without the expected picker.

    Under rapid sequential requests the portal intermittently serves a page missing its
    `state-btn active` marker. That is a transient bad response, not a markup change --
    the same URL returns the real page on retry. Retry rather than abort, but never
    *skip*: a silently dropped state would understate every national total.
    """
    for attempt in range(tries):
        html = urllib.request.urlopen(
            urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")
        if expect_state is None:
            return html
        got = ACTIVE_STATE.search(html)
        if got and got.group(1) == expect_state:
            return html
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"{url}: never rendered as {expect_state!r} in {tries} tries")


def parse(html, league, state=None, sid=None):
    """Cards on one listing page. `state` is None for the national women's series."""
    # Cut the page at each card anchor; block i belongs to the anchor that opened it.
    anchors = list(SPLIT.finditer(html))
    rows = []
    for i, a in enumerate(anchors):
        end = anchors[i + 1].start() if i + 1 < len(anchors) else len(html)
        blk = html[a.start():end]

        def one(rx, what):
            m = rx.search(blk)
            assert m, f"{state or 'national'}/{league}: card {i} has no {what} -- markup changed"
            return m

        tid = int(one(TID, "tournament id").group(1))
        date, tm, game = (g.strip() for g in one(HEAD, "date/time/game").groups())
        confirmed, slots = (int(g) for g in one(SEATS, "seat counter").groups())
        prize = int(one(PRIZE, "prize").group(1).replace(",", ""))
        rows.append({
            "tid": tid, "url": f"https://www.esukan.gg/tournament/{tid}", "league": league,
            "state": state, "state_id": sid,
            "date": date, "time": tm, "game": game,
            "title": html_unescape(one(TITLE, "title").group(1).strip()),
            # 0 on the portal means "not published yet", not "no prize". Kept distinct so
            # no downstream sum can quietly treat an unannounced pool as a real zero.
            "prize": prize if prize else None,
            "format": one(FORMAT, "format").group(1).strip(),
            "confirmed": confirmed, "slots": slots,
        })
    return rows


def main():
    out = []

    # 1. State League -- genuinely per state.
    for sid, name in STATES.items():
        url = f"{BASE}?country_state_id={sid}&league={LEAGUES['state']}"
        out.extend(parse(fetch(url, expect_state=name), "state", state=name, sid=sid))
        time.sleep(0.4)  # be polite to a government-adjacent portal

    # 2. Women's Open Series -- ONE national bracket set. Fetched once, on purpose.
    women = parse(fetch(f"{BASE}?league={LEAGUES['women']}"), "women")
    assert women, "women's series returned no tournaments"
    out.extend(women)

    out.sort(key=lambda r: (r["league"], r["state_id"] or 0, r["game"]))

    # A tournament id must appear exactly once. This is the assertion that would have
    # caught the women's series being 16x duplicated had it been scraped per state.
    tids = [r["tid"] for r in out]
    assert len(tids) == len(set(tids)), "duplicate tournament ids across pages"
    assert len({r["state"] for r in out if r["league"] == "state"}) == 16, "expected 16 states"

    doc = {"scraped_at": datetime.now(MYT).isoformat(timespec="seconds"),
           "source": BASE, "n": len(out), "rows": out}
    json.dump(doc, open("mel26.json", "w"), indent=1, ensure_ascii=False)
    print(f"scraped {len(out)} tournaments -> mel26.json  @ {doc['scraped_at']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
