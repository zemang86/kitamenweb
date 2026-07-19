#!/usr/bin/env python3
"""Bring the three live MEL26 posts in line with the confirmed registration details.

WHY THIS IS NOT COSMETIC
------------------------
#92401, #92406 and #92410 were written during the teaser window and still tell readers
that nothing is confirmed. Three of their FAQ answers are now flatly false, and they are
FAQPage schema -- served to Google and to AI answer engines as fact. The worst of them
tells players that "Valorant and Free Fire are the safest expectation" when neither title
is in MEL26 at all. That is the priority fix; the prose and the update banner are
secondary.

Each FAQ answer exists TWICE in the stored HTML -- once in the visible <p> and once in
the JSON-LD acceptedAnswer. Both must move together or FAQ parity breaks, so every swap
carries an explicit expected count rather than assuming 1 (the pillar patch in the
esports-data batch failed exactly this way).

The original predictions are NOT deleted. They are left in the body as what was said at
the time, with a dated update block on top. Rewriting history would be the dishonest fix.
"""
import base64
import json
import os
import re
import sys
import urllib.request

from cuts_mel26 import O as C
from build_mel26 import (PERMA_EN, PERMA_BM, REG_OPEN, REG_CLOSE, COMP_START, COMP_END,
                         REG_OPEN_BM, REG_CLOSE_BM, money, SHORT, MLBB, PUBG, EFB)

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"

GAMES_EN = f"{SHORT[MLBB]}, {SHORT[PUBG]} and {SHORT[EFB]}"
GAMES_BM = f"{SHORT[MLBB]}, {SHORT[PUBG]} dan {SHORT[EFB]}"

UPDATE_EN = f"""<section>
    <h2>Update: MEL26 Registration Is Open</h2>
    <p><strong>Registration opened on {REG_OPEN} and closes {REG_CLOSE}.</strong> The confirmed
    line-up is {GAMES_EN}, across {C['n_states']} states and federal territories, plus a national
    Women’s Open Series — {C['n_total']} brackets in total, {money(C['state_total'])} in
    state-league prize money, free to enter, with competition running {COMP_START} to {COMP_END}.
    The analysis below was written during the teaser window and is left as published.
    <a href="{PERMA_EN}">Read the confirmed MEL26 registration details</a>.</p>
  </section>

  """

UPDATE_BM = f"""<section>
    <h2>Kemas Kini: Pendaftaran MEL26 Dibuka</h2>
    <p><strong>Pendaftaran dibuka pada {REG_OPEN_BM} dan ditutup pada {REG_CLOSE_BM}.</strong>
    Permainan yang disahkan ialah {GAMES_BM}, merentas {C['n_states']} negeri dan wilayah
    persekutuan, serta Women’s Open Series peringkat kebangsaan — {C['n_total']} kategori
    kesemuanya, hadiah {money(C['state_total'])} bagi liga peringkat negeri, penyertaan percuma.
    Analisis di bawah ditulis semasa tempoh usikan dan dikekalkan sebagaimana diterbitkan.
    <a href="{PERMA_BM}">Baca butiran penuh pendaftaran MEL26</a>.</p>
  </section>

  """

# (anchor, replacement, expected_count)
PATCHES = {
    92401: {
        "update": UPDATE_EN,
        "link": PERMA_EN,
        "swaps": [
            ("Esports Integrated has teased the return of the Malaysia Esports League under the "
             "hashtag #MEL26, with no dates, games or prize pool confirmed yet.",
             f"Esports Integrated has opened MEL26 registration: {REG_OPEN} to {REG_CLOSE}, on "
             f"{GAMES_EN}, with {money(C['state_total'])} in state-league prize money.", 1),
            ("That makes this an anticipation window, not a confirmed bracket.",
             f"That teaser has since been answered: registration opened on {REG_OPEN} with the "
             "full bracket list published on the official portal.", 1),
            ("MEL26 has not announced a figure",
             f"MEL26 has since published {money(C['state_total'])} across its state leagues, with "
             "national finals money still unannounced", 1),
            ("Teased (#MEL26), details pending",
             f"Registration open {REG_OPEN} – {REG_CLOSE}", 1),
        ],
        "faq": [
            (0, f"Registration runs {REG_OPEN} to {REG_CLOSE}, and competition runs {COMP_START} "
                f"to {COMP_END}. All {C['n_total']} brackets — {C['n_state']} State League brackets "
                f"across {C['n_states']} states and federal territories, plus {C['n_women']} national "
                "Women’s Open Series brackets — start on the same day."),
            (1, f"Three titles are confirmed on the official registration portal: {SHORT[MLBB]} "
                f"({C['prize_by_game'][MLBB]['format']}), {SHORT[PUBG]} "
                f"({C['prize_by_game'][PUBG]['format']}) and {SHORT[EFB]} "
                f"({C['prize_by_game'][EFB]['format']}). Valorant and Free Fire, which featured in "
                "earlier MEL editions, are not part of MEL26."),
            (2, f"MEL’s total prize pool has ranged from about RM393,700 in 2023 to RM259,700 in "
                f"2024 across all titles. For 2026, the published state-league prize money is "
                f"{money(C['state_total'])} — {money(C['per_state'])} in each of the "
                f"{C['n_states']} states — and no national finals prize money has been announced yet."),
        ],
    },
    92406: {
        "update": UPDATE_EN,
        "link": PERMA_EN,
        "swaps": [
            ("the 2026 edition, MEL26, has just been teased",
             f"the 2026 edition, MEL26, has opened registration on {GAMES_EN}", 1),
            ("<tr><td>2026 (MEL26)</td><td>Teased — TBA</td><td>Not yet announced</td>"
             "<td>MEL official</td></tr>",
             f"<tr><td>2026 (MEL26)</td><td>Registration open</td><td>{money(C['state_total'])} "
             "state leagues</td><td>MEL official portal</td></tr>", 1),
        ],
        "faq": [
            (1, "MEL has run annual editions since 2023, with multi-title competitions in 2023 and "
                f"2024 and individual-title events in 2025. The 2026 edition, MEL26, opened "
                f"registration on {REG_OPEN} and competes from {COMP_START}."),
            (2, f"Across editions MEL has featured Mobile Legends: Bang Bang, PUBG Mobile, Valorant "
                f"and Free Fire, among other titles. MEL26 runs three: {GAMES_EN}."),
        ],
    },
    92410: {
        "update": UPDATE_BM,
        "link": PERMA_BM,
        "swaps": [
            ("Esports Integrated telah mengusik kepulangan Liga Esports Malaysia menerusi hashtag "
             "#MEL26, tanpa sebarang tarikh, permainan atau jumlah hadiah disahkan lagi.",
             f"Esports Integrated telah membuka pendaftaran MEL26: {REG_OPEN_BM} hingga "
             f"{REG_CLOSE_BM}, menampilkan {GAMES_BM}, dengan hadiah {money(C['state_total'])} "
             "bagi liga peringkat negeri.", 1),
            ("Maka ini ialah tempoh antisipasi, bukan carta pertandingan yang disahkan.",
             f"Usikan itu kini telah dijawab: pendaftaran dibuka pada {REG_OPEN_BM} dengan senarai "
             "penuh kategori diterbitkan di portal rasmi.", 1),
            ("MEL26 belum mengumumkan sebarang angka",
             f"MEL26 kini menerbitkan {money(C['state_total'])} bagi liga peringkat negerinya, "
             "manakala hadiah peringkat akhir kebangsaan masih belum diumumkan", 1),
            ("The Malaysia Esports League has teased its 2026 return under the hashtag #MEL26 with "
             "no dates, games or prize pool confirmed.",
             f"The Malaysia Esports League opened MEL26 registration on {REG_OPEN}, running to "
             f"{REG_CLOSE}, on {GAMES_EN}.", 1),
        ],
        "faq": [
            (0, f"Pendaftaran berlangsung dari {REG_OPEN_BM} hingga {REG_CLOSE_BM}, dan pertandingan "
                f"berlangsung dari 21 Ogos 2026 hingga 13 September 2026. Kesemua {C['n_total']} "
                f"kategori — {C['n_state']} kategori Liga Negeri merentas {C['n_states']} negeri dan "
                f"wilayah persekutuan, serta {C['n_women']} kategori Women’s Open Series peringkat "
                "kebangsaan — bermula pada hari yang sama."),
            (1, f"Tiga permainan disahkan di portal pendaftaran rasmi: {SHORT[MLBB]} "
                f"({C['prize_by_game'][MLBB]['format']}), {SHORT[PUBG]} "
                f"({C['prize_by_game'][PUBG]['format']}) dan {SHORT[EFB]} "
                f"({C['prize_by_game'][EFB]['format']}). Valorant dan Free Fire yang pernah "
                "dipertandingkan dalam edisi MEL terdahulu tidak termasuk dalam MEL26."),
            (2, f"Jumlah hadiah keseluruhan MEL pernah berkisar daripada kira-kira RM393,700 pada "
                f"2023 kepada RM259,700 pada 2024 merentas semua permainan. Bagi 2026, hadiah liga "
                f"peringkat negeri yang diterbitkan ialah {money(C['state_total'])} — "
                f"{money(C['per_state'])} bagi setiap satu daripada {C['n_states']} negeri — dan "
                "hadiah peringkat akhir kebangsaan belum diumumkan."),
        ],
    },
}


def req(url, data=None, method=None):
    h = dict(H)
    if data:
        h["Content-Type"] = "application/json"
    return json.load(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=60))


def patch(pid, spec, dry=True):
    post = req(f"{B}/posts/{pid}?context=edit&_fields=content,status,title")
    raw, status = post["content"]["raw"], post["status"]
    new = raw

    # 1. prose swaps
    for old, rep, want in spec["swaps"]:
        got = new.count(old)
        assert got == want, f"#{pid}: anchor found {got}x, expected {want}: {old[:60]!r}"
        new = new.replace(old, rep)

    # 2. FAQ answers -- replace visible <p> and JSON-LD acceptedAnswer together
    blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S)
    assert blk, f"#{pid}: no JSON-LD"
    ld = json.loads(blk.group(1))
    for idx, newtext in spec["faq"]:
        oldtext = ld["mainEntity"][idx]["acceptedAnswer"]["text"]
        got = new.count(oldtext)
        assert got == 2, f"#{pid}: FAQ answer {idx} appears {got}x, expected 2 (visible + JSON-LD)"
        new = new.replace(oldtext, newtext)

    # 3. update banner directly after the subtitle
    sub = re.search(r'<p class="subtitle">[^<]*</p>\s*', new)
    assert sub, f"#{pid}: no subtitle to anchor the update block to"
    assert "Registration Is Open" not in new and "Pendaftaran MEL26 Dibuka" not in new, \
        f"#{pid}: update block already present - refusing to double-insert"
    new = new[:sub.end()] + "\n  " + spec["update"] + new[sub.end():]

    # 4. dateModified
    new = re.sub(r'"dateModified":\s*"[^"]*"', '"dateModified": "2026-07-19"', new)

    # ---- gates on the result
    blk2 = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S)
    ld2 = json.loads(blk2.group(1))
    onpage = [re.sub(r"&#8217;", "’", q) for q in re.findall(r"<h3>([^<]*\?)</h3>", new)]
    names = [q["name"] for q in ld2["mainEntity"]]
    assert onpage == names, f"#{pid}: FAQ parity broken\n  {onpage}\n  {names}"
    for idx, newtext in spec["faq"]:
        assert ld2["mainEntity"][idx]["acceptedAnswer"]["text"] == newtext, \
            f"#{pid}: FAQ answer {idx} did not land in JSON-LD"
        assert new.count(newtext) == 2, f"#{pid}: FAQ answer {idx} not in both places"
    assert spec["link"] in new, f"#{pid}: link to the new post missing"
    assert "km-enhance" in new, f"#{pid}: enhancer block lost"
    assert new.count("application/ld+json") == raw.count("application/ld+json"), \
        f"#{pid}: JSON-LD block count changed"
    # nothing may still claim MEL26 is unconfirmed
    for dead in ("no dates, games or prize pool confirmed", "Nothing is confirmed yet",
                 "Belum ada yang disahkan", "has not been announced, but it sits",
                 "anticipation window", "tempoh antisipasi", "Teased — TBA"):
        assert dead not in new, f"#{pid}: stale claim survives: {dead!r}"

    print(f"#{pid} {post['title']['raw'][:52]:52} {len(raw):,} -> {len(new):,} chars  OK")
    if dry:
        return
    req(f"{B}/posts/{pid}", data=json.dumps({"content": new, "status": status}).encode(),
        method="POST")


def main():
    dry = "--apply" not in sys.argv
    print("DRY RUN (pass --apply to write)\n" if dry else "APPLYING\n")
    for pid, spec in PATCHES.items():
        patch(pid, spec, dry=dry)
    if not dry:
        print("\n--- verify")
        for pid, spec in PATCHES.items():
            v = req(f"{B}/posts/{pid}?context=edit&_fields=content")["content"]["raw"]
            print(f"  #{pid} link={spec['link'] in v} "
                  f"update={'Update: MEL26' in v or 'Kemas Kini' in v} "
                  f"ldjson={v.count('application/ld+json')}")


if __name__ == "__main__":
    main()
