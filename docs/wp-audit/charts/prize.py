#!/usr/bin/env python3
"""Canonical prize-pool dedup for the Malaysian grassroots esports census.

WHY THIS EXISTS
---------------
Prize pools repeat across a series' stages: an organiser advertises one RM10,000
pool and every stage row (Qualifiers, Group Stage, Playoffs) carries that same
figure. Summing the raw rows therefore double-counts money that only exists once.
Raw rows: 272 / RM1,108,746. Deduped: see below.

The original pipeline (grassroots.mjs) that produced the first published totals was
lost before it was committed. Its aggregate output survives in grassroots.json and
its percentiles are reproduced here EXACTLY (median 1950, p25 1000, p75 3500,
p90 9000, min 80, max 70000), but its event count and grand total are not
re-derivable. Rather than keep an unreproducible number load-bearing, this module
defines the rule explicitly and every published figure now derives from it plus the
committed snapshot (events-2026-07-15.csv). Stated in the articles' method sections.

THE RULE
--------
Two rows are the same tournament when ALL of:
  1. they share a series root -- the event name with its trailing stage segment
     removed (the text after the last " - "). A name with no " - " has no root and
     is NEVER merged: identical repeated names are genuinely recurring events
     (e.g. "Mobile Legend Big Bang E-Sports Tournament" ran 4 separate times at
     RM3,000 each -- that is RM12,000 of real prize money, not RM3,000).
  2. they advertise the SAME amount. A series whose stages carry different figures
     is listing different pools, so those stay separate.
  3. their game sets INTERSECT. A carnival that runs a per-title sub-event under one
     banner ("... - FC26 Mini Challenge" vs "... - Tekken 8 Mini Challenge", RM450
     each) is two tournaments with two pools, not one -- disjoint titles, no merge.

Only rows with a positive RM amount are counted. USD rows are the professional tier
(excluded upstream); the 3 rows with an explicit RM0 and the 97 with no prize stated
are counted as events but contribute no money.
"""
import csv
import os

CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events-2026-07-15.csv")


def games(row):
    return {g.strip() for g in row["games"].split("|") if g.strip()}


def amount(row):
    try:
        return float(row["prize_amount"])
    except (TypeError, ValueError):
        return None


def root(name):
    """Series root, or None when the name carries no stage segment (never merge)."""
    return name.rsplit(" - ", 1)[0].strip() if " - " in name else None


def load(path=CSV):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def paying_rows(rows):
    """Grassroots rows advertising a positive RM pool."""
    return [r for r in rows
            if r["tier"] == "grassroots" and r["prize_currency"] == "RM"
            and amount(r) and amount(r) > 0]


def dedup(rows):
    """Collapse series stages -> one entry per distinct tournament.

    Returns a list of (representative_row, amount). Rows sharing (root, amount) are
    clustered transitively by game overlap, so a 3-stage series with a common title
    collapses to one entry while disjoint-title sub-events stay separate.
    """
    groups = {}
    for r in paying_rows(rows):
        groups.setdefault((root(r["name"]), r["prize_amount"]), []).append(r)

    out = []
    for (rt, _amt), members in groups.items():
        if rt is None:                      # no stage segment -> each row stands alone
            out += [(r, amount(r)) for r in members]
            continue
        clusters = []                       # [(game_set, [rows])]
        for r in members:
            g = games(r)
            hit = [c for c in clusters if c[0] & g]
            if not hit:
                clusters.append([set(g), [r]])
            else:                           # merge every cluster this row touches
                keep = hit[0]
                keep[0] |= g
                keep[1].append(r)
                for c in hit[1:]:
                    keep[0] |= c[0]
                    keep[1] += c[1]
                    clusters.remove(c)
        out += [(c[1][0], amount(c[1][0])) for c in clusters]
    return out


def pct(values, q):
    """Nearest-rank percentile -- the definition the whole cluster is published on.

    NOT statistics.median: that averages the two middle values and disagrees with
    the published per-state figures on 8 of 16 states.
    """
    s = sorted(values)
    return s[min(len(s) - 1, int(len(s) * q))]


if __name__ == "__main__":
    rows = load()
    raw = paying_rows(rows)
    dd = dedup(rows)
    vals = [a for _r, a in dd]
    print(f"raw rows   n={len(raw):3d} total=RM{int(sum(amount(r) for r in raw)):,}")
    print(f"deduped    n={len(dd):3d} total=RM{int(sum(vals)):,}")
    print(f"median={pct(vals,.5):g} p25={pct(vals,.25):g} p75={pct(vals,.75):g} "
          f"p90={pct(vals,.9):g} min={min(vals):g} max={max(vals):g}")
