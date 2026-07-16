#!/usr/bin/env python3
"""Cuts for A6 (venues), A8 (the Malay-language half), A10 (women's events).

Every figure derives from the committed snapshot through prize.py (money),
venues.py (where) and language.py (naming). Nothing here is hand-typed.
Percentiles use the nearest-rank definition the whole cluster is published on.
"""
import collections
import datetime
import json

from prize import load, dedup, games, pct
from venues import categorise, counts, LABELS, PURPOSE_BUILT
from language import is_malay, is_women, series, head_noun

import re

rows = load()
g = [r for r in rows if r["tier"] == "grassroots"]
pro = [r for r in rows if r["tier"] == "pro"]
cat = categorise(rows)
CAT = {id(r): c for r, c in cat}
DD = {id(r): a for r, a in dedup(rows)}          # deduped prize pool per event
O = {}

O["grass_n"] = len(g)
O["pro_n"] = len(pro)
O["labels"] = LABELS

# ------------------------------------------------ A6: where Malaysia plays
c = counts(rows)
PHYS = len(cat)
O["phys_n"] = PHYS
O["online_n"] = sum(1 for r in g if r["kind"] == "online")
O["venues_distinct"] = len({r["venue"].strip() for r, _ in cat})
O["venue_counts"] = [[k, v, round(v / PHYS * 100, 1)] for k, v in c.most_common()]
O["built_n"] = sum(v for k, v in c.items() if k in PURPOSE_BUILT)
O["built_pct"] = round(O["built_n"] / PHYS * 100)
O["borrowed_n"] = PHYS - O["built_n"]
O["borrowed_pct"] = round(O["borrowed_n"] / PHYS * 100)
O["mall_dewan"] = c["mall"] + c["dewan"]
O["mall_dewan_pct"] = round(O["mall_dewan"] / PHYS * 100)

# money by venue type -- the counterintuitive cut: purpose-built pays least
by = collections.defaultdict(list)
for r, k in cat:
    if id(r) in DD:
        by[k].append(DD[id(r)])
O["median_by_venue"] = sorted([[k, pct(v, .5), len(v)] for k, v in by.items() if len(v) >= 5],
                              key=lambda x: -x[1])

# weekend share by venue type
wk = {}
for k in c:
    rs = [r for r, kk in cat if kk == k]
    wk[k] = round(sum(1 for r in rs if datetime.date.fromisoformat(r["date_from"]).weekday() >= 4)
                  / len(rs) * 100)
O["weekend_by_venue"] = wk

# the geography of the venue layer
KV = {"KUALA LUMPUR", "SELANGOR", "PUTRAJAYA"}
O["geo"] = {}
for lab, f in (("kv", lambda r: r["place"] in KV), ("rest", lambda r: r["place"] not in KV)):
    rs = [(r, k) for r, k in cat if f(r)]
    cc = collections.Counter(k for _r, k in rs)
    O["geo"][lab] = {"n": len(rs), "mix": [[k, v, round(v / len(rs) * 100, 1)] for k, v in cc.most_common()]}

O["repeat_venues"] = [[v, n] for v, n in
                      collections.Counter(r["venue"].strip() for r, _ in cat).most_common(6) if n > 1]

# ------------------------------------------------ A8: the Malay-language half
my = [r for r in g if is_malay(r)]
en = [r for r in g if not is_malay(r)]
O["malay_n"] = len(my)
O["malay_pct"] = round(len(my) / len(g) * 100)
O["english_n"] = len(en)
O["malay_pro_n"] = sum(1 for r in pro if is_malay(r))
O["malay_alltier_pct"] = round(sum(1 for r in rows if is_malay(r)) / len(rows) * 100)

# One head noun per event, so these sum to malay_n and may be added.
O["head_nouns"] = [[w, n] for w, n in collections.Counter(head_noun(r) for r in my).most_common()]
assert sum(n for _w, n in O["head_nouns"]) == len(my), "head nouns must partition the Malay-named set"

for lab, rs in (("malay", my), ("english", en)):
    v = [DD[id(r)] for r in rs if id(r) in DD]
    O[f"{lab}_median"] = pct(v, .5)
    O[f"{lab}_paying_n"] = len(v)
    O[f"{lab}_total"] = int(sum(v))
    O[f"{lab}_online_pct"] = round(sum(1 for r in rs if r["kind"] == "online") / len(rs) * 100)
    phys = [r for r in rs if id(r) in CAT]
    cc = collections.Counter(CAT[id(r)] for r in phys)
    O[f"{lab}_venue_mix"] = [[k, v2, round(v2 / len(phys) * 100, 1)] for k, v2 in cc.most_common()]
    O[f"{lab}_phys_n"] = len(phys)

st = collections.Counter(r["place"] for r in my)
al = collections.Counter(r["place"] for r in g)
O["malay_by_state"] = sorted([[p, n, al[p], round(n / al[p] * 100)] for p, n in st.items() if al[p] >= 8],
                             key=lambda x: -x[3])

# ------------------------------------------------ A10: women's events
w = [r for r in g if is_women(r)]
O["women_n"] = len(w)
O["women_pct"] = round(len(w) / len(g) * 100, 1)
O["women_events"] = sorted(
    [[series(r["name"]), int(DD[id(r)]), r["place"], sorted(games(r))] for r in w if id(r) in DD],
    key=lambda x: -x[1])
O["women_distinct"] = len({series(r["name"]) for r in w})
wv = [DD[id(r)] for r in w if id(r) in DD]
allv = sorted(a for _r, a in dedup(rows))
O["women_total"] = int(sum(wv))
O["women_median"] = pct(wv, .5)
O["women_money_pct"] = round(sum(wv) / sum(allv) * 100, 1)
O["nat_median"] = pct(allv, .5)
O["women_games"] = collections.Counter(t for r in w for t in games(r)).most_common()
O["women_places"] = collections.Counter(r["place"] for r in w).most_common()
O["women_offline_states"] = sorted({r["place"] for r in w if r["kind"] == "state"})
pw = [r for r in pro if is_women(r)]
O["women_pro_n"] = len(pw)
O["women_pro_pct"] = round(len(pw) / len(pro) * 100, 1)
O["women_pro_series"] = sorted({series(r["name"]) for r in pw})

if __name__ == "__main__":
    json.dump(O, open("cuts5.json", "w"), indent=1, ensure_ascii=False)
    print("=== A6 venues")
    print(f"  physical={O['phys_n']} distinct={O['venues_distinct']} online={O['online_n']}")
    print(f"  purpose-built={O['built_n']} ({O['built_pct']}%)  borrowed={O['borrowed_n']} ({O['borrowed_pct']}%)")
    print(f"  malls+dewan={O['mall_dewan']} ({O['mall_dewan_pct']}%)")
    print("  median by venue:", [(LABELS[k][:18], int(m), n) for k, m, n in O["median_by_venue"][:4]])
    print("=== A8 malay")
    print(f"  malay={O['malay_n']} ({O['malay_pct']}%)  pro={O['malay_pro_n']}  "
          f"median RM{O['malay_median']:,.0f} vs english RM{O['english_median']:,.0f}")
    print(f"  online: malay {O['malay_online_pct']}% vs english {O['english_online_pct']}%")
    print("  head nouns:", O["head_nouns"][:6])
    print("  by state:", O["malay_by_state"][:4])
    print("=== A10 women")
    print(f"  {O['women_n']} rows ({O['women_pct']}%), {O['women_distinct']} distinct tournaments")
    print(f"  total RM{O['women_total']:,} = {O['women_money_pct']}% of money; median RM{O['women_median']:,.0f} "
          f"vs national RM{O['nat_median']:,.0f}")
    print(f"  offline states: {O['women_offline_states']}   places: {O['women_places']}")
    print(f"  pro women: {O['women_pro_n']} ({O['women_pro_pct']}%) {O['women_pro_series']}")
