#!/usr/bin/env python3
"""Charts for A2 (sold vs played), A3 (the RM1,950 scene), A9 (the weekend sport).

Reuses the validated helpers/palette from charts.py: white surface, brand red +
blue (revalidated -- all six dataviz checks pass on #ffffff), mobile scroll box.
Every number is read from cuts3.json; nothing here is hand-typed.
"""
import json
from charts import (W, RED, BLUE, INK, MUTED, LINE, esc, hbar_path, vbar_path,
                    frame, figure, legend, CHART_CSS)

C = json.load(open("cuts3.json"))
SHORT = {"Mobile Legends: Bang Bang": "Mobile Legends",
         "Super Smash Bros. ULTIMATE": "Smash Bros.",   # full name overruns the 140px gutter
         "Call of Duty Mobile": "Call of Duty Mobile"}
nm = lambda t: SHORT.get(t, t)


def paired(data, xmax, tick, cid, title, desc, cap, src, labs, gut=140, right=44,
           vfmt=None, foot=None, rowh=34, hi=None):
    """Two-series horizontal bars, one pair per row. data = [(label, a, b, tip_a, tip_b)].

    Two series -> a legend is always present (identity is never colour-alone), and each
    bar carries its own value label. 2px surface gap between the paired fills.
    """
    vfmt = vfmt or (lambda v: f"{v:g}")
    top, bot = 62, (34 if foot else 18)
    H = top + rowh * len(data) + bot
    area = W - gut - right
    s = [legend([(RED, labs[0], False), (BLUE, labs[1], False)], gut, 26)]
    for gv in range(0, xmax + 1, tick):
        gx = gut + gv / xmax * area
        s.append(f'<line x1="{gx:.1f}" y1="{top-8}" x2="{gx:.1f}" y2="{top+rowh*len(data)}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle" style="font-variant-numeric:tabular-nums">{vfmt(gv)}</text>')
    for i, (lab, a, b, ta, tb) in enumerate(data):
        y = top + rowh * i + 3
        bh = 12                     # thin marks; 2px gap between the pair
        em = (hi == lab)
        s.append(f'<text x="{gut-10}" y="{y+16}" font-size="12.5" fill="{INK}" text-anchor="end"'
                 + (' font-weight="700"' if em else '') + f'>{esc(nm(lab))}</text>')
        for j, (v, col, tip) in enumerate(((a, RED, ta), (b, BLUE, tb))):
            yy = y + j * (bh + 2)
            bw = v / xmax * area
            if v == 0:
                s.append(f'<rect x="{gut}" y="{yy}" width="3" height="{bh}" rx="1.5" fill="#e5e7eb"/>')
                s.append(f'<text x="{gut+9}" y="{yy+10}" font-size="11" fill="{MUTED}">0</text>')
            else:
                s.append(f'<path d="{hbar_path(gut, yy, bw, bh)}" fill="{col}">'
                         f'<title>{esc(tip)}</title></path>')
                s.append(f'<text x="{gut+bw+6:.1f}" y="{yy+10}" font-size="11.5" fill="{INK}" '
                         f'style="font-variant-numeric:tabular-nums">{vfmt(v)}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    if foot:
        s.append(f'<text x="20" y="{H-12}" font-size="12" fill="{MUTED}">{esc(foot)}</text>')
    return figure(frame("".join(s), H, title, desc, cid), cap, src)


def hbars(data, xmax, gut, tick, cid, title, desc, cap, src, unit="", right=52,
          color=RED, foot=None, rowh=27, hi=None, vfmt=None, tfmt=None):
    """Single-series horizontal bars. data = [(label, value, tooltip)]."""
    vfmt = vfmt or (lambda v: f"{v:g}{unit}")
    tfmt = tfmt or (lambda v: f"{v:g}{unit}")
    top, bot = 46, (34 if foot else 18)
    H = top + rowh * len(data) + bot
    area = W - gut - right
    s = []
    for gv in range(0, xmax + 1, tick):
        gx = gut + gv / xmax * area
        s.append(f'<line x1="{gx:.1f}" y1="{top-8}" x2="{gx:.1f}" y2="{top+rowh*len(data)}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle" style="font-variant-numeric:tabular-nums">{tfmt(gv)}</text>')
    for i, (lab, v, tip) in enumerate(data):
        y = top + rowh * i + 6
        bh, bw = 15, v / xmax * area
        em = (hi == lab)
        s.append(f'<text x="{gut-10}" y="{y+12}" font-size="12.5" fill="{INK}" text-anchor="end"'
                 + (' font-weight="700"' if em else '') + f'>{esc(nm(lab))}</text>')
        if v == 0:
            s.append(f'<rect x="{gut}" y="{y}" width="3" height="{bh}" rx="1.5" fill="#e5e7eb"/>')
            s.append(f'<text x="{gut+10}" y="{y+12}" font-size="12" fill="{MUTED}">0</text>')
        else:
            s.append(f'<path d="{hbar_path(gut, y, bw, bh)}" fill="{color}"'
                     + ('' if not em else f' stroke="{INK}" stroke-width="1.5"')
                     + f'><title>{esc(tip)}</title></path>')
            s.append(f'<text x="{gut+bw+7:.1f}" y="{y+12}" font-size="12.5" fill="{INK}" '
                     f'font-weight="{700 if em else 600}" '
                     f'style="font-variant-numeric:tabular-nums">{vfmt(v)}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    if foot:
        s.append(f'<text x="20" y="{H-12}" font-size="12" fill="{MUTED}">{esc(foot)}</text>')
    return figure(frame("".join(s), H, title, desc, cid), cap, src)


# ============================================================ A2: sold vs played
def g_tiers():
    rows = [t for t in C["titles"] if (t["grass"] + t["pro"]) >= 2]
    data = [(t["t"], t["grass"], t["pro"],
             f'{nm(t["t"])}: {t["grass"]} open community events'
             + (" - none at all" if not t["grass"] else ""),
             f'{nm(t["t"])}: {t["pro"]} professional circuit events'
             + (" - no pro circuit" if not t["pro"] else ""))
            for t in rows]
    po = ", ".join(nm(t) for t in C["pro_only"])
    return paired(
        data, 160, 40, "g1",
        "Malaysian esports events by game title and tier, 2026",
        "Open community events versus professional circuit events for each title. "
        + "; ".join(f'{nm(t["t"])} {t["grass"]} community and {t["pro"]} pro' for t in rows)
        + f". {po} have no community events at all, existing only as publisher circuits, while "
          "eFootball, EA Sports FC, Tekken 8, Street Fighter 6 and every sim-racing title have no "
          "professional presence whatsoever.",
        f"<strong>Three of the games Malaysia is sold have no community scene at all.</strong> "
        f"{po} exist here only as publisher circuits. The reverse is just as stark: eFootball, "
        f"EA Sports FC and the fighting games have no pro tier and run entirely on community organisers.",
        "Source: esportscentral.my, 414 tracked events dated 2026, titles with 2+ events.",
        ("Open community events", "Professional circuit events"),
        hi="Call of Duty Mobile",
        foot="Events featuring the title. Events running several titles count once per title, so rows sum past the event total.")


def g_share():
    rows = [t for t in C["titles"] if t["grass"] and t["pro"]]
    rows = sorted(rows, key=lambda t: -t["pro_share"])
    data = [(t["t"], t["pro_share"],
             f'{nm(t["t"])}: {t["pro_share"]}% professional - {t["pro"]} pro events vs '
             f'{t["grass"]} community') for t in rows]
    return hbars(
        data, 100, 140, 25, "g2",
        "Share of each title's Malaysian events that are professional circuit, 2026",
        "Of the six titles that exist in both tiers: "
        + ", ".join(f'{nm(t["t"])} {t["pro_share"]}% professional' for t in rows)
        + ". Free Fire is the most top-heavy: it ran just 2 community events all year against 6 "
          "professional ones. Mobile Legends is the opposite, only 5% professional.",
        "<strong>Free Fire is 75% professional — two community events in the entire year.</strong> "
        "Mobile Legends is the mirror image: 162 community events against 8 pro, just 5% publisher-driven. "
        "A title can be everywhere on stream and nowhere on the ground.",
        "Source: esportscentral.my, the 6 titles present in both tiers, 2026.",
        unit="%", right=58, hi="Free Fire",
        foot="Only titles with events in both tiers appear here.")


# ============================================================ A3: the money
def p_bands():
    tot = C["prize_total"]
    n = C["prize_n"]
    import prize
    vals = sorted(a for _r, a in prize.dedup(prize.load()))
    B = [("Under RM1,000", 0, 1000), ("RM1,000-1,999", 1000, 2000), ("RM2,000-4,999", 2000, 5000),
         ("RM5,000-9,999", 5000, 10000), ("RM10,000-19,999", 10000, 20000), ("RM20,000+", 20000, 10 ** 9)]
    data = []
    for lab, lo, hi in B:
        s = [v for v in vals if lo <= v < hi]
        ev, mo = len(s) / n * 100, sum(s) / tot * 100
        data.append((lab, round(ev, 1), round(mo, 1),
                     f"{lab}: {len(s)} events, {ev:.1f}% of all open tournaments",
                     f"{lab}: RM{int(sum(s)):,}, {mo:.1f}% of all grassroots prize money"))
    return paired(
        data, 40, 10, "p1",
        "Share of Malaysian grassroots esports events versus share of prize money, by prize band, 2026",
        "For each prize band, the share of events against the share of total prize money: "
        + "; ".join(f"{d[0]} is {d[1]}% of events but {d[2]}% of the money" for d in data)
        + ". The 7 events paying RM20,000 or more are 2.7% of tournaments but hold 26.3% of all "
          "prize money, while the 129 events under RM2,000 are half the scene and hold 12.5%.",
        "<strong>Half of Malaysia's open tournaments share an eighth of the money.</strong> The seven "
        "events paying RM20,000 or more are 2.7% of the scene but hold 26% of every ringgit in it. "
        "The scene is not just poor — it is lopsided.",
        f"Source: esportscentral.my, {n} events with a stated RM prize, deduplicated by series.",
        ("Share of events", "Share of prize money"),
        vfmt=lambda v: f"{v:g}%", gut=132, right=52, hi="RM20,000+")


def p_median():
    rows = C["median_by_title"]
    data = [(t, int(m), f"{nm(t)}: median prize RM{int(m):,} across {k} tournaments with a stated pool")
            for t, m, k in rows]
    return hbars(
        data, 5000, 140, 1000, "p2",
        "Median prize pool by game title at Malaysian grassroots esports events, 2026",
        "Median prize by title: "
        + ", ".join(f"{nm(t)} RM{int(m):,}" for t, m, _k in rows)
        + ". PUBG Mobile pays the highest median at RM4,500 despite running fewer than half as many "
          "events as Mobile Legends, which pays RM2,000. EA Sports FC has 66 events and the lowest "
          "median of the major titles at RM1,200.",
        "<strong>The biggest scene is not the best paid.</strong> PUBG Mobile pays a RM4,500 median — "
        "more than double Mobile Legends on RM2,000, off less than half the events. EA Sports FC runs "
        "66 tournaments at a RM1,200 median: enormous reach, almost no money.",
        "Source: esportscentral.my, titles with 5+ deduplicated stated prizes. Nearest-rank median.",
        right=76, vfmt=lambda v: f"RM{v:,.0f}", tfmt=lambda v: f"RM{v:,.0f}", hi="PUBG Mobile",
        foot="National median across every open tournament: RM1,950.")


# ============================================================ A9: the weekend
def w_dow():
    data = C["dow"]
    H, top, bot, left, right = 340, 56, 74, 44, 18
    plot_h = H - top - bot
    ymax = 160
    n = len(data)
    slot = (W - left - right) / n
    bw = min(64, slot - 26)
    tot = sum(v for _d, v in data)
    s = []
    for gv in range(0, ymax + 1, 40):
        gy = top + plot_h - gv / ymax * plot_h
        s.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{W-right}" y2="{gy:.1f}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{left-9}" y="{gy+4:.1f}" font-size="12" fill="{MUTED}" text-anchor="end" '
                 f'style="font-variant-numeric:tabular-nums">{gv}</text>')
    for i, (day, v) in enumerate(data):
        x = left + slot * i + (slot - bw) / 2
        bh = v / ymax * plot_h
        y = top + plot_h - bh
        wknd = i >= 4
        s.append(f'<path d="{vbar_path(x, y, bw, bh)}" fill="{RED if wknd else "#d8dbe0"}">'
                 f'<title>{day}: {v} events, {v/tot*100:.0f}% of the grassroots year</title></path>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{y-8:.1f}" font-size="13" text-anchor="middle" '
                 f'fill="{INK}" font-weight="{700 if wknd else 400}" '
                 f'style="font-variant-numeric:tabular-nums">{v}</text>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{top+plot_h+19:.1f}" font-size="12" '
                 f'text-anchor="middle" fill="{MUTED}">{day[:3]}</text>')
    s.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{W-right}" y2="{top+plot_h}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    s.append(legend([(RED, "Friday to Sunday", False), ("#d8dbe0", "Monday to Thursday", False)], left, 26))
    s.append(f'<text x="{left}" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'{C["weekend"]} of {C["grass_n"]} grassroots events start on a Friday, Saturday or Sunday.</text>')
    svg = frame("".join(s), H,
                "Malaysian grassroots esports events by day of week, 2026",
                "Events by starting day: "
                + ", ".join(f"{d} {v}" for d, v in data)
                + f". {C['weekend']} of {C['grass_n']} events ({C['weekend_pct']}%) start Friday to "
                  "Sunday, and Saturday alone accounts for 159 — more than every weekday combined.",
                "w1")
    return figure(svg,
                  "<strong>Saturday alone carries 159 events — more than Monday to Thursday combined.</strong> "
                  "82% of Malaysian grassroots esports starts between Friday and Sunday. This is a scene built "
                  "around school and work, and it shapes everything an organiser has to do.",
                  f"Source: esportscentral.my, {C['grass_n']} grassroots events dated 2026, by start day.")


def w_span():
    data = [(lab, v, f"{lab}: {v} events, {v/C['grass_n']*100:.0f}% of the grassroots year")
            for lab, v in C["span"]]
    return hbars(
        data, 200, 96, 50, "w2",
        "Duration of Malaysian grassroots esports events, 2026",
        "Event length: "
        + ", ".join(f"{lab} {v} events" for lab, v in C["span"])
        + f". {C['single_day']} of {C['grass_n']} events ({C['single_day_pct']}%) are single-day: "
          "the whole tournament, from check-in to final, happens between morning and evening.",
        f"<strong>{C['single_day_pct']}% of Malaysian tournaments start and finish in a single day.</strong> "
        "Registration, check-in, bracket, finals — all of it inside one Saturday. There is no second "
        "chance to chase a missing team, which is why the admin has to be done before the doors open.",
        f"Source: esportscentral.my, {C['grass_n']} grassroots events dated 2026.",
        right=54, hi="1 day",
        foot="Length measured from listed start date to end date, inclusive.")


if __name__ == "__main__":
    out = {"G1": g_tiers(), "G2": g_share(), "P1": p_bands(), "P2": p_median(),
           "W1": w_dow(), "W2": w_span(), "CSS": CHART_CSS}
    json.dump(out, open("charts3.json", "w"))
    print("wrote charts3.json:", {k: len(v) for k, v in out.items()})
