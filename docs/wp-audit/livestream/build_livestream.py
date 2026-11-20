#!/usr/bin/env python3
"""Build the launch-livestream guide (EN + BM) -> articles_livestream.json.

  How to Run a Brand Launch Livestream in Malaysia: 8 Lessons from Esports Broadcasting (2026)
  Cara Menjalankan Siaran Langsung Pelancaran Jenama di Malaysia: 8 Pengajaran daripada Penyiaran Esukan (2026)

House structure and gates as agencies/build_agencies.py (POST-STRUCTURE.md), without the
ItemList: this is a guide, not a ranking.

WHY THIS POST, AND HOW DRAGONFLY AND NAGA APPEAR
------------------------------------------------
The second KITAMEN piece that names Dragonfly (Hazman, 2026-11-20), spaced weeks after the
agencies list. Its angle is KITAMEN's own trade, broadcast, applied to brand launches; it does
not compete with the tournament-broadcast guide (#91264, "esports broadcast Malaysia"), it
links to it. Dragonfly and Naga DDB Tribal are two examples among many, disclosed up front
(KITAMEN's founder builds both websites), with ONE link to dragonflystudio.io (gated below).
Dragonfly's 6.45M / 3.69M livestream views exist only on its own case page: they are always
attributed to that page, and the page's "highest recorded" claim is NOT repeated in KITAMEN's
voice (gated below).

SOURCES
-------
Two research ledgers, 2026-11-20, summarised in ledger.md. Bot-blocked pages (403 to scripts:
paultan.org, Malay Mail, Marketing Magazine, Esports Charts) are cited as text, not linked,
per house rule; their URLs sit in comments. Esports Charts figures come from its pages'
own excerpts and its methodology PDF.

DATE: WordPress takes the permalink date from the publish day. The plan is to publish about
four weeks after the agencies list, so the default is 2026-12-16. Rebuild with
PUBLISH_DATE=YYYY-MM-DD (and patch the stored drafts) if it goes out another day:
publish_livestream.py asserts the match.
"""
import html as H
import json
import os
import re

DATE = os.environ.get("PUBLISH_DATE", "2026-12-16")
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

DRAGONFLY_SAGA = "https://dragonflystudio.io/work/proton-saga"


def a(url, text):
    return f'<a href="{url}">{text}</a>'


# --- Sources (each resolved 2026-11-20 with a script; 403s are text) ----------------------
ESC = "Esports Charts"  # tournament pages + https://cdn.escharts.com/media/Sales/Esports_Charts_Overall_Metrics.pdf (403 to scripts)
PAULTAN = "paultan.org"  # https://paultan.org/2025/11/06/2026-proton-saga-mc3-open-for-booking-november-10/ (403)
MALAYMAIL = "Malay Mail"  # .../2025/11/27/proton-launches-all-new-saga-...199924 and .../2025/10/08/protons-emas-5-...193863 (403)
MMAG = "Marketing Magazine"  # https://marketingmagazine.com.my/?p=131090 (403)
LOWYAT = a("https://www.lowyat.net/2025/374023/2026-proton-saga-mc3-launching-on-27-november-2025/", "Lowyat.NET")
MI_PROTON = a("https://www.marketing-interactive.com/proton-picks-new-creative-agency-prudential-urmunchy-s-and-ayam-brand-extend-ties", "MARKETING-INTERACTIVE")
MI_EMAS = a("https://www.marketing-interactive.com/pro-net-brings-the-e-mas-5-ev-straight-to-the-screens-in-livestreamed-booking-event", "MARKETING-INTERACTIVE")
MEA25 = a("https://awards.marketing-interactive.com/marketing-excellence-my/2025-winners/", "MEA 2025")
MEA26 = a("https://awards.marketing-interactive.com/marketing-excellence-my/2026-winners/", "MEA 2026")
BERNAMA = a("https://www.bernama.com/en/news.php?id=2592197", "BERNAMA")
CELCOMDIGI = a("https://corporate.celcomdigi.com/news/celcomdigi-sets-two-guinness-world-records-tm-with-42-hour-nationwide-livestream", "CelcomDigi")
DATAREPORTAL = a("https://datareportal.com/reports/digital-2027-malaysia", "DataReportal")
YT_LATENCY = a("https://support.google.com/youtube/answer/7444635", "YouTube Help")
YT_BACKUP = a("https://support.google.com/youtube/answer/3006768", "YouTube Help")
YT_EVENT = a("https://support.google.com/youtube/answer/2853856", "YouTube Help")
YT_MULTI = a("https://support.google.com/youtube/answer/16404722", "YouTube Help")
YT_METRICS = a("https://support.google.com/youtube/answer/2853833", "YouTube Help")
YT_CHAT = a("https://support.google.com/youtube/answer/9826490", "YouTube Help")
FB_BACKUP = a("https://developers.facebook.com/docs/live-video-api/guides/backup_stream", "Meta for Developers")
TT_METRICS = a("https://www.tiktok.com/live/studio/help/article/Track-your-performance-and-grow/Analyze-your-performance-and-understand-viewers?lang=en", "TikTok LIVE Studio")
SVG_EWC = a("https://www.sportsvideo.org/2025/08/14/esports-world-cup-2025-inside-efgs-hybrid-production/", "SVG")
SVG_WORLDS = a("https://www.sportsvideo.org/2026/11/16/riot-games-continues-to-blaze-the-remote-production-trail-with-league-of-legends-worlds-grand-final-at-barclays-center/", "SVG")

# --- Internal links (live, from charts/links.py 2026-11-20) -------------------------------
L_BROADCAST = ("https://kitamen.my/2026/06/18/esports-broadcast-live-production-malaysia-2026/",
               "Esports Broadcast & Live Production in Malaysia (2026)")
L_PRODUCER = ("https://kitamen.my/2025/08/31/broadcast-producer-in-malaysian-esports-2025-the-orchestrators-behind-the-screen/",
              "Broadcast Producer in Malaysian Esports: The Orchestrators Behind the Screen")
L_CASTERS = ("https://kitamen.my/2026/06/27/malaysian-esports-casters-emcees-2026/",
             "Malaysian Esports Casters and Emcees 2026: The Complete Talent Directory")
L_SPONSORS = ("https://kitamen.my/2025/08/11/how-esports-events-in-malaysia-integrate-sponsors-into-broadcasts/",
              "How Esports Events in Malaysia Integrate Sponsors into Broadcasts")
L_AGENCIES = ("https://kitamen.my/2026/11/20/top-10-esports-marketing-agencies-malaysia-2026/",
              "Top 10 Esports Marketing Agencies and Production Studios in Malaysia 2026")
L_TRACK = ("https://kitamen.my/2026/06/18/kitamen-track-record-esports-events-clients-malaysia/",
           "KITAMEN’s track record")
L_BROADCAST_BM = ("https://kitamen.my/2026/06/20/penyiaran-produksi-langsung-esukan-malaysia-2026/",
                  "Penyiaran dan Produksi Langsung E-Sukan di Malaysia 2026")
L_TONTON_BM = ("https://kitamen.my/2026/06/20/cara-tonton-mpl-malaysia-msc-2026/",
               "Cara Tonton MPL Malaysia dan MSC 2026 Secara Langsung")
L_TEMPLAT_BM = ("https://kitamen.my/2025/10/14/templat-laporan-pasca-acara-esukan-malaysia-2025-kpi-metodologi-contoh-isi/",
                "Templat Laporan Pasca-Acara Esukan Malaysia: KPI, Metodologi dan Contoh Isi")
L_PERALATAN_BM = ("https://kitamen.my/2025/08/11/peralatan-asas-untuk-memulakan-streaming-esukan-di-malaysia-2025/",
                  "Peralatan Asas untuk Memulakan Streaming dan Esukan di Malaysia")
L_AGENSI_BM = ("https://kitamen.my/2026/11/20/10-agensi-pemasaran-esukan-terbaik-malaysia-2026/",
               "10 Agensi Pemasaran dan Syarikat Produksi Esukan Terbaik Malaysia 2026")


def il(link, text=None):
    return a(link[0], text or link[1])


# --- Rendering (agencies/build_agencies.py, without the ItemList) ------------------------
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
    "<p><strong>A disclosure first.</strong> KITAMEN’s founder is working on websites for Naga DDB "
    "Tribal and for Dragonfly. Work by both appears below among the Malaysian examples, with every "
    "figure credited to its source. No company paid to be mentioned.</p>"
)

LESSONS_EN = [
    "<strong>1. Announce the time and the platform, early.</strong> Esports schedules go out weeks "
    "ahead, and every broadcast opens with a pre-show while the audience arrives. Do the same for a "
    "launch. A week before the All-New Saga launch on 27 November 2025, PROTON had already said it "
    f"would stream live on its Facebook and TikTok accounts at 2.15pm ({LOWYAT}). On the technical "
    "side, YouTube advises setting up encoders at least two hours before a live event and starting "
    f"them at least 15 minutes before it begins ({YT_EVENT}).",

    "<strong>2. Run the launch in stages, like a tournament.</strong> A league builds from group "
    "stage to grand final, and each stage feeds the next. PROTON opened bookings for the Saga on "
    f"10 November 2025 with its own livestream on Facebook and TikTok ({PAULTAN}), and had 20,000 "
    f"bookings by launch day ({MALAYMAIL}). Dragonfly, the content studio of Naga DDB Tribal, which "
    f"PROTON appointed as its integrated marketing agency in September 2025 ({MI_PROTON}), reports "
    f"on {a(DRAGONFLY_SAGA, 'its case page for the launch')} 3.69 million views for the booking "
    "livestream and 6.45 million for the launch livestream, across Facebook and TikTok.",

    "<strong>3. Write the rundown to the second, then rehearse it.</strong> Esports producers treat "
    "the run of show as the script. At the Esports World Cup 2025, the broadcast team reworked "
    "player walkouts, analysis segments and celebration moments in the rundown, and had one to "
    f"three days to change the setup and rehearse ({SVG_EWC}). A launch rundown needs the reveal on "
    "a cue, a standby segment in case the reveal slips, and named chat moderators. YouTube can hold "
    f"potentially inappropriate chat messages for review and slow the chat down ({YT_CHAT}).",

    "<strong>4. Build a second path for every signal.</strong> In esports the rule is that the "
    "audience never sees a failure. For a launch, that starts with a backup stream: YouTube and "
    f"Facebook both accept one and switch to it if the primary fails ({YT_BACKUP}; {FB_BACKUP}), "
    "but YouTube’s switch only works when the primary and backup run exactly the same settings. Add "
    "a second internet line and a spare encoder, and if you stream to several platforms at once, "
    f"follow YouTube’s guidance of an upload speed 1.5 to 2 times the total of all streams ({YT_MULTI}).",

    "<strong>5. Pick the latency on purpose.</strong> YouTube offers three settings: normal latency "
    "gives viewers the least buffering, low latency keeps the delay under 10 seconds, and ultra-low "
    f"keeps it under 5 seconds at a higher risk of buffering ({YT_LATENCY}). If the host answers "
    "comments or runs a timed flash deal, go low. If the stream is a film-quality reveal, normal is "
    "safer. Esports sometimes adds delay on purpose, to protect the competition; a launch usually "
    "wants the opposite.",

    "<strong>6. Let the graphics do the selling.</strong> An esports viewer can join mid-match and "
    "read the score, the teams and the stakes from the scorebug alone. A launch viewer who joins late "
    "should get the same from the screen: the product, the price, the variant and where to book, on "
    "lower thirds that stay up. Dragonfly’s case page lists 36 broadcast-ready lower thirds made for "
    "the Saga launch stream. Replays work too: esports replays the deciding moment, and a launch can "
    "replay the reveal for everyone who arrived after it.",

    "<strong>7. Cast hosts like casters, and stream on more than one channel.</strong> Malaysian "
    f"esports is cast in Malay and English, often by the same people ({il(L_CASTERS, 'see our casters directory')}). "
    "A launch host needs the same range and the same ability to fill a gap. The bigger lesson is "
    "reach beyond your own channel: community co-streams carried 43.2% of the watch time of MPL "
    f"Malaysia Season 18 ({ESC}). Brands are doing a version of it. PROTON’s e.MAS 5 booking "
    f"livestream went out across eight TikTok pages and a main Facebook channel ({MI_EMAS}), and "
    "Khairul Aming’s Sambal Nyet Bilis launch, streamed live on TikTok Shop from Level 118 of "
    "Menara Merdeka Maybank, sold RM3.5 million in one session with a peak audience of 388,000 "
    f"({BERNAMA}).",

    "<strong>8. Count viewers, not views.</strong> Esports sells on peak concurrent viewers and hours "
    f"watched, and {ESC} warns against confusing them with views, which each platform counts its own "
    f"way. YouTube and TikTok both report peak concurrent viewers for a live stream ({YT_METRICS}; "
    f"{TT_METRICS}). The e.MAS 5 livestream shows why it matters: around 572,000 live viewers and "
    f"over a million views afterwards ({MI_EMAS}), and 1,607 bookings in 24 hours ({MALAYMAIL}). "
    "Three numbers, three different things. Report the peak, the average watch and the business "
    "result, and say which is which.",
]

ARTS = {}
ARTS["livestream_en"] = {
    "title": "How to Run a Brand Launch Livestream in Malaysia: 8 Lessons from Esports Broadcasting (2026)",
    "slug": "brand-launch-livestream-malaysia-2026",
    "kw": "brand launch livestream",
    "lang": "en", "cat": 545, "disc": NOTE_EN,
    "desc": "A brand launch livestream has no second take. Eight lessons from esports broadcasting "
            "for Malaysian marketers, from backup streams to hosts and metrics.",
    "summary": [
        "A brand launch livestream is a broadcast with no second take, and esports crews run that kind "
        "of show every week: MPL Malaysia Season 18 peaked at <strong>774,127 concurrent viewers</strong> "
        f"at its final on 1 November 2026 ({ESC}).",
        "Malaysian brands already launch live. PROTON streamed the All-New Saga launch on Facebook and "
        "TikTok, and the Marketing Excellence Awards added a Live-Streaming Marketing category in 2025.",
        "Eight lessons from the esports broadcast: announce the show, run it in stages, rehearse the "
        "rundown, build a second path, pick latency on purpose, let graphics sell, cast hosts and reach "
        "beyond one channel, and count viewers, not views.",
    ],
    "sections": [
        ("Why Esports Is the School for Launch Livestreams", [
            "A launch event plays to the room once. A launch livestream plays to everyone who is not in "
            "the room, live, with no edit and no second take. That is the esports broadcast’s everyday "
            "condition. MPL Malaysia Season 18 was on air for about 181 hours and peaked at "
            "<strong>774,127 concurrent viewers</strong> at its final on 1 November 2026, with TikTok and "
            f"YouTube carrying over 99% of the watch time ({ESC}). When Kuala Lumpur hosted the M6 World "
            "Championship in December 2024, its final peaked at 4,129,026 viewers, and TikTok’s 1.35 "
            f"million peak set a record for an esports broadcast on the platform at the time ({ESC}).",
            "The production behind numbers like these is built so that failure never shows. Riot Games "
            "ran the League of Legends Worlds 2026 final with 91 contribution video paths in full "
            f"active-active redundancy and delivered the world feed in 24 languages ({SVG_WORLDS}). A brand "
            "launch needs a fraction of that, but the same habits: a rundown, a rehearsal, a second path "
            "for every signal, and someone watching the numbers that matter.",
        ]),
        ("The Eight Lessons", LESSONS_EN),
        ("Local Insight: Malaysian Brands Already Launch Live", [
            "The Marketing Excellence Awards Malaysia added Excellence in Live-Streaming Marketing in "
            "2025. Telekom Malaysia’s Unifi, with GrowthOps Asia, has taken Gold in both years so far, for "
            "“Unifi Device Fiesta” in 2025 and “Wedding Crashers” in 2026. KFC’s Raya Meowriah, by Naga "
            f"DDB Tribal, took Silver in 2025 ({MEA25}); it sold cat-sized Baju Melayu and Kebaya on KFC’s "
            f"first TikTok Shop Live ({MMAG}). In 2026, Silver went to Anchor Butter with Bella Astillah "
            "(Bridges PR) and Bronze to Watsons’ “11 Days of Livestreaming” for 11.11 (Accenture Song) "
            f"({MEA26}).",
            "The scale keeps growing. CelcomDigi ran a 42-hour nationwide livestream across 20 stores in "
            f"July and August 2026 and set two Guinness World Records titles ({CELCOMDIGI}). The audience "
            f"is there too: YouTube had 25.6 million users in Malaysia in late 2026 ({DATAREPORTAL}).",
        ]),
        ("Where KITAMEN Fits", [
            "KITAMEN has run esports events since 2018, including the Kejohanan E-Sukan Kampus circuit it "
            "co-created in 2019, which reached more than 266 campuses and drew 5 million livestream views "
            f"({il(L_TRACK)}). A launch livestream uses the same crew skills as a tournament broadcast: "
            "the observer becomes the camera director, the caster becomes the host, and the scorebug "
            f"becomes the price and booking graphic. Read how we run broadcasts in {il(L_BROADCAST)}.",
        ]),
    ],
    "table": ("Quick Data Snapshot", ["Metric", "Value", "Source"], [
        ("MPL Malaysia Season 18 peak viewers", "774,127 (1 Nov 2026)", ESC),
        ("MPL Malaysia Season 18 watch time from co-streams", "43.2%", ESC),
        ("M6 World Championship, Kuala Lumpur, peak viewers", "4,129,026 (15 Dec 2024)", ESC),
        ("PROTON All-New Saga bookings by launch day", "20,000 (27 Nov 2025)", MALAYMAIL),
        ("PROTON e.MAS 5 booking livestream", "About 572,000 live viewers", MI_EMAS),
        ("Sambal Nyet Bilis TikTok Shop launch", "RM3.5 million sales; 388,000 peak audience", BERNAMA),
        ("YouTube users in Malaysia", "25.6 million (late 2026)", DATAREPORTAL),
    ]),
    "faq": [
        ("How do you run a brand launch livestream in Malaysia?",
         "Treat it as a broadcast, not an event. Announce the time and platform early, run the launch in "
         "stages, write and rehearse a rundown, send a backup stream, cast a host who can fill a gap, put "
         "the price and booking details on screen, and measure peak concurrent viewers and the business "
         "result."),
        ("Which platforms do Malaysian brands use for launch livestreams?",
         "PROTON streamed the All-New Saga launch and the e.MAS 5 booking livestream on Facebook and "
         "TikTok. KFC and Khairul Aming sold live on TikTok Shop. YouTube had 25.6 million users in "
         "Malaysia in late 2026, and TikTok and YouTube carried over 99% of the watch time of MPL "
         "Malaysia Season 18."),
        ("What is the difference between views and peak concurrent viewers?",
         "Views count how many times a stream was watched, and each platform counts them its own way. "
         "Peak concurrent viewers is the highest number of people watching at the same moment. Esports "
         "reports peak viewers and hours watched because those numbers can be compared."),
        ("How do you stop a launch livestream from failing?",
         "Send a backup stream with the same settings as the primary, so YouTube or Facebook can switch "
         "to it automatically. Add a second internet line and a spare encoder, keep upload speed at 1.5 "
         "to 2 times the total of all streams, set encoders up two hours ahead, and rehearse the rundown."),
        ("Is this article sponsored?",
         "No. No company paid to be mentioned. KITAMEN’s founder is working on websites for Naga DDB "
         "Tribal and Dragonfly, whose work appears among the examples, and every figure is credited to "
         "its source."),
    ],
    "cta": "Planning a launch livestream and want an esports broadcast crew behind it?",
    "related": [L_BROADCAST, L_PRODUCER, L_CASTERS, L_SPONSORS, L_AGENCIES],
    "flip": "Siaran langsung pelancaran jenama ialah siaran tanpa peluang kedua, dan kru esukan "
            "menjalankan siaran seperti itu setiap minggu: MPL Malaysia Musim 18 mencapai puncak 774,127 "
            "penonton serentak pada perlawanan akhirnya. Artikel ini mengupas lapan pengajaran daripada "
            "penyiaran esukan untuk pemasar Malaysia: umumkan masa dan platform lebih awal, jalankan "
            "pelancaran secara berperingkat, tulis dan latih susunan acara, sediakan strim sandaran, pilih "
            "kependaman dengan sengaja, biar grafik yang menjual, pilih hos yang mampu dan bersiaran di "
            "lebih daripada satu saluran, dan kira penonton serentak, bukan sekadar tontonan. Contoh "
            "tempatan termasuk pelancaran PROTON All-New Saga dan e.MAS 5, Raya Meowriah oleh KFC dan "
            "pelancaran Sambal Nyet Bilis oleh Khairul Aming.",
}


# =============================================================================================
# BAHASA MALAYSIA (Malaysian, never Indonesian: POST-STRUCTURE.md §2a; bm_lint.py gates it)
# =============================================================================================
NOTE_BM = (
    "<p><strong>Pendedahan terlebih dahulu.</strong> Pengasas KITAMEN sedang mengusahakan laman web "
    "untuk Naga DDB Tribal dan Dragonfly. Kerja kedua-duanya muncul di bawah antara contoh Malaysia, "
    "dengan setiap angka dikreditkan kepada sumbernya. Tiada syarikat membayar untuk disebut.</p>"
)

LESSONS_BM = [
    "<strong>1. Umumkan masa dan platform lebih awal.</strong> Jadual esukan diumumkan beberapa minggu "
    "lebih awal, dan setiap siaran dibuka dengan pra-rancangan sementara penonton tiba. Lakukan perkara "
    "yang sama untuk pelancaran. Seminggu sebelum pelancaran All-New Saga pada 27 November 2025, PROTON "
    "sudah mengumumkan bahawa ia akan disiarkan secara langsung di akaun Facebook dan TikTok "
    f"syarikat itu pada pukul 2.15 petang ({LOWYAT}). Dari sudut teknikal, YouTube menasihatkan agar "
    "pengekod (encoder) disediakan sekurang-kurangnya dua jam sebelum acara langsung dan dimulakan "
    f"sekurang-kurangnya 15 minit sebelum acara bermula ({YT_EVENT}).",

    "<strong>2. Jalankan pelancaran secara berperingkat, seperti kejohanan.</strong> Liga dibina "
    "daripada peringkat kumpulan hingga perlawanan akhir, dan setiap peringkat menyuap peringkat "
    "seterusnya. PROTON membuka tempahan Saga pada 10 November 2025 dengan siaran langsungnya sendiri "
    f"di Facebook dan TikTok ({PAULTAN}), dan menerima 20,000 tempahan menjelang hari pelancaran "
    f"({MALAYMAIL}). Dragonfly, studio kandungan Naga DDB Tribal, yang dilantik PROTON sebagai agensi "
    f"perkhidmatan pemasaran bersepadunya pada September 2025 ({MI_PROTON}), melaporkan dalam "
    f"{a(DRAGONFLY_SAGA, 'halaman kes pelancaran itu')} 3.69 juta tontonan bagi siaran langsung "
    "tempahan dan 6.45 juta bagi siaran langsung pelancaran, merentas Facebook dan TikTok.",

    "<strong>3. Tulis susunan acara hingga ke saat, kemudian latih.</strong> Penerbit esukan menganggap "
    "susunan acara (run of show) sebagai skrip. Di Esports World Cup 2025, pasukan penyiaran menyusun "
    "semula kemasukan pemain, segmen analisis dan detik meraikan kemenangan dalam susunan acara, dan "
    f"mempunyai satu hingga tiga hari untuk mengubah persediaan dan menjalankan latihan ({SVG_EWC}). "
    "Susunan acara pelancaran memerlukan detik pendedahan produk pada isyarat yang ditetapkan, segmen "
    "simpanan sekiranya pendedahan tertangguh, dan moderator sembang yang dinamakan. YouTube boleh "
    f"menahan mesej sembang yang mungkin tidak sesuai untuk disemak dan memperlahankan sembang ({YT_CHAT}).",

    "<strong>4. Sediakan laluan kedua untuk setiap isyarat.</strong> Dalam esukan, peraturannya ialah "
    "penonton tidak pernah melihat kegagalan. Untuk pelancaran, ia bermula dengan strim sandaran: "
    "YouTube dan Facebook kedua-duanya menerima strim sandaran dan beralih kepadanya jika strim utama "
    f"gagal ({YT_BACKUP}; {FB_BACKUP}), tetapi peralihan YouTube hanya berfungsi apabila strim utama dan "
    "sandaran menggunakan tetapan yang sama sepenuhnya. Tambah talian internet kedua dan pengekod "
    "simpanan, dan jika anda bersiaran ke beberapa platform serentak, ikut panduan YouTube: kelajuan "
    f"muat naik 1.5 hingga 2 kali jumlah semua strim anda ({YT_MULTI}).",

    "<strong>5. Pilih kependaman (latency) dengan sengaja.</strong> YouTube menawarkan tiga tetapan: "
    "kependaman biasa memberi penimbalan paling sedikit kepada penonton, kependaman rendah mengekalkan "
    "kelewatan bawah 10 saat, dan kependaman ultra-rendah bawah 5 saat, dengan risiko penimbalan yang "
    f"lebih tinggi ({YT_LATENCY}). Jika hos menjawab komen atau menjalankan tawaran kilat bermasa, pilih "
    "kependaman rendah. Jika siaran ialah pendedahan produk berkualiti filem, tetapan biasa lebih "
    "selamat. Esukan kadangkala menambah kelewatan dengan sengaja untuk melindungi pertandingan; "
    "pelancaran biasanya mahukan sebaliknya.",

    "<strong>6. Biar grafik yang menjual.</strong> Penonton esukan boleh menyertai di pertengahan "
    "perlawanan dan membaca skor, pasukan dan apa yang dipertaruhkan daripada papan skor sahaja. "
    "Penonton pelancaran yang tiba lewat patut mendapat perkara yang sama daripada skrin: produk, harga, "
    "varian dan cara menempah, pada grafik lower third yang kekal di skrin. Halaman kes Dragonfly "
    "menyenaraikan 36 grafik lower third sedia siar yang dihasilkan untuk siaran pelancaran Saga. "
    "Ulang tayang juga berkesan: esukan mengulang detik penentu, dan pelancaran boleh mengulang detik "
    "pendedahan untuk semua yang tiba selepasnya.",

    "<strong>7. Pilih hos seperti memilih pengulas, dan bersiaran di lebih daripada satu saluran.</strong> "
    "Esukan Malaysia diulas dalam bahasa Melayu dan Inggeris, selalunya oleh orang yang sama "
    f"({il(L_CASTERS, 'lihat direktori pengulas kami')}). Hos pelancaran memerlukan julat yang sama dan "
    "kebolehan yang sama untuk mengisi kekosongan. Pengajaran yang lebih besar ialah jangkauan di luar "
    "saluran sendiri: siaran bersama (co-stream) komuniti membawa 43.2% daripada jam tontonan MPL "
    f"Malaysia Musim 18 ({ESC}). Jenama juga melakukan versinya. Siaran langsung tempahan PROTON e.MAS 5 "
    f"disiarkan di lapan halaman TikTok dan satu saluran Facebook utama ({MI_EMAS}), dan pelancaran "
    "Sambal Nyet Bilis oleh Khairul Aming, yang disiarkan secara langsung di TikTok Shop dari Aras 118 "
    "Menara Merdeka Maybank, mencatat jualan RM3.5 juta dalam satu sesi dengan puncak 388,000 penonton "
    f"({BERNAMA}).",

    "<strong>8. Kira penonton, bukan tontonan.</strong> Esukan dijual berdasarkan puncak penonton "
    f"serentak dan jam tontonan, dan {ESC} mengingatkan supaya angka itu tidak dikelirukan dengan "
    "tontonan (views), yang dikira oleh setiap platform dengan cara tersendiri. YouTube dan TikTok "
    f"kedua-duanya melaporkan puncak penonton serentak bagi siaran langsung ({YT_METRICS}; {TT_METRICS}). "
    "Siaran langsung e.MAS 5 menunjukkan sebabnya: kira-kira 572,000 penonton langsung dan lebih sejuta "
    f"tontonan selepas itu ({MI_EMAS}), serta 1,607 tempahan dalam 24 jam ({MALAYMAIL}). Tiga angka, "
    "tiga perkara berbeza. Laporkan puncak, purata tontonan dan hasil perniagaan, dan nyatakan yang "
    f"mana satu. {il(L_TEMPLAT_BM, 'Templat laporan pasca-acara KITAMEN')} boleh membantu.",
]

ARTS["livestream_bm"] = {
    "title": "Cara Menjalankan Siaran Langsung Pelancaran Jenama di Malaysia: 8 Pengajaran daripada "
             "Penyiaran Esukan (2026)",
    "slug": "siaran-langsung-pelancaran-jenama-malaysia-2026",
    "kw": "siaran langsung pelancaran jenama",
    "lang": "ms", "cat": 545, "disc": NOTE_BM,
    "desc": "Siaran langsung pelancaran jenama tiada peluang kedua. Lapan pengajaran daripada penyiaran "
            "esukan untuk pemasar Malaysia, dari strim sandaran hingga metrik.",
    "summary": [
        "Siaran langsung pelancaran jenama ialah siaran tanpa peluang kedua, dan kru esukan menjalankan "
        "siaran seperti itu setiap minggu: MPL Malaysia Musim 18 mencapai puncak <strong>774,127 penonton "
        f"serentak</strong> pada perlawanan akhirnya, 1 November 2026 ({ESC}).",
        "Jenama Malaysia sudah pun melancarkan produk secara langsung. PROTON menyiarkan pelancaran "
        "All-New Saga di Facebook dan TikTok, dan Anugerah Marketing Excellence menambah kategori "
        "Live-Streaming Marketing pada 2025.",
        "Lapan pengajaran daripada penyiaran esukan: umumkan siaran lebih awal, jalankan secara "
        "berperingkat, latih susunan acara, sediakan laluan kedua, pilih kependaman dengan sengaja, biar "
        "grafik yang menjual, pilih hos dan bersiaran di lebih daripada satu saluran, dan kira penonton, "
        "bukan tontonan.",
    ],
    "sections": [
        ("Mengapa Esukan Ialah Sekolah untuk Siaran Langsung Pelancaran", [
            "Majlis pelancaran dimainkan kepada mereka yang hadir, sekali sahaja. Siaran langsung "
            "pelancaran dimainkan kepada semua yang tidak hadir, secara langsung, tanpa suntingan dan "
            "tanpa peluang kedua. Itulah keadaan harian penyiaran esukan. MPL Malaysia Musim 18 bersiaran "
            "kira-kira 181 jam dan mencapai puncak <strong>774,127 penonton serentak</strong> pada "
            "perlawanan akhirnya pada 1 November 2026, dengan TikTok dan YouTube membawa lebih 99% "
            f"daripada jam tontonan ({ESC}). Apabila Kuala Lumpur menjadi tuan rumah Kejohanan Dunia M6 "
            "pada Disember 2024, perlawanan akhirnya mencapai puncak 4,129,026 penonton, dan puncak 1.35 "
            "juta di TikTok mencatat rekod bagi siaran esukan di platform itu pada ketika itu "
            f"({ESC}).",
            "Produksi di sebalik angka seperti ini dibina supaya kegagalan tidak pernah kelihatan. Riot "
            "Games menjalankan perlawanan akhir League of Legends Worlds 2026 dengan 91 laluan video "
            "sumbangan yang mempunyai sandaran aktif-aktif sepenuhnya, dan menghantar suapan dunia dalam "
            f"24 bahasa ({SVG_WORLDS}). Pelancaran jenama hanya memerlukan sebahagian kecil daripada itu, "
            "tetapi tabiat yang sama: susunan acara, latihan, laluan kedua untuk setiap isyarat, dan "
            "seseorang yang memerhati angka yang penting.",
        ]),
        ("Lapan Pengajaran", LESSONS_BM),
        ("Wawasan Tempatan: Jenama Malaysia Sudah Melancarkan Secara Langsung", [
            "Anugerah Marketing Excellence Malaysia menambah kategori Excellence in Live-Streaming "
            "Marketing pada 2025. Unifi milik Telekom Malaysia, bersama GrowthOps Asia, memenangi Emas "
            "dalam kedua-dua tahun setakat ini, untuk “Unifi Device Fiesta” pada 2025 dan “Wedding "
            f"Crashers” pada 2026. Raya Meowriah oleh KFC, hasil Naga DDB Tribal, memenangi Perak pada 2025 "
            f"({MEA25}); kempen itu menjual Baju Melayu dan Kebaya bersaiz kucing dalam TikTok Shop Live "
            f"pertama KFC ({MMAG}). Pada 2026, Perak diberikan kepada Anchor Butter bersama Bella Astillah "
            "(Bridges PR) dan Gangsa kepada “11 Days of Livestreaming” oleh Watsons untuk 11.11 (Accenture "
            f"Song) ({MEA26}).",
            "Skalanya terus berkembang. CelcomDigi menjalankan siaran langsung seluruh negara selama 42 jam "
            f"di 20 kedai pada Julai dan Ogos 2026 dan mencatat dua gelaran Guinness World Records ({CELCOMDIGI}). "
            f"Penontonnya pun ada: YouTube mempunyai 25.6 juta pengguna di Malaysia pada akhir 2026 ({DATAREPORTAL}).",
        ]),
        ("Di Mana KITAMEN Berperanan", [
            "KITAMEN telah menganjurkan acara esukan sejak 2018, termasuk litar Kejohanan E-Sukan Kampus "
            "yang diasaskan bersama pada 2019, yang menjangkau lebih 266 kampus dan meraih 5 juta tontonan "
            f"siaran langsung ({il(L_TRACK, 'rekod kerja KITAMEN')}). Siaran langsung pelancaran menggunakan "
            "kemahiran kru yang sama seperti siaran kejohanan: pemerhati (observer) menjadi pengarah kamera, "
            "pengulas menjadi hos, dan papan skor menjadi grafik harga dan tempahan. Baca cara kami "
            f"menjalankan siaran dalam {il(L_BROADCAST_BM)}.",
        ]),
    ],
    "table": ("Jadual Data Ringkas", ["Metrik", "Nilai", "Sumber"], [
        ("Puncak penonton MPL Malaysia Musim 18", "774,127 (1 Nov 2026)", ESC),
        ("Jam tontonan MPL Malaysia Musim 18 daripada siaran bersama", "43.2%", ESC),
        ("Puncak penonton Kejohanan Dunia M6, Kuala Lumpur", "4,129,026 (15 Dis 2024)", ESC),
        ("Tempahan PROTON All-New Saga menjelang hari pelancaran", "20,000 (27 Nov 2025)", MALAYMAIL),
        ("Siaran langsung tempahan PROTON e.MAS 5", "Kira-kira 572,000 penonton langsung", MI_EMAS),
        ("Pelancaran Sambal Nyet Bilis di TikTok Shop", "Jualan RM3.5 juta; puncak 388,000 penonton", BERNAMA),
        ("Pengguna YouTube di Malaysia", "25.6 juta (akhir 2026)", DATAREPORTAL),
    ]),
    "faq": [
        ("Bagaimanakah cara menjalankan siaran langsung pelancaran jenama di Malaysia?",
         "Anggap ia sebagai siaran, bukan majlis. Umumkan masa dan platform lebih awal, jalankan "
         "pelancaran secara berperingkat, tulis dan latih susunan acara, hantar strim sandaran, pilih hos "
         "yang boleh mengisi kekosongan, letakkan harga dan cara menempah pada skrin, dan ukur puncak "
         "penonton serentak serta hasil perniagaan."),
        ("Platform manakah yang digunakan jenama Malaysia untuk siaran langsung pelancaran?",
         "PROTON menyiarkan pelancaran All-New Saga dan siaran langsung tempahan e.MAS 5 di Facebook dan "
         "TikTok. KFC dan Khairul Aming menjual secara langsung di TikTok Shop. YouTube mempunyai 25.6 "
         "juta pengguna di Malaysia pada akhir 2026, dan TikTok serta YouTube membawa lebih 99% daripada "
         "jam tontonan MPL Malaysia Musim 18."),
        ("Apakah beza antara tontonan dan puncak penonton serentak?",
         "Tontonan mengira berapa kali siaran ditonton, dan setiap platform mengiranya dengan cara "
         "tersendiri. Puncak penonton serentak ialah bilangan tertinggi orang yang menonton pada masa yang "
         "sama. Esukan melaporkan puncak penonton dan jam tontonan kerana angka itu boleh dibandingkan."),
        ("Bagaimanakah cara mengelakkan siaran langsung pelancaran daripada gagal?",
         "Hantar strim sandaran dengan tetapan yang sama seperti strim utama, supaya YouTube atau Facebook "
         "boleh beralih kepadanya secara automatik. Sediakan talian internet kedua dan pengekod simpanan, "
         "pastikan kelajuan muat naik 1.5 hingga 2 kali jumlah semua strim, sediakan pengekod dua jam "
         "lebih awal, dan latih susunan acara."),
        ("Adakah artikel ini ditaja?",
         "Tidak. Tiada syarikat membayar untuk disebut. Pengasas KITAMEN sedang mengusahakan laman web "
         "untuk Naga DDB Tribal dan Dragonfly, yang kerjanya muncul antara contoh di sini, dan setiap "
         "angka dikreditkan kepada sumbernya."),
    ],
    "cta": "Merancang siaran langsung pelancaran dan mahukan kru penyiaran esukan di belakangnya?",
    "related": [L_BROADCAST_BM, L_TONTON_BM, L_TEMPLAT_BM, L_PERALATAN_BM, L_AGENSI_BM],
    "flip": "A brand launch livestream is a broadcast with no second take, and esports crews run that "
            "kind of show every week: MPL Malaysia Season 18 peaked at 774,127 concurrent viewers at its "
            "final. This guide sets out eight lessons from esports broadcasting for Malaysian marketers: "
            "announce the time and platform early, run the launch in stages, write and rehearse the "
            "rundown, send a backup stream, pick latency on purpose, let the graphics sell, cast capable "
            "hosts and stream on more than one channel, and count concurrent viewers, not just views. "
            "Local examples include PROTON’s All-New Saga and e.MAS 5 launches, KFC’s Raya Meowriah and "
            "Khairul Aming’s Sambal Nyet Bilis launch.",
}

for k, art in ARTS.items():
    art["perma"] = BASE + art["slug"] + "/"
    art["og"] = OG.format(art["slug"])
    art["html"] = render(art)


if __name__ == "__main__":
    for k, art in ARTS.items():
        h = art["html"]
        bm = art["lang"] == "ms"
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
        assert "'" not in "".join(names), f"{k}: straight apostrophe in a FAQ question (use ’)"
        assert 3 <= len(names) <= 6, f"{k}: FAQ count {len(names)}"

        lessons = re.findall(r"<p><strong>(\d)\. ", h)
        assert lessons == [str(i) for i in range(1, 9)], f"{k}: lessons {lessons}"

        # Dragonfly: disclosed, linked once, its own figures always attributed to its own page,
        # and its "highest recorded" claim never restated in KITAMEN's voice.
        assert ("founder is working on websites" in h) or ("Pengasas KITAMEN sedang mengusahakan" in h), \
            f"{k}: disclosure missing"
        assert h.count('href="https://dragonflystudio.io') == 1, f"{k}: dragonflystudio.io must be linked once"
        for p in re.findall(r"<p>(.*?)</p>", h, re.S):
            if "6.45" in p or "3.69" in p or "36 " in p and "lower third" in p:
                assert ("case page" in p) or ("halaman kes" in p.lower()), f"{k}: unattributed Dragonfly figure: {p[:80]}"
        assert not re.search(r"highest recorded|tertinggi pernah direkodkan", h), f"{k}: record claim restated"
        for banned in ("MyGameOn", "Media Prima", "Masta Studios", "Serenitilabs"):
            assert banned not in h, f"{k}: {banned} must not appear"
        # House rule: bot-blocked sources are text, never links.
        for blocked in ("paultan.org/", "malaymail.com", "marketingmagazine.com.my", "escharts.com"):
            assert f'href="https://{blocked}' not in h and f'href="https://www.{blocked}' not in h, f"{k}: {blocked} linked"

        assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h), f"{k}: emoji found"
        internal = set(re.findall(r'href="(https://kitamen\.my/20[^"]+)"', h))
        assert len(internal) >= 3, f"{k}: <3 internal links"
        print(f"{k:14s} OK  {len(h):6,} chars | desc {dl} | FAQ {len(names)} | lessons {len(lessons)} "
              f"| internal {len(internal)} | {art['slug']}")

    out = {k: {kk: vv for kk, vv in v.items() if kk != "sections"} for k, v in ARTS.items()}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "articles_livestream.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nwrote articles_livestream.json ({len(ARTS)} articles), permalinks dated {DATE}")
