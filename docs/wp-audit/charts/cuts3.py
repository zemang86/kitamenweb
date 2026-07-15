#!/usr/bin/env python3
"""Cuts for A2 (sold vs played), A3 (the RM1,950 scene), A9 (the weekend sport).

Every figure derives from the committed snapshot via prize.py -- nothing hand-typed.
Percentiles use the nearest-rank definition the whole cluster is published on.
"""
import collections, datetime, json
from prize import load, dedup, games, amount, pct, paying_rows

rows = load()
g = [r for r in rows if r["tier"] == "grassroots"]
pro = [r for r in rows if r["tier"] == "pro"]
O = {}

# ------------------------------------------------ A2: sold vs played
gt, pt = collections.Counter(), collections.Counter()
for r in g:
    for t in games(r):
        gt[t] += 1
for r in pro:
    for t in games(r):
        pt[t] += 1
titles = sorted(set(gt) | set(pt), key=lambda t: -(gt[t] + pt[t]))
O["titles"] = [{"t": t, "grass": gt[t], "pro": pt[t],
                "pro_share": round(pt[t] / (gt[t] + pt[t]) * 100) if (gt[t] + pt[t]) else 0}
               for t in titles]
O["pro_only"] = [t for t in titles if gt[t] == 0 and pt[t] > 0]
O["grass_only"] = [t for t in titles if pt[t] == 0 and gt[t] > 0]
O["both"] = [t for t in titles if gt[t] and pt[t]]
O["n_titles_all"] = len(titles)
O["n_titles_grass"] = len(gt)

# ------------------------------------------------ A3: the money
dd = dedup(rows)
vals = sorted(a for _r, a in dd)
O["prize_n"] = len(vals)
O["prize_total"] = int(sum(vals))
O["prize_raw_n"] = len(paying_rows(rows))
O["prize_raw_total"] = int(sum(amount(r) for r in paying_rows(rows)))
O["median"] = pct(vals, .5)
O["p25"], O["p75"], O["p90"] = pct(vals, .25), pct(vals, .75), pct(vals, .9)
O["pmin"], O["pmax"] = vals[0], vals[-1]
O["no_prize"] = sum(1 for r in g if not r["prize_amount"])
O["zero_prize"] = sum(1 for r in g if r["prize_amount"] and float(r["prize_amount"]) == 0)
BANDS = [("Under RM1,000", 0, 1000), ("RM1,000-1,999", 1000, 2000), ("RM2,000-4,999", 2000, 5000),
         ("RM5,000-9,999", 5000, 10000), ("RM10,000-19,999", 10000, 20000), ("RM20,000+", 20000, 10 ** 9)]
O["bands"] = [[lab, sum(1 for v in vals if lo <= v < hi)] for lab, lo, hi in BANDS]
O["under_9000_pct"] = round(sum(1 for v in vals if v < 9000) / len(vals) * 100)
# what the money looks like split per title (median of the deduped set)
mt = collections.defaultdict(list)
for r, a in dd:
    for t in games(r):
        mt[t].append(a)
O["median_by_title"] = sorted([[t, pct(v, .5), len(v)] for t, v in mt.items() if len(v) >= 5],
                              key=lambda x: -x[1])
O["top_prizes"] = [[int(a), r["name"], r["venue"], r["date_from"]]
                   for r, a in sorted(dd, key=lambda x: -x[1])[:8]]
# the pro contrast: how much ONE circuit pays vs the whole grassroots year
O["pro_usd_rows"] = sum(1 for r in pro if r["prize_currency"] == "USD" and r["prize_amount"])

# ------------------------------------------------ A9: the weekend
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
dow = collections.Counter()
for r in g:
    dow[datetime.date.fromisoformat(r["date_from"]).weekday()] += 1
O["dow"] = [[DAYS[i], dow[i]] for i in range(7)]
O["weekend"] = sum(dow[i] for i in (4, 5, 6))
O["weekend_pct"] = round(O["weekend"] / len(g) * 100)
O["saturday"] = dow[5]


def span(r):
    a = datetime.date.fromisoformat(r["date_from"])
    b = datetime.date.fromisoformat(r["date_to"]) if r["date_to"] else a
    return (b - a).days + 1


sp = collections.Counter(min(span(r), 4) for r in g)
O["span"] = [["1 day", sp[1]], ["2 days", sp[2]], ["3 days", sp[3]], ["4+ days", sp[4]]]
O["single_day"] = sp[1]
O["single_day_pct"] = round(sp[1] / len(g) * 100)
# weekend share by format -- does online escape the weekend?
for kind, lab in (("state", "offline"), ("online", "online")):
    a = [r for r in g if r["kind"] == kind]
    O[f"weekend_{lab}_pct"] = round(
        sum(1 for r in a if datetime.date.fromisoformat(r["date_from"]).weekday() >= 4) / len(a) * 100)
O["grass_n"] = len(g)

if __name__ == "__main__":
    json.dump(O, open("cuts3.json", "w"), indent=1)
    print("=== A2 sold vs played")
    print("  pro-only titles :", O["pro_only"])
    print("  grassroots-only :", O["grass_only"])
    print("  both            :", O["both"])
    print("=== A3 money")
    print(f"  n={O['prize_n']} total=RM{O['prize_total']:,} median={O['median']} "
          f"p90={O['p90']} under9k={O['under_9000_pct']}% noprize={O['no_prize']}")
    print("  bands:", O["bands"])
    print("  median by title:", O["median_by_title"])
    print("  top:", [(a, n[:38]) for a, n, v, d in O["top_prizes"][:4]])
    print("=== A9 weekend")
    print("  dow:", O["dow"])
    print(f"  weekend={O['weekend']} ({O['weekend_pct']}%) offline={O['weekend_offline_pct']}% "
          f"online={O['weekend_online_pct']}%")
    print("  span:", O["span"], f"single-day {O['single_day_pct']}%")
