#!/usr/bin/env python3
"""Build the sponsorship-pitch guide (EN + BM) -> articles_niles.json.

  How to Pitch an Esports Sponsorship Proposal to a Malaysian Brand (2026)
  Cara Membentangkan Cadangan Penajaan Esukan kepada Jenama Malaysia (2026)

House structure and gates as livestream/build_livestream.py (POST-STRUCTURE.md).

WHY THIS POST, AND HOW NILES APPEARS
------------------------------------
The first KITAMEN piece that names Niles (niles.biz, an AI sales coach KITAMEN's founder builds),
requested by Hazman 2026-11-21. KITAMEN's sponsorship posts are all written for the BUYER (why
brands should sponsor, how to buy esports safely); nothing covered the SELLER: the team,
organiser or creator pitching a brand. That is a sales job, which is where Niles fits.

Niles appears once, disclosed up front, with ONE followed link to a single Niles guide
(just-send-me-a-proposal), on the step it actually helps with. Gated below. The sales advice
in the steps adapts Niles' own published guides (no book quotes, no mention of the book or its
author: Niles' editorial rules, gated). Sources and judgement calls: ledger.md.

DATE: WordPress takes the permalink date from the publish day, and the JSON-LD
`mainEntityOfPage` is baked here. Build with PUBLISH_DATE=<day it goes live>, re-patch the
drafts, and publish_niles.py asserts the live permalink matches before calling it done.
"""
import html as H
import json
import os
import re

DATE = os.environ.get("PUBLISH_DATE", "2026-11-21")
Y, M, D = DATE.split("-")
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December"]
MONTHS_BM = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos",
             "September", "Oktober", "November", "Disember"]
MONTH_EN = f"{MONTHS_EN[int(M) - 1]} {Y}"
MONTH_BM = f"{MONTHS_BM[int(M) - 1]} {Y}"
BASE = f"https://kitamen.my/{Y}/{M}/{D}/"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
OG = f"https://kitamen.my/wp-content/uploads/{Y}/{M}/" + "{}-og.png"

NILES = "https://niles.biz/blog/just-send-me-a-proposal"


def a(url, text):
    return f'<a href="{url}">{text}</a>'


# --- Sources -----------------------------------------------------------------------------
# Esports Charts returns 403 to scripts, so it is cited as text (house rule). Figures as in
# livestream/ledger.md, read 2026-11-20 from
# https://escharts.com/tournaments/mobile-legends/mpl-malaysia-season-18 and the methodology PDF
# https://cdn.escharts.com/media/Sales/Esports_Charts_Overall_Metrics.pdf
ESC = "Esports Charts"

# --- Internal links (resolved from charts/posts-cache.json 2026-11-21, never hand-typed) ---
L_PLAYBOOK = ("https://kitamen.my/2025/10/21/sponsor-playbook-2025-how-to-buy-esports-safely-in-malaysia/",
              "Sponsor Playbook 2026: How to Buy Esports Safely in Malaysia")
L_PRIZE = ("https://kitamen.my/2026/07/15/esports-prize-money-malaysia-2026/",
           "What Malaysian Esports Actually Pays")
L_TOURN = ("https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/",
           "Esports Tournaments in Malaysia 2026")
L_PTPTN = ("https://kitamen.my/2026/06/18/case-study-ptptn-mobile-legends-esports-challenge/",
           "Case Study: KITAMEN x PTPTN")
L_INTEGRATE = ("https://kitamen.my/2025/08/11/how-esports-events-in-malaysia-integrate-sponsors-into-broadcasts/",
               "How Esports Events in Malaysia Integrate Sponsors into Broadcasts")
L_TRACK = ("https://kitamen.my/2026/06/18/kitamen-track-record-esports-events-clients-malaysia/",
           "KITAMEN’s Track Record: Brands and Esports Events We Have Powered in Malaysia")
L_ROI = ("https://kitamen.my/2025/07/29/the-roi-of-sponsoring-an-esports-tournament-in-malaysia-kitamen/",
         "The ROI of Sponsoring an Esports Tournament in Malaysia")
L_FUND = ("https://kitamen.my/2026/06/26/fund-esports-prize-pool-sponsor-malaysia-2026/",
          "How to Fund an Esports Prize Pool: A Sponsor-First Guide (Malaysia, 2026)")
L_PAKEJ_BM = ("https://kitamen.my/2025/10/22/pakej-penaja-esukan-malaysia-2025/",
              "Pakej Penaja Esukan Malaysia: Panduan Selamat dan Berkesan")
L_TEMPLAT_BM = ("https://kitamen.my/2025/10/14/templat-laporan-pasca-acara-esukan-malaysia-2025-kpi-metodologi-contoh-isi/",
                "Templat Laporan Pasca-Acara Esukan Malaysia: KPI, Metodologi dan Contoh Isi")
L_BIAYA_BM = ("https://kitamen.my/2026/06/26/biaya-hadiah-kejohanan-esukan-penaja-malaysia-2026/",
              "Cara Membiayai Hadiah Kejohanan Esukan Tanpa Unsur Judi: Panduan Utamakan Penaja")
L_PELUANG_BM = ("https://kitamen.my/2025/07/30/peluang-perniagaan-dalam-esukan-malaysia-2025-dari-playpod-ke-penajaan/",
                "Peluang Perniagaan Dalam Esukan Malaysia: Dari PlayPod ke Penajaan")


def il(link, text=None):
    return a(link[0], text or link[1])


# --- Rendering (livestream/build_livestream.py) -------------------------------------------
def plain(s):
    return H.unescape(re.sub(r"<[^>]+>", "", s))


def jsonld(head, desc, perma, lang, og, faq):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": ["BlogPosting", "FAQPage"],
        "headline": head,
        "description": desc,
        "image": og,
        "inLanguage": lang,
        "author": {"@type": "Organization", "name": "KITAMEN", "url": "https://kitamen.my"},
        "publisher": {"@type": "Organization", "name": "KITAMEN",
                      "logo": {"@type": "ImageObject", "url": LOGO}},
        "mainEntityOfPage": perma,
        "datePublished": DATE,
        "dateModified": DATE,
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in faq],
    }, ensure_ascii=False, indent=2)


def render(a):
    bm = a["lang"] == "ms"
    h = [
        '<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
        '  <meta itemprop="author" content="KITAMEN">',
        '  <meta itemprop="publisher" content="KITAMEN">',
        f'  <meta itemprop="datePublished" content="{DATE}">',
        f'  <meta itemprop="headline" content="{a["title"]}">',
        f'  <meta itemprop="description" content="{a["desc"]}">',
        f'  <h1>{a["title"]}</h1>',
        f'  <p class="subtitle">{"Oleh KITAMEN" if bm else "By KITAMEN"} &#8226; {MONTH_BM if bm else MONTH_EN}</p>',
        f'  <section>{a["disc"]}</section>',
        "  <section>",
        f'    <h2>{"Ringkasan Eksekutif" if bm else "Executive Summary"}</h2>',
        "    <ul>",
    ]
    h += [f"      <li>{x}</li>" for x in a["summary"]]
    h += ["    </ul>", "  </section>"]
    for head, paras in a["sections"]:
        h += ["  <section>", f"    <h2>{head}</h2>"]
        h += [f"    <p>{p}</p>" for p in paras]
        h.append("  </section>")
    cap, cols, rows = a["table"]
    h += ["  <section>", f"    <h3>{cap}</h3>", "    <table>",
          "      <thead><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr></thead>",
          "      <tbody>"]
    h += ["        <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows]
    h += ["      </tbody>", "    </table>", "  </section>"]
    h += ["  <section>", f'    <h2>{"Soalan Lazim" if bm else "Frequently Asked Questions"}</h2>']
    for q, ans in a["faq"]:
        h += [f"    <h3>{q}</h3>", f"    <p>{ans}</p>"]
    h.append("  </section>")
    h += ["  <section>", f'    <h2>{"Hubungi Kami" if bm else "Call to Action"}</h2>',
          f'    <p>{a["cta"]} <a href="mailto:hello@kitamen.my">'
          f'{"Hubungi KITAMEN" if bm else "Contact KITAMEN"}</a> '
          f'{"atau lihat" if bm else "or explore"} <a href="https://kitamen.my/services/">'
          f'{"perkhidmatan kami" if bm else "our services"}</a>.</p>',
          "  </section>"]
    h += ["  <section>", f'    <h3>{"Artikel Berkaitan" if bm else "Related Knowledgebase Articles"}</h3>', "    <ul>"]
    h += [f'      <li><a href="{u}">{t}</a></li>' for u, t in a["related"]]
    h += ["    </ul>", "  </section>"]
    h += ["  <section>", f'    <h2>{"English Summary" if bm else "Versi Bahasa Melayu"}</h2>',
          f'    <p>{a["flip"]}</p>', "  </section>", "</article>", "",
          "<!-- JSON-LD: BlogPosting + FAQPage -->", '<script type="application/ld+json">',
          jsonld(a["title"], a["desc"], a["perma"], a["lang"], a["og"], a["faq"]), "</script>"]
    return "\n".join(h)


# =============================================================================================
# ENGLISH
# =============================================================================================
NOTE_EN = (
    "<p><strong>A disclosure first.</strong> KITAMEN’s founder builds Niles, an AI sales coach, and "
    "one of its guides is linked in step 4. No company paid to be mentioned.</p>"
)

STEPS_EN = [
    "<strong>1. Research the brand before you ask for anything.</strong> Find out what the brand is "
    "selling this year and when: a product launch, a Raya or Merdeka campaign, a back-to-school push. "
    "Check whether it already sponsors anything in esports or sport, and who it is trying to reach. A "
    "proposal that arrives two weeks after the brand has locked its Raya plan is late, however good it "
    "is. Plan around the brand’s calendar as well: key people often take leave around Hari Raya, "
    "Chinese New Year, Deepavali and the year-end holidays, and the budget cycle decides when money is "
    "free.",

    "<strong>2. Make the first meeting about their objective, not your audience.</strong> Go in with "
    "one goal: to learn what a win looks like for the brand. Ask what the campaign has to achieve, how "
    "they will judge it, and what they tried last time. Then shape the event around the answer. When "
    "PTPTN used esports for its 2024 Bulan Menabung SSPN savings campaign, the Mobile Legends challenge "
    "KITAMEN ran for it asked for a RM50 deposit to enter, so every match also built a saving habit "
    f"({il(L_PTPTN, 'see the case study')}). The format sold the objective, and the audience came with it.",

    "<strong>3. Map everyone who has a say.</strong> A sponsorship is rarely one person’s decision. "
    "The brand manager who likes your idea still has to take it to a marketing head, to finance, "
    "sometimes to procurement or legal, and often to the brand’s agency. Ask early: “Who else will want "
    "a say in this, and what would they need to see?” Then help your contact sell it inside the "
    "company: offer a one-page summary they can take upstairs, and credit their team when the senior "
    "person is in the room. Going over your contact’s head can win the meeting and lose you the person "
    "who was arguing for you.",

    "<strong>4. When they say “just send me the deck”, ask three questions first.</strong> It sounds "
    "like progress. Often it is a polite way to end the meeting, or a request for a price to put next "
    "to another organiser’s. Agree, then ask: what is prompting this now, who else will read it, and "
    "what would make it worth taking forward? A deck written without those answers can only compete on "
    f"price. Niles, an AI sales coach, has a fuller guide to {a(NILES, 'answering “just send me a proposal”')}, "
    "including what to say when the request arrives by email.",

    "<strong>5. Put the proposal on one page before you put it in a deck.</strong> Start with what you "
    "heard: the brand’s objective, in its own words. Then two or three packages, each with a price range "
    "and what the price depends on, how you will measure the result, and a proposed date to go through "
    "it together. Build the packages around activations the audience will notice, not logo sizes "
    f"({il(L_INTEGRATE, 'how Malaysian events integrate sponsors into broadcasts')}). Book the "
    "walk-through before you send the file. Once it is sitting in their inbox, the reason to meet is gone.",

    "<strong>6. Hold the price and change the scope.</strong> When a brand says the package is too "
    "expensive, a quick discount tells them the first number was not real. Ask what the budget is and "
    "offer to fit the scope to it: one qualifier instead of three, an online stage instead of a mall "
    "final, fewer deliverables at the same rate. The brand keeps its standing with whoever approves the "
    "budget, and you keep a price you can quote to the next sponsor.",

    "<strong>7. Report viewers, not views, then pitch the renewal.</strong> The same sponsor playbook "
    "tells brands to ask for a post-event KPI report and to write data delivery into the contract, so "
    "promise the report before they ask for it. Lead with peak concurrent viewers and watch time, which "
    f"{ESC} warns should not be confused with views, then add what the brand cares about: sign-ups, codes "
    "redeemed, footfall. The renewal conversation starts the day that report lands.",
]

ARTS = {}
ARTS["niles_en"] = {
    "title": "How to Pitch an Esports Sponsorship Proposal to a Malaysian Brand (2026)",
    "slug": "esports-sponsorship-proposal-malaysia-2026",
    "kw": "esports sponsorship proposal",
    "lang": "en", "cat": 545, "disc": NOTE_EN,
    "desc": "An esports sponsorship proposal wins when it answers the brand’s question first. Seven "
            "steps for Malaysian teams and organisers, from first meeting to renewal.",
    "summary": [
        "An esports sponsorship proposal wins when it answers the brand’s question, what will this do "
        "for us, before it shows any audience numbers. Most decks in Malaysian esports lead with "
        "follower counts and logo placements instead.",
        "Most deals are small. The median open tournament in Malaysia in 2026 paid <strong>RM1,950</strong> "
        f"in prize money, and nine in ten paid under RM9,000 ({il(L_PRIZE, 'KITAMEN’s count')}). The "
        "person you pitch usually has to justify the spend to someone else.",
        "Seven steps: research the brand’s calendar, make the first meeting about its objective, map who "
        "has a say, answer “send me the deck” with three questions, put the proposal on one page, hold the "
        "price and change the scope, and report viewers, not views.",
    ],
    "sections": [
        ("Why Most Esports Sponsorship Proposals Miss", [
            "Most sponsorship pitches in Malaysian esports open the same way: follower counts, a "
            "viewership screenshot and a rate card of logo placements. The brand reading it is asking "
            "something else: what will this do for us, and how will I prove it to my boss? Brands have "
            f"learned to be wary. KITAMEN’s own {il(L_PLAYBOOK, 'sponsor playbook')} warns them about "
            "flashy decks, exaggerated numbers and events that never send a post-event report.",
            "The deals are also smaller than the headlines suggest. In KITAMEN’s count of open "
            "tournaments in Malaysia in 2026, the median prize was RM1,950 and nine in ten paid under "
            "RM9,000. At that size the buyer is rarely a sponsorship department with a strategy. More "
            "often it is a brand or marketing manager with a campaign budget, who will have to defend the "
            "decision to someone who was not in the meeting. Selling to that person is a sales job, and "
            "the seven steps below treat it as one.",
        ]),
        ("The Seven Steps", STEPS_EN),
        ("Local Insight: Two Markets Under One Name", [
            "Malaysian esports sponsorship is really two markets. At the top, the publisher leagues draw "
            "national audiences: MPL Malaysia Season 18 peaked at <strong>774,127 concurrent viewers</strong> "
            f"at its final on 1 November 2026 ({ESC}). Below them sits the open scene most teams and "
            "organisers actually sell: hundreds of community tournaments a year, 82% of them held Friday to "
            f"Sunday ({il(L_TOURN, 'KITAMEN’s count')}), with the prize sizes above.",
            "One figure links the two. Community co-streams carried 43.2% of the watch time of MPL "
            f"Malaysia Season 18 ({ESC}). A team or creator streaming to its own community is part of how "
            "the country’s biggest esports broadcast reaches its audience, and that reach can be measured "
            "and sold on its own terms. Pitch the community you can prove, not the league you play in.",
        ]),
        ("Where KITAMEN Fits", [
            "KITAMEN has run esports events for brands and public bodies since 2018, from the Mobile "
            "Legends savings challenge for PTPTN to a sim racing booth for Toyota Gazoo Racing at Super GT "
            f"Sepang ({il(L_TRACK, 'see our track record')}). If you are an organiser getting a "
            "sponsorship pitch ready, or a brand weighing one, we can help shape an event a sponsor can "
            "say yes to.",
        ]),
    ],
    "table": ("Quick Data Snapshot", ["Metric", "Value", "Source"], [
        ("Median prize, open esports tournaments in Malaysia (2026)", "RM1,950", il(L_PRIZE, "KITAMEN")),
        ("Open tournaments paying under RM9,000", "90%", il(L_PRIZE, "KITAMEN")),
        ("Open tournaments held Friday to Sunday", "82%", il(L_TOURN, "KITAMEN")),
        ("MPL Malaysia Season 18 peak viewers", "774,127 (1 Nov 2026)", ESC),
        ("MPL Malaysia Season 18 watch time from co-streams", "43.2%", ESC),
        ("PTPTN Esports Challenge entry requirement", "RM50 SSPN deposit (2024)", il(L_PTPTN, "KITAMEN")),
    ]),
    "faq": [
        ("What should an esports sponsorship proposal include?",
         "Start with the brand’s objective in its own words. Then add two or three packages, each with a "
         "price range and what the price depends on, the activations the audience will see, how the result "
         "will be measured, and a date to go through it together. Keep the first version to one page."),
        ("How do you answer a brand that says “just send me the deck”?",
         "Agree, then ask three questions before you write it: what is prompting this now, who else will "
         "read it, and what would make it worth taking forward. Book a time to walk through the proposal "
         "together before you send it."),
        ("Should you discount an esports sponsorship to close the deal?",
         "Not first. A quick discount tells the brand the first price was not real. Ask what the budget "
         "is and change the scope to fit it, such as fewer qualifiers or deliverables, so the rate stays "
         "the same."),
        ("What should you report to a sponsor after an esports event?",
         "Peak concurrent viewers and watch time rather than views alone, plus the results the brand "
         "cares about, such as sign-ups, codes redeemed or footfall. Promise the report in the proposal, "
         "because brands are now told to ask for one."),
        ("Is this article sponsored?",
         "No. No company paid to be mentioned. KITAMEN’s founder builds Niles, the AI sales coach whose "
         "guide is linked in step 4."),
    ],
    "cta": "Planning a sponsored esports event and want it built around what the sponsor needs?",
    "related": [L_PLAYBOOK, L_ROI, L_INTEGRATE, L_FUND, L_TRACK],
    "flip": "Cadangan penajaan esukan menang apabila ia menjawab soalan jenama, iaitu apa faedahnya "
            "untuk kami, sebelum menunjukkan angka penonton. Kebanyakan penajaan esukan di Malaysia "
            "bersaiz kecil: hadiah median kejohanan terbuka pada 2026 ialah RM1,950, jadi orang yang anda "
            "temui biasanya perlu mempertahankan perbelanjaan itu kepada orang lain. Artikel ini "
            "menggariskan tujuh langkah untuk pasukan dan penganjur: kaji kalendar jenama, jadikan "
            "mesyuarat pertama tentang objektifnya, kenal pasti semua yang ada suara, jawab permintaan "
            "“hantar sahaja deck” dengan tiga soalan, tulis cadangan pada satu muka surat, kekalkan harga "
            "dan ubah skop, dan laporkan penonton, bukan tontonan.",
}


# =============================================================================================
# BAHASA MALAYSIA (Malaysian, never Indonesian: POST-STRUCTURE.md §2a; bm_lint.py gates it)
# =============================================================================================
NOTE_BM = (
    "<p><strong>Pendedahan terlebih dahulu.</strong> Pengasas KITAMEN membangunkan Niles, jurulatih "
    "jualan AI, dan salah satu panduannya dipautkan dalam langkah 4. Tiada syarikat membayar untuk "
    "disebut.</p>"
)

STEPS_BM = [
    "<strong>1. Kaji jenama sebelum meminta apa-apa.</strong> Ketahui apa yang dijual jenama itu tahun "
    "ini dan bila: pelancaran produk, kempen Raya atau Merdeka, atau promosi musim persekolahan. Semak "
    "sama ada ia sudah menaja apa-apa dalam esukan atau sukan, dan siapa yang cuba didekatinya. Cadangan "
    "yang tiba dua minggu selepas jenama memuktamadkan pelan Raya sudah terlambat, walau sebaik mana pun "
    "ia. Rancang mengikut kalendar jenama juga: orang penting selalunya bercuti sekitar Hari Raya, Tahun "
    "Baharu Cina, Deepavali dan cuti akhir tahun, dan kitaran bajet menentukan bila wang tersedia.",

    "<strong>2. Jadikan mesyuarat pertama tentang objektif mereka, bukan penonton anda.</strong> Masuk "
    "dengan satu matlamat: memahami rupa kejayaan bagi jenama itu. Tanya apa yang perlu dicapai kempen, "
    "bagaimana mereka akan menilainya, dan apa yang mereka cuba sebelum ini. Kemudian bentuk acara "
    "berdasarkan jawapannya. Apabila PTPTN menggunakan esukan untuk kempen simpanan Bulan Menabung SSPN "
    "2024, cabaran Mobile Legends yang dijalankan KITAMEN untuknya mensyaratkan deposit RM50 untuk "
    "menyertai, jadi setiap perlawanan turut membina tabiat menyimpan "
    f"({il(L_PTPTN, 'lihat kajian kes')}). Format itu menjual objektif, dan penonton datang bersamanya.",

    "<strong>3. Kenal pasti semua yang ada suara dalam keputusan.</strong> Penajaan jarang diputuskan "
    "oleh seorang. Pengurus jenama yang menyukai idea anda masih perlu membawanya kepada ketua pemasaran, "
    "bahagian kewangan, kadangkala bahagian perolehan atau undang-undang, dan selalunya agensi jenama "
    "itu. Tanya lebih awal: “Siapa lagi yang mahu memberi pandangan, dan apa yang mereka perlu lihat?” "
    "Kemudian bantu kenalan anda menjualnya di dalam syarikat: tawarkan ringkasan satu muka surat yang "
    "boleh dibawa kepada pihak atasan, dan kreditkan pasukannya apabila orang kanan ada di dalam bilik. "
    "Melangkaui kenalan anda mungkin memenangi mesyuarat, tetapi anda kehilangan orang yang menyokong "
    "anda di dalam syarikat itu.",

    "<strong>4. Apabila mereka berkata “hantar sahaja deck”, tanya tiga soalan dahulu.</strong> Ia "
    "kedengaran seperti kemajuan. Selalunya ia cara sopan untuk menamatkan mesyuarat, atau permintaan "
    "harga untuk dibandingkan dengan penganjur lain. Setuju, kemudian tanya: apa yang mendorong perkara "
    "ini sekarang, siapa lagi yang akan membacanya, dan apa yang menjadikannya berbaloi untuk diteruskan? "
    "Deck yang ditulis tanpa jawapan itu hanya boleh bersaing dari segi harga. Niles, jurulatih jualan "
    f"AI, mempunyai panduan yang lebih lengkap dalam bahasa Inggeris untuk {a(NILES, 'menjawab permintaan “just send me a proposal”')}, "
    "termasuk apa yang perlu dikatakan apabila permintaan itu tiba melalui e-mel.",

    "<strong>5. Tulis cadangan pada satu muka surat sebelum menjadikannya deck.</strong> Mulakan dengan "
    "apa yang anda dengar: objektif jenama, dalam kata-katanya sendiri. Kemudian dua atau tiga pakej, "
    "setiap satu dengan julat harga dan faktor yang menentukan harga itu, cara anda akan mengukur hasil, "
    "dan tarikh yang dicadangkan untuk menelitinya bersama. Bina pakej berdasarkan pengaktifan yang "
    "disedari penonton, bukan saiz logo. Tempah sesi penelitian itu sebelum menghantar fail. Sebaik "
    "sahaja fail berada dalam peti mel mereka, alasan untuk bertemu sudah hilang.",

    "<strong>6. Kekalkan harga, ubah skop.</strong> Apabila jenama berkata pakej terlalu mahal, diskaun "
    "segera memberitahu mereka bahawa harga pertama tidak benar. Tanya berapa bajetnya dan tawarkan untuk "
    "menyesuaikan skop: satu pusingan kelayakan dan bukan tiga, pentas dalam talian dan bukan perlawanan "
    "akhir di pusat beli-belah, atau kurang item serahan pada kadar yang sama. Jenama menjaga air mukanya "
    "di hadapan orang yang meluluskan bajet, dan anda mengekalkan harga yang boleh disebut kepada penaja "
    "seterusnya.",

    "<strong>7. Laporkan penonton, bukan tontonan, kemudian bentangkan pembaharuan.</strong> Panduan "
    "yang sama menasihati jenama supaya menyisipkan klausa laporan KPI dalam perjanjian penajaan, jadi "
    "janjikan laporan itu sebelum mereka meminta. Dahulukan puncak penonton serentak dan jam tontonan, "
    f"yang menurut {ESC} tidak patut dikelirukan dengan tontonan (views), kemudian tambah apa yang penting "
    "bagi jenama: pendaftaran, kod yang ditebus, kunjungan ke kedai. "
    f"{il(L_TEMPLAT_BM, 'Templat laporan pasca-acara KITAMEN')} boleh membantu. Perbualan pembaharuan "
    "bermula pada hari laporan itu sampai.",
]

ARTS["niles_bm"] = {
    "title": "Cara Membentangkan Cadangan Penajaan Esukan kepada Jenama Malaysia (2026)",
    "slug": "cadangan-penajaan-esukan-malaysia-2026",
    "kw": "cadangan penajaan esukan",
    "lang": "ms", "cat": 545, "disc": NOTE_BM,
    "desc": "Cadangan penajaan esukan menang apabila ia menjawab soalan jenama dahulu. Tujuh langkah "
            "untuk pasukan dan penganjur Malaysia, dari mesyuarat hingga pembaharuan.",
    "summary": [
        "Cadangan penajaan esukan menang apabila ia menjawab soalan jenama, iaitu apa faedahnya untuk "
        "kami, sebelum menunjukkan sebarang angka penonton. Kebanyakan deck dalam esukan Malaysia "
        "sebaliknya mendahulukan bilangan pengikut dan penempatan logo.",
        "Kebanyakan tawaran bersaiz kecil. Hadiah median kejohanan terbuka di Malaysia pada 2026 ialah "
        f"<strong>RM1,950</strong>, dan sembilan daripada sepuluh membayar bawah RM9,000 "
        f"({il(L_PRIZE, 'kiraan KITAMEN')}). Orang yang anda temui biasanya perlu mempertahankan "
        "perbelanjaan itu kepada orang lain.",
        "Tujuh langkah: kaji kalendar jenama, jadikan mesyuarat pertama tentang objektifnya, kenal pasti "
        "semua yang ada suara, jawab “hantar sahaja deck” dengan tiga soalan, tulis cadangan pada satu muka "
        "surat, kekalkan harga dan ubah skop, dan laporkan penonton, bukan tontonan.",
    ],
    "sections": [
        ("Mengapa Kebanyakan Cadangan Penajaan Esukan Tidak Mengena", [
            "Kebanyakan pembentangan penajaan dalam esukan Malaysia bermula dengan cara yang sama: "
            "bilangan pengikut, tangkapan skrin angka tontonan dan senarai harga penempatan logo. Jenama "
            "yang membacanya bertanya soalan lain: apa faedahnya untuk kami, dan bagaimana saya hendak "
            f"membuktikannya kepada bos saya? Jenama kini lebih berhati-hati. {il(L_PAKEJ_BM, 'Panduan pakej penaja KITAMEN')} "
            "sendiri mengingatkan mereka tentang angka tontonan yang meragukan, laporan KPI yang tidak "
            "dihantar dan pelaksanaan yang tidak menepati janji.",
            "Tawarannya juga lebih kecil daripada yang digambarkan tajuk berita. Dalam kiraan KITAMEN bagi "
            "kejohanan terbuka di Malaysia pada 2026, hadiah median ialah RM1,950 dan sembilan daripada "
            "sepuluh membayar bawah RM9,000. Pada saiz itu, pembelinya jarang sekali jabatan penajaan yang "
            "mempunyai strategi. Lebih kerap ia pengurus jenama atau pemasaran dengan bajet kempen, yang "
            "perlu mempertahankan keputusan itu kepada orang yang tidak hadir dalam mesyuarat. Menjual "
            "kepada orang itu ialah kerja jualan, dan tujuh langkah di bawah menganggapnya begitu.",
        ]),
        ("Tujuh Langkah", STEPS_BM),
        ("Wawasan Tempatan: Dua Pasaran di Bawah Satu Nama", [
            "Penajaan esukan Malaysia sebenarnya terdiri daripada dua pasaran. Di peringkat atas, liga "
            "penerbit menarik penonton seluruh negara: MPL Malaysia Musim 18 mencapai puncak "
            "<strong>774,127 penonton serentak</strong> pada perlawanan akhirnya, 1 November 2026 "
            f"({ESC}). Di bawahnya terdapat pasaran terbuka yang sebenarnya dijual oleh kebanyakan pasukan "
            "dan penganjur: ratusan kejohanan komuniti setahun, 82% daripadanya diadakan dari Jumaat hingga "
            f"Ahad ({il(L_TOURN, 'kiraan KITAMEN')}), dengan saiz hadiah seperti di atas.",
            "Satu angka menghubungkan kedua-duanya. Siaran bersama (co-stream) komuniti membawa 43.2% "
            f"daripada jam tontonan MPL Malaysia Musim 18 ({ESC}). Pasukan atau pencipta kandungan yang "
            "bersiaran kepada komunitinya sendiri ialah sebahagian daripada cara siaran esukan terbesar "
            "negara sampai kepada penontonnya, dan capaian itu boleh diukur serta dijual atas namanya "
            "sendiri. Bentangkan komuniti yang boleh anda buktikan, bukan liga tempat anda bermain.",
        ]),
        ("Di Mana KITAMEN Berperanan", [
            "KITAMEN telah menganjurkan acara esukan untuk jenama dan badan awam sejak 2018, daripada "
            "cabaran simpanan Mobile Legends untuk PTPTN hingga reruai simulator perlumbaan untuk Toyota "
            f"Gazoo Racing di Super GT Sepang ({il(L_TRACK, 'lihat rekod kerja kami')}). Jika anda "
            "penganjur yang sedang menyediakan pembentangan penajaan, atau jenama yang sedang "
            "menimbangkannya, kami boleh membantu membentuk acara yang mudah dipersetujui penaja.",
        ]),
    ],
    "table": ("Jadual Data Ringkas", ["Metrik", "Nilai", "Sumber"], [
        ("Hadiah median, kejohanan esukan terbuka di Malaysia (2026)", "RM1,950", il(L_PRIZE, "KITAMEN")),
        ("Kejohanan terbuka yang membayar bawah RM9,000", "90%", il(L_PRIZE, "KITAMEN")),
        ("Kejohanan terbuka dari Jumaat hingga Ahad", "82%", il(L_TOURN, "KITAMEN")),
        ("Puncak penonton MPL Malaysia Musim 18", "774,127 (1 Nov 2026)", ESC),
        ("Jam tontonan MPL Malaysia Musim 18 daripada siaran bersama", "43.2%", ESC),
        ("Syarat penyertaan PTPTN Esports Challenge", "Deposit SSPN RM50 (2024)", il(L_PTPTN, "KITAMEN")),
    ]),
    "faq": [
        ("Apakah yang perlu ada dalam cadangan penajaan esukan?",
         "Mulakan dengan objektif jenama dalam kata-katanya sendiri. Kemudian tambah dua atau tiga pakej, "
         "setiap satu dengan julat harga dan faktor yang menentukan harga itu, pengaktifan yang akan "
         "dilihat penonton, cara hasil akan diukur, dan tarikh untuk menelitinya bersama. Pastikan versi "
         "pertama hanya satu muka surat."),
        ("Bagaimanakah cara menjawab jenama yang berkata “hantar sahaja deck”?",
         "Setuju, kemudian tanya tiga soalan sebelum menulisnya: apa yang mendorong perkara ini sekarang, "
         "siapa lagi yang akan membacanya, dan apa yang menjadikannya berbaloi untuk diteruskan. Tempah "
         "masa untuk meneliti cadangan itu bersama sebelum menghantarnya."),
        ("Patutkah anda memberi diskaun untuk memuktamadkan penajaan esukan?",
         "Bukan sebagai langkah pertama. Diskaun segera memberitahu jenama bahawa harga pertama tidak "
         "benar. Tanya berapa bajetnya dan ubah skop supaya sepadan, seperti kurang pusingan kelayakan "
         "atau item serahan, supaya kadarnya kekal."),
        ("Apakah yang perlu dilaporkan kepada penaja selepas acara esukan?",
         "Puncak penonton serentak dan jam tontonan, bukan tontonan semata-mata, serta hasil yang penting "
         "bagi jenama, seperti pendaftaran, kod yang ditebus atau kunjungan ke kedai. Janjikan laporan itu "
         "dalam cadangan, kerana jenama kini dinasihatkan supaya memintanya."),
        ("Adakah artikel ini ditaja?",
         "Tidak. Tiada syarikat membayar untuk disebut. Pengasas KITAMEN membangunkan Niles, jurulatih "
         "jualan AI yang panduannya dipautkan dalam langkah 4."),
    ],
    "cta": "Merancang acara esukan bertaja dan mahu ia dibina berdasarkan keperluan penaja?",
    "related": [L_PAKEJ_BM, L_TEMPLAT_BM, L_BIAYA_BM, L_PELUANG_BM, L_TRACK],
    "flip": "An esports sponsorship proposal wins when it answers the brand’s question, what will this "
            "do for us, before it shows audience numbers. Most Malaysian esports sponsorships are small: "
            "the median open tournament in 2026 paid RM1,950 in prize money, so the person you pitch "
            "usually has to defend the spend to someone else. This guide sets out seven steps for teams "
            "and organisers: research the brand’s calendar, make the first meeting about its objective, "
            "map who has a say, answer “send me the deck” with three questions, put the proposal on one "
            "page, hold the price and change the scope, and report viewers, not views.",
}

for k, art in ARTS.items():
    art["perma"] = BASE + art["slug"] + "/"
    art["og"] = OG.format(art["slug"])
    art["html"] = render(art)


if __name__ == "__main__":
    for k, art in ARTS.items():
        h = art["html"]
        dl = len(H.unescape(art["desc"]))
        assert 140 <= dl <= 160, f"{k}: metadesc {dl} chars"
        assert h.count("<h1>") == 1, f"{k}: h1 count"
        assert "km-enhanced" in h, f"{k}: enhancer class missing"
        kw = art["kw"].lower()
        assert kw in art["title"].lower() and kw in art["desc"].lower(), f"{k}: focus keyword not in title + desc"
        assert kw in plain(art["summary"][0]).lower(), f"{k}: focus keyword not in the opening"

        blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
        assert len(blocks) == 1, f"{k}: expected 1 JSON-LD block, got {len(blocks)}"
        ld = json.loads(blocks[0])
        assert ld["mainEntityOfPage"] == art["perma"], f"{k}: permalink mismatch"
        assert ld["inLanguage"] == art["lang"], f"{k}: inLanguage mismatch"

        onpage = re.findall(r"<h3>([^<]*\?)</h3>", h)
        names = [q["name"] for q in ld["mainEntity"]]
        assert onpage == names, f"{k}: FAQ parity broken\n  page={onpage}\n  ld  ={names}"
        assert "'" not in "".join(names) and '"' not in "".join(names), f"{k}: straight quote in a FAQ question"
        assert 3 <= len(names) <= 6, f"{k}: FAQ count {len(names)}"

        steps = re.findall(r"<p><strong>(\d)\. ", h)
        assert steps == [str(i) for i in range(1, 8)], f"{k}: steps {steps}"

        # Niles: disclosed, ONE followed link to the one guide, and nothing about the book or its
        # author (Niles' editorial rules: book quotes and author facts need their own checks).
        assert ("founder builds Niles" in h) or ("Pengasas KITAMEN membangunkan Niles" in h), f"{k}: disclosure missing"
        assert len(re.findall(r'href="https?://(?:www\.)?niles\.biz', h)) == 1, f"{k}: niles.biz must be linked once"
        assert f'<a href="{NILES}">' in h, f"{k}: the Niles link must be the plain followed guide link"
        assert "nofollow" not in h, f"{k}: nofollow found"
        for banned in ("MyGameOn", "Media Prima", "Masta Studios", "Serenitilabs", "Pharaoh", "Ivan Yong"):
            assert banned not in h, f"{k}: {banned} must not appear"
        # House rule: bot-blocked sources are text, never links.
        assert "escharts.com" not in h, f"{k}: Esports Charts linked"

        assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h), f"{k}: emoji found"
        internal = set(re.findall(r'href="(https://kitamen\.my/20[^"]+)"', h))
        assert len(internal) >= 3, f"{k}: <3 internal links"
        print(f"{k:9s} OK  {len(h):6,} chars | desc {dl} | FAQ {len(names)} | steps {len(steps)} "
              f"| internal {len(internal)} | {art['slug']}")

    out = {k: {kk: vv for kk, vv in v.items() if kk != "sections"} for k, v in ARTS.items()}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "articles_niles.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nwrote articles_niles.json ({len(ARTS)} articles), permalinks dated {DATE}")
