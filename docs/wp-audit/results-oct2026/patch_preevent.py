#!/usr/bin/env python3
"""Correct and annotate the six PRE-EVENT Asian Games posts (27 Jun) now that the Games are over.

  #93613/#93614 pillar   #93617/#93618 schedule   #93619/#93620 odds

Philosophy: these are dated pre-event analyses. They stay as published. We (1) add a dated result
callout at the top, (2) add a "what was the result" FAQ, and (3) change only statements that were
FACTUALLY WRONG (programme start date, "first time esports is a medal sport", Vietnam tie-break,
"bronze-medal match" that the format never had, 12 vs 11 teams) -- not predictions.

Every text replacement is applied to the whole raw string BEFORE the JSON-LD is parsed, so the
on-page FAQ and the schema receive the identical edit and word-for-word parity cannot drift.
Dry-run by default; --apply backs up each post first and PUTs.
"""
import base64
import html
import json
import os
import re
import sys
import urllib.request

from lib import BASE, a, url

BACKUP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/posts/"

BRONZE_EN = BASE + "malaysia-mlbb-bronze-asian-games-2026/"
BRONZE_BM = BASE + "malaysia-gangsa-mlbb-sukan-asia-2026/"
SQ_EN, SQ_BM = url(93615), url(93616)

# --- the callouts ---------------------------------------------------------------------------------
CALLOUT = {
    ("pillar", "en"): (
        "<p><strong>Update, 9 October 2026: the result is in.</strong> Malaysia won MLBB bronze at the Asian Games, "
        "sharing the medal with Mongolia, after topping Group B, beating Jordan 2-0 in the quarter-final and losing the "
        "semi-final 0-2 to champions Myanmar. Read the full recap, "
        f'<a href="{BRONZE_EN}">Malaysia Wins MLBB Bronze at the Asian Games 2026</a>, and meet '
        f'<a href="{SQ_EN}">the squad that went</a>. This article was written on 27 June, before the Games. We have '
        "corrected the facts that were wrong (programme dates, how Malaysia qualified) and left the rest as published.</p>"),
    ("pillar", "ms"): (
        "<p><strong>Kemas kini, 9 Oktober 2026: keputusan sudah diketahui.</strong> Malaysia memenangi gangsa MLBB di "
        "Sukan Asia, dikongsi dengan Mongolia, selepas mendahului Kumpulan B, menewaskan Jordan 2-0 di suku akhir dan "
        "tewas 0-2 kepada juara Myanmar di separuh akhir. Baca rumusan penuh, "
        f'<a href="{BRONZE_BM}">Malaysia Raih Gangsa MLBB di Sukan Asia 2026</a>, dan kenali '
        f'<a href="{SQ_BM}">skuad yang ke Jepun</a>. Artikel ini ditulis pada 27 Jun, sebelum Sukan bermula. Kami telah '
        "membetulkan fakta yang salah (tarikh program, cara Malaysia layak) dan membiarkan selebihnya seperti diterbitkan.</p>"),
    ("sched", "en"): (
        "<p><strong>Update, 9 October 2026: the Games are over.</strong> This guide was written before the event. Malaysia "
        "won MLBB bronze, shared with Mongolia; Myanmar took gold and Indonesia silver; and eleven teams played because "
        "Iran did not. Full recap: "
        f'<a href="{BRONZE_EN}">Malaysia Wins MLBB Bronze at the Asian Games 2026</a>. The dates and format below are kept '
        "as published, with corrections.</p>"),
    ("sched", "ms"): (
        "<p><strong>Kemas kini, 9 Oktober 2026: Sukan sudah tamat.</strong> Panduan ini ditulis sebelum acara bermula. "
        "Malaysia memenangi gangsa MLBB, dikongsi dengan Mongolia; Myanmar meraih emas dan Indonesia perak; dan sebelas "
        "pasukan bertanding kerana Iran tidak beraksi. Rumusan penuh: "
        f'<a href="{BRONZE_BM}">Malaysia Raih Gangsa MLBB di Sukan Asia 2026</a>. Tarikh dan format di bawah dikekalkan '
        "seperti diterbitkan, dengan pembetulan.</p>"),
    ("odds", "en"): (
        "<p><strong>Update, 9 October 2026: how this read held up.</strong> We called Malaysia an underdog whose realistic "
        "aim was the playoff, and a medal a stretch but not a fantasy. Malaysia topped Group B and won bronze, shared with "
        "Mongolia. We expected the Philippines to be the favourites; they lost their quarter-final 1-2 to Indonesia. The "
        "event also had no bronze-medal match: both beaten semi-finalists took bronze. This article is kept as written "
        f'on 27 June. Full recap: <a href="{BRONZE_EN}">Malaysia Wins MLBB Bronze at the Asian Games 2026</a>.</p>'),
    ("odds", "ms"): (
        "<p><strong>Kemas kini, 9 Oktober 2026: bagaimana bacaan ini bertahan.</strong> Kami menganggap Malaysia pasukan "
        "di bawah jangkaan yang matlamat realistiknya ialah playoff, dan pingat sebagai cabaran besar tetapi bukan "
        "mustahil. Malaysia mendahului Kumpulan B dan memenangi gangsa, dikongsi dengan Mongolia. Kami menjangka Filipina "
        "menjadi pilihan utama; mereka tewas 1-2 kepada Indonesia di suku akhir. Acara itu juga tiada perlawanan "
        "perebutan gangsa: kedua-dua pasukan yang tewas di separuh akhir menerima gangsa. Artikel ini dikekalkan "
        f'seperti ditulis pada 27 Jun. Rumusan penuh: <a href="{BRONZE_BM}">Malaysia Raih Gangsa MLBB di Sukan Asia 2026</a>.</p>'),
}

RESULT_FAQ = {
    "en": ("What was Malaysia’s result in MLBB at the Asian Games 2026?",
           "Malaysia won bronze, shared with Mongolia. It topped Group B, beat Jordan 2-0 in the quarter-final and lost the "
           "semi-final 0-2 to Myanmar, who beat Indonesia 4-0 in the final on 1 October 2026."),
    "ms": ("Apakah keputusan Malaysia dalam MLBB di Sukan Asia 2026?",
           "Malaysia meraih gangsa, dikongsi dengan Mongolia. Pasukan mendahului Kumpulan B, menewaskan Jordan 2-0 di "
           "suku akhir dan tewas 0-2 kepada Myanmar, yang menewaskan Indonesia 4-0 di perlawanan akhir pada 1 Oktober 2026."),
}

# --- factual corrections (old -> new), per post ----------------------------------------------------
VN_EN_BODY = ("edged Vietnam for the final place on game difference, as logged on",
              "finished one point ahead of Vietnam (10 points to 9) for the final place, although Vietnam won the teams’ "
              "meeting 2-1 on the last day, as logged on")
VN_EN_FAQ = ("edging Vietnam for the final place on game difference, according to Liquipedia.",
             "finishing one point ahead of Vietnam (10 points to 9) for the final place, according to Liquipedia, "
             "although Vietnam won the two teams’ meeting 2-1.")
VN_BM = ("menewaskan Vietnam untuk tempat terakhir berdasarkan perbezaan permainan",
         "mendahului Vietnam satu mata (10 berbanding 9) untuk tempat terakhir, walaupun Vietnam menang 2-1 dalam pertemuan kedua-dua pasukan")
IRAN_EN = " Iran did not play, so eleven teams competed."
IRAN_BM = " Iran tidak bertanding, jadi sebelas pasukan beraksi."

FIXES = {
    93613: [
        ("For the first time, esports is a full medal sport at the Asian Games with its own podium, not a demonstration event.",
         "Esports is a full medal sport at the Asian Games, as it was at Hangzhou 2022, and this edition adds Mobile Legends: Bang Bang to the medal programme for the first time."),
        ("esports is a full medal sport for the first time", "Mobile Legends is on the Asian Games medal programme for the first time"),
        VN_EN_BODY, VN_EN_FAQ,
        ("according to Moonton. They are drawn into four groups",
         "according to Moonton, but Iran did not play, so eleven teams competed. They are drawn into four groups"),
    ],
    93614: [
        ("Buat kali pertama, esukan ialah sukan pingat penuh di Sukan Asia dengan podiumnya sendiri, bukan acara demonstrasi.",
         "Esukan ialah sukan pingat penuh di Sukan Asia, seperti di Hangzhou 2022, dan edisi ini menambah Mobile Legends: Bang Bang ke dalam program pingat buat kali pertama."),
        VN_BM,
        ("menurut Moonton. Mereka dibahagikan kepada empat kumpulan",
         "menurut Moonton, tetapi Iran tidak bertanding, jadi sebelas pasukan beraksi. Mereka dibahagikan kepada empat kumpulan"),
    ],
    93617: [
        ("and Iran, per Moonton and Liquipedia.", "and Iran, per Moonton and Liquipedia." + IRAN_EN),
        ("Twelve nations are drawn into four groups for a single round-robin.",
         "Twelve nations qualified, but Iran did not play, so eleven teams were drawn into four groups (three of three and one of two) for a single round-robin."),
        ("confirms <strong>12 nations</strong> qualified.", "confirms <strong>12 nations</strong> qualified (Iran did not play, so eleven teams competed)."),
    ],
    93618: [
        ("dan Iran, menurut Moonton dan Liquipedia.", "dan Iran, menurut Moonton dan Liquipedia." + IRAN_BM),
        ("Dua belas negara dibahagi kepada empat kumpulan untuk satu pusingan liga.",
         "Dua belas negara layak, tetapi Iran tidak bertanding, jadi sebelas pasukan dibahagi kepada empat kumpulan (tiga berisi tiga pasukan dan satu berisi dua) untuk satu pusingan liga."),
        ("mengesahkan <strong>12 negara</strong> layak.", "mengesahkan <strong>12 negara</strong> layak (Iran tidak bertanding, jadi sebelas pasukan beraksi)."),
        ("Malaysia antara 12 negara yang layak", "Malaysia antara 12 negara yang layak (Iran tidak bertanding, jadi sebelas pasukan beraksi)"),
    ],
    93619: [
        ("With 12 teams in four groups", "With 12 teams drawn into four groups (Iran later did not play)"),
        ("the dream outcome is a bronze-medal match",
         "the dream outcome is a semi-final, which, because the event has no bronze-medal match, earns bronze"),
        ("with a medal match as the dream outcome", "with a semi-final place as the dream outcome"),
        ("a deep run or medal match is a realistic dream", "a deep run or a semi-final place is a realistic dream"),
        ("impian ialah perlawanan pingat gangsa", "impian ialah tempat di separuh akhir (tiada perlawanan perebutan gangsa; pasukan yang tewas di separuh akhir menerima gangsa)"),
    ],
    93620: [
        ("Dengan 12 pasukan dalam empat kumpulan", "Dengan 12 pasukan dalam empat kumpulan (Iran kemudian tidak bertanding)"),
        ("hasil impian ialah perlawanan pingat gangsa",
         "hasil impian ialah tempat di separuh akhir, yang membawa gangsa kerana tiada perlawanan perebutan gangsa"),
        ("dengan perlawanan pingat sebagai hasil impian", "dengan tempat di separuh akhir sebagai hasil impian"),
        ("kemaraan jauh atau perlawanan pingat ialah impian yang realistik",
         "kemaraan jauh atau tempat di separuh akhir ialah impian yang realistik"),
        ("the dream is a bronze-medal match", "the dream is a semi-final place (there is no bronze-medal match; beaten semi-finalists take bronze)"),
    ],
}
KIND = {93613: ("pillar", "en"), 93614: ("pillar", "ms"), 93617: ("sched", "en"), 93618: ("sched", "ms"),
        93619: ("odds", "en"), 93620: ("odds", "ms")}


def patch(pid, raw, report):
    kind, lang = KIND[pid]
    out = raw
    # 1. factual fixes + the programme start date, on the whole string (HTML and JSON-LD alike)
    for old, new in FIXES[pid]:
        n = out.count(old)
        report.append(f"   {n}x  {old[:70]!r}")
        if n == 0:
            raise SystemExit(f"#{pid}: pattern not found -> {old!r}")
        out = out.replace(old, new)
    out, n = re.subn(r"\b23 (September|Sep)\b", r"22 \1", out)
    report.append(f"   {n}x  '23 Sep(tember)' -> '22 ...' (programme start)")
    # 2. schema: legal entity name -> KITAMEN, dateModified, and the result FAQ (parsed, not regexed)
    m = re.search(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', out, re.S)
    ld = json.loads(m.group(2))
    ld["author"]["name"] = "KITAMEN"
    ld["dateModified"] = "2026-10-09"
    q, ans = RESULT_FAQ[lang]
    ld["mainEntity"].insert(0, {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}})
    out = out[:m.start(2)] + json.dumps(ld, ensure_ascii=False) + out[m.end(2):]
    # 3. the on-page FAQ: first <h3> after the FAQ <h2>
    h2 = re.search(r"<h2>(?:Frequently Asked Questions|Soalan Lazim)</h2>\s*", out)
    if not h2:
        raise SystemExit(f"#{pid}: FAQ heading not found")
    out = out[:h2.end()] + f"<h3>{q}</h3>\n    <p>{ans}</p>\n    " + out[h2.end():]
    # 4. callout right after the subtitle; subtitle gets an "updated" stamp
    sub = re.search(r'(<p class="subtitle">[^<]*)(</p>)', out)
    stamp = " &#8226; Updated 9 October 2026" if lang == "en" else " &#8226; Dikemas kini 9 Oktober 2026"
    out = out[:sub.end(1)] + stamp + out[sub.start(2):]
    sub = re.search(r'<p class="subtitle">[^<]*</p>', out)
    out = out[:sub.end()] + f"\n  <section>{CALLOUT[(kind, lang)]}</section>" + out[sub.end():]
    return out


def req(u, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=H, method=method), timeout=90))


def main():
    apply = "--apply" in sys.argv
    os.makedirs(BACKUP, exist_ok=True)
    for pid in FIXES:
        raw = req(B + f"{pid}?context=edit&_fields=content")["content"]["raw"]
        report = []
        new = patch(pid, raw, report)
        names = [html.unescape(x) for x in re.findall(r"<h3>([^<]*\?)</h3>", new)]
        ld = json.loads(re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S).group(1))
        parity = names == [x["name"] for x in ld["mainEntity"]]
        print(f"#{pid} {KIND[pid]}  parity={parity}  {len(raw)} -> {len(new)} bytes")
        print("\n".join(report))
        if not parity:
            raise SystemExit(f"#{pid}: FAQ parity broken, aborting")
        if apply:
            open(os.path.join(BACKUP, f"{pid}.pre-patch.html"), "w").write(raw)
            req(B + str(pid), data=json.dumps({"content": new}, ensure_ascii=False).encode(), method="POST")
            print("   -> PUT ok (backup saved)")
    print("\n" + ("APPLIED" if apply else "DRY RUN only; pass --apply to write"))


if __name__ == "__main__":
    main()
