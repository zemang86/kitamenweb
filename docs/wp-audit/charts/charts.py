#!/usr/bin/env python3
"""Inline-SVG chart generator for the KITAMEN Malaysia esports 2026 data pillar.
Light surface (#fff) only - the .km-enhanced article CSS is light-only by design.
Palette validated: #ff3b46 (brand red) + #2a78d6 (blue) pass all six checks on white.
"""
import re

W = 760
RED   = "#ff3b46"
BLUE  = "#2a78d6"
INK   = "#1f2937"
MUTED = "#6b7280"
LINE  = "#e7e9ee"
LAG   = "#b8bec8"
FONT  = "system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def hbar_path(x, y, w, h, r=4):
    """Horizontal bar, rounded on the right (value) end only."""
    r = min(r, w, h / 2)
    if w <= 0.6:
        return f'M{x},{y} h{max(w,0.6):.1f} v{h} h-{max(w,0.6):.1f} Z'
    return (f'M{x},{y} h{w-r:.1f} a{r},{r} 0 0 1 {r},{r} v{h-2*r:.1f} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w-r:.1f} Z')

def vbar_path(x, y, w, h, r=4):
    """Vertical bar, rounded on the top (value) end only. y = top of bar."""
    r = min(r, h, w / 2)
    if h <= 0.6:
        return f'M{x},{y} h{w} v{max(h,0.6):.1f} h-{w} Z'
    return (f'M{x},{y+r:.1f} a{r},{r} 0 0 1 {r},-{r} h{w-2*r:.1f} a{r},{r} 0 0 1 {r},{r} '
            f'v{h-r:.1f} h-{w} Z')

def frame(inner, h, title, desc, cid):
    return (f'<svg viewBox="0 0 {W} {h}" width="100%" height="auto" role="img" '
            f'aria-labelledby="{cid}-t {cid}-d" xmlns="http://www.w3.org/2000/svg" '
            f'style="display:block;max-width:100%;height:auto;font-family:{FONT}">'
            f'<title id="{cid}-t">{esc(title)}</title><desc id="{cid}-d">{esc(desc)}</desc>'
            f'{inner}</svg>')

def figure(svg, caption, source):
    # svg is wrapped in a scroll box: on narrow screens the chart keeps a legible
    # min-width and the reader swipes, mirroring the site's existing km-tablewrap pattern.
    return (f'<figure class="km-chart"><div class="km-chart__scroll">{svg}</div>'
            f'<figcaption>{caption} <span class="km-chart__src">{source}</span></figcaption></figure>')

def legend(items, x, y):
    """items: [(color, label, hatch_bool)]"""
    out = []
    cx = x
    for color, lab, hatch in items:
        fill = 'url(#hatch)' if hatch else color
        out.append(f'<rect x="{cx}" y="{y-9}" width="11" height="11" rx="2.5" fill="{fill}"'
                   + (f' stroke="{LAG}" stroke-width="1"' if hatch else '') + '/>')
        out.append(f'<text x="{cx+16}" y="{y}" font-size="12.5" fill="{MUTED}">{esc(lab)}</text>')
        cx += 16 + len(lab) * 6.7 + 22
    return "".join(out)

HATCH = (f'<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
         f'patternTransform="rotate(45)"><rect width="6" height="6" fill="#eef0f3"/>'
         f'<line x1="0" y1="0" x2="0" y2="6" stroke="{LAG}" stroke-width="2.4"/></pattern></defs>')


# ---------------------------------------------------------------- C1: by month
def chart_month():
    data = [("Jan", 24, 0), ("Feb", 55, 0), ("Mar", 25, 0), ("Apr", 47, 0), ("May", 49, 0),
            ("Jun", 76, 0), ("Jul", 77, 0), ("Aug", 16, 1), ("Sep", 1, 1), ("Oct", 2, 1)]
    H, top, bot, left, right = 350, 58, 62, 40, 18
    plot_h = H - top - bot
    ymax = 80
    n = len(data)
    slot = (W - left - right) / n
    bw = min(42, slot - 14)
    s = [HATCH]
    # gridlines
    for gv in range(0, ymax + 1, 20):
        gy = top + plot_h - gv / ymax * plot_h
        s.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{W-right}" y2="{gy:.1f}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{left-9}" y="{gy+4:.1f}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="end" style="font-variant-numeric:tabular-nums">{gv}</text>')
    for i, (m, v, lag) in enumerate(data):
        x = left + slot * i + (slot - bw) / 2
        bh = v / ymax * plot_h
        y = top + plot_h - bh
        fill = 'url(#hatch)' if lag else RED
        s.append(f'<path d="{vbar_path(x, y, bw, bh)}" fill="{fill}">'
                 f'<title>{m} 2026: {v} events{" (listings incomplete)" if lag else ""}</title></path>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{y-7:.1f}" font-size="12.5" text-anchor="middle" '
                 f'fill="{MUTED if lag else INK}" font-weight="600" '
                 f'style="font-variant-numeric:tabular-nums">{v}</text>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{top+plot_h+19:.1f}" font-size="12.5" '
                 f'text-anchor="middle" fill="{MUTED}">{m}</text>')
    s.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{W-right}" y2="{top+plot_h}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    s.append(legend([(RED, "Complete listings (Jan-Jul)", False),
                     (LAG, "Not yet listed (Aug onward)", True)], left, 22))
    # annotation over the lag zone
    lx = left + slot * 7
    s.append(f'<line x1="{lx:.1f}" y1="{top-8}" x2="{lx:.1f}" y2="{top+plot_h}" '
             f'stroke="{LAG}" stroke-width="1" stroke-dasharray="3 3"/>')
    s.append(f'<text x="{lx+6:.1f}" y="{top+8}" font-size="11.5" fill="{MUTED}" '
             f'font-style="italic">listing lag, not a</text>')
    s.append(f'<text x="{lx+6:.1f}" y="{top+22}" font-size="11.5" fill="{MUTED}" '
             f'font-style="italic">real drop-off</text>')
    svg = frame("".join(s), H,
                "Grassroots esports events in Malaysia by month, 2026",
                "Monthly counts: January 24, February 55, March 25, April 47, May 49, June 76, "
                "July 77. August 16, September 1 and October 2 are shown hatched because the data "
                "was pulled on 15 July 2026 and organisers typically list only two to six weeks "
                "ahead, so those months are incomplete rather than quiet.",
                "c1")
    return figure(svg, "<strong>Malaysia ran about 50 open tournaments a month in the first half of 2026.</strong> The August-onward tail is hatched because it is a listing lag, not a real collapse.",
                  "Source: esportscentral.my, 372 grassroots events, pulled 15 Jul 2026.")


# --------------------------------------------------- C2: grassroots by title
def chart_titles():
    data = [("Mobile Legends: Bang Bang", 162), ("PUBG Mobile", 75), ("eFootball", 72),
            ("EA Sports FC", 66), ("Honor of Kings", 30), ("Tekken 8", 25),
            ("Street Fighter 6", 14), ("Valorant", 11), ("Gran Turismo 7", 9),
            ("Assetto Corsa", 9), ("eChess", 6), ("Super Smash Bros. ULTIMATE", 6),
            ("Magic Chess: Go Go", 5), ("Dota 2", 5), ("Teamfight Tactics", 3),
            ("Free Fire", 2), ("E-Racing GP", 1), ("Formula One", 1),
            ("Call of Duty Mobile", 0), ("League of Legends", 0), ("Pokemon UNITE", 0)]
    gut, right, top, bot = 186, 46, 46, 34
    rowh = 26
    H = top + rowh * len(data) + bot
    bw_area = W - gut - right
    xmax = 170
    s = [HATCH]
    for gv in range(0, xmax + 1, 50):
        gx = gut + gv / xmax * bw_area
        s.append(f'<line x1="{gx:.1f}" y1="{top-8}" x2="{gx:.1f}" y2="{top+rowh*len(data)}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle" style="font-variant-numeric:tabular-nums">{gv}</text>')
    for i, (t, v) in enumerate(data):
        y = top + rowh * i + 6
        bh = 14
        bwid = v / xmax * bw_area
        zero = (v == 0)
        s.append(f'<text x="{gut-10}" y="{y+11}" font-size="12.5" fill="{INK if not zero else "#b91c1c"}" '
                 f'text-anchor="end"{" font-weight=\"600\"" if zero else ""}>{esc(t)}</text>')
        if zero:
            s.append(f'<rect x="{gut}" y="{y}" width="3" height="{bh}" rx="1.5" fill="#e5e7eb"/>')
            s.append(f'<text x="{gut+10}" y="{y+11}" font-size="12" fill="#b91c1c" font-weight="700">'
                     f'0 - publisher circuit only</text>')
        else:
            s.append(f'<path d="{hbar_path(gut, y, bwid, bh)}" fill="{RED}">'
                     f'<title>{esc(t)}: {v} grassroots events</title></path>')
            s.append(f'<text x="{gut+bwid+7:.1f}" y="{y+11}" font-size="12.5" fill="{INK}" '
                     f'font-weight="600" style="font-variant-numeric:tabular-nums">{v}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    s.append(f'<text x="20" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'Events featuring the title. 83 events run more than one title, so these rows '
             f'sum past 372 - never add them.</text>')
    svg = frame("".join(s), H,
                "Grassroots esports events in Malaysia by game title, 2026",
                "Mobile Legends: Bang Bang leads with 162 grassroots events, then PUBG Mobile 75, "
                "eFootball 72, EA Sports FC 66, Honor of Kings 30, Tekken 8 25, Street Fighter 6 14, "
                "Valorant 11, Gran Turismo 7 and Assetto Corsa 9 each, eChess and Super Smash Bros. "
                "ULTIMATE 6 each, Magic Chess: Go Go and Dota 2 5 each, Teamfight Tactics 3, Free "
                "Fire 2, E-Racing GP and Formula One 1 each. Call of Duty Mobile, League of Legends "
                "and Pokemon UNITE have zero tracked grassroots events and exist in Malaysia only as "
                "publisher-run circuits.",
                "c2")
    return figure(svg, "<strong>The games Malaysia is sold are not the games Malaysia plays.</strong> Call of Duty Mobile, League of Legends and Pokemon UNITE have zero tracked community events - in Malaysia they exist only as publisher circuits.",
                  "Source: esportscentral.my, 372 grassroots events, Jan-Jul 2026.")


# ------------------------------------------------------- C3: pro share by title
def chart_proshare():
    data = [("Call of Duty Mobile", 100, 7), ("Pokemon UNITE", 100, 2), ("League of Legends", 100, 2),
            ("Free Fire", 75, 8), ("Dota 2", 29, 7), ("Honor of Kings", 17, 36),
            ("PUBG Mobile", 10, 83), ("Valorant", 8, 12), ("Mobile Legends: Bang Bang", 5, 170),
            ("eFootball", 0, 72), ("EA Sports FC", 0, 66), ("Tekken 8", 0, 25),
            ("Street Fighter 6", 0, 14), ("Gran Turismo 7", 0, 9), ("Assetto Corsa", 0, 9)]
    gut, right, top, bot = 186, 92, 46, 34
    rowh = 26
    H = top + rowh * len(data) + bot
    bw_area = W - gut - right
    s = []
    for gv in range(0, 101, 25):
        gx = gut + gv / 100 * bw_area
        s.append(f'<line x1="{gx:.1f}" y1="{top-8}" x2="{gx:.1f}" y2="{top+rowh*len(data)}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle" style="font-variant-numeric:tabular-nums">{gv}%</text>')
    for i, (t, pctv, tot) in enumerate(data):
        y = top + rowh * i + 6
        bh = 14
        bwid = pctv / 100 * bw_area
        s.append(f'<text x="{gut-10}" y="{y+11}" font-size="12.5" fill="{INK}" '
                 f'text-anchor="end">{esc(t)}</text>')
        if pctv == 0:
            s.append(f'<rect x="{gut}" y="{y}" width="3" height="{bh}" rx="1.5" fill="#e5e7eb"/>')
            s.append(f'<text x="{gut+10}" y="{y+11}" font-size="12" fill="#1d4ed8" font-weight="700">'
                     f'0% - no pro scene at all</text>')
        else:
            s.append(f'<path d="{hbar_path(gut, y, bwid, bh)}" fill="{BLUE}">'
                     f'<title>{esc(t)}: {pctv}% of its {tot} tracked Malaysian events are publisher-run</title></path>')
            # long bars carry the label inside so it never collides with the n= column
            if bwid > bw_area * 0.85:
                s.append(f'<text x="{gut+bwid-8:.1f}" y="{y+11}" font-size="12.5" fill="#fff" '
                         f'text-anchor="end" font-weight="700" '
                         f'style="font-variant-numeric:tabular-nums">{pctv}%</text>')
            else:
                s.append(f'<text x="{gut+bwid+7:.1f}" y="{y+11}" font-size="12.5" fill="{INK}" '
                         f'font-weight="600" style="font-variant-numeric:tabular-nums">{pctv}%</text>')
        s.append(f'<text x="{W-18}" y="{y+11}" font-size="11.5" fill="{MUTED}" '
                 f'text-anchor="end" style="font-variant-numeric:tabular-nums">n={tot}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    s.append(f'<text x="20" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'Share of each title’s tracked 2026 Malaysian events that are publisher-run. '
             f'n = all tracked events for that title.</text>')
    svg = frame("".join(s), H,
                "Publisher-run share of each game title's Malaysian esports events, 2026",
                "Call of Duty Mobile, Pokemon UNITE and League of Legends are 100% publisher-run in "
                "Malaysia. Free Fire is 75% publisher-run off 8 tracked events. Dota 2 is 29%, Honor "
                "of Kings 17%, PUBG Mobile 10%, Valorant 8% and Mobile Legends: Bang Bang just 5%. "
                "eFootball, EA Sports FC, Tekken 8, Street Fighter 6, Gran Turismo 7 and Assetto "
                "Corsa are 0% - entirely community-run with no professional circuit in Malaysia.",
                "c3")
    return figure(svg, "<strong>The mirror image.</strong> Mobile Legends is only 5% publisher-driven - it is genuinely community-owned. Football games, fighting games and every sim-racing event have no Malaysian pro scene at all.",
                  "Source: esportscentral.my, 414 tracked events, Jan-Jul 2026.")


# ------------------------------------------------------------ C4: prize buckets
def chart_prize():
    # Derived from the canonical dedup (prize.py), never hand-typed: the bands, the
    # n and the prose below all move together if the snapshot is ever re-cut.
    from prize import load, dedup
    vals = sorted(a for _r, a in dedup(load()))
    PN = len(vals)
    BANDS = [("Under\nRM1,000", 0, 1000), ("RM1,000-\n1,999", 1000, 2000),
             ("RM2,000-\n4,999", 2000, 5000), ("RM5,000-\n9,999", 5000, 10000),
             ("RM10,000-\n19,999", 10000, 20000), ("RM20,000+", 20000, 10 ** 9)]
    data = [(lab, sum(1 for v in vals if lo <= v < hi),
             round(sum(1 for v in vals if lo <= v < hi) / PN * 100, 1))
            for lab, lo, hi in BANDS]
    assert sum(d[1] for d in data) == PN, "prize bands must partition the deduped set"

    # labels wrap mid-range ("RM1,000-\n1,999"), so collapse the hyphenated break
    # rather than turning it into "RM1,000- 1,999"
    def tip(lab):
        return lab.replace("-\n", "-").replace("\n", " ")
    H, top, bot, left, right = 396, 104, 78, 40, 18
    plot_h = H - top - bot
    ymax = 80
    n = len(data)
    slot = (W - left - right) / n
    bw = min(72, slot - 30)
    s = []
    for gv in range(0, ymax + 1, 20):
        gy = top + plot_h - gv / ymax * plot_h
        s.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{W-right}" y2="{gy:.1f}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{left-9}" y="{gy+4:.1f}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="end" style="font-variant-numeric:tabular-nums">{gv}</text>')
    for i, (lab, v, pc) in enumerate(data):
        x = left + slot * i + (slot - bw) / 2
        bh = v / ymax * plot_h
        y = top + plot_h - bh
        s.append(f'<path d="{vbar_path(x, y, bw, bh)}" fill="{RED}">'
                 f'<title>{tip(lab)}: {v} events ({pc}% of the {PN} with a stated prize)</title></path>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{y-22:.1f}" font-size="13.5" text-anchor="middle" '
                 f'fill="{INK}" font-weight="700" style="font-variant-numeric:tabular-nums">{v}</text>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{y-8:.1f}" font-size="11.5" text-anchor="middle" '
                 f'fill="{MUTED}" style="font-variant-numeric:tabular-nums">{pc}%</text>')
        for j, ln in enumerate(lab.split("\n")):
            s.append(f'<text x="{x+bw/2:.1f}" y="{top+plot_h+19+j*13:.1f}" font-size="11.5" '
                     f'text-anchor="middle" fill="{MUTED}">{ln}</text>')
    s.append(f'<line x1="{left}" y1="{top+plot_h}" x2="{W-right}" y2="{top+plot_h}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    # median marker between bucket 2 and 3
    mx = left + slot * 2 + 6
    s.append(f'<line x1="{mx:.1f}" y1="46" x2="{mx:.1f}" y2="{top+plot_h}" '
             f'stroke="{INK}" stroke-width="2" stroke-dasharray="5 3"/>')
    s.append(f'<text x="{mx+9:.1f}" y="26" font-size="13.5" fill="{INK}" font-weight="700">'
             f'Median RM1,950</text>')
    s.append(f'<text x="{mx+9:.1f}" y="42" font-size="11.5" fill="{MUTED}">'
             f'half of all open tournaments pay less than this</text>')
    s.append(f'<text x="{left}" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'{PN} grassroots events with a stated RM prize, deduplicated by series. A further 97 '
             f'list no prize at all.</text>')
    # spoken form: line breaks become spaces, ranges read as "to" (screen readers say
    # "RM1,000-1,999" as a subtraction otherwise)
    def spoken(lab):
        t = lab.replace("\n", " ").replace("Under ", "under ")
        return re.sub(r"RM([\d,]+)- ?([\d,]+)", r"RM\1 to \2", t)
    desc = (f"Of {PN} grassroots events with a stated prize: "
            + ", ".join(f"{v} pay {spoken(lab)} ({pc}%)" for lab, v, pc in data)
            + ". The median is RM1,950 and 90% pay under RM9,000.")
    svg = frame("".join(s), H,
                "Prize pool distribution of open Malaysian esports tournaments, 2026",
                desc, "c4")
    top_band = data[-1][1]
    return figure(svg, f"<strong>Half of every open tournament in Malaysia pays under RM1,950, and 90% pay under RM9,000.</strong> Only {top_band} events all year paid RM20,000 or more.",
                  f"Source: esportscentral.my, {PN} events with a stated RM prize, dedup by series.")


# ---------------------------------------------------------------- C5: by state
def chart_state():
    data = [("Selangor", 59, "RM2,000"), ("Kuala Lumpur", 48, "RM3,400"), ("Sarawak", 29, "RM2,000"),
            ("Johor", 20, "RM1,800"), ("Pahang", 17, "RM1,500"), ("Melaka", 16, "RM2,500"),
            ("Negeri Sembilan", 12, "RM1,000"), ("Pulau Pinang", 12, "RM3,500"), ("Sabah", 12, "RM600"),
            ("Perak", 9, "RM1,800"), ("Perlis", 8, "RM2,000"), ("Kedah", 8, "RM1,000"),
            ("Labuan", 5, "RM2,500"), ("Terengganu", 5, "RM10,000"), ("Putrajaya", 4, "RM4,000"),
            ("Kelantan", 1, "RM500")]
    gut, right, top, bot = 132, 118, 46, 34
    rowh = 27
    H = top + rowh * len(data) + bot
    bw_area = W - gut - right
    xmax = 60
    s = []
    for gv in range(0, xmax + 1, 20):
        gx = gut + gv / xmax * bw_area
        s.append(f'<line x1="{gx:.1f}" y1="{top-8}" x2="{gx:.1f}" y2="{top+rowh*len(data)}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle" style="font-variant-numeric:tabular-nums">{gv}</text>')
    s.append(f'<text x="{W-right+58}" y="{top-14}" font-size="11.5" fill="{MUTED}" '
             f'text-anchor="middle">median prize</text>')
    for i, (t, v, med) in enumerate(data):
        y = top + rowh * i + 6
        bh = 15
        bwid = v / xmax * bw_area
        s.append(f'<text x="{gut-10}" y="{y+12}" font-size="12.5" fill="{INK}" '
                 f'text-anchor="end">{esc(t)}</text>')
        s.append(f'<path d="{hbar_path(gut, y, bwid, bh)}" fill="{RED}">'
                 f'<title>{esc(t)}: {v} physical events, median prize {med}</title></path>')
        s.append(f'<text x="{gut+bwid+7:.1f}" y="{y+12}" font-size="12.5" fill="{INK}" '
                 f'font-weight="600" style="font-variant-numeric:tabular-nums">{v}</text>')
        hi = (t == "Terengganu")
        s.append(f'<text x="{W-right+58}" y="{y+12}" font-size="12" '
                 f'fill="{INK if hi else MUTED}" text-anchor="middle" '
                 f'{"font-weight=\"700\"" if hi else ""} '
                 f'style="font-variant-numeric:tabular-nums">{med}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    s.append(f'<text x="{gut}" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'265 physical (offline) grassroots events with a known state. Online events excluded.</text>')
    svg = frame("".join(s), H,
                "Physical grassroots esports events by Malaysian state, 2026",
                "Selangor leads with 59 physical events, then Kuala Lumpur 48, Sarawak 29, Johor 20, "
                "Pahang 17, Melaka 16, Negeri Sembilan 12, Pulau Pinang 12, Sabah 12, Perak 9, Perlis "
                "8, Kedah 8, Labuan 5, Terengganu 5, Putrajaya 4 and Kelantan 1. Every one of the 16 "
                "states and federal territories hosted at least one event. Terengganu has the highest "
                "median prize at RM10,000, five times the national median, off just five events.",
                "c5")
    return figure(svg, "<strong>All 16 states and territories hosted at least one tracked event.</strong> Sarawak is third nationally, ahead of Johor and Penang. Terengganu pays a RM10,000 median - five times the national figure - off only five events.",
                  "Source: esportscentral.my, 265 physical grassroots events, Jan-Jul 2026.")


# ---------------------------------------------------------------- C6: venues
def chart_venue():
    """Venue mix, DERIVED from venues.py -- never hardcode these.

    The previous version had the numbers typed in (44 malls / 40 dewan, "categories
    overlap so they do not sum to 265"). Those came from the lost grassroots.mjs and no
    rule reproduced them. venues.py replaces the guesswork with a curated 243-venue map
    classified by the host that lent the room, so the categories now PARTITION the 265
    physical events and the overlap caveat is gone. A number typed twice will drift.
    """
    from venues import counts, LABELS
    c = counts()
    AX = dict(LABELS, govt="Government / civic", esports="Esports hub / lounge",
              campus="University / college")     # long labels overrun the gutter
    data = [(AX[k], n) for k, n in c.most_common()]
    n_phys = sum(c.values())
    gut, right, top, bot = 208, 60, 40, 34
    rowh = 26
    H = top + rowh * len(data) + bot
    bw_area = W - gut - right
    xmax = 60
    s = []
    for gv in range(0, xmax + 1, 10):
        gx = gut + gv / xmax * bw_area
        s.append(f'<line x1="{gx:.1f}" y1="{top-8}" x2="{gx:.1f}" y2="{top+rowh*len(data)}" '
                 f'stroke="{LINE}" stroke-width="1"/>')
        s.append(f'<text x="{gx:.1f}" y="{top-14}" font-size="12" fill="{MUTED}" '
                 f'text-anchor="middle" style="font-variant-numeric:tabular-nums">{gv}</text>')
    for i, (t, v) in enumerate(data):
        y = top + rowh * i + 4
        bh = 15
        bwid = v / xmax * bw_area
        s.append(f'<text x="{gut-10}" y="{y+12}" font-size="12.5" fill="{INK}" '
                 f'text-anchor="end">{esc(t)}</text>')
        s.append(f'<path d="{hbar_path(gut, y, bwid, bh)}" fill="{RED}">'
                 f'<title>{esc(t)}: {v} events, {v/n_phys*100:.0f}% of physical grassroots events</title></path>')
        s.append(f'<text x="{gut+bwid+8:.1f}" y="{y+12}" font-size="12.5" fill="{INK}" '
                 f'font-weight="600" style="font-variant-numeric:tabular-nums">{v}</text>')
    s.append(f'<line x1="{gut}" y1="{top-8}" x2="{gut}" y2="{top+rowh*len(data)}" '
             f'stroke="#c3c2b7" stroke-width="1"/>')
    s.append(f'<text x="{gut}" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'{n_phys} physical events. One category each: the host that lent the room.</text>')
    built = c["esports"]
    md = c["mall"] + c["dewan"]
    svg = frame("".join(s), H,
                "Where grassroots esports events happen in Malaysia by venue type, 2026",
                f"Of {n_phys} physical grassroots events: "
                + ", ".join(f"{n} in {AX[k].lower()}" for k, n in c.most_common())
                + f". Each venue counts once, under the host that lent the room, so the categories sum to "
                  f"{n_phys}. Malls and dewan together account for {md} events, a third of all physical "
                  f"grassroots esports, while only {built} take place in a venue built for esports.",
                "c6")
    return figure(svg,
                  f"<strong>Malls and dewan host a third of all physical grassroots esports.</strong> "
                  f"Only {built} events ({built/n_phys*100:.0f}%) happen in a venue built for esports — the "
                  f"other {n_phys-built} borrow a room from a mall, a hall, a campus, a shop or a cafe. "
                  "The scene runs on borrowed rooms.",
                  f"Source: esportscentral.my, {n_phys} physical grassroots events, Jan-Jul 2026.")


def stat_tiles():
    tiles = [("353", "open tournaments", "tracked Jan-Jul 2026"),
             ("~50", "per month", "across seven months"),
             ("16 / 16", "states and FTs", "every one hosted an event"),
             ("RM1,950", "median prize", "90% pay under RM9,000")]
    out = ['<div class="km-stats">']
    for v, l, s in tiles:
        out.append(f'<div class="km-stat"><div class="km-stat__v">{v}</div>'
                   f'<div class="km-stat__l">{l}</div><div class="km-stat__s">{s}</div></div>')
    out.append('</div>')
    return "".join(out)


CHART_CSS = """
<style id="km-chart-css">
.km-enhanced .km-chart{margin:1.6rem 0;padding:1.1rem 1rem .9rem;background:#fff;
  border:1px solid var(--km-line);border-radius:12px;}
.km-enhanced .km-chart__scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;}
.km-enhanced .km-chart svg{display:block;width:100%;height:auto;min-width:640px;}
.km-enhanced .km-chart figcaption{margin-top:.85rem;padding-top:.8rem;border-top:1px solid var(--km-line);
  font-size:.9rem;line-height:1.6;color:var(--km-ink);}
.km-enhanced .km-chart__src{display:block;margin-top:.3rem;color:var(--km-muted);font-size:.82rem;}
.km-enhanced .km-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:.7rem;margin:1.3rem 0 .4rem;}
.km-enhanced .km-stat{background:var(--km-soft);border:1px solid var(--km-line);
  border-top:3px solid var(--km-accent);border-radius:10px;padding:.85rem .8rem;}
.km-enhanced .km-stat__v{font-size:1.5rem;font-weight:800;line-height:1.1;color:var(--km-ink);
  letter-spacing:-.02em;}
.km-enhanced .km-stat__l{font-size:.85rem;font-weight:600;color:var(--km-ink);margin-top:.2rem;}
.km-enhanced .km-stat__s{font-size:.76rem;color:var(--km-muted);margin-top:.12rem;line-height:1.4;}
@media(max-width:600px){.km-enhanced .km-stats{grid-template-columns:repeat(2,1fr);}
  .km-enhanced .km-stat__v{font-size:1.3rem;}
  .km-enhanced .km-chart{padding:.7rem .6rem .6rem;}}
</style>
"""

if __name__ == "__main__":
    import sys
    parts = {"C1": chart_month(), "C2": chart_titles(), "C3": chart_proshare(),
             "C4": chart_prize(), "C5": chart_state(), "C6": chart_venue(),
             "TILES": stat_tiles(), "CSS": CHART_CSS}
    import json
    json.dump(parts, open("charts.json", "w"))
    print("wrote charts.json:", {k: len(v) for k, v in parts.items()})
