#!/usr/bin/env python3
"""Build the esports agencies listicle (EN + BM) -> articles_agencies.json.

  Top 10 Esports Marketing Agencies and Production Studios in Malaysia 2026 (A KITAMEN Pick)
  10 Agensi Pemasaran dan Syarikat Produksi Esukan Terbaik Malaysia 2026 (Pilihan KITAMEN)

Same house structure and gates as oating/build_top5.py (POST-STRUCTURE.md + ItemList layer).

WHY NAGA DDB TRIBAL AND DRAGONFLY ARE NOT RANKED
------------------------------------------------
KITAMEN's founder is building dragonflystudio.io and the Naga DDB Tribal revamp. The oat milk
list set the house rule for exactly this: a brand we are commercially connected to appears
unranked, clearly labelled, with the connection disclosed ("putting a brand we are
commercially connected to at the top of a list we also write would make the whole list worth
less"). Both earned real awards from independent juries, so they get a section with those
facts, after the ten. Dragonfly gets ONE contextual link (gated below).

REL_EN / REL_BM is the only sentence that states Dragonfly is Naga DDB Tribal's studio. No
public source linked the two (checked 2026-11-20), so this post is the first. Confirmed for
print by Hazman, 2026-11-20: Dragonfly is Dragonfly Designworks Sdn Bhd, a Naga subsidiary
(Naga finance's invoice email), and the aim is both ranking. Naming the company matches
dragonflystudio.io's Organization schema (legalName, parentOrganization).

Also left out of the ranking: anything tied to KITAMEN (Media Prima Digital / MyGameOn signed
an esports MoU with Kitamen in 2018), and non-Malaysian agencies (Ampverse, Redd+E, EMERGE:
Singapore; Nexplay: Philippines; Kamelion: Bangkok).

SOURCES
-------
Every claim is from an official winners list, trade press, Liquipedia or the company's own
site, read 2026-11-20. Award claims were re-checked against the official lists that day:
MEA 2024/2025/2026 and MARKies 2024/2025 (awards.marketing-interactive.com). Two research
ledgers are summarised in ledger.md. Bot-blocked pages (403) are cited as text, not linked.

DATE: WordPress takes the permalink date from the publish day. Rebuild with
PUBLISH_DATE=YYYY-MM-DD on the day you publish, or the JSON-LD points at a dead URL
(publish_agencies.py asserts it).
"""
import html as H
import json
import os
import re

DATE = os.environ.get("PUBLISH_DATE", "2026-11-20")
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

# The Naga link and the company's legal name (see docstring).
REL_EN = "It is the content studio of Naga DDB Tribal, incorporated as Dragonfly Designworks Sdn Bhd."
REL_BM = "Ia ialah studio kandungan Naga DDB Tribal, yang diperbadankan sebagai Dragonfly Designworks Sdn Bhd."

DRAGONFLY = "https://dragonflystudio.io/"


def a(url, text):
    return f'<a href="{url}">{text}</a>'


# --- Sources (each resolved 2026-11-20; see linkcheck.py) ------------------------------------
MEA24 = a("https://awards.marketing-interactive.com/marketing-excellence-my/2024-winners/", "MEA 2024 winners")
MEA25 = a("https://awards.marketing-interactive.com/marketing-excellence-my/2025-winners/", "MEA 2025 winners")
MEA26 = a("https://awards.marketing-interactive.com/marketing-excellence-my/2026-winners/", "MEA 2026 winners")
MK24 = a("https://awards.marketing-interactive.com/agency-of-the-year-my/2024-markies-winners", "MARKies 2024 winners")
MK25 = a("https://awards.marketing-interactive.com/agency-of-the-year-my/2025-markies-winners", "MARKies 2025 winners")
MES24 = a("https://awards.marketing-interactive.com/marketing-events-sg/2024-winners", "Marketing Events Awards 2024 winners")
KANCIL = a("https://aaaa.org.my/?p=7179", "4As Malaysia")
VCL = "Liquipedia"  # https://liquipedia.net/valorant/VCL/2024/Malaysia_and_Singapore/Split_2 (bot-blocked: cited as text, house rule)
IO_REBRAND = a("https://www.marketing-interactive.com/met-malaysia-parts-ways-with-mineski-global,-rebrands-as-io-esports", "MARKETING-INTERACTIVE")
MPL16 = "Liquipedia"  # https://liquipedia.net/mobilelegends/MPL/Malaysia/Season_16 (bot-blocked: cited as text, house rule)
M6 = "Liquipedia"  # https://liquipedia.net/mobilelegends/M6_World_Championship (bot-blocked: cited as text, house rule)
BERNAMA = a("https://bernama.com/en/news.php?id=2609408", "BERNAMA")
DEW = a("https://www.freemalaysiatoday.com/category/leisure/2024/01/12/mountain-dew-achieves-2-guinness-world-records-at-dew-challenge-2023", "Free Malaysia Today")
INTEL = a("https://lovethework.com/work-awards/campaigns/intel-gamer-days-kitagamerkitamalaysian-1474592", "LIONS")
MANTAYAY = a("https://www.mantayay.com/", "MantaYaY")
KOSMO = a("https://www.kosmo.com.my/?p=907152", "Kosmo")
VERTEX = a("https://vertexprod.com/", "Vertex")
LALIGA = a("https://www.laliga.com/en-GB/news/laliga-beat-the-best-crowns-the-2025-best-amateur-fc-25-player-in-malaysia", "LALIGA")
AEON = a("https://www.marketing-interactive.com/luis-garcia-headlines-aeon-s-foray-into-esports-rewriting-youth-marketing-in-malaysia", "MARKETING-INTERACTIVE")
GROWTHOPS = a("https://www.marketing-interactive.com/growthops-creative-launches-dedicated-studio-for-celcomdigi", "MARKETING-INTERACTIVE")
OHSEM = a("https://ohsem.me/2025/07/riot-games-easy-onair-league-of-legends-titans-cup-my-sg/", "Oh!Sem")
TITANS = "Liquipedia"  # https://liquipedia.net/leagueoflegends/TITANS_CUP/2025 (bot-blocked: cited as text, house rule)
SAYS = a("https://says.com/my/entertainment/soloz-game-of-life-movie", "SAYS")
RTM = a("https://berita.rtm.gov.my/?p=200245", "Berita RTM")
JUARA = a("https://www.marketing-interactive.com/resorts-world-genting-launches-creator-led-reality-series-juara-genting-on-tiktok", "MARKETING-INTERACTIVE")
JALUR = a("https://corporate.astro.com.my/mediaroom-releases/jalur-14-part-2-a-docuseries-on-the-impact-of-esports-in-malaysia", "Astro")
MEL = "Liquipedia"  # https://liquipedia.net/mobilelegends/Malaysia_Esports_League/2024 (bot-blocked: cited as text, house rule)

# --- Internal links (live, from charts/links.py 2026-11-20) -------------------------------
L_PILLAR = ("https://kitamen.my/2026/06/14/top-10-malaysia-esports-power-rankings-2026/",
            "KITAMEN Top 10s: Malaysia Esports Power Rankings 2026")
L_MEDIA = ("https://kitamen.my/2025/08/01/malaysias-top-10-esports-gaming-media-outlets-2025-edition/",
           "Malaysia’s Top 10 Esports & Gaming Media Outlets")
L_CREATORS = ("https://kitamen.my/2026/06/14/top-10-malaysian-esports-content-creators-streamers-2026/",
              "Top 10 Malaysian Esports Content Creators and Streamers 2026")
L_BROADCAST = ("https://kitamen.my/2026/06/18/esports-broadcast-live-production-malaysia-2026/",
               "Esports Broadcast & Live Production in Malaysia (2026)")
L_PLAYBOOK = ("https://kitamen.my/2025/10/21/sponsor-playbook-2025-how-to-buy-esports-safely-in-malaysia/",
              "Sponsor Playbook 2026: How to Buy Esports Safely in Malaysia")
L_BROADCAST_BM = ("https://kitamen.my/2026/06/20/penyiaran-produksi-langsung-esukan-malaysia-2026/",
                  "Penyiaran dan Produksi Langsung E-Sukan di Malaysia 2026")
L_PENAJA_BM = ("https://kitamen.my/2025/10/22/pakej-penaja-esukan-malaysia-2025/",
               "Pakej Penaja Esukan Malaysia")
L_MEDIA_BM = ("https://kitamen.my/2025/10/14/media-esukan-malaysia-dari-liputan-ke-kepimpinan-industri-2025/",
              "Media Esukan Malaysia: Dari Liputan ke Kepimpinan Industri")


# --- Rendering (from oating/build_oating.py, with the table's columns per article) --------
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


def plain(s):
    return H.unescape(re.sub(r"<[^>]+>", "", s))


def itemlist(name, items):
    """Top-level ItemList, never nested in the BlogPosting (GSC flagged a nested node once)."""
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(items),
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "description": plain(d)}
            for i, (n, d) in enumerate(items, 1)
        ],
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
          jsonld(a["title"], a["desc"], a["perma"], a["lang"], a["og"], a["faq"]), "</script>", "",
          "<!-- JSON-LD: ItemList -->", '<script type="application/ld+json">',
          itemlist(*a["itemlist"]), "</script>"]
    return "\n".join(h)


# =============================================================================================
# ENGLISH
# =============================================================================================
NOTE_EN = (
    "<p><strong>How to read this list.</strong> This is KITAMEN’s editorial pick from inside the "
    "Malaysian esports scene: the agencies and studios whose work we have seen on stage, on stream "
    "and on the awards lists. It is not a paid placement, a sponsorship or a poll, and no company "
    "paid to appear. One disclosure up front: KITAMEN’s founder is working on websites for Naga DDB "
    "Tribal and for Dragonfly. That is why neither is in the ranking. Both appear, unranked, after "
    "the ten.</p>"
)

TOP_EN = [
    ("The Gaming Company (TGC)",
     "The esports-native pick. A Kuala Lumpur esports marketing agency with its own live-production "
     "arm, TGC Productions, and the only gaming specialist here with trade-award Golds in both 2024 "
     f"and 2025. It co-organised VALORANT Challengers Malaysia &amp; Singapore 2024 with Riot Games "
     f"({VCL}). Its Samsung Odyssey Cup, a Southeast Asia influencer invitational, took Bronze for "
     f"Excellence in Gaming at MEA 2024 and Gold at the MARKies 2024 ({MEA24}; {MK24}). Its work on "
     "Goodday’s esports team of senior citizens took Gold for Content at the MARKies 2025, shared "
     f"with Ampersand Advisory and Fishermen Integrated ({MK25}). We could not find dated 2026 work, "
     "which is the one thing holding it back."),
    ("Ampersand Advisory",
     "The most-awarded esports marketing in Malaysia. With Geek Events, this Mid Valley consultancy "
     "took Mountain Dew’s PUBG MOBILE tournament off the screen and into the real world: Silver for "
     f"Excellence in Gaming and Gold for Interactive at MEA 2024 ({MEA24}). The next year it gave "
     "Etika’s Goodday what the entry calls Malaysia’s first esports month, which won Gold for "
     f"Gamification and Silver for Mobile at MEA 2025 ({MEA25}). It is a business and media "
     "consultancy rather than a production house, so expect a production partner on the job."),
    ("IO Esports",
     "The broadcast backbone. Formerly MET Malaysia, Mineski’s events arm, until it went "
     f"independent in 2020 ({IO_REBRAND}). IO co-organises MPL Malaysia with MOONTON, including "
     f"Season 16 in late 2025 ({MPL16}), and co-organised the M6 World Championship in Kuala Lumpur "
     f"({M6}; {BERNAMA}). If your campaign needs to live inside the country’s biggest MLBB "
     "broadcast, this is the door. It ranks lower on brand-campaign awards, where it has none in its "
     "own name."),
    ("Geek Events",
     "The stunt makers. The events sister of GeekFam built Mountain Dew’s Dew Challenge 2023, which "
     "took PUBG MOBILE into real-world paintball and set two Guinness World Records at its Sentul "
     f"Depot finale ({DEW}). With Ampersand Advisory it took three Golds at the MARKies 2024 for "
     f"that campaign ({MK24}), and it won Gold for Best Hybrid Event at the Marketing Events Awards "
     f"2024 in Singapore ({MES24}). Its most recent work on public record is from 2024."),
    ("VML Malaysia",
     "The network agency that took a game seriously. VML’s KFC entry, “Turning an addictive game "
     "into the most addictive rewards”, credited with UM Malaysia, won Silver for Gamification and "
     "Silver for Mobile at MEA 2026, and the same night VML’s KFC Treats launch, aimed at young "
     f"snackers, took Gold for Launch Marketing ({MEA26}). Its gaming-creator work goes back to "
     f"Intel Gamer Days #KitaGamerKitaMalaysian in 2022, made as VMLY&amp;R Commerce Malaysia ({INTEL})."),
    ("MantaYaY",
     f"The creator network. A Kuala Lumpur TikTok network that describes itself as specialising in "
     f"gaming influencers ({MANTAYAY}). It won Bronze for Gamification at MEA 2025 for Honor of "
     f"Kings, “A Hero for All Malaysians”, and Silver for Viral Marketing for Grab ({MEA25}; {KOSMO}). "
     "The most creator-native gaming option on this list."),
    ("Vertex Esports Productions",
     "The production house with its own kit. A Bangi company doing broadcast production, "
     f"tournaments and sim-racing rigs ({VERTEX}). It was LALIGA’s local partner for Beat the Best "
     "Malaysia 2025, an EA SPORTS FC 25 competition with AEON as title sponsor and the final at SP "
     f"Sports Park in Kuala Lumpur ({LALIGA}; {AEON}). Few publisher leagues on its record yet, but "
     "brand-funded gaming is exactly its lane."),
    ("GrowthOps Asia",
     "The live-stream specialist. Gold for Live-Streaming Marketing at MEA 2026 for Unifi’s "
     f"“Wedding Crashers”, which also took Bronze in the Influencer / KOLs category ({MEA26}), and "
     f"a dedicated studio of 30-plus people for CelcomDigi, set up in October 2025 ({GROWTHOPS}). "
     "Its gaming work is not yet on public record beyond a CelcomDigi entry titled “From Players to "
     "Customers”, so it ranks here on live production."),
    ("Easy Onair",
     "Riot’s pick for League. A Malaysian production house holding a two-year Riot Games deal to "
     "run operations, broadcast and casting for the League of Legends TITANS CUP Malaysia &amp; "
     f"Singapore, which ran 2 to 10 August 2025 ({OHSEM}; {TITANS}). One publisher on its record, "
     "but it is the one that matters if your audience plays League."),
    ("Key Billions",
     "Esports on the big screen. The film company behind Soloz: Game of Life, the MOONTON-licensed "
     "feature about MLBB player Soloz, directed by Syafiq Yusof, which premiered in January 2025 "
     f"({SAYS}) and went on to a Thai release in 80 cinemas ({RTM}). Not a campaign agency, but it is "
     "the Malaysian studio with an esports feature film on its record."),
]

ARTS = {}
ARTS["agencies_en"] = {
    "title": "Top 10 Esports Marketing Agencies and Production Studios in Malaysia 2026 (A KITAMEN Pick)",
    "slug": "top-10-esports-marketing-agencies-malaysia-2026",
    "kw": "esports marketing agency Malaysia",
    "lang": "en", "cat": 545, "disc": NOTE_EN,
    "desc": "KITAMEN’s pick of the 10 agencies and production studios Malaysian brands should know "
            "for esports and gaming campaigns in 2026, and the awards behind them.",
    "summary": [
        "Ranked on five things a brand needs from an esports partner: gaming work on record, live and "
        "creator-native production, Malaysian fluency, recent awards, and production it owns.",
        "The Gaming Company (TGC) takes the top spot: esports-native, with its own live-production arm "
        "and trade-award Golds in 2024 and 2025. Ampersand Advisory is the most awarded for esports "
        "marketing campaigns.",
        "Naga DDB Tribal, Kancil Agency of the Year 2025, and Dragonfly appear after the ten, unranked, "
        "with the connection disclosed.",
    ],
    "sections": [
        ("How We Ranked These", [
            "Five criteria, in the order a brand feels them. <strong>Gaming work on record</strong> "
            "first: tournaments, leagues, game campaigns or creator work with players, dated and "
            "public. <strong>Live and creator-native production</strong> second, because esports is "
            "watched live and on vertical video, and a partner that only makes 30-second TV spots "
            "will feel slow. <strong>Malaysian fluency</strong> third: the language, the festive "
            "calendar, MLBB culture. <strong>Recognition from 2024 to 2026</strong> fourth, from "
            "juries we have no part in: the Marketing Excellence Awards (MEA), the MARKies and the "
            "Kancils. <strong>Production it owns</strong> last: crews, studios and broadcast kit "
            "in-house rather than subcontracted.",
            "Every fact below comes from an official winners list, the trade press, Liquipedia or the "
            "company itself, and says which. Where a company’s gaming work stops in 2024, we say so. "
            "Companies connected to KITAMEN, and agencies based outside Malaysia, were left out of the "
            "ranking.",
        ]),
        ("The Top 10", [
            "Ranked for a brand that wants to reach Malaysian players, not for an awards night."
        ] + [f"<strong>{i}. {n}</strong> — {d}" for i, (n, d) in enumerate(TOP_EN, 1)] + [
            "<strong>Also worth knowing.</strong> Two names that are not agencies for hire but shape "
            f"the scene: Astro, whose eGG brand made the esports docuseries Jalur 14 with Esports "
            f"Integrated ({JALUR}), and Esports Integrated (ESI) itself, the Ministry of Youth and "
            f"Sports initiative that runs the Malaysia Esports League ({MEL}).",
        ]),
        ("Connected, Not Ranked: Naga DDB Tribal and Dragonfly", [
            "<strong>Why they are not in the ten.</strong> KITAMEN’s founder is working on websites "
            "for both. Ranking companies we are commercially connected to would make the whole list "
            "worth less, including the ten entries above that we stand behind. Both have won awards "
            "from juries we have no part in, so we set them out here as context, not as a ranking.",
            f"<strong>Naga DDB Tribal</strong> was Agency of the Year at the Kancil Awards 2025 "
            f"({KANCIL}). Its esports thread is Juara Genting, a six-episode, TikTok-only creator "
            f"reality series for Resorts World Genting shot at Genting SkyWorlds ({JUARA}), which won "
            f"Gold for Influencer / KOLs Marketing at MEA 2026 ({MEA26}). Two of its four creators, "
            "SRG Kramm and SRG Sekys, play MLBB for Selangor Red Giants (Marketing Magazine). Its 2025 "
            "Golds were for content and social: Resorts World Genting’s “CEO 2.0” and KFC’s “Raya "
            f"Meowriah”, which also took Silver for Live-Streaming ({MEA25}).",
            f"<strong>Dragonfly</strong> makes brand films, social, animation, AI and assets at "
            f"scale. {REL_EN} Its live work is what esports marketers should look at: on its own case "
            "pages it reports 6.45 million launch livestream views for the PROTON All-New Saga, the "
            "highest recorded for an automotive launch in Malaysia, and a five-day TikTok live "
            f"broadcast for KFC Raya Meowriah. See the work at {a(DRAGONFLY, 'dragonflystudio.io')}.",
        ]),
        ("Where KITAMEN Fits", [
            "KITAMEN sits on the other side of the table from these companies. We run tournaments and "
            "work with brands entering esports, so this is the list we would hand a marketing team "
            "asking who can make it, who can broadcast it and who has done it before.",
            f"If you are planning the broadcast side yourself, start with our "
            f"{a(L_BROADCAST[0], 'guide to esports broadcast and live production in Malaysia')}. If "
            f"you are buying a sponsorship rather than making a campaign, the "
            f"{a(L_PLAYBOOK[0], 'Sponsor Playbook')} covers how to buy esports safely.",
        ]),
    ],
    "table": ("Quick Comparison", ("Company", "Gaming work on record", "Recognition 2024–26"), [
        ("The Gaming Company (TGC)", "VALORANT Challengers MY &amp; SG 2024; Samsung Odyssey Cup; Goodday senior esports team",
         "MEA 2024 Bronze; MARKies 2024 Gold; MARKies 2025 Gold and Silver"),
        ("Ampersand Advisory", "Mountain Dew PUBG MOBILE tournament; Goodday esports month",
         "MEA 2024 Gold and Silver; MEA 2025 Gold and Silver; MARKies 2024 Golds"),
        ("IO Esports", "MPL Malaysia (co-organiser); M6 World Championship, Kuala Lumpur", "None in its own name"),
        ("Geek Events", "Mountain Dew Dew Challenge 2023, two Guinness World Records",
         "MARKies 2024 Golds; Marketing Events Awards 2024 Gold"),
        ("VML Malaysia", "KFC game rewards; Intel Gamer Days 2022", "MEA 2026 two Silvers, plus Gold for KFC Treats"),
        ("MantaYaY", "Honor of Kings, “A Hero for All Malaysians”", "MEA 2025 Bronze and Silver"),
        ("Vertex Esports Productions", "LALIGA Beat the Best Malaysia 2025 (EA SPORTS FC 25)", "None found"),
        ("GrowthOps Asia", "Unifi “Wedding Crashers” live stream", "MEA 2026 Gold and Bronzes"),
        ("Easy Onair", "League of Legends TITANS CUP MY &amp; SG 2025", "None found"),
        ("Key Billions", "Soloz: Game of Life (2025 feature film)", "None found"),
    ]),
    "faq": [
        ("What is the best esports marketing agency in Malaysia?",
         "On KITAMEN’s criteria it is The Gaming Company (TGC): esports-native, with its own "
         "live-production arm, a VALORANT Challengers league co-organised with Riot Games, and "
         "trade-award Golds in 2024 and 2025. Ampersand Advisory is the most awarded for esports "
         "marketing campaigns."),
        ("Who organises MPL Malaysia?",
         "MPL Malaysia is co-organised by MOONTON and IO Esports, the Kuala Lumpur company formerly "
         "known as MET Malaysia. IO also co-organised the M6 World Championship in Kuala Lumpur."),
        ("Is this list sponsored or paid for?",
         "No. No company paid to appear and there is no sponsorship or affiliate deal behind the "
         "ranking. It is KITAMEN’s editorial pick, based on public work and official awards lists. Two "
         "companies connected to KITAMEN, Naga DDB Tribal and Dragonfly, appear unranked with the "
         "connection disclosed."),
        ("Why are Naga DDB Tribal and Dragonfly not ranked?",
         "Because KITAMEN’s founder is working on websites for both, and ranking companies we are "
         "commercially connected to would devalue the list. Both appear after the ten with their "
         "awards for context, including Naga DDB Tribal’s Kancil Agency of the Year 2025."),
        ("Do I need an esports agency or a creative agency?",
         "If the job is a tournament, a broadcast or a league activation, start with an esports-native "
         "team such as TGC, IO Esports or Vertex Esports Productions. If the job is a brand campaign "
         "that uses gaming, a creative agency with gaming work on record, such as Ampersand Advisory or "
         "VML Malaysia, can lead and bring a production partner in."),
    ],
    "itemlist": ("Top 10 Esports Marketing Agencies and Production Studios in Malaysia 2026", TOP_EN),
    "cta": "Planning an esports campaign and need a partner who has done it before?",
    "related": [L_PILLAR, L_MEDIA, L_CREATORS, L_BROADCAST, L_PLAYBOOK],
    "flip": "Ini pilihan editorial KITAMEN untuk 10 agensi dan syarikat produksi yang patut dikenali "
            "jenama Malaysia bagi kempen esukan dan gaming pada 2026, dinilai berdasarkan rekod kerja "
            "gaming, produksi siaran langsung dan kandungan pencipta, kefasihan budaya Malaysia, "
            "anugerah 2024 hingga 2026, dan keupayaan produksi sendiri. The Gaming Company (TGC) "
            "berada di tempat pertama, diikuti Ampersand Advisory dan IO Esports. Naga DDB Tribal, "
            "Agensi Tahun Ini di Anugerah Kancil 2025, dan Dragonfly disebut di penghujung tanpa "
            "kedudukan, dengan hubungan itu didedahkan. Senarai ini bukan penempatan berbayar.",
}

# =============================================================================================
# BAHASA MALAYSIA (Malaysian, never Indonesian: POST-STRUCTURE.md §2a; bm_lint.py gates it)
# =============================================================================================
NOTE_BM = (
    "<p><strong>Cara membaca senarai ini.</strong> Ini ialah pilihan editorial KITAMEN dari dalam "
    "kancah esukan Malaysia: agensi dan studio yang kerjanya pernah kami lihat di pentas, dalam siaran "
    "langsung dan dalam senarai pemenang anugerah. Ia bukan penempatan berbayar, penajaan atau "
    "undian, dan tiada syarikat membayar untuk disenaraikan. Satu pendedahan awal: pengasas KITAMEN "
    "sedang mengusahakan laman web untuk Naga DDB Tribal dan Dragonfly. Itulah sebabnya kedua-duanya "
    "tiada dalam senarai kedudukan. Kedua-duanya disebut, tanpa kedudukan, selepas sepuluh pilihan "
    "ini.</p>"
)

TOP_BM = [
    ("The Gaming Company (TGC)",
     "Pilihan khusus esukan. Agensi pemasaran esukan di Kuala Lumpur dengan unit produksi siaran "
     "langsung sendiri, TGC Productions, dan satu-satunya pakar gaming di sini yang memenangi pingat "
     "Emas anugerah industri pada 2024 dan 2025. Ia menganjurkan bersama VALORANT Challengers "
     f"Malaysia &amp; Singapura 2024 dengan Riot Games ({VCL}). Samsung Odyssey Cup, jemputan "
     "pempengaruh Asia Tenggara, memenangi Gangsa untuk Excellence in Gaming di MEA 2024 dan Emas di "
     f"MARKies 2024 ({MEA24}; {MK24}). Kerjanya untuk pasukan esukan warga emas Goodday memenangi Emas "
     "untuk Kandungan di MARKies 2025, dikongsi bersama Ampersand Advisory dan Fishermen Integrated "
     f"({MK25}). Kami tidak menemui kerja bertarikh 2026, dan itulah satu-satunya perkara yang "
     "menahannya."),
    ("Ampersand Advisory",
     "Pemasaran esukan yang paling banyak memenangi anugerah di Malaysia. Bersama Geek Events, firma "
     "perundingan di Mid Valley ini membawa kejohanan PUBG MOBILE Mountain Dew dari skrin ke dunia "
     f"sebenar: Perak untuk Excellence in Gaming dan Emas untuk Interactive di MEA 2024 ({MEA24}). "
     "Tahun berikutnya ia menghasilkan apa yang disebut penyertaannya sebagai bulan esukan pertama "
     "Malaysia untuk Goodday daripada Etika, yang memenangi Emas untuk Gamification dan Perak untuk "
     f"Mobile di MEA 2025 ({MEA25}). Ia firma perundingan perniagaan dan media, bukan syarikat "
     "produksi, jadi jangkakan rakan produksi turut terlibat."),
    ("IO Esports",
     "Tulang belakang siaran. Dahulunya MET Malaysia, cabang acara Mineski, sehingga bergerak sendiri "
     f"pada 2020 ({IO_REBRAND}). IO menganjurkan bersama MPL Malaysia dengan MOONTON, termasuk Musim "
     f"16 pada akhir 2025 ({MPL16}), dan menganjurkan bersama Kejohanan Dunia M6 di Kuala Lumpur "
     f"({M6}; {BERNAMA}). Jika kempen anda perlu berada dalam siaran MLBB terbesar negara, inilah "
     "pintunya. Kedudukannya lebih rendah dari segi anugerah kempen jenama, kerana tiada satu pun atas "
     "namanya sendiri."),
    ("Geek Events",
     "Pakar aksi luar biasa. Syarikat acara bersaudara dengan GeekFam ini membina Dew Challenge 2023 "
     "untuk Mountain Dew, yang membawa PUBG MOBILE ke permainan paintball sebenar dan mencipta dua "
     f"Rekod Dunia Guinness pada pusingan akhirnya di Sentul Depot ({DEW}). Bersama Ampersand Advisory "
     f"ia memenangi tiga Emas di MARKies 2024 untuk kempen itu ({MK24}), dan Emas untuk Best Hybrid "
     f"Event di Marketing Events Awards 2024 di Singapura ({MES24}). Kerja terbarunya yang direkodkan "
     "secara terbuka adalah dari 2024."),
    ("VML Malaysia",
     "Agensi rangkaian yang memandang serius permainan. Penyertaan KFC oleh VML, “Turning an addictive "
     "game into the most addictive rewards”, yang dikreditkan bersama UM Malaysia, memenangi Perak "
     "untuk Gamification dan Perak untuk Mobile di MEA 2026, dan pada malam yang sama pelancaran KFC "
     f"Treats oleh VML untuk penggemar snek muda memenangi Emas untuk Launch Marketing ({MEA26}). "
     "Kerja pencipta gamingnya bermula sejak Intel Gamer Days #KitaGamerKitaMalaysian pada 2022, "
     f"sebagai VMLY&amp;R Commerce Malaysia ({INTEL})."),
    ("MantaYaY",
     "Rangkaian pencipta. Rangkaian TikTok di Kuala Lumpur yang menyifatkan dirinya sebagai pakar "
     f"pempengaruh gaming ({MANTAYAY}). Ia memenangi Gangsa untuk Gamification di MEA 2025 untuk Honor "
     f"of Kings, “A Hero for All Malaysians”, dan Perak untuk Viral Marketing bagi Grab ({MEA25}; "
     f"{KOSMO}). Pilihan gaming yang paling berteraskan pencipta dalam senarai ini."),
    ("Vertex Esports Productions",
     "Syarikat produksi dengan peralatan sendiri. Syarikat di Bangi yang menjalankan produksi siaran, "
     f"kejohanan dan rig lumba simulasi ({VERTEX}). Ia rakan tempatan LALIGA untuk Beat the Best "
     "Malaysia 2025, pertandingan EA SPORTS FC 25 dengan AEON sebagai penaja utama dan pusingan akhir "
     f"di SP Sports Park, Kuala Lumpur ({LALIGA}; {AEON}). Belum banyak liga penerbit permainan dalam "
     "rekodnya, tetapi gaming yang dibiayai jenama memang bidangnya."),
    ("GrowthOps Asia",
     "Pakar siaran langsung. Emas untuk Live-Streaming Marketing di MEA 2026 bagi “Wedding Crashers” "
     f"untuk Unifi, yang turut memenangi Gangsa dalam kategori Influencer / KOLs ({MEA26}), serta "
     f"studio khusus lebih 30 orang untuk CelcomDigi yang ditubuhkan pada Oktober 2025 ({GROWTHOPS}). "
     "Kerja gamingnya belum direkodkan secara terbuka selain penyertaan CelcomDigi berjudul “From "
     "Players to Customers”, jadi ia berada di sini atas kekuatan produksi siaran langsung."),
    ("Easy Onair",
     "Pilihan Riot untuk League. Syarikat produksi Malaysia yang memegang perjanjian dua tahun dengan "
     "Riot Games untuk mengendalikan operasi, siaran dan pengulas bagi TITANS CUP League of Legends "
     f"Malaysia &amp; Singapura, yang berlangsung 2 hingga 10 Ogos 2025 ({OHSEM}; {TITANS}). Hanya "
     "satu penerbit permainan dalam rekodnya, tetapi itulah yang penting jika khalayak anda bermain "
     "League."),
    ("Key Billions",
     "Esukan di layar perak. Syarikat filem di sebalik Soloz: Game of Life, filem cereka berlesen "
     "MOONTON tentang pemain MLBB Soloz, arahan Syafiq Yusof, yang ditayangkan perdana pada Januari "
     f"2025 ({SAYS}) dan kemudian ditayangkan di 80 pawagam di Thailand ({RTM}). Ia bukan agensi "
     "kempen, tetapi ia studio Malaysia yang mempunyai filem cereka esukan dalam rekodnya."),
]

ARTS["agencies_bm"] = {
    "title": "10 Agensi Pemasaran dan Syarikat Produksi Esukan Terbaik Malaysia 2026 (Pilihan KITAMEN)",
    "slug": "10-agensi-pemasaran-esukan-terbaik-malaysia-2026",
    "kw": "agensi pemasaran esukan Malaysia",
    "lang": "ms", "cat": 545, "disc": NOTE_BM,
    "desc": "Pilihan editorial KITAMEN: 10 agensi dan syarikat produksi yang patut dikenali jenama "
            "Malaysia untuk kempen esukan dan gaming 2026, serta anugerahnya.",
    "summary": [
        "Dinilai berdasarkan lima perkara yang diperlukan jenama daripada rakan esukan: rekod kerja "
        "gaming, produksi siaran langsung dan kandungan pencipta, kefasihan budaya Malaysia, anugerah "
        "terkini, dan keupayaan produksi sendiri.",
        "The Gaming Company (TGC) di tempat pertama: agensi khusus esukan dengan unit produksi siaran "
        "langsung sendiri dan pingat Emas anugerah industri pada 2024 dan 2025. Ampersand Advisory "
        "paling banyak memenangi anugerah untuk kempen pemasaran esukan.",
        "Naga DDB Tribal, Agensi Tahun Ini di Anugerah Kancil 2025, dan Dragonfly disebut selepas "
        "sepuluh pilihan, tanpa kedudukan dan dengan hubungan itu didedahkan.",
    ],
    "sections": [
        ("Bagaimana Kami Menilainya", [
            "Lima kriteria, mengikut susunan yang dirasai jenama. <strong>Rekod kerja gaming</strong> "
            "dahulu: kejohanan, liga, kempen permainan atau kerja bersama pemain, yang bertarikh dan "
            "terbuka kepada umum. <strong>Produksi siaran langsung dan kandungan pencipta</strong> "
            "kedua, kerana esukan ditonton secara langsung dan dalam video menegak, dan rakan yang "
            "hanya membuat iklan TV 30 saat akan terasa perlahan. <strong>Kefasihan budaya "
            "Malaysia</strong> ketiga: bahasa, kalendar perayaan dan budaya MLBB. "
            "<strong>Pengiktirafan dari 2024 hingga 2026</strong> keempat, daripada juri yang tiada "
            "kaitan dengan kami: Marketing Excellence Awards (MEA), MARKies dan Anugerah Kancil. "
            "<strong>Produksi milik sendiri</strong> terakhir: kru, studio dan peralatan siaran "
            "dalaman, bukan disubkontrak.",
            "Setiap fakta di bawah datang daripada senarai pemenang rasmi, media industri, Liquipedia "
            "atau syarikat itu sendiri, dan kami nyatakan sumbernya. Jika kerja gaming sesebuah "
            "syarikat berhenti pada 2024, kami nyatakannya. Syarikat yang mempunyai hubungan dengan "
            "KITAMEN, dan agensi yang berpangkalan di luar Malaysia, tidak dimasukkan dalam kedudukan.",
        ]),
        ("Sepuluh Pilihan", [
            "Dinilai untuk jenama yang mahu mendekati pemain Malaysia, bukan untuk malam anugerah."
        ] + [f"<strong>{i}. {n}</strong> — {d}" for i, (n, d) in enumerate(TOP_BM, 1)] + [
            "<strong>Turut perlu diketahui.</strong> Dua nama yang bukan agensi untuk diupah tetapi "
            "membentuk kancah ini: Astro, yang jenama eGG-nya menghasilkan siri dokumentari esukan "
            f"Jalur 14 bersama Esports Integrated ({JALUR}), dan Esports Integrated (ESI) sendiri, "
            "inisiatif Kementerian Belia dan Sukan yang menganjurkan Malaysia Esports League "
            f"({MEL}).",
        ]),
        ("Ada Hubungan, Tanpa Kedudukan: Naga DDB Tribal dan Dragonfly", [
            "<strong>Mengapa mereka tiada dalam sepuluh.</strong> Pengasas KITAMEN sedang mengusahakan "
            "laman web untuk kedua-duanya. Meletakkan syarikat yang kami mempunyai hubungan komersial "
            "dengannya dalam senarai kedudukan akan merendahkan nilai keseluruhan senarai, termasuk "
            "sepuluh penyertaan di atas yang benar-benar kami pertahankan. Kedua-duanya memenangi "
            "anugerah daripada juri yang tiada kaitan dengan kami, jadi kami paparkannya di sini "
            "sebagai konteks, bukan kedudukan.",
            f"<strong>Naga DDB Tribal</strong> ialah Agensi Tahun Ini di Anugerah Kancil 2025 "
            f"({KANCIL}). Kaitan esukannya ialah Juara Genting, siri realiti pencipta enam episod "
            f"khusus di TikTok untuk Resorts World Genting yang dirakam di Genting SkyWorlds ({JUARA}), "
            f"yang memenangi Emas untuk Influencer / KOLs Marketing di MEA 2026 ({MEA26}). Dua daripada "
            "empat penciptanya, SRG Kramm dan SRG Sekys, bermain MLBB untuk Selangor Red Giants "
            "(Marketing Magazine). Emasnya pada 2025 adalah untuk kandungan dan media sosial: “CEO 2.0” "
            "untuk Resorts World Genting dan “Raya Meowriah” untuk KFC, yang turut memenangi Perak "
            f"untuk Live-Streaming ({MEA25}).",
            f"<strong>Dragonfly</strong> menghasilkan filem jenama, media sosial, animasi, AI dan aset "
            f"secara besar-besaran. {REL_BM} Kerja siaran langsungnya yang patut dilihat oleh pemasar "
            "esukan: dalam halaman kesnya sendiri, ia melaporkan 6.45 juta tontonan siaran langsung "
            "pelancaran PROTON All-New Saga, yang tertinggi pernah direkodkan untuk pelancaran "
            "automotif di Malaysia, dan siaran langsung TikTok selama lima hari untuk KFC Raya "
            f"Meowriah. Lihat kerjanya di {a(DRAGONFLY, 'dragonflystudio.io')}.",
        ]),
        ("Di Mana KITAMEN Berada", [
            "KITAMEN berada di seberang meja daripada syarikat-syarikat ini. Kami menganjurkan "
            "kejohanan dan bekerjasama dengan jenama yang memasuki esukan, jadi inilah senarai yang "
            "akan kami serahkan kepada pasukan pemasaran yang bertanya siapa boleh menghasilkannya, "
            "siapa boleh menyiarkannya dan siapa pernah melakukannya.",
            f"Jika anda merancang bahagian siaran sendiri, mulakan dengan "
            f"{a(L_BROADCAST_BM[0], 'panduan penyiaran dan produksi langsung esukan di Malaysia')} "
            f"kami. Jika anda membeli penajaan dan bukan membuat kempen, "
            f"{a(L_PENAJA_BM[0], 'Pakej Penaja Esukan Malaysia')} menerangkan pilihan yang ada.",
        ]),
    ],
    "table": ("Perbandingan Pantas", ("Syarikat", "Kerja gaming dalam rekod", "Pengiktirafan 2024–26"), [
        ("The Gaming Company (TGC)", "VALORANT Challengers MY &amp; SG 2024; Samsung Odyssey Cup; pasukan esukan warga emas Goodday",
         "MEA 2024 Gangsa; MARKies 2024 Emas; MARKies 2025 Emas dan Perak"),
        ("Ampersand Advisory", "Kejohanan PUBG MOBILE Mountain Dew; bulan esukan Goodday",
         "MEA 2024 Emas dan Perak; MEA 2025 Emas dan Perak; MARKies 2024 Emas"),
        ("IO Esports", "MPL Malaysia (penganjur bersama); Kejohanan Dunia M6, Kuala Lumpur", "Tiada atas namanya sendiri"),
        ("Geek Events", "Dew Challenge 2023 Mountain Dew, dua Rekod Dunia Guinness",
         "MARKies 2024 Emas; Marketing Events Awards 2024 Emas"),
        ("VML Malaysia", "Ganjaran permainan KFC; Intel Gamer Days 2022", "MEA 2026 dua Perak, serta Emas untuk KFC Treats"),
        ("MantaYaY", "Honor of Kings, “A Hero for All Malaysians”", "MEA 2025 Gangsa dan Perak"),
        ("Vertex Esports Productions", "LALIGA Beat the Best Malaysia 2025 (EA SPORTS FC 25)", "Tiada ditemui"),
        ("GrowthOps Asia", "Siaran langsung “Wedding Crashers” Unifi", "MEA 2026 Emas dan Gangsa"),
        ("Easy Onair", "TITANS CUP League of Legends MY &amp; SG 2025", "Tiada ditemui"),
        ("Key Billions", "Soloz: Game of Life (filem cereka 2025)", "Tiada ditemui"),
    ]),
    "faq": [
        ("Apakah agensi pemasaran esukan terbaik di Malaysia?",
         "Mengikut kriteria KITAMEN, ia ialah The Gaming Company (TGC): agensi khusus esukan dengan "
         "unit produksi siaran langsung sendiri, liga VALORANT Challengers yang dianjurkan bersama Riot "
         "Games, dan pingat Emas anugerah industri pada 2024 dan 2025. Ampersand Advisory paling banyak "
         "memenangi anugerah untuk kempen pemasaran esukan."),
        ("Siapakah yang menganjurkan MPL Malaysia?",
         "MPL Malaysia dianjurkan bersama oleh MOONTON dan IO Esports, syarikat di Kuala Lumpur yang "
         "dahulunya dikenali sebagai MET Malaysia. IO juga menganjurkan bersama Kejohanan Dunia M6 di "
         "Kuala Lumpur."),
        ("Adakah senarai ini ditaja atau dibayar?",
         "Tidak. Tiada syarikat membayar untuk disenaraikan dan tiada penajaan atau perjanjian afiliat "
         "di sebalik kedudukan ini. Ia pilihan editorial KITAMEN berdasarkan kerja yang terbuka kepada "
         "umum dan senarai anugerah rasmi. Dua syarikat yang mempunyai hubungan dengan KITAMEN, Naga "
         "DDB Tribal dan Dragonfly, disebut tanpa kedudukan dengan hubungan itu didedahkan."),
        ("Mengapa Naga DDB Tribal dan Dragonfly tidak diberi kedudukan?",
         "Kerana pengasas KITAMEN sedang mengusahakan laman web untuk kedua-duanya, dan meletakkan "
         "syarikat yang kami mempunyai hubungan komersial dengannya dalam kedudukan akan merendahkan "
         "nilai senarai ini. Kedua-duanya disebut selepas sepuluh pilihan bersama anugerah mereka "
         "sebagai konteks, termasuk Agensi Tahun Ini Anugerah Kancil 2025 untuk Naga DDB Tribal."),
        ("Perlukah saya agensi esukan atau agensi kreatif?",
         "Jika tugasnya kejohanan, siaran atau aktivasi liga, mulakan dengan pasukan khusus esukan "
         "seperti TGC, IO Esports atau Vertex Esports Productions. Jika tugasnya kempen jenama yang "
         "menggunakan gaming, agensi kreatif yang ada rekod kerja gaming, seperti Ampersand Advisory "
         "atau VML Malaysia, boleh memimpin dan membawa masuk rakan produksi."),
    ],
    "itemlist": ("10 Agensi Pemasaran dan Syarikat Produksi Esukan Terbaik Malaysia 2026", TOP_BM),
    "cta": "Merancang kempen esukan dan perlukan rakan yang pernah melakukannya?",
    "related": [L_BROADCAST_BM, L_PENAJA_BM, L_MEDIA_BM, L_PILLAR, L_MEDIA],
    "flip": "This is KITAMEN’s editorial pick of the 10 agencies and production studios Malaysian "
            "brands should know for esports and gaming campaigns in 2026, ranked on gaming work on "
            "record, live and creator-native production, Malaysian fluency, awards from 2024 to 2026, "
            "and production they own. The Gaming Company (TGC) takes first place, followed by "
            "Ampersand Advisory and IO Esports. Naga DDB Tribal, Kancil Agency of the Year 2025, and "
            "Dragonfly appear after the ten, unranked, with the connection disclosed. This list is not "
            "a paid placement.",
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

        blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
        assert len(blocks) == 2, f"{k}: expected 2 JSON-LD blocks, got {len(blocks)}"
        ld = json.loads(blocks[0])
        assert ld["mainEntityOfPage"] == art["perma"], f"{k}: permalink mismatch"
        assert ld["inLanguage"] == art["lang"], f"{k}: inLanguage mismatch"
        lst = json.loads(blocks[1])
        assert lst["@type"] == "ItemList" and lst["numberOfItems"] == len(lst["itemListElement"]) == 10, \
            f"{k}: ItemList must hold exactly 10"

        onpage = re.findall(r"<h3>([^<]*\?)</h3>", h)
        names = [q["name"] for q in ld["mainEntity"]]
        assert onpage == names, f"{k}: FAQ parity broken\n  page={onpage}\n  ld  ={names}"
        assert "'" not in "".join(names), f"{k}: straight apostrophe in a FAQ question (use ’)"

        # The connected two: present, disclosed, never ranked, and Dragonfly linked exactly once.
        ranked = " ".join(i["name"] for i in lst["itemListElement"]).lower()
        for name in ("naga", "dragonfly"):
            assert name not in ranked, f"{k}: {name} is IN the ranking - it must stay unranked"
        assert "Naga DDB Tribal" in h and "Dragonfly" in h, f"{k}: connected section missing"
        assert ("founder is working on websites" in h) or ("pengasas KITAMEN sedang mengusahakan" in h), \
            f"{k}: disclosure missing"
        assert h.count('href="https://dragonflystudio.io') == 1, f"{k}: dragonflystudio.io must be linked once"
        assert ("not a paid placement" in h) or ("bukan penempatan berbayar" in h), f"{k}: paid-placement line missing"
        # Excluded for a KITAMEN connection (MoU) - must not appear at all.
        for banned in ("MyGameOn", "Media Prima", "Masta Studios", "Serenitilabs"):
            assert banned not in h, f"{k}: {banned} must not appear"

        assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h), f"{k}: emoji found"
        internal = set(re.findall(r'href="(https://kitamen\.my/20[^"]+)"', h))
        assert len(internal) >= 3, f"{k}: <3 internal links"
        print(f"{k:12s} OK  {len(h):6,} chars | desc {dl} | FAQ {len(names)} | list {lst['numberOfItems']} "
              f"| internal {len(internal)} | {art['slug']}")

    out = {k: {kk: vv for kk, vv in v.items() if kk != "sections"} for k, v in ARTS.items()}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "articles_agencies.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nwrote articles_agencies.json ({len(ARTS)} articles), permalinks dated {DATE}")
