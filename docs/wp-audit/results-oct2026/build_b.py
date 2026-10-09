#!/usr/bin/env python3
"""Sprint B: MSC 2026 results + EWC 2026 results (EN + BM) -> articles_b.json

Sources: docs/wp-audit/results-oct2026/research-msc2026.md and research-ewc2026.md. Wording rules those files'
"DO NOT REPEAT" / "conflicts" lists impose, baked in below:
  * MSC prize pool = "US$3 million" (sources split 3.0M / 3.025M).
  * Spirit = first team from OUTSIDE SOUTHEAST ASIA to win an official international MLBB major. Never "fourth
    region to lift MSC" (Thailand won in 2017).
  * Spirit LED 3-1 and survived a Yangon comeback. Never "came back from 3-1". Never quote game-7 length.
  * Never "won every match without dropping a game" (Spirit dropped a game to Guangzhou). Say "swept both
    playoff series before the final".
  * Vamos' five-man Paris line-up is single-source/conflicting -> not printed. Sub-podium prizes come from the
    published prize ladder, not payout reports -> said so.
  * EWC viewership: organiser (850M viewers / 440M hours) and Esports Charts (237M+ hours) are different scopes ->
    each attributed, never blended. Dota 2 winner = PARIVISION. Closing-ceremony venue and EF CEO name omitted.
  * Geekay in MSC (13th-16th) is a DIFFERENT, non-Malaysian roster from the Malaysian Honor of Kings Geekay.
"""
import json
import sys

from lib import BASE, OG, a, check_built, ext, render, url

ASIAN_EN, ASIAN_BM = 95168, 95169
HAUL_EN, HAUL_BM = 95170, 95171
WATCH_MSC_EN, WATCH_MSC_BM = 91576, 91662
FRANCHISE = 91578
SRG_S17, SRG_DYN = 91570, 93694
EWC_GUIDE, EWC_PARIS = 91577, 89564

EWC_PR = ext("https://esportsworldcup.com/en/press-releases/team-spirit-emerges-victorious-mlbb-msc-at-ewc26-finals", "EWC press release")
EWC_CH = ext("https://esportsworldcup.com/en/news/msc-at-ewc26-champions", "EWC")
EWC_MLBB = ext("https://esportsworldcup.com/en/competitions/2026/mlbb", "EWC standings")
MOON360 = ext("https://en.moonton.com/news/360.html", "Moonton")
MOON359 = ext("https://en.moonton.com/news/359.html", "Moonton")
GOSU_GROUP = ext("https://www.gosugamers.net/mobile-legends/news/78862-msc-2026-group-stage-sees-last-year-s-finalists-team-liquid-ph-and-selangor-red-giants-fall", "GosuGamers")
FRAGSTER = ext("https://www.fragster.com/team-spirit-win-mlbb-mid-season-cup-2026/", "Fragster")
NST_META = ext("https://www.nst.com.my/amp/sports/esports/2026/08/1503067/wrong-meta-sank-srg-new-mlbb-order-emerges", "NST")
RTM_VAMOS = ext("https://berita.rtm.gov.my/arena/senarai-berita-arena/senarai-artikel/msc-x-ewc-vamos-cemerlang-di-paris-tundukkan-spirit-2-0/", "RTM")
RTM_DELAY = ext("https://berita.rtm.gov.my/?p=666041", "RTM")
HOTSPAWN_V = ext("https://www.hotspawn.com/?p=190202", "Hotspawn")
MEDCOM = ext("https://www.medcom.id/teknologi/esports/Zke13gqk-mlbb-jadi-game-esports-paling-banyak-ditonton-di-ewc-2026-tembus-2-juta-penonton", "Medcom")
WIKI_MSC = ext("https://en.wikipedia.org/wiki/2026_MLBB_Mid_Season_Cup", "Wikipedia")

INVEN = ext("https://www.invenglobal.com/articles/25064/esports-world-cup-2026-concludes-successfully-in-paris", "Inven Global")
POCKET = ext("https://www.pocketgamer.biz/ewc-paris-2026-draws-2m-visits-as-agal-claims-club-championship/", "PocketGamer.biz")
GAMESBEAT = ext("https://gamesbeat.com/esports-world-cup-viewership-jumps-37-in-2026/", "GamesBeat")
INSIDER = ext("https://insider-gaming.com/esports-world-cup-2026-most-watched-tournaments/", "Insider Gaming")
EURONEWS = ext("https://www.euronews.com/2026/08/24/esports-world-cup-crowns-champions-in-paris-after-move-from-riyadh", "Euronews")
EWC_ANN = ext("https://esportsworldcup.com/en/press-releases/esports-world-cup-2026-to-be-hosted-in-paris", "EWC announcement")
EWC_GUIDE_SRC = ext("https://esportsworldcup.com/en/news/ewc26-attendee-guide", "EWC attendee guide")
EWC_HOK = ext("https://esportsworldcup.com/en/press-releases/kuaishou-gaming-defy-odds-to-win-kwc-at-ewc26", "EWC press release")
WIKI_EWC = ext("https://en.wikipedia.org/wiki/2026_Esports_World_Cup", "Wikipedia")
EWC_W7 = ext("https://esportsworldcup.com/en/news/ewc26-week-7-champions-recap", "EWC week 7 recap")
NST_REY = ext("https://www.nst.com.my/amp/sports/esports/2026/07/1491545/team-rey-young-coach-takes-blame-quarter-final-exit", "NST")

SLUG = {
    "msc_en": "msc-2026-results-team-spirit-srg-vamos",
    "msc_ms": "keputusan-msc-2026-team-spirit-srg-vamos",
    "ewc_en": "esports-world-cup-2026-results-champions-malaysia",
    "ewc_ms": "keputusan-esports-world-cup-2026-juara-malaysia",
    # Sprint A posts (already live) that Sprint B links to
    "haul_en": "malaysia-asian-games-2026-esports-medals",
    "haul_ms": "pingat-esukan-malaysia-sukan-asia-2026",
}
P = lambda s: BASE + s + "/"  # noqa: E731


def _tbl(head, rows):
    t = ["<table>", "<thead><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead>", "<tbody>"]
    t += ["<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows]
    t += ["</tbody>", "</table>"]
    return "".join(t)


MSC_STANDINGS = [
    ("1", "Team Spirit", "1,000,000"), ("2", "Yangon Galacticos", "500,000"), ("3", "ONIC", "250,000"),
    ("4", "Team Falcons PH", "150,000"), ("5-8", "Team Vitality, <strong>Team Vamos</strong>, Aurora, PRO Esports", "100,000 each"),
    ("9-12", "<strong>Selangor Red Giants</strong>, Guangzhou, Entity7, Team Falcons (MENA)", "65,000 each"),
    ("13-16", "Team Liquid PH, Geekay, IGNITE, True Rippers", "45,000 each"),
]

ARTS = {}

# =============================================================================================
# MSC RESULTS (EN)
# =============================================================================================
ARTS["msc_en"] = {
    "title": "MSC 2026 Results: Team Spirit Win in Paris as SRG and Vamos Fall Short",
    "slug": SLUG["msc_en"], "kw": "MSC 2026 results", "lang": "en", "cat": 2,
    "desc": "Team Spirit beat Yangon Galacticos 4-3 to win MSC 2026 in Paris, while SRG went out in the group stage and Team Vamos lost the quarter-final 0-3 to Spirit.",
    "summary": [
        "Team Spirit won MSC 2026 on 1 August in Paris, beating Yangon Galacticos 4-3 in the best-of-seven grand final "
        "for US$1 million. Spirit is the first team from outside Southeast Asia to win an official international MLBB major.",
        "Both Malaysian teams were out before the semi-finals. Selangor Red Giants went out in the group stage (9th to "
        "12th, US$65,000) and Team Vamos lost the quarter-final 0-3 to Spirit (5th to 8th, US$100,000).",
        "Defending champions Team Liquid PH also went out in the group stage, and the SRG v ONIC match set a "
        "group-stage viewership record of 2.01 million peak concurrent viewers.",
    ],
    "sections": [
        ("Deep Dive: How MSC 2026 Was Won", [
            f"Team Spirit beat Yangon Galacticos of Myanmar 4-3 in the grand final on <strong>1 August 2026</strong> in Paris, "
            f"taking US$1 million and 1,000 Club Championship points ({EWC_PR}). It is the first time a team from outside "
            f"Southeast Asia has won an official international MLBB major, per {MOON360}. EXP laner Mathaios &#8220;Kid "
            f"Bomba&#8221; Chatzilakos was named Finals MVP.",
            f"The final was close. Spirit led 3-1, Yangon won games five and six to level the series at 3-3, and Spirit took "
            f"game seven ({EWC_CH}, {FRAGSTER}). Spirit swept both of its playoff series before the final, 3-0 over Team Vamos "
            f"in the quarter-final and 3-0 over ONIC in the semi-final.",
            f"ONIC of Indonesia took third place with a 3-0 win over Team Falcons PH in the third-place match. The prize pool "
            f"was US$3 million.",
            f"<strong>The format.</strong> Sixteen teams played in Paris in two groups of eight, using GSL double-elimination "
            f"best-of-three series, from 22 to 26 July. The top four in each group advanced to single-elimination "
            f"best-of-five knockouts from 29 July to 1 August, with a best-of-seven final. Group winners picked their "
            f"quarter-final opponents ({MOON359}). MSC 2026 was the Mobile Legends event inside the Esports World Cup, and it "
            f"was the first MSC held in Europe after the tournament moved from Riyadh ({WIKI_MSC}).",
            "<strong>The playoffs.</strong> Quarter-finals: Yangon 3-0 PRO Esports, Team Falcons PH 3-1 Team Vitality, "
            "Spirit 3-0 Team Vamos, ONIC 3-2 Aurora. Semi-finals: Yangon 3-2 Team Falcons PH, Spirit 3-0 ONIC.",
        ]),
        ("Local Insight: What Happened to SRG and Vamos", [
            f"Only two Malaysian teams qualified, both from MPL Malaysia Season 17: champions Selangor Red Giants (SRG) and "
            f"runners-up Team Vamos. Our {a(WATCH_MSC_EN, 'watch guide')} and the {a(FRANCHISE, 'franchise-model explainer')} "
            f"cover how they got there.",
            f"<strong>SRG, 9th to 12th.</strong> In Group B, SRG lost 1-2 to PRO Esports on 23 July, beat Geekay 2-1 in the lower "
            f"bracket on 25 July, then lost 0-2 to ONIC on 26 July in the lower-bracket decider ({GOSU_GROUP}). Unii replaced "
            f"Sekys at jungle from game three against Geekay. It ended with a 3-5 game record and US$65,000, a long way from "
            f"2024, when SRG won MSC, and 2025, when they finished runners-up. NST analyst Laphel said SRG &#8220;read the meta "
            f"really wrong&#8230; They trained wrongly&#8221; ({NST_META}); that is one analyst&#8217;s opinion, not a "
            f"finding. The SRG v ONIC match set the group-stage viewership record (below).",
            f"<strong>Team Vamos, 5th to 8th.</strong> In Group A, Vamos beat Team Falcons (MENA) 2-0 on 22 July and then beat "
            f"Spirit 2-0 in the upper-bracket final on 24 July, advancing without dropping a series ({RTM_VAMOS}). Before the "
            f"group stage, coach Valdo said a flight delay of up to 12 hours left the team only one light training session "
            f"({RTM_DELAY}). In the quarter-final on 30 July they met Spirit again and lost 0-3. {HOTSPAWN_V} reports Vamos "
            f"chose Spirit as their opponent, which we could not confirm from a second source. They shared 5th to 8th and "
            f"US$100,000 with Vitality, Aurora and PRO Esports, and were the last Malaysian team left.",
            "We have not printed Vamos&#8217; five-player line-up for Paris, because the sources we found disagree on it. "
            "Prize figures for the sub-podium places come from the published prize ladder rather than reported payouts.",
        ]),
        ("Why It Matters", [
            f"<strong>The winner.</strong> Spirit&#8217;s title ends Southeast Asian dominance of MSC. The runner-up, Yangon "
            f"Galacticos, was Myanmar&#8217;s first international MLBB final in five years, and only the second for a Myanmar "
            f"team after Burmese Ghouls at M2 in 2021 ({EWC_PR}). Myanmar then won MLBB gold at the Asian Games on 1 October "
            f"(see {a(ASIAN_EN, 'our bronze recap')}, where Malaysia took bronze).",
            f"<strong>The audience.</strong> The group stage passed 2 million peak concurrent viewers for the first time, "
            f"2,010,159 during ONIC v SRG, per {MOON359} and {MEDCOM}, using Esports Charts data as of 26 July. For the whole "
            f"event, Moonton quotes Esports Charts at a peak of about 2.9 million and about 45 million hours watched, the most of any "
            f"tournament at EWC 2026 ({MOON360}); we could not read Esports Charts directly.",
            "<strong>The defending champions.</strong> Team Liquid PH, the 2025 champions, went out in the group stage with no "
            "game wins, finishing 13th to 16th.",
        ]),
        ("Final Standings", [
            _tbl(["Place", "Team", "Prize (US$)"], MSC_STANDINGS),
            f"Standings and prizes from the {EWC_MLBB}. Note that the Geekay in this table is a different, non-Malaysian roster "
            f"from the Malaysian Geekay Honor of Kings team at the same event.",
        ]),
        ("The Central Connection", [
            f"KITAMEN covered MSC 2026 from the Malaysian qualification onward. For the wider tournament, see our "
            f"<a href=\"{P(SLUG['ewc_en'])}\">Esports World Cup 2026 results</a>; for SRG&#8217;s history, the "
            f"{a(SRG_DYN, 'dynasty story')} and {a(SRG_S17, 'Season 17 title report')}.",
        ]),
    ],
    "faq": [
        ("Who won MSC 2026?",
         "Team Spirit won MSC 2026, beating Yangon Galacticos 4-3 in the grand final on 1 August 2026 in Paris. Spirit took "
         "US$1 million and is the first team from outside Southeast Asia to win an official international MLBB major."),
        ("How did Selangor Red Giants do at MSC 2026?",
         "SRG went out in the group stage and finished 9th to 12th for US$65,000. They lost 1-2 to PRO Esports and 0-2 to "
         "ONIC either side of a 2-1 win over Geekay."),
        ("How did Team Vamos do at MSC 2026?",
         "Team Vamos beat Spirit 2-0 in the group stage to advance directly, then lost the quarter-final 0-3 to Spirit. They "
         "finished 5th to 8th for US$100,000."),
        ("What was the MSC 2026 prize pool and format?",
         "The prize pool was US$3 million. Sixteen teams played double-elimination best-of-three groups, then single-elimination "
         "best-of-five knockouts, with a best-of-seven grand final."),
        ("Where was MSC 2026 held?",
         "In Paris, as the Mobile Legends event of the Esports World Cup 2026. It was the first MSC held in Europe, after the "
         "wider tournament moved from Riyadh."),
        ("How many people watched MSC 2026?",
         "Moonton, quoting Esports Charts, reports a peak of about 2.9 million concurrent viewers and about 45 million hours "
         "watched. The group-stage match between ONIC and SRG peaked at 2,010,159 viewers, a group-stage record."),
    ],
    "cta": "Planning a watch party, league or brand campaign around the next MSC?",
    "related": [(url(WATCH_MSC_EN), "How to Watch MSC 2026 from Malaysia"),
                (url(FRANCHISE), "MPL Malaysia Goes Franchise: How the New 2026 Model Actually Works"),
                (url(SRG_DYN), "Selangor Red Giants: The Dynasty Story and 2026 Roster"),
                (P(SLUG["ewc_en"]), "Esports World Cup 2026 Results: Every Champion and Malaysia’s Podium")],
    "flip": "Team Spirit won MSC 2026 in Paris, beating Yangon Galacticos 4-3 in the grand final on 1 August. It is the first "
            "win by a team from outside Southeast Asia. Both Malaysian teams were out before the semi-finals: Selangor Red "
            "Giants in the group stage and Team Vamos in the quarter-final.",
}

# =============================================================================================
# MSC RESULTS (BM)
# =============================================================================================
ARTS["msc_ms"] = {
    "title": "Keputusan MSC 2026: Team Spirit Juara di Paris, SRG dan Vamos Tersingkir Awal",
    "slug": SLUG["msc_ms"], "kw": "keputusan MSC 2026", "lang": "ms", "cat": 2,
    "desc": "Team Spirit juara MSC 2026 di Paris selepas menewaskan Yangon Galacticos 4-3. SRG tersingkir di peringkat kumpulan, Team Vamos tewas 0-3 di suku akhir.",
    "summary": [
        "Team Spirit memenangi MSC 2026 pada 1 Ogos di Paris, menewaskan Yangon Galacticos 4-3 dalam perlawanan akhir "
        "terbaik-daripada-tujuh untuk US$1 juta. Spirit ialah pasukan pertama dari luar Asia Tenggara yang menjuarai "
        "kejohanan utama MLBB antarabangsa rasmi.",
        "Kedua-dua pasukan Malaysia tersingkir sebelum separuh akhir. Selangor Red Giants tersingkir di peringkat kumpulan "
        "(tempat ke-9 hingga ke-12, US$65,000) dan Team Vamos tewas 0-3 kepada Spirit di suku akhir (tempat ke-5 hingga "
        "ke-8, US$100,000).",
        "Juara bertahan Team Liquid PH juga tersingkir di peringkat kumpulan, dan perlawanan SRG menentang ONIC mencipta "
        "rekod penonton peringkat kumpulan, 2.01 juta penonton serentak pada kemuncak.",
    ],
    "sections": [
        ("Huraian: Bagaimana MSC 2026 Dimenangi", [
            f"Team Spirit menewaskan Yangon Galacticos dari Myanmar 4-3 dalam perlawanan akhir pada <strong>1 Ogos 2026</strong> "
            f"di Paris, membawa pulang US$1 juta dan 1,000 mata Kejuaraan Kelab ({EWC_PR}). Ini kali pertama pasukan dari luar "
            f"Asia Tenggara menjuarai kejohanan utama MLBB antarabangsa rasmi, menurut {MOON360}. Pemain lorong EXP Mathaios "
            f"&#8220;Kid Bomba&#8221; Chatzilakos dinobatkan Pemain Terbaik Perlawanan Akhir.",
            f"Perlawanan akhir itu sengit. Spirit mendahului 3-1, Yangon memenangi permainan kelima dan keenam untuk menyamakan "
            f"3-3, dan Spirit merangkul permainan ketujuh ({EWC_CH}, {FRAGSTER}). Spirit menyapu bersih kedua-dua siri playoff "
            f"sebelum akhir, 3-0 ke atas Team Vamos di suku akhir dan 3-0 ke atas ONIC di separuh akhir.",
            "ONIC dari Indonesia menduduki tempat ketiga dengan kemenangan 3-0 ke atas Team Falcons PH dalam perlawanan tempat "
            "ketiga. Jumlah hadiah ialah US$3 juta.",
            f"<strong>Format.</strong> Enam belas pasukan bertanding di Paris dalam dua kumpulan berisi lapan pasukan, menggunakan "
            f"siri tersingkir-dua-kali GSL terbaik-daripada-tiga, dari 22 hingga 26 Julai. Empat teratas setiap kumpulan mara "
            f"ke pusingan kalah mati terbaik-daripada-lima dari 29 Julai hingga 1 Ogos, dengan perlawanan akhir "
            f"terbaik-daripada-tujuh. Pemenang kumpulan memilih lawan suku akhir mereka ({MOON359}). MSC 2026 ialah acara Mobile "
            f"Legends dalam Esports World Cup, dan MSC pertama di Eropah selepas kejohanan dipindahkan dari Riyadh ({WIKI_MSC}).",
            "<strong>Playoff.</strong> Suku akhir: Yangon 3-0 PRO Esports, Team Falcons PH 3-1 Team Vitality, Spirit 3-0 Team "
            "Vamos, ONIC 3-2 Aurora. Separuh akhir: Yangon 3-2 Team Falcons PH, Spirit 3-0 ONIC.",
        ]),
        ("Pandangan Tempatan: Apa Berlaku kepada SRG dan Vamos", [
            f"Hanya dua pasukan Malaysia layak, kedua-duanya dari MPL Malaysia Musim 17: juara Selangor Red Giants (SRG) dan "
            f"naib juara Team Vamos. {a(WATCH_MSC_BM, 'Panduan tontonan')} kami dan "
            f"{a(FRANCHISE, 'penerangan model francais')} menjelaskan bagaimana mereka sampai ke sini.",
            f"<strong>SRG, tempat ke-9 hingga ke-12.</strong> Dalam Kumpulan B, SRG tewas 1-2 kepada PRO Esports pada 23 Julai, "
            f"menewaskan Geekay 2-1 dalam bracket bawah pada 25 Julai, kemudian tewas 0-2 kepada ONIC pada 26 Julai dalam "
            f"penentuan bracket bawah ({GOSU_GROUP}). Unii menggantikan Sekys sebagai jungler mulai permainan ketiga menentang "
            f"Geekay. Mereka menamatkan kempen dengan rekod permainan 3-5 dan US$65,000, jauh daripada 2024 apabila SRG "
            f"menjuarai MSC, dan 2025 apabila mereka menjadi naib juara. Penganalisis NST, Laphel, berkata SRG &#8220;tersalah "
            f"baca meta&#8230; Mereka berlatih dengan cara yang salah&#8221; ({NST_META}); itu pendapat seorang penganalisis, "
            f"bukan dapatan. Perlawanan SRG menentang ONIC mencipta rekod penonton peringkat kumpulan (di bawah).",
            f"<strong>Team Vamos, tempat ke-5 hingga ke-8.</strong> Dalam Kumpulan A, Vamos menewaskan Team Falcons (MENA) 2-0 pada "
            f"22 Julai, kemudian menewaskan Spirit 2-0 dalam perlawanan akhir bracket atas pada 24 Julai, lalu mara tanpa "
            f"kehilangan sebarang siri ({RTM_VAMOS}). Sebelum peringkat kumpulan, jurulatih Valdo berkata kelewatan penerbangan "
            f"sehingga 12 jam hanya meninggalkan satu sesi latihan ringan ({RTM_DELAY}). Di suku akhir pada 30 Julai mereka "
            f"bertemu Spirit sekali lagi dan tewas 0-3. {HOTSPAWN_V} melaporkan Vamos memilih Spirit sebagai lawan, yang tidak "
            f"dapat kami sahkan daripada sumber kedua. Mereka berkongsi tempat ke-5 hingga ke-8 dan US$100,000 bersama Vitality, "
            f"Aurora dan PRO Esports, dan menjadi pasukan Malaysia terakhir yang tinggal.",
            "Kami tidak menyenaraikan lima pemain Vamos di Paris kerana sumber yang kami temui tidak sependapat. Angka hadiah "
            "bagi tempat di bawah podium diambil daripada senarai hadiah yang diterbitkan, bukan bayaran yang dilaporkan.",
        ]),
        ("Mengapa Ia Penting", [
            f"<strong>Pemenang.</strong> Kemenangan Spirit menamatkan penguasaan Asia Tenggara dalam MSC. Naib juara, Yangon "
            f"Galacticos, ialah finalis MLBB antarabangsa pertama Myanmar dalam lima tahun, dan hanya pasukan Myanmar kedua "
            f"selepas Burmese Ghouls di M2 pada 2021 ({EWC_PR}). Myanmar kemudian memenangi emas MLBB di Sukan Asia pada 1 "
            f"Oktober (lihat {a(ASIAN_BM, 'rumusan gangsa kami')}, apabila Malaysia meraih gangsa).",
            f"<strong>Penonton.</strong> Peringkat kumpulan melepasi 2 juta penonton serentak pada kemuncak buat kali pertama, "
            f"2,010,159 semasa ONIC menentang SRG, menurut {MOON359} dan {MEDCOM}, menggunakan data Esports Charts setakat 26 "
            f"Julai. Bagi keseluruhan acara, Moonton memetik Esports Charts dengan kemuncak kira-kira 2.9 juta dan kira-kira 45 "
            f"juta jam ditonton, tertinggi mana-mana kejohanan di EWC 2026 ({MOON360}); kami tidak dapat membaca Esports Charts "
            f"secara langsung.",
            "<strong>Juara bertahan.</strong> Team Liquid PH, juara 2025, tersingkir di peringkat kumpulan tanpa sebarang "
            "kemenangan permainan dan menduduki tempat ke-13 hingga ke-16.",
        ]),
        ("Kedudukan Akhir", [
            _tbl(["Tempat", "Pasukan", "Hadiah (US$)"], [(p, t, pr.replace("each", "setiap satu")) for p, t, pr in MSC_STANDINGS]),
            f"Kedudukan dan hadiah daripada {EWC_MLBB}. Perhatikan bahawa Geekay dalam jadual ini ialah barisan berbeza dan "
            f"bukan dari Malaysia, berlainan daripada pasukan Honor of Kings Geekay dari Malaysia pada acara yang sama.",
        ]),
        ("Kaitan KITAMEN", [
            f"KITAMEN mengikuti MSC 2026 sejak kelayakan Malaysia. Untuk kejohanan yang lebih luas, lihat "
            f"<a href=\"{P(SLUG['ewc_ms'])}\">keputusan Esports World Cup 2026</a>; untuk sejarah SRG, "
            f"{a(SRG_DYN, 'kisah dinasti')} dan {a(SRG_S17, 'laporan gelaran Musim 17')}.",
        ]),
    ],
    "faq": [
        ("Siapa juara MSC 2026?",
         "Team Spirit menjuarai MSC 2026 dengan menewaskan Yangon Galacticos 4-3 dalam perlawanan akhir pada 1 Ogos 2026 di "
         "Paris. Spirit membawa pulang US$1 juta dan ialah pasukan pertama dari luar Asia Tenggara yang menjuarai kejohanan "
         "utama MLBB antarabangsa rasmi."),
        ("Bagaimana prestasi Selangor Red Giants di MSC 2026?",
         "SRG tersingkir di peringkat kumpulan dan menduduki tempat ke-9 hingga ke-12 dengan US$65,000. Mereka tewas 1-2 kepada "
         "PRO Esports dan 0-2 kepada ONIC, dengan kemenangan 2-1 ke atas Geekay di antaranya."),
        ("Bagaimana prestasi Team Vamos di MSC 2026?",
         "Team Vamos menewaskan Spirit 2-0 di peringkat kumpulan untuk mara terus, kemudian tewas 0-3 kepada Spirit di suku "
         "akhir. Mereka menduduki tempat ke-5 hingga ke-8 dengan US$100,000."),
        ("Berapakah jumlah hadiah dan format MSC 2026?",
         "Jumlah hadiah ialah US$3 juta. Enam belas pasukan bermain kumpulan tersingkir-dua-kali terbaik-daripada-tiga, "
         "kemudian kalah mati terbaik-daripada-lima, dengan perlawanan akhir terbaik-daripada-tujuh."),
        ("Di manakah MSC 2026 diadakan?",
         "Di Paris, sebagai acara Mobile Legends dalam Esports World Cup 2026. Ia MSC pertama di Eropah, selepas kejohanan "
         "yang lebih luas dipindahkan dari Riyadh."),
        ("Berapa ramai yang menonton MSC 2026?",
         "Moonton, memetik Esports Charts, melaporkan kemuncak kira-kira 2.9 juta penonton serentak dan kira-kira 45 juta jam "
         "ditonton. Perlawanan peringkat kumpulan antara ONIC dan SRG mencecah 2,010,159 penonton, rekod peringkat kumpulan."),
    ],
    "cta": "Merancang tayangan bersama, liga atau kempen jenama sekitar MSC akan datang?",
    "related": [(url(WATCH_MSC_BM), "Cara Tonton MPL Malaysia dan MSC 2026 Secara Langsung"),
                (url(FRANCHISE), "MPL Malaysia Goes Franchise: How the New 2026 Model Actually Works"),
                (url(SRG_DYN), "Selangor Red Giants: The Dynasty Story and 2026 Roster"),
                (P(SLUG["ewc_ms"]), "Keputusan Esports World Cup 2026: Setiap Juara dan Podium Malaysia")],
    "flip": "Team Spirit won MSC 2026 in Paris, beating Yangon Galacticos 4-3 in the grand final on 1 August, the first win by a "
            "team from outside Southeast Asia. Both Malaysian teams were out before the semi-finals: Selangor Red Giants in the "
            "group stage and Team Vamos in the quarter-final.",
}

# =============================================================================================
# EWC RESULTS
# =============================================================================================
CHAMPS = [  # title, winner, runner-up
    ("Apex Legends", "UNLIMIT", "Team Vision"), ("Call of Duty: Black Ops 7", "OpTic Gaming", "Team Heretics"),
    ("Call of Duty: Warzone", "G2 Esports", "T1"), ("Chess", "Magnus Carlsen (Team Liquid)", "Denis Lazavik (AG.AL)"),
    ("Counter-Strike 2", "Team Spirit (3-1 over FUT)", "FUT Esports"), ("CrossFire", "BaiSha Gaming", "Team Liquid"),
    ("Dota 2", "PARIVISION (3-1 over BB Team)", "BB Team"), ("EA Sports FC 26", "RvPLegend", "levyfinn"),
    ("Fatal Fury", "DarkAngel (NAVI)", "mi2ha4 (Virtus.pro)"), ("Fortnite Reload", "BIG", "Momsy / SkyJump"),
    ("Free Fire", "LYON", "AG.AL"), ("Honor of Kings", "Kuaishou Gaming (4-3 over AG.AL)", "AG.AL"),
    ("League of Legends", "Dplus KIA (3-0 over Karmine Corp)", "Karmine Corp"),
    ("Mobile Legends: Bang Bang (MSC)", "Team Spirit (4-3 over Yangon Galacticos)", "Yangon Galacticos"),
    ("Mobile Legends: Bang Bang (Women&#8217;s)", "Team Vitality (4-2 over NAVI PH)", "NAVI PH"),
    ("Overwatch", "ZETA DIVISION", "Twisted Minds"), ("PUBG Battlegrounds", "Virtus.pro", "The Vicious"),
    ("PUBG Mobile", "S2G Esports", "Nongshim RedForce"), ("Rainbow Six Siege", "FaZe Clan (3-1 over FURIA)", "FURIA"),
    ("Rocket League", "Team Falcons", "Spacestation Gaming"), ("Street Fighter 6", "Craime (Falcons)", "Hibiki"),
    ("Teamfight Tactics", "Team Vision", "Aurora Gaming"), ("Tekken 8", "M. Zubair (AG.AL)", "LowHigh"),
    ("Trackmania", "Gwen (AG.AL)", "Epos"), ("Valorant", "100 Thieves (3-1 over NRG)", "NRG"),
]
CHAMPS_BM = {"Call of Duty: Black Ops 7": "Call of Duty: Black Ops 7", "Mobile Legends: Bang Bang (Women&#8217;s)": "Mobile Legends: Bang Bang (Wanita)"}
TOP5 = [("1", "AG.AL", "5,300", "7,000,000"), ("2", "Team Falcons", "4,600", "5,000,000"),
        ("3", "Team Vitality", "3,300", "4,000,000"), ("4", "Natus Vincere", "2,950", "3,000,000"),
        ("5", "Team Liquid", "2,700", "2,000,000")]

ARTS["ewc_en"] = {
    "title": "Esports World Cup 2026 Results: Every Champion and Malaysia’s Podium",
    "slug": SLUG["ewc_en"], "kw": "Esports World Cup 2026 results", "lang": "en", "cat": 12,
    "desc": "AG.AL won the Esports World Cup 2026 Club Championship in Paris. Every champion across 25 tournaments, plus Malaysia’s best result: an Honor of Kings bronze.",
    "summary": [
        "AG.AL won the Esports World Cup 2026 Club Championship in Paris with 5,300 points and US$7 million, ending Team "
        "Falcons’ run of titles. The tournament ran from 6 July to 23 August, with first matches on 2 July.",
        "Malaysia won no title. Its best result was Geekay Esports’ Malaysian Honor of Kings team taking bronze (US$280,000), "
        "ahead of fellow Malaysian side ROC Esports in fourth.",
        "In Mobile Legends, Team Spirit won MSC; Selangor Red Giants and Team Vamos were out before the semi-finals.",
    ],
    "sections": [
        ("Deep Dive: The Club Championship and the Numbers", [
            f"The Esports World Cup (EWC) 2026 moved from Riyadh to Paris, announced on 20 May as a response to &#8220;the current "
            f"regional situation&#8221; ({EWC_ANN}). It ran from <strong>6 July to 23 August 2026</strong>, with first matches on 2 "
            f"July, mainly at Paris Expo Porte de Versailles ({EWC_GUIDE_SRC}). Counter-Strike 2 moved its finals to the "
            f"20,000-seat Accor Arena because of ticket demand ({EURONEWS}). Riyadh hosts again in 2027.",
            f"<strong>The top five clubs</strong> by Club Championship points ({INVEN}): ",
            _tbl(["Rank", "Club", "Points", "Prize (US$)"], TOP5),
            "AG.AL&#8217;s title ended Team Falcons&#8217; run as champion. It was decided late, when AG.AL&#8217;s Gwen won "
            f"the Trackmania final ({EWC_W7}). The announced prize pool was a record US$75 million across 24 games and 25 "
            f"tournaments; we found no report of the total actually distributed.",
            f"<strong>Attendance and viewership: two sets of numbers.</strong> The organiser, the Esports Foundation, claims "
            f"175,000 tickets sold (up 94% on 2025), more than 2 million visits (visits, not unique people), and 850 million "
            f"viewers and 440 million hours watched ({INVEN}, {POCKET}). We could not find a primary release for the viewership "
            f"claim. Esports Charts, via {GAMESBEAT} and {INSIDER}, counts 237 million hours watched (up 29.5%), an average of "
            f"145,100 live viewers, and a peak slightly below the 2025 record. The two use different scopes, so do not compare "
            f"them directly. On Esports Charts&#8217; count, MSC (Mobile Legends) was the biggest event, at a peak of 2.89 million.",
        ]),
        ("All 25 Champions", [
            _tbl(["Title", "Champion", "Runner-up"], CHAMPS),
            f"Champions confirmed from EWC recaps and {WIKI_EWC}; runners-up from Wikipedia and the EWC recaps. The official EWC "
            f"release names PARIVISION as the Dota 2 champion.",
        ]),
        ("Local Insight: Malaysia at EWC 2026", [
            f"<strong>Honor of Kings: bronze.</strong> Geekay Esports, whose Honor of Kings roster the EWC release identifies as "
            f"Malaysian, beat Team Nemesis 4-1 in the quarter-final, lost 0-4 to eventual champions Kuaishou Gaming in the "
            f"semi-final, then beat fellow Malaysian side ROC Esports 3-0 for third place on 8 August, winning US$280,000 and 500 "
            f"club points ({EWC_HOK}). ROC Esports finished fourth; we found no reported prize. Aurora Gaming, reportedly on a "
            f"Malaysian roster, lost its quarter-final to AG.AL and finished 5th to 8th.",
            f"<strong>Mobile Legends, MSC.</strong> Selangor Red Giants went out in the group stage (9th to 12th) and Team Vamos lost "
            f"the quarter-final 0-3 to the champions, Spirit (5th to 8th). The full story is in our "
            f"<a href=\"{P(SLUG['msc_en'])}\">MSC 2026 results</a>. Note that the Geekay in MSC (13th to 16th) is a different "
            f"roster from the Malaysian Honor of Kings team.",
            f"<strong>Women&#8217;s Mobile Legends.</strong> Team Rey Young, on their EWC debut, won both group games 2-0 and lost "
            f"the quarter-final 0-2 to NAVI PH on 17 July. Coach Frost said: &#8220;Don&#8217;t blame the players. It&#8217;s on "
            f"me&#8221; ({NST_REY}).",
            "We found no Malaysian team in Free Fire, PUBG Mobile, Valorant, EA Sports FC, chess, Tekken, Street Fighter 6, "
            "Teamfight Tactics, Counter-Strike 2, Dota 2 or League of Legends. By that reading Malaysia took no gold or silver "
            "in any of the 25 tournaments. The prize figures below the podium come from published prize ladders, not payout reports.",
        ]),
        ("What It Means", [
            f"Malaysian colours did better in Japan a few weeks later: at the Asian Games, Malaysia won five esports medals including a "
            f"first esports gold (see <a href=\"{P(SLUG['haul_en'])}\">our medal breakdown</a>). For how the EWC was previewed, see our "
            f"{a(EWC_GUIDE, 'guide')} and {a(EWC_PARIS, 'Paris explainer')}.",
        ]),
    ],
    "faq": [
        ("Who won the Esports World Cup 2026 Club Championship?",
         "AG.AL won the Club Championship with 5,300 points and US$7 million, ahead of Team Falcons (4,600), Team Vitality "
         "(3,300), Natus Vincere (2,950) and Team Liquid (2,700)."),
        ("When and where was the Esports World Cup 2026?",
         "In Paris, from 6 July to 23 August 2026, with the first matches on 2 July. It was moved from Riyadh, and Riyadh hosts "
         "again in 2027."),
        ("Did Malaysia win anything at the Esports World Cup 2026?",
         "No title. The best Malaysian result was bronze in Honor of Kings, won by Geekay Esports’ Malaysian roster for "
         "US$280,000, with ROC Esports fourth. Selangor Red Giants and Team Vamos were out of MSC before the semi-finals."),
        ("Who won Mobile Legends at the Esports World Cup 2026?",
         "Team Spirit won the men’s MLBB event, MSC, beating Yangon Galacticos 4-3 on 1 August. Team Vitality won the "
         "women’s event, beating NAVI PH 4-2."),
        ("How big was the Esports World Cup 2026 prize pool?",
         "The announced prize pool was a record US$75 million across 24 games and 25 tournaments, including US$30 million for "
         "the Club Championship. The total actually distributed has not been reported."),
        ("How many people watched the Esports World Cup 2026?",
         "It depends on the source. The organiser claims 850 million viewers and 440 million hours watched. Esports Charts "
         "counts 237 million hours watched. They use different scopes."),
    ],
    "cta": "Building a watch party, tournament or brand activation around the next big esports event?",
    "related": [(P(SLUG["msc_en"]), "MSC 2026 Results: Team Spirit Win in Paris as SRG and Vamos Fall Short"),
                (url(EWC_GUIDE), "Esports World Cup 2026: Every Major Game, the Malaysian Teams and How to Watch"),
                (url(EWC_PARIS), "Esports World Cup 2026 Heads to Paris: What It Means for Malaysian Esports"),
                (P(SLUG["haul_en"]), "Malaysia’s Best Asian Games Esports Haul: 1 Gold, 2 Silver, 2 Bronze")],
    "flip": "AG.AL won the Esports World Cup 2026 Club Championship in Paris. Malaysia won no title; its best result was "
            "Geekay Esports’ Malaysian Honor of Kings team taking bronze. In MLBB, Team Spirit won MSC while Selangor Red "
            "Giants and Team Vamos were out before the semi-finals.",
}

ARTS["ewc_ms"] = {
    "title": "Keputusan Esports World Cup 2026: Setiap Juara dan Podium Malaysia",
    "slug": SLUG["ewc_ms"], "kw": "keputusan Esports World Cup 2026", "lang": "ms", "cat": 12,
    "desc": "AG.AL menjuarai Kejuaraan Kelab Esports World Cup 2026 di Paris. Setiap juara dalam 25 kejohanan, dan keputusan terbaik Malaysia: gangsa Honor of Kings Geekay.",
    "summary": [
        "AG.AL menjuarai Kejuaraan Kelab Esports World Cup 2026 di Paris dengan 5,300 mata dan US$7 juta, menamatkan "
        "penguasaan Team Falcons. Kejohanan berlangsung dari 6 Julai hingga 23 Ogos, dengan perlawanan pertama pada 2 Julai.",
        "Malaysia tidak memenangi sebarang gelaran. Keputusan terbaik ialah pasukan Honor of Kings Malaysia di bawah Geekay "
        "Esports meraih gangsa (US$280,000), mendahului pasukan Malaysia ROC Esports di tempat keempat.",
        "Dalam Mobile Legends, Team Spirit memenangi MSC; Selangor Red Giants dan Team Vamos tersingkir sebelum separuh akhir.",
    ],
    "sections": [
        ("Huraian: Kejuaraan Kelab dan Angkanya", [
            f"Esports World Cup (EWC) 2026 berpindah dari Riyadh ke Paris, diumumkan pada 20 Mei sebagai tindak balas kepada "
            f"&#8220;keadaan serantau semasa&#8221; ({EWC_ANN}). Ia berlangsung dari <strong>6 Julai hingga 23 Ogos 2026</strong>, dengan "
            f"perlawanan pertama pada 2 Julai, kebanyakannya di Paris Expo Porte de Versailles ({EWC_GUIDE_SRC}). Counter-Strike 2 "
            f"memindahkan perlawanan akhirnya ke Accor Arena berkapasiti 20,000 tempat duduk kerana permintaan tiket ({EURONEWS}). "
            f"Riyadh menjadi tuan rumah semula pada 2027.",
            f"<strong>Lima kelab teratas</strong> mengikut mata Kejuaraan Kelab ({INVEN}):",
            _tbl(["Kedudukan", "Kelab", "Mata", "Hadiah (US$)"], TOP5),
            f"Kejuaraan AG.AL menamatkan penguasaan Team Falcons. Ia ditentukan lewat apabila Gwen dari AG.AL memenangi perlawanan "
            f"akhir Trackmania ({EWC_W7}). Jumlah hadiah yang diumumkan ialah rekod US$75 juta merentas 24 permainan dan 25 "
            f"kejohanan; kami tidak menemui laporan jumlah sebenar yang diagihkan.",
            f"<strong>Kehadiran dan penontonan: dua set angka.</strong> Penganjur, Esports Foundation, menuntut 175,000 tiket terjual "
            f"(naik 94% berbanding 2025), lebih 2 juta lawatan (lawatan, bukan individu unik), serta 850 juta penonton dan 440 juta "
            f"jam ditonton ({INVEN}, {POCKET}). Kami tidak menemui siaran utama bagi tuntutan penontonan itu. Esports Charts, melalui "
            f"{GAMESBEAT} dan {INSIDER}, mengira 237 juta jam ditonton (naik 29.5%), purata 145,100 penonton langsung, dan kemuncak "
            f"sedikit di bawah rekod 2025. Kedua-duanya menggunakan skop berbeza, jadi jangan bandingkan terus. Menurut kiraan Esports "
            f"Charts, MSC (Mobile Legends) ialah acara terbesar, dengan kemuncak 2.89 juta.",
        ]),
        ("Kesemua 25 Juara", [
            _tbl(["Tajuk", "Juara", "Naib juara"], [(CHAMPS_BM.get(t, t), w, r) for t, w, r in CHAMPS]),
            f"Juara disahkan daripada rumusan EWC dan {WIKI_EWC}; naib juara daripada Wikipedia dan rumusan EWC. Siaran rasmi EWC "
            f"menamakan PARIVISION sebagai juara Dota 2.",
        ]),
        ("Pandangan Tempatan: Malaysia di EWC 2026", [
            f"<strong>Honor of Kings: gangsa.</strong> Geekay Esports, yang barisan Honor of Kings-nya dikenal pasti siaran EWC sebagai "
            f"dari Malaysia, menewaskan Team Nemesis 4-1 di suku akhir, tewas 0-4 kepada juara Kuaishou Gaming di separuh akhir, "
            f"kemudian menewaskan pasukan Malaysia ROC Esports 3-0 untuk tempat ketiga pada 8 Ogos, memenangi US$280,000 dan 500 mata "
            f"kelab ({EWC_HOK}). ROC Esports menduduki tempat keempat; kami tidak menemui hadiah yang dilaporkan. Aurora Gaming, "
            f"dilaporkan dengan barisan Malaysia, tewas di suku akhir kepada AG.AL dan menduduki tempat ke-5 hingga ke-8.",
            f"<strong>Mobile Legends, MSC.</strong> Selangor Red Giants tersingkir di peringkat kumpulan (tempat ke-9 hingga ke-12) dan "
            f"Team Vamos tewas 0-3 kepada juara Spirit di suku akhir (tempat ke-5 hingga ke-8). Kisah penuh ada dalam "
            f"<a href=\"{P(SLUG['msc_ms'])}\">keputusan MSC 2026</a> kami. Geekay dalam MSC (tempat ke-13 hingga ke-16) ialah barisan "
            f"berbeza daripada pasukan Honor of Kings dari Malaysia.",
            f"<strong>Mobile Legends wanita.</strong> Team Rey Young, dalam penampilan sulung di EWC, memenangi kedua-dua perlawanan "
            f"kumpulan 2-0 dan tewas 0-2 kepada NAVI PH di suku akhir pada 17 Julai. Jurulatih Frost berkata: &#8220;Jangan salahkan "
            f"pemain. Ini tanggungjawab saya&#8221; ({NST_REY}).",
            "Kami tidak menemui pasukan Malaysia dalam Free Fire, PUBG Mobile, Valorant, EA Sports FC, catur, Tekken, Street Fighter 6, "
            "Teamfight Tactics, Counter-Strike 2, Dota 2 atau League of Legends. Berdasarkan bacaan itu, Malaysia tidak meraih emas "
            "atau perak dalam mana-mana daripada 25 kejohanan. Angka hadiah di bawah podium diambil daripada senarai hadiah yang "
            "diterbitkan, bukan bayaran sebenar.",
        ]),
        ("Apa Maknanya", [
            f"Warna Malaysia lebih cemerlang di Jepun beberapa minggu kemudian: di Sukan Asia, Malaysia memenangi lima pingat esukan "
            f"termasuk emas esukan pertama (lihat <a href=\"{P(SLUG['haul_ms'])}\">rumusan pingat kami</a>). Untuk bagaimana EWC "
            f"dipratonton, lihat {a(EWC_GUIDE, 'panduan')} dan {a(EWC_PARIS, 'penerangan Paris')} kami.",
        ]),
    ],
    "faq": [
        ("Siapa menjuarai Kejuaraan Kelab Esports World Cup 2026?",
         "AG.AL menjuarai Kejuaraan Kelab dengan 5,300 mata dan US$7 juta, mendahului Team Falcons (4,600), Team Vitality (3,300), "
         "Natus Vincere (2,950) dan Team Liquid (2,700)."),
        ("Bilakah dan di manakah Esports World Cup 2026 diadakan?",
         "Di Paris, dari 6 Julai hingga 23 Ogos 2026, dengan perlawanan pertama pada 2 Julai. Ia dipindahkan dari Riyadh, dan "
         "Riyadh menjadi tuan rumah semula pada 2027."),
        ("Adakah Malaysia memenangi apa-apa di Esports World Cup 2026?",
         "Tiada gelaran. Keputusan terbaik Malaysia ialah gangsa dalam Honor of Kings, dimenangi barisan Malaysia di bawah Geekay "
         "Esports dengan US$280,000, dan ROC Esports di tempat keempat. Selangor Red Giants dan Team Vamos tersingkir dari MSC "
         "sebelum separuh akhir."),
        ("Siapa memenangi Mobile Legends di Esports World Cup 2026?",
         "Team Spirit memenangi acara MLBB lelaki, MSC, dengan menewaskan Yangon Galacticos 4-3 pada 1 Ogos. Team Vitality "
         "memenangi acara wanita dengan menewaskan NAVI PH 4-2."),
        ("Berapakah jumlah hadiah Esports World Cup 2026?",
         "Jumlah hadiah yang diumumkan ialah rekod US$75 juta merentas 24 permainan dan 25 kejohanan, termasuk US$30 juta untuk "
         "Kejuaraan Kelab. Jumlah sebenar yang diagihkan belum dilaporkan."),
        ("Berapa ramai yang menonton Esports World Cup 2026?",
         "Bergantung kepada sumber. Penganjur menuntut 850 juta penonton dan 440 juta jam ditonton. Esports Charts mengira 237 juta "
         "jam ditonton. Kedua-duanya menggunakan skop berbeza."),
    ],
    "cta": "Membina tayangan bersama, kejohanan atau aktivasi jenama sekitar acara esukan besar seterusnya?",
    "related": [(P(SLUG["msc_ms"]), "Keputusan MSC 2026: Team Spirit Juara di Paris, SRG dan Vamos Tersingkir Awal"),
                (url(EWC_GUIDE), "Esports World Cup 2026: Every Major Game, the Malaysian Teams and How to Watch"),
                (url(EWC_PARIS), "Esports World Cup 2026 Heads to Paris: What It Means for Malaysian Esports"),
                (P(SLUG["haul_ms"]), "Rekod Terbaik Pingat Esukan Malaysia di Sukan Asia: 1 Emas, 2 Perak, 2 Gangsa")],
    "flip": "AG.AL won the Esports World Cup 2026 Club Championship in Paris. Malaysia won no title; its best result was "
            "Geekay Esports’ Malaysian Honor of Kings team taking bronze. In MLBB, Team Spirit won MSC while Selangor Red "
            "Giants and Team Vamos were out before the semi-finals.",
}


def main():
    problems = []
    for k, art in ARTS.items():
        art["og"] = OG.format(art["slug"])
        art["perma"] = P(art["slug"])
        art["html"] = render(art)
        problems += check_built(k, art)
    json.dump(ARTS, open("articles_b.json", "w"), ensure_ascii=False, indent=1)
    for k, art in ARTS.items():
        print(f"{k:8s} desc={len(art['desc'])} faq={len(art['faq'])} html={len(art['html'])}B")
    if problems:
        print("\nBUILD GATES FAILED:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("\nbuild gates clean -> articles_b.json")


if __name__ == "__main__":
    main()
