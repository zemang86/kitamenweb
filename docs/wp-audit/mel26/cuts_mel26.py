#!/usr/bin/env python3
"""Every MEL26 figure the articles are allowed to state, derived from the scrape.

Import `O` and read numbers out of it. Nothing about MEL26 gets hand-typed into prose --
that is the rule that stopped the venue/prize figures in the esports-data cluster from
drifting, and it applies here with more force because this portal is live and changing.

Run directly to print the cut sheet.
"""
import json
from collections import Counter, defaultdict

LISTING = json.load(open("mel26.json"))
OVERVIEW = json.load(open("mel26_overview.json"))
ROWS = LISTING["rows"]
OV = {o["tid"]: o for o in OVERVIEW["rows"]}

STATE = [r for r in ROWS if r["league"] == "state"]
WOMEN = [r for r in ROWS if r["league"] == "women"]

# Short names for prose. The portal's own strings are the source of truth for identity;
# these are only for readability in tables.
SHORT = {"Mobile Legends: Bang Bang": "Mobile Legends: Bang Bang (MLBB)",
         "PUBG MOBILE": "PUBG Mobile", "eFootball (Mobile)": "eFootball Mobile"}


def _uniform(rows, field, src=None):
    """The single value of `field` across rows, or raise. Uniformity is a CLAIM we make
    in prose ('every bracket is free to enter') so it has to be checked, not assumed."""
    vals = {(OV[r["tid"]][field] if src == "ov" else r[field]) for r in rows}
    assert len(vals) == 1, f"{field} is not uniform: {sorted(vals, key=str)}"
    return vals.pop()


def build():
    games = [g for g, _ in Counter(r["game"] for r in STATE).most_common()]

    # Prize per game is uniform across states -- verified, not assumed.
    prize_by_game = {}
    for g in games:
        rows = [r for r in STATE if r["game"] == g]
        prize_by_game[g] = {
            "n": len(rows),
            "prize": _uniform(rows, "prize"),
            "format": _uniform(rows, "format"),
            "placings": OV[rows[0]["tid"]]["placings"],
        }
        # every bracket of a game must publish the same split
        splits = {json.dumps(OV[r["tid"]]["placings"]) for r in rows}
        assert len(splits) == 1, f"{g}: placing splits differ across states"

    state_total = sum(r["prize"] for r in STATE)
    per_state = state_total // len({r["state"] for r in STATE})

    # Published placings sum to LESS than the declared pool. That gap is real and
    # unexplained by the portal (its /prize tab 500s), so it is surfaced, never hidden.
    gaps = {}
    for g, d in prize_by_game.items():
        paid = sum(p["amount"] for p in d["placings"])
        gaps[g] = {"pool": d["prize"], "published": paid, "gap": d["prize"] - paid}

    # Registration momentum: a SNAPSHOT. Only ever published with the timestamp.
    reg_by_game = defaultdict(int)
    for r in ROWS:
        reg = OV[r["tid"]]["registered"]
        if reg is not None:
            reg_by_game[r["game"]] += int(reg)

    o = {
        "scraped_at": LISTING["scraped_at"],
        "n_total": len(ROWS), "n_state": len(STATE), "n_women": len(WOMEN),
        "n_states": len({r["state"] for r in STATE}),
        "games": games,
        "games_short": [SHORT[g] for g in games],
        "prize_by_game": prize_by_game,
        "gaps": gaps,
        "state_total": state_total,
        "per_state": per_state,
        "slots": int(_uniform(ROWS, "slots")),
        "total_slots": sum(r["slots"] for r in ROWS),
        "fee": _uniform(ROWS, "fee", "ov"),
        "reg_open": _uniform(ROWS, "reg_open", "ov"),
        "reg_close": _uniform(ROWS, "reg_close", "ov"),
        "comp_start": _uniform(ROWS, "comp_start", "ov"),
        "comp_end": _uniform(ROWS, "comp_end", "ov"),
        "women_games": [SHORT[r["game"]] for r in WOMEN],
        "women_prize_published": any(r["prize"] for r in WOMEN),
        "registered_by_game": dict(reg_by_game),
        "registered_total": sum(reg_by_game.values()),
    }

    # The women's pools are unannounced; if that ever changes the articles must be
    # rewritten rather than silently keep saying "not yet published".
    assert not o["women_prize_published"], "women's prize pool is now published - update the prose"
    assert o["n_state"] == o["n_states"] * len(games), "state grid is not complete"
    return o


O = build()

if __name__ == "__main__":
    print(json.dumps(O, indent=1, ensure_ascii=False))
