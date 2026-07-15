#!/usr/bin/env python3
"""Charts for A4 (football), A5 (Sarawak), A7 (states). Reuses the validated helpers/palette
from charts.py — same white surface, same brand-red/blue pair, same mobile scroll box.
"""
import json
from charts import (W, RED, BLUE, INK, MUTED, LINE, esc, hbar_path, vbar_path,
                    frame, figure, CHART_CSS)

C = json.load(open("cuts.json"))
TITLE = {"Mobile Legends: Bang Bang": "Mobile Legends", "Super Smash Bros. ULTIMATE": "Smash Bros. ULTIMATE"}
SNAME = {"KUALA LUMPUR": "Kuala Lumpur", "NEGERI SEMBILAN": "Negeri Sembilan", "PULAU PINANG": "Pulau Pinang"}
nice = lambda s: SNAME.get(s, s.title())


def hbars(data, xmax, gut, tick, cid, title, desc, cap, src, unit="", right=52,
          color=RED, foot=None, rowh=27, hi=None, vfmt=None, tfmt=None):
    """Generic horizontal bar chart. data = [(label, value, tooltip)]"""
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
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" text-anchor="middle" '
                 f'style="font-variant-numeric:tabular-nums">{tfmt(gv)}</text>')
    for i, (lab, v, tip) in enumerate(data):
        y = top + rowh * i + 6
        bh = 15
        bw = v / xmax * area
        em = (hi == lab)
        s.append(f'<text x="{gut-10}" y="{y+12}" font-size="12.5" fill="{INK}" text-anchor="end"'
                 + (' font-weight="700"' if em else '') + f'>{esc(lab)}</text>')
        if v == 0:
            s.append(f'<rect x="{gut}" y="{y}" width="3" height="{bh}" rx="1.5" fill="#e5e7eb"/>')
            s.append(f'<text x="{gut+10}" y="{y+12}" font-size="12" fill="{MUTED}">0</text>')
        else:
            s.append(f'<path d="{hbar_path(gut, y, bw, bh)}" fill="{color}"'
                     + (' ' if not em else f' stroke="{INK}" stroke-width="1.5" ')
                     + f'><title>{esc(tip)}</title></path>')
            s.append(f'<text x="{gut+bw+7:.1f}" y="{y+12}" font-size="12.5" fill="{INK}" '
                     f'font-weight="{700 if em else 600}" '
                     f'style="font-variant-numeric:tabular-nums">{vfmt(v)}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    if foot:
        s.append(f'<text x="20" y="{H-12}" font-size="12" fill="{MUTED}">{esc(foot)}</text>')
    return figure(frame("".join(s), H, title, desc, cid), cap, src)


# ============================================================ A4: football
def f_state():
    d = [(nice(s), n, f"{nice(s)}: {n} football-game events") for s, n in C['fb_by_state']]
    return hbars(d, 20, 132, 5, "f1",
                 "Football-game esports events by Malaysian state, 2026",
                 "Physical grassroots events featuring eFootball or EA Sports FC, by state: "
                 + ", ".join(f"{nice(s)} {n}" for s, n in C['fb_by_state']) + ". Kuala Lumpur leads "
                 "with 19. Johor is the only state where EA Sports FC outranks Mobile Legends.",
                 "<strong>Football gaming is a national scene, not a Klang Valley one.</strong> Kuala Lumpur leads on 19, but Johor, Pahang, Kedah and Sabah all out-punch their size — and Johor is the only state in Malaysia where EA Sports FC beats Mobile Legends.",
                 "Source: esportscentral.my, 106 physical football-game events, Jan-Jul 2026.",
                 hi="Johor",
                 foot="Physical events featuring eFootball or EA Sports FC. Online events excluded.")


def f_offline():
    d = [("Tekken 8", 96, "Tekken 8: 96% offline"), ("EA Sports FC", 95, "EA Sports FC: 95% offline — the most physical major title"),
         ("Street Fighter 6", 93, "Street Fighter 6: 93% offline"), ("PUBG Mobile", 84, "PUBG Mobile: 84% offline"),
         ("Mobile Legends", 80, "Mobile Legends: 80% offline"), ("eFootball", 78, "eFootball: 78% offline"),
         ("Honor of Kings", 53, "Honor of Kings: 53% offline — the most online-native title")]
    return hbars(d, 100, 132, 25, "f2",
                 "Share of each title's Malaysian grassroots events held offline, 2026",
                 "Offline share by title: Tekken 8 96%, EA Sports FC 95%, Street Fighter 6 93%, "
                 "PUBG Mobile 84%, Mobile Legends 80%, eFootball 78%, Honor of Kings 53%. EA Sports "
                 "FC is the most physical of the major titles: only 3 of its 66 events were online.",
                 "<strong>EA Sports FC is the most physical major title in Malaysia — 95% offline.</strong> Only 3 of its 66 events ran online all year. You need a console, a screen and a room, and that is exactly why brands and malls like it.",
                 "Source: esportscentral.my, grassroots events with a known format, Jan-Jul 2026.",
                 unit="%", right=62, hi="EA Sports FC")


# ============================================================ A5: Sarawak
def s_pubg():
    d = [(nice(s), n, f"{nice(s)}: {n} physical PUBG Mobile events") for s, n in C['pubg_by_state'][:9]]
    return hbars(d, 20, 132, 5, "s1",
                 "Physical PUBG Mobile esports events by Malaysian state, 2026",
                 "Sarawak hosts 20 physical PUBG Mobile events, double Kuala Lumpur on 10, then "
                 "Selangor 5, and Kedah, Perlis and Johor on 3 each. Sarawak hosts more PUBG Mobile "
                 "events than the whole of the Klang Valley combined.",
                 "<strong>Sarawak hosts twice as many PUBG Mobile events as Kuala Lumpur, and more than the entire Klang Valley combined.</strong> No other state comes close. This is the single most concentrated regional pattern in Malaysian esports.",
                 "Source: esportscentral.my, physical grassroots PUBG Mobile events, Jan-Jul 2026.",
                 hi="Sarawak")


def s_mix():
    d = [(TITLE.get(t, t), n, f"{TITLE.get(t,t)}: {n} of Sarawak's 29 events") for t, n in C['sw_games']]
    return hbars(d, 20, 132, 5, "s2",
                 "Game titles at Sarawak grassroots esports events, 2026",
                 "Of Sarawak's 29 tracked grassroots events: 20 feature PUBG Mobile, 6 Mobile "
                 "Legends, 6 EA Sports FC, 3 Tekken 8, 1 Gran Turismo 7 and 1 eFootball. PUBG "
                 "Mobile appears in roughly two thirds of all Sarawak events, a share found in no "
                 "other state.",
                 "<strong>PUBG Mobile appears in 20 of Sarawak's 29 events.</strong> Nationally Mobile Legends outnumbers PUBG Mobile more than two to one — in Sarawak that ratio inverts completely.",
                 "Source: esportscentral.my, 29 Sarawak grassroots events, Jan-Jul 2026.",
                 hi="PUBG Mobile",
                 foot="Events featuring the title. Some events run more than one title, so rows sum past 29.")


# ============================================================ A7: states
def t_events():
    st = C['states']
    d = [(nice(s), v['n'], f"{nice(s)}: {v['n']} physical events, median prize RM{int(v['median']):,}" if v['median'] else f"{nice(s)}: {v['n']} physical events")
         for s, v in st.items()]
    return hbars(d, 60, 132, 20, "t1",
                 "Physical grassroots esports events by Malaysian state, 2026",
                 "Selangor 59, Kuala Lumpur 48, Sarawak 29, Johor 20, Pahang 17, Melaka 16, Negeri "
                 "Sembilan 12, Pulau Pinang 12, Sabah 12, Perak 9, Perlis 8, Kedah 8, Labuan 5, "
                 "Terengganu 5, Putrajaya 4, Kelantan 1. All 16 states and federal territories "
                 "hosted at least one tracked event.",
                 "<strong>Every state and federal territory hosted at least one tracked event.</strong> Selangor and Kuala Lumpur take 107 of 265 physical events between them - but that is only 40%, so the majority of the scene happens outside the Klang Valley.",
                 "Source: esportscentral.my, 265 physical grassroots events, Jan-Jul 2026.",
                 foot="Physical (offline) events with a known state. Online events excluded.")


def t_median():
    st = C['states']
    rows = sorted(((s, v) for s, v in st.items() if v['median']), key=lambda x: -x[1]['median'])
    d = [(nice(s), int(v['median']),
          f"{nice(s)}: median prize RM{int(v['median']):,} across {v['rm_n']} events with a stated prize")
         for s, v in rows]
    return hbars(d, 10000, 132, 2500, "t2",
                 "Median esports prize pool by Malaysian state, 2026",
                 "Median prize by state: Terengganu RM10,000, Putrajaya RM4,000, Pulau Pinang "
                 "RM3,500, Kuala Lumpur RM3,400, Melaka RM2,500, Labuan RM2,500, Selangor RM2,000, "
                 "Sarawak RM2,000, Perlis RM2,000, Johor RM1,800, Perak RM1,800, Pahang RM1,500, "
                 "Kedah RM1,000, Negeri Sembilan RM1,000, Sabah RM600, Kelantan RM500. The national "
                 "median is RM1,950.",
                 "<strong>Volume and money are two different maps.</strong> Terengganu ran only 5 events but pays a RM10,000 median - five times the national figure. Sabah ran 12 events at a RM600 median. Busy does not mean well-funded.",
                 "Source: esportscentral.my, physical events with a stated RM prize. Nearest-rank median.",
                 right=84,
                 vfmt=lambda v: f"RM{v:,.0f}", tfmt=lambda v: f"RM{v:,.0f}",
                 hi="Terengganu",
                 foot="States with at least one stated RM prize. National median across all open tournaments: RM1,950.")


if __name__ == "__main__":
    out = {"F1": f_state(), "F2": f_offline(), "S1": s_pubg(), "S2": s_mix(),
           "T1": t_events(), "T2": t_median(), "CSS": CHART_CSS}
    json.dump(out, open("charts2.json", "w"))
    print("wrote charts2.json:", {k: len(v) for k, v in out.items()})
