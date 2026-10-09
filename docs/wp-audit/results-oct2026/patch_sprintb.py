#!/usr/bin/env python3
"""Add a dated result note + 'what happened' FAQ to the pre-event MSC / EWC / SRG posts, and fix the one
factual error found while reading them: the BM watch guide #91662 says MSC is part of EWC 2026 "di Riyadh"
(it moved to Paris -- and the same post says "di Paris" elsewhere).

  #91576 How to watch MSC 2026 (EN)      #91662 Cara tonton MPL Malaysia dan MSC 2026 (BM)
  #91577 EWC 2026 guide                  #89564 EWC 2026 heads to Paris
  #91570 SRG win MPL MY S17              #93694 SRG dynasty + roster

Same mechanics as patch_preevent.py: text fixes applied to the raw string BEFORE the JSON-LD is parsed (so the
on-page FAQ and the schema get the identical edit), author -> KITAMEN, dateModified, result FAQ inserted first,
callout after the subtitle. Dry-run by default; --apply backs up each post first.
RUN ONLY AFTER the four Sprint B posts are PUBLISHED, or the callouts link to URLs that do not exist yet.
"""
import base64
import html
import json
import os
import re
import sys
import urllib.request

from lib import BASE

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "backups")
A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/posts/"

MSC_EN, MSC_BM = BASE + "msc-2026-results-team-spirit-srg-vamos/", BASE + "keputusan-msc-2026-team-spirit-srg-vamos/"
EWC_EN, EWC_BM = BASE + "esports-world-cup-2026-results-champions-malaysia/", BASE + "keputusan-esports-world-cup-2026-juara-malaysia/"


def note(kind, lang, written):
    if lang == "ms":
        return {
            "msc": (f"<p><strong>Kemas kini, 9 Oktober 2026: MSC 2026 sudah tamat.</strong> Team Spirit menewaskan Yangon Galacticos "
                    f"4-3 dalam perlawanan akhir pada 1 Ogos. Kedua-dua pasukan Malaysia tersingkir sebelum separuh akhir: "
                    f"Selangor Red Giants di peringkat kumpulan dan Team Vamos di suku akhir. Keputusan penuh: "
                    f'<a href="{MSC_BM}">Keputusan MSC 2026</a>. Panduan ini ditulis pada {written}, sebelum acara bermula. Kami telah '
                    f"membetulkan satu kesilapan lokasi (EWC 2026 diadakan di Paris, bukan Riyadh) dan membiarkan selebihnya seperti diterbitkan.</p>"),
        }[kind]
    return {
        "msc": (f"<p><strong>Update, 9 October 2026: MSC 2026 is over.</strong> Team Spirit beat Yangon Galacticos 4-3 in the grand "
                f"final on 1 August. Both Malaysian teams were out before the semi-finals: Selangor Red Giants in the group stage and "
                f'Team Vamos in the quarter-final. Full results: <a href="{MSC_EN}">MSC 2026 Results</a>. This guide was written on '
                f"{written}, before the event, and is kept as published.</p>"),
        "ewc": (f"<p><strong>Update, 9 October 2026: the Esports World Cup 2026 is over.</strong> It ended on 23 August in Paris. AG.AL "
                f"won the Club Championship. Malaysia won no title; its best result was Geekay Esports&#8217; Malaysian Honor of Kings "
                f"team taking bronze. In Mobile Legends, Team Spirit won MSC and both Malaysian teams went out before the semi-finals. "
                f'Full results: <a href="{EWC_EN}">Esports World Cup 2026 Results</a>. This article was written on {written}, before '
                f"the event, and is kept as published.</p>"),
        "srg": (f"<p><strong>Update, 9 October 2026: SRG at MSC 2026.</strong> Selangor Red Giants went out in the group stage in Paris "
                f"(9th to 12th); Team Vamos reached the quarter-final; Team Spirit won the title. Full results: "
                f'<a href="{MSC_EN}">MSC 2026 Results</a>. This article was written on {written}, before the event, and is kept as published.</p>'),
    }[kind]


FAQ_MSC_EN = [
    ("Who won MSC 2026?", "Team Spirit won MSC 2026, beating Yangon Galacticos 4-3 in the grand final on 1 August 2026 in Paris. "
                          "It is the first team from outside Southeast Asia to win an official international MLBB major."),
    ("What happened to the Malaysian teams at MSC 2026?",
     "Both were out before the semi-finals. Selangor Red Giants went out in the group stage (9th to 12th) and Team Vamos lost the "
     "quarter-final 0-3 to the champions, Team Spirit (5th to 8th)."),
]
FAQ_EWC_EN = [("Who won the Esports World Cup 2026 and how did Malaysia do?",
               "AG.AL won the Club Championship. Malaysia won no title; the best Malaysian result was bronze in Honor of Kings, "
               "won by Geekay Esports’ Malaysian roster. In Mobile Legends, Team Spirit won MSC while Selangor Red Giants and "
               "Team Vamos were out before the semi-finals.")]
FAQ_SRG_EN = [("How did Selangor Red Giants do at MSC 2026?",
               "SRG went out in the group stage in Paris and finished 9th to 12th for US$65,000, after losing 1-2 to PRO Esports "
               "and 0-2 to ONIC either side of a 2-1 win over Geekay. Team Spirit won the title.")]
FAQ_MSC_BM = [("Siapa juara MSC 2026 dan bagaimana prestasi pasukan Malaysia?",
               "Team Spirit menewaskan Yangon Galacticos 4-3 pada 1 Ogos 2026 di Paris. Selangor Red Giants tersingkir di peringkat "
               "kumpulan dan Team Vamos tewas 0-3 kepada Spirit di suku akhir.")]

CONFIG = {
    91576: dict(lang="en", kind="msc", written="20 June", faqs=FAQ_MSC_EN, fixes=[]),
    91662: dict(lang="ms", kind="msc", written="20 Jun", faqs=FAQ_MSC_BM, must_zero=["Riyadh"], fixes=[
        ("Esports World Cup 2026 di Riyadh", "Esports World Cup 2026 di Paris"),
        ("Esports World Cup 2026 in Riyadh", "Esports World Cup 2026 in Paris"),
    ]),
    91577: dict(lang="en", kind="ewc", written="20 June", faqs=FAQ_EWC_EN, fixes=[]),
    89564: dict(lang="en", kind="ewc", written="13 June", faqs=FAQ_EWC_EN, fixes=[]),
    91570: dict(lang="en", kind="srg", written="19 June", faqs=FAQ_SRG_EN, fixes=[]),
    93694: dict(lang="en", kind="srg", written="27 June", faqs=FAQ_SRG_EN, fixes=[]),
}


def patch(pid, raw, report):
    c = CONFIG[pid]
    out = raw
    for old, new in c["fixes"]:
        n = out.count(old)
        report.append(f"   {n}x  {old[:70]!r}")
        if n == 0:
            raise SystemExit(f"#{pid}: pattern not found -> {old!r}")
        out = out.replace(old, new)
    for word in c.get("must_zero", []):
        left = out.count(word)
        report.append(f"   {left}x  {word!r} remaining (must be 0)")
        if left:
            raise SystemExit(f"#{pid}: {word!r} still present after fixes")
    m = re.search(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', out, re.S)
    ld = json.loads(m.group(2))
    ld["author"]["name"] = "KITAMEN"
    ld["dateModified"] = "2026-10-09"
    for q, ans in reversed(c["faqs"]):
        ld["mainEntity"].insert(0, {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}})
    out = out[:m.start(2)] + json.dumps(ld, ensure_ascii=False) + out[m.end(2):]
    h2 = re.search(r"<h2>(?:Frequently Asked Questions|Soalan Lazim)</h2>\s*", out)
    if not h2:
        raise SystemExit(f"#{pid}: FAQ heading not found")
    block = "".join(f"<h3>{q}</h3>\n    <p>{ans}</p>\n    " for q, ans in c["faqs"])
    out = out[:h2.end()] + block + out[h2.end():]
    sub = re.search(r'(<p class="subtitle">[^<]*)(</p>)', out)
    stamp = " &#8226; Updated 9 October 2026" if c["lang"] == "en" else " &#8226; Dikemas kini 9 Oktober 2026"
    out = out[:sub.end(1)] + stamp + out[sub.start(2):]
    sub = re.search(r'<p class="subtitle">[^<]*</p>', out)
    out = out[:sub.end()] + f"\n  <section>{note(c['kind'], c['lang'], c['written'])}</section>" + out[sub.end():]
    return out


def req(u, data=None, method=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers=H, method=method), timeout=90))


def main():
    apply = "--apply" in sys.argv
    os.makedirs(BACKUP, exist_ok=True)
    for pid in CONFIG:
        raw = req(B + f"{pid}?context=edit&_fields=content")["content"]["raw"]
        report = []
        new = patch(pid, raw, report)
        names = [html.unescape(x) for x in re.findall(r"<h3>([^<]*\?)</h3>", new)]
        ld = json.loads(re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', new, re.S).group(1))
        ans = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"</h3>\s*<p>(.*?)</p>", new, re.S)]
        parity = names == [q["name"] for q in ld["mainEntity"]] and ans == [q["acceptedAnswer"]["text"] for q in ld["mainEntity"]]
        print(f"#{pid} {CONFIG[pid]['kind']}/{CONFIG[pid]['lang']}  parity(Q+A)={parity}  {len(raw)} -> {len(new)} bytes")
        print("\n".join(report))
        if not parity:
            raise SystemExit(f"#{pid}: FAQ parity broken, aborting")
        if apply:
            open(os.path.join(BACKUP, f"{pid}.pre-sprintb.html"), "w").write(raw)
            req(B + str(pid), data=json.dumps({"content": new}, ensure_ascii=False).encode(), method="POST")
            print("   -> PUT ok (backup saved)")
    print("\n" + ("APPLIED" if apply else "DRY RUN only; pass --apply to write"))


if __name__ == "__main__":
    main()
