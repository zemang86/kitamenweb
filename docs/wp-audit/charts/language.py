#!/usr/bin/env python3
"""Canonical name-based classification: Malay-branded events, and women's events.

Both counts are NAME-BASED and that limit must be stated in any article using them:
an event whose name does not say so is invisible to these rules.

MALAY-NAMED -- WHY THIS RULE AND NOT THE PUBLISHED ONE
------------------------------------------------------
The pillar publishes "66 of 372 (18%)". That figure came from the lost grassroots.mjs
and no principled rule reproduces it -- the candidates land at 51, 77, 81 or 98
depending purely on the word list:

  - the doc's own stated markers (Kejohanan/Piala/Liga/e-Sukan/Terbuka) give 51 (14%)
  - a broad "any Malay word" glossary gives 98 (26%), but it is wrong in the same way
    the women's rule was: `negeri` matches the PLACE "Negeri Sembilan", `daerah`
    matches the English-branded "Selangor Future Cup Daerah Hulu Langat". Matching a
    Malay word is not the same as being named in Malay.

THE RULE: an event is Malay-named when its TOURNAMENT-TYPE NOUN is Malay -- the head
noun that says what kind of event it is (Kejohanan, Piala, Liga, Pertandingan,
Karnival, Pemilihan...). That is what "named in Bahasa Malaysia" means, and it is
immune to place names and to incidental Malay words.

Text after `sempena` / `bersempena` / `anjuran` ("in conjunction with" / "organised
by") names the HOST event, not the tournament, so it is stripped before matching.
Without this, "MLBB Esports Challenge 2026 sempena Karnival Pendidikan MARA" counts
as Malay-branded on the strength of a carnival it is merely attached to.

Result: 77 of 372 grassroots (21%), and 0 of 42 professional.

WOMEN'S EVENTS
--------------
Reproduces the published 8 of 372 (2.2%) exactly. Note `puteri` is NOT a marker: it
matches the place name "Iskandar Puteri" and pulled in a non-women's event. This is
the semantic twin of the trap in the dataset doc -- `USA` matching inside `PUSAT` --
and it is why every name rule here is word-boundary AND hand-checked against the hits.
"""
import collections
import re

from prize import load

# Malay nouns that name an event type. A name carrying one of these is branded in Malay.
#
# (display label, pattern). Patterns must not overlap: `\bsukan\b` matches INSIDE
# "e-Sukan" (the hyphen is a word boundary), so an event called "Kejohanan e-Sukan X"
# would otherwise count under kejohanan AND e-sukan AND sukan -- the same column-sum
# error the dataset doc warns about. `e-?sukan` already covers "esukan", and plain
# `sukan` is guarded with a negative lookbehind so it only fires when standalone.
HEAD_NOUN_PATTERNS = [
    ("Kejohanan", r"\bkejohanan\b"),
    ("Pertandingan", r"\bpertandingan\b"),
    ("e-Sukan", r"\be-?sukan\b"),
    ("Piala", r"\bpiala\b"),
    ("Karnival", r"\bkarnival\b"),
    ("Liga", r"\bliga\b"),
    ("Pemilihan", r"\bpemilihan\b"),
    ("Sukan", r"(?<!e-)(?<!e)\bsukan\b"),
    ("Terbuka", r"\bterbuka\b"),
    ("Himpunan", r"\bhimpunan\b"),
    ("Cabaran", r"\bcabaran\b"),
    ("Jelajah", r"\bjelajah\b"),
    ("Klinik", r"\bklinik\b"),
    ("Pesta", r"\bpesta\b"),
    ("Temasya", r"\btemasya\b"),
    ("Permainan", r"\bpermainan\b"),
    ("Siri", r"\bsiri\b"),
]
HEAD_NOUNS = [w for w, _rx in HEAD_NOUN_PATTERNS]

# "in conjunction with" / "organised by" -- what follows is the host event's name.
HOST_CLAUSE = r"\b(?:sempena|bersempena|anjuran)\b"

# Deliberately excludes `puteri`: it is the place name "Iskandar Puteri", not "princess".
WOMEN_MARKERS = ["women", "woman", "wanita", "female", "girl", "girls", "ladies", "srikandi"]

_HEAD_RX = [(w, re.compile(rx)) for w, rx in HEAD_NOUN_PATTERNS]
_WOMEN_RX = re.compile(r"\b(" + "|".join(WOMEN_MARKERS) + r")\b")


def tournament_part(name):
    """The tournament's own name, with any host-event clause removed."""
    return re.split(HOST_CLAUSE, name.lower())[0]


def head_noun(row):
    """The event's PRIMARY Malay head noun -- the earliest one in the name -- or None.

    Exactly one per event, so these counts partition the Malay-named set and may be
    added together. Earliest-wins because Malay names lead with the event type:
    "Kejohanan e-Sukan MSSD" is a Kejohanan.
    """
    t = tournament_part(row["name"])
    hits = [(m.start(), w) for w, rx in _HEAD_RX for m in [rx.search(t)] if m]
    return min(hits)[1] if hits else None


def is_malay(row):
    return head_noun(row) is not None


def is_women(row):
    return bool(_WOMEN_RX.search(row["name"].lower()))


def series(name):
    """Series name with any trailing stage segment removed -- for counting distinct events."""
    return re.split(r" - ", name)[0].strip()


def grassroots(rows=None):
    return [r for r in (rows or load()) if r["tier"] == "grassroots"]


if __name__ == "__main__":
    rows = load()
    g = grassroots(rows)
    pro = [r for r in rows if r["tier"] == "pro"]

    for lab, rs in (("grassroots", g), ("professional", pro), ("all tiers", rows)):
        h = [r for r in rs if is_malay(r)]
        print(f"  malay-named  {lab:13} {len(h):3d}/{len(rs):3d} = {len(h)/len(rs)*100:4.1f}%")
    print()
    hn = collections.Counter(head_noun(r) for r in g if is_malay(r))
    print(f"  head nouns (one per event, sums to {sum(hn.values())}):")
    for w, n in hn.most_common():
        print(f"     {w:14} {n}")
    print()
    w = [r for r in g if is_women(r)]
    print(f"  women's grassroots rows : {len(w)} = {len(w)/len(g)*100:.1f}%")
    print(f"  distinct women's events : {len({series(r['name']) for r in w})}")
    for n, c in collections.Counter(series(r["name"]) for r in w).items():
        print(f"     {c}x {n}")
