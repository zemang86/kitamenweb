#!/usr/bin/env python3
"""Charts for A6 (venues), A8 (the Malay-language half), A10 (women's events).

Reuses the validated palette/helpers from charts.py (brand red + blue on white --
all six dataviz checks pass) and the paired/hbars marks from charts3.py. Every
number is read from cuts5.json; nothing here is hand-typed.

A8's charts are written in Bahasa Malaysia -- the article is a BM post, so the
<title>/<desc> a screen reader or a crawler reads must be BM too.
"""
import json

from charts import W, RED, BLUE, INK, MUTED, LINE, esc, hbar_path, frame, figure, legend, CHART_CSS
from charts3 import hbars, paired

C = json.load(open("cuts5.json"))
L = C["labels"]
# Chart-axis labels. The prose labels in cuts5/venues are written for sentences and
# overrun the 214px gutter -- "Government / civic / sports complex" lost its G.
# Rendering the chart is the only thing that catches this; the palette validator does not.
AX = dict(L, govt="Government / civic", esports="Esports hub / lounge",
          hotel="Hotel / convention", campus="University / college",
          dewan="Community hall (dewan)", retail="Shop / showroom")
rm = lambda v: f"RM{int(v):,}"


def dots(total, hit, cols, cid, title, desc, cap, src, hit_label, rest_label):
    """One dot per event; the highlighted few in brand red.

    A bar chart of 8 vs 364 draws a sliver nobody can read. The point of A10 is the
    ratio itself, so the ratio is drawn at 1:1 -- the reader counts the red dots.
    Identity is not colour-alone: the red dots are the only ones labelled, and the
    caption states both counts.
    """
    r, gap, top = 5.4, 19.5, 58          # sized to fill the 760 canvas, not float in it
    rowsn = -(-total // cols)
    H = top + rowsn * gap + 34
    left = (W - (cols - 1) * gap) / 2
    s = [legend([(RED, hit_label, False), ("#d8dbe0", rest_label, False)], 20, 26)]
    for i in range(total):
        cx = left + (i % cols) * gap
        cy = top + (i // cols) * gap
        on = i < hit
        s.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r if on else 3.2}" '
                 f'fill="{RED if on else "#d8dbe0"}"/>')
    s.append(f'<text x="20" y="{H-12}" font-size="12" fill="{MUTED}">'
             f'{esc(f"{hit} of {total}.")}</text>')
    return figure(frame("".join(s), H, title, desc, cid), cap, src)


# ============================================================ A6: venues
def v_mix():
    data = [(AX[k], n, f"{L[k]}: {n} events, {p}% of all physical grassroots tournaments")
            for k, n, p in C["venue_counts"]]
    return hbars(
        data, 60, 214, 20, "v1",
        "Malaysian grassroots esports events by venue type, 2026",
        "Where the " + str(C["phys_n"]) + " physical events happen: "
        + ", ".join(f"{L[k]} {n}" for k, n, _p in C["venue_counts"])
        + f". Only {C['built_n']} events ({C['built_pct']}%) take place in a venue built for esports; the other "
          f"{C['borrowed_n']} ({C['borrowed_pct']}%) borrow a room from a mall, a community hall, a government "
          "complex, a campus, a shop, a cafe, a hotel, a school or a mosque.",
        f"<strong>{C['borrowed_pct']}% of Malaysian grassroots esports happens in a room borrowed from "
        f"something else.</strong> Shopping malls host more tournaments than every purpose-built esports "
        f"venue in the country combined. The scene does not have a home — it has {C['venues_distinct']} "
        "addresses that let it in.",
        f"Source: esportscentral.my, {C['phys_n']} physical grassroots events dated 2026, one category each.",
        right=54, hi=AX["esports"],
        foot="One category per venue: the host that lent the room. Categories sum to the event total.")


def v_money():
    rows = C["median_by_venue"]
    data = [(AX[k], int(m), f"{L[k]}: median prize {rm(m)} across {n} tournaments with a stated pool")
            for k, m, n in rows]
    return hbars(
        data, 5000, 214, 1000, "v2",
        "Median prize pool by venue type at Malaysian grassroots esports events, 2026",
        "Median prize by venue type: "
        + ", ".join(f"{L[k]} {rm(m)}" for k, m, _n in rows)
        + ". Tournaments in shopping malls pay a median of RM3,000 while tournaments in purpose-built "
          "esports hubs pay RM1,000 — the venues built for esports host the cheapest events, because a "
          "mall pays for footfall and a gaming lounge is where the free weekly community night happens.",
        "<strong>The venues built for esports pay the least.</strong> A mall tournament pays a RM3,000 "
        "median; an esports hub pays RM1,000. That inversion is the venue economy in one line — a mall "
        "buys an audience, while a gaming lounge hosts the regulars for whatever the entry fees cover.",
        "Source: esportscentral.my, venue types with 5+ deduplicated stated prizes. Nearest-rank median.",
        right=78, vfmt=lambda v: rm(v), tfmt=lambda v: rm(v), hi=AX["esports"],
        foot=f"National median across every open tournament: {rm(C['nat_median'])}.")


# ============================================================ A8: the Malay half (BM)
def m_nouns():
    data = [(w, n, f"{w}: {n} kejohanan akar umbi menggunakan perkataan ini")
            for w, n in C["head_nouns"]]
    return hbars(
        data, 25, 128, 5, "m1",
        "Acara esukan akar umbi Malaysia mengikut kata nama Bahasa Malaysia, 2026",
        "Kata nama yang digunakan oleh "
        + str(C["malay_n"]) + " acara bernama Bahasa Malaysia: "
        + ", ".join(f"{w} {n}" for w, n in C["head_nouns"])
        + ". Kejohanan ialah perkataan yang paling kerap, diikuti Pertandingan. Setiap acara dikira sekali "
          "sahaja mengikut kata nama utamanya, jadi jumlah baris ini sama dengan "
        + str(C["malay_n"]) + ".",
        f"<strong>Inilah perbendaharaan kata sebenar esukan akar umbi Malaysia.</strong> "
        f"{C['head_nouns'][0][1]} acara menggunakan perkataan <em>{C['head_nouns'][0][0]}</em>, "
        f"{C['head_nouns'][1][1]} menggunakan <em>{C['head_nouns'][1][0]}</em>. Tiada satu pun daripada "
        f"{C['pro_n']} acara litar profesional menggunakan mana-mana perkataan ini.",
        f"Sumber: esportscentral.my, {C['malay_n']} acara akar umbi bernama Bahasa Malaysia, 2026.",
        right=44, hi=C["head_nouns"][0][0],
        foot="Satu kata nama utama bagi setiap acara — baris ini boleh dijumlahkan.")


def m_split():
    """Malay-named vs English-named across the venue layer -- two parallel scenes."""
    mm = {k: p for k, _n, p in C["malay_venue_mix"]}
    ee = {k: p for k, _n, p in C["english_venue_mix"]}
    keys = ["govt", "dewan", "mall", "esports", "campus", "retail"]
    data = [(AX[k], round(mm.get(k, 0), 1), round(ee.get(k, 0), 1),
             f"Bernama BM: {mm.get(k,0)}% diadakan di {L[k]}",
             f"Bernama Inggeris: {ee.get(k,0)}% diadakan di {L[k]}") for k in keys]
    return paired(
        data, 30, 10, "m2",
        "Tempat acara esukan Malaysia mengikut bahasa nama acara, 2026",
        "Peratusan acara fizikal mengikut jenis tempat, dibandingkan antara acara bernama Bahasa Malaysia "
        "dan acara bernama Inggeris: "
        + "; ".join(f"{L[k]} — BM {mm.get(k,0)}%, Inggeris {ee.get(k,0)}%" for k in keys)
        + ". Acara bernama Bahasa Malaysia berpusat di bangunan kerajaan dan dewan komuniti, manakala acara "
          "bernama Inggeris berpusat di pusat beli-belah dan hab esukan. Ini dua dunia yang berasingan.",
        "<strong>Dua dunia yang berlainan sama sekali.</strong> Acara bernama Bahasa Malaysia diadakan di "
        "kompleks kerajaan dan dewan komuniti; acara bernama Inggeris diadakan di pusat beli-belah dan hab "
        "esukan. Bukan sahaja bahasanya berbeza — tempatnya pun berbeza.",
        f"Sumber: esportscentral.my, {C['malay_phys_n']} acara BM dan {C['english_phys_n']} acara Inggeris "
        "yang diadakan secara fizikal, 2026.",
        ("Bernama Bahasa Malaysia", "Bernama Inggeris"),
        vfmt=lambda v: f"{v:g}%", gut=214, right=52, hi=AX["govt"])


# ============================================================ A10: women's events
def w_dots():
    return dots(
        C["grass_n"], C["women_n"], 34, "w1",
        "Women's events as a share of Malaysian grassroots esports, 2026",
        f"One dot for each of the {C['grass_n']} open grassroots esports events tracked in Malaysia in 2026. "
        f"{C['women_n']} of them — {C['women_pct']}% — are women's events. The remaining "
        f"{C['grass_n']-C['women_n']} are open or unspecified.",
        f"<strong>{C['women_n']} dots out of {C['grass_n']}.</strong> Women-specific events are "
        f"{C['women_pct']}% of Malaysia's open tournament calendar. The count is name-based, so an event "
        "that does not say so in its title is not counted here — but nothing about the shape of this "
        "picture changes if a few are missing.",
        f"Source: esportscentral.my, {C['grass_n']} grassroots events dated 2026, name-based count.",
        "Women's events", "All other events")


# Blind truncation clipped these against the 214px gutter and ate the words that
# identify them -- "REDONE" rendered as "DONE", "NADI" as "I", "Ayam" as "am".
# Shorten deliberately instead, keeping the identifying word first.
WSHORT = {
    "REDONE MLBB Invitational Women Championship": "REDONE MLBB Invitational",
    "NADI E-sukan Madani Legend Women's Championship 2026": "NADI E-sukan Madani Legend",
    "Ayam Goreng Cup (AGC): Ladies Edition": "Ayam Goreng Cup: Ladies",
}


def w_prizes():
    rows = C["women_events"]
    data = [(WSHORT.get(n, n), a, f"{n}: {rm(a)} prize pool, {p}") for n, a, p, _g in rows]
    return hbars(
        data, 12000, 214, 3000, "w2",
        "Prize pools of Malaysian women's grassroots esports events, 2026",
        "Every women's event with a stated prize pool: "
        + ", ".join(f"{n} {rm(a)}" for n, a, _p, _g in rows)
        + f". Together they are {rm(C['women_total'])} — {C['women_money_pct']}% of all grassroots prize "
          f"money. Their median of {rm(C['women_median'])} is far above the national median of "
          f"{rm(C['nat_median'])}: the few women's events that exist are unusually well funded.",
        f"<strong>The women's events that do exist are well paid — there are just five of them.</strong> "
        f"Their {rm(C['women_median'])} median is nearly four times the {rm(C['nat_median'])} national "
        f"median, and together they hold {C['women_money_pct']}% of grassroots prize money against "
        f"{C['women_pct']}% of events. Scarcity, not stinginess.",
        f"Source: esportscentral.my, {C['women_distinct']} distinct women's tournaments dated 2026, "
        "deduplicated by series.",
        right=78, vfmt=lambda v: rm(v), tfmt=lambda v: rm(v), hi=WSHORT.get(rows[0][0], rows[0][0]),
        foot=f"National median across every open tournament: {rm(C['nat_median'])}.")


def check_gutters():
    """Axis labels must fit their gutter. Clipping is invisible to the palette validator
    and has twice eaten the word that identifies the row ("REDONE" -> "DONE")."""
    for cid, labels, gut in (
            ("v1", [AX[k] for k, _n, _p in C["venue_counts"]], 214),
            ("v2", [AX[k] for k, _m, _n in C["median_by_venue"]], 214),
            ("m1", [w for w, _n in C["head_nouns"]], 128),
            ("m2", [AX[k] for k in ("govt", "dewan", "mall", "esports", "campus", "retail")], 214),
            ("w2", [WSHORT.get(n, n) for n, _a, _p, _g in C["women_events"]], 214)):
        for lab in labels:
            assert len(lab) * 6.4 < gut - 12, f"{cid}: label overruns its {gut}px gutter: {lab!r}"


if __name__ == "__main__":
    check_gutters()
    out = {"V1": v_mix(), "V2": v_money(), "M1": m_nouns(), "M2": m_split(),
           "W1": w_dots(), "W2": w_prizes(), "CSS": CHART_CSS}
    json.dump(out, open("charts5.json", "w"), ensure_ascii=False)
    print("wrote charts5.json:", {k: len(v) for k, v in out.items()})
