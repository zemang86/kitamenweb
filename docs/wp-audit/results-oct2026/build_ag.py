#!/usr/bin/env python3
"""Sprint A: Asian Games 2026 recap batch -> articles_ag.json

  bronze_en/ms   NEW   Malaysia wins MLBB bronze: the run, the squad change, what it means
  haul_en/ms     NEW   Malaysia's esports haul at the Games: 1 gold, 2 silver, 2 bronze
  squad_en/ms    REWRITE of live #93615/#93616 (kept in place: slug, permalink, OG, featured media)

Every claim traces to docs/wp-audit/results-oct2026/research-asiangames2026.md. Wording rules that file's
"contradicts the narrative" and error lists impose, baked in below:
  * Vietnam: Malaysia took the last SEA slot on POINTS (10 v 9) but Vietnam WON the head-to-head 2-1.
    Never "edged Vietnam on head-to-head" / "on game difference".
  * 11 teams played (Iran did not), not 12.
  * Never NST's "third overall" for the esports medal table: that was a 1 Oct mid-event snapshot.
  * Roles for the Games squad are Liquipedia-only -> "listed as".
  * Xorn's account is NST, single-source, and NST quotes no MESF statement. Attribute, don't adopt.
  * Bernama's "Philippines lost in the other semi-final" is wrong (they lost the QF 1-2 to Indonesia).
"""
import json
import re
import sys

from lib import BASE, OG, a, check_built, ext, render, url

LIQ = ext("https://liquipedia.net/mobilelegends/Asian_Games/2026", "Liquipedia")
RES_G = ext("https://results.asiangames2026.org/ag2026/reports/ELSOMLB---------------------------.C76_1_0.pdf",
            "official group results")
RES_B = ext("https://results.asiangames2026.org/ag2026/reports/ELSOMLB---------------------------.C75_2_0.pdf",
            "official bracket")
BERNAMA_SF = ext("https://bernama.com/en/sports/news.php?id=2613899", "Bernama")
BERNAMA_SQ = ext("https://bernama.com/en/news.php?id=2616164", "Bernama")
BERNAMA_QL = ext("https://bernama.com/en/news.php?id=2571578", "Bernama")
NST_XORN = ext("https://www.nst.com.my/amp/sports/esports/2026/09/1526259/"
               "mlbb-superstar-xorn-dropped-malaysias-asian-games-squad", "NST")
NST_MESF = ext("https://www.nst.com.my/amp/sports/esports/2026/10/1545192/"
               "malaysian-esports-asiad-success-triggers-call-more-firepower", "NST")
MOONTON_RES = ext("https://en.moonton.com/news/378.html", "Moonton")
WIKI_ES = ext("https://en.wikipedia.org/wiki/Esports_at_the_2026_Asian_Games", "Wikipedia")
WIKI_MY = ext("https://en.wikipedia.org/wiki/Malaysia_at_the_2026_Asian_Games", "Wikipedia")
WIKI_22 = ext("https://en.wikipedia.org/wiki/Malaysia_at_the_2022_Asian_Games", "Wikipedia")
SIXTH = ext("https://www.sixthtone.com/news/1019093", "Sixth Tone")
INVEN = ext("https://www.invenglobal.com/articles/26768/"
            "south-korea-finishes-asian-games-esports-with-2-gold-1-silver-2-bronze", "Inven")
BERNAMA_MESF = ext("https://bernama.com/en/news.php?id=2614527", "Bernama")
BERNAMA_TARGET = ext("https://bernama.com/en/news.php?id=2596533", "Bernama")
STAR_OCA = ext("https://www.thestar.com.my/news/world/2026/09/29/oca-says-e-sports-will-continue-to-be-a-medal-sport-at-asian-games", "The Star")
STAR_PM = ext("https://www.thestar.com.my/news/nation/2026/10/04/pm-anwar-congratulates-malaysian-contingent-on-nine-gold-haul-at-asian-games", "The Star")

PILLAR_EN, PILLAR_BM = 93613, 93614
SQUAD_EN, SQUAD_BM = 93615, 93616
SCHED_EN, SCHED_BM = 93617, 93618
ODDS_EN, ODDS_BM = 93619, 93620

SLUG = {
    "bronze_en": "malaysia-mlbb-bronze-asian-games-2026",
    "bronze_ms": "malaysia-gangsa-mlbb-sukan-asia-2026",
    "haul_en": "malaysia-asian-games-2026-esports-medals",
    "haul_ms": "pingat-esukan-malaysia-sukan-asia-2026",
}
P = lambda s: BASE + s + "/"  # noqa: E731  (permalink of a NEW post, dated today)

ARTS = {}

# ---------------------------------------------------------------------------------------------
# 1. BRONZE RECAP  (EN)
# ---------------------------------------------------------------------------------------------
ARTS["bronze_en"] = {
    "title": "Malaysia Wins MLBB Bronze at the Asian Games 2026: How the Run Ended",
    "slug": SLUG["bronze_en"], "kw": "Malaysia MLBB Asian Games bronze", "lang": "en", "cat": 2,
    "desc": "Malaysia took bronze in MLBB at the Asian Games 2026, topping Group B and beating Jordan before a 0-2 semi-final loss to eventual champions Myanmar.",
    "summary": [
        "Malaysia won bronze in Mobile Legends: Bang Bang at the Aichi-Nagoya 2026 Asian Games, sharing the "
        "medal with Mongolia. The event had no bronze-medal match, so both beaten semi-finalists took bronze.",
        "The run: top of Group B (2-0 over Indonesia, 2-1 over Saudi Arabia), a 2-0 quarter-final win over Jordan, "
        "then a 0-2 semi-final loss to Myanmar, who beat Indonesia 4-0 for gold on 1 October.",
        "The squad that medalled was not the one that qualified in June: only one of the six qualifier players "
        "travelled to Japan, and the head coach changed. The reasons are only partly on record.",
    ],
    "sections": [
        ("Deep Dive: The Run, Match by Match", [
            f"MLBB made its debut as an Asian Games medal event at the Aichi Sky Expo in Tokoname, with the group "
            f"stage on <strong>29 September</strong>, the quarter-finals and semi-finals on <strong>30 September</strong> "
            f"and the final on <strong>1 October</strong>, per the {RES_B}. Iran, one of the 12 nations that had "
            f"qualified, did not play, leaving eleven teams in four groups (three groups of three and one of two). "
            f"The top two in each group went through to an eight-team knockout of best-of-three series, with a "
            f"best-of-seven final.",
            f"Malaysia sat in Group B with Indonesia and Saudi Arabia and won both matches. It beat Indonesia 2-0, "
            f"then beat Saudi Arabia 2-1 after losing game one, finishing top of the group on a 4-1 game record "
            f"({RES_G}). Beating Indonesia was the second time in 2026 Malaysia had done it: it also won 2-1 at the "
            f"June qualifier in Singapore ({LIQ}).",
            f"The knockouts were decided on 30 September. Malaysia beat Jordan 2-0 in the quarter-final, then met "
            f"Myanmar in the semi-final and lost 0-2. Myanmar went on to beat Indonesia 4-0 in the final for gold "
            f"({MOONTON_RES}). There was no bronze-medal match: the official bracket shows both beaten semi-finalists, "
            f"Malaysia and Mongolia, awarded bronze.",
            f"After the semi-final, Sekys told {BERNAMA_SF} that Malaysia led in game two and had the chance to force a "
            f"decider: &#8220;Perhaps, we were too overexcited because we took the lead. We could not keep each other "
            f"calm and maintain our composure midway through the game.&#8221; He also said that once the Philippines, "
            f"the qualifier winners, went out in the quarter-final, the team felt confident of gold.",
        ]),
        ("Local Insight: A Different Squad From the One That Qualified", [
            f"Malaysia reached Japan by the narrowest route. It finished fifth of eight at the Singapore qualifier on "
            f"a 3-4 record and took the last Southeast Asian slot one point ahead of Vietnam (10 points to 9), "
            f"although Vietnam had beaten Malaysia 2-1 in their meeting on the final day ({LIQ}).",
            f"Five weeks later the team changed. {NST_XORN} reported on 5 September, after a squad list circulated on "
            f"social media, that Xorn had been dropped. Of the six players who played the qualifier, only Sizkaa "
            f"travelled to Aichi-Nagoya, and the head coach moved from SaintDeLucaz to Poon Kok Sing, known as "
            f"OzoraVeki ({BERNAMA_SQ}). See the full list in our {a(SQUAD_EN, 'squad guide')}.",
            f"Xorn told NST he was informed through a WhatsApp group message and said the selectors wanted stronger "
            f"medal prospects, adding that the qualifier showing was &#8220;not convincing&#8221;. NST quotes no "
            f"statement from the {a(89654, 'Malaysia Esports Federation (MESF)')} on the decision, we found no official "
            f"announcement of the final squad, and we found no published reason for the coaching change. "
            f"The result is the only evidence available on whether the overhaul worked: the new squad won its group, "
            f"which the qualifier squad had not come close to doing.",
        ]),
        ("What the Bronze Means", [
            f"Our June analysis, {a(ODDS_EN, 'Can Malaysia Win an MLBB Medal?')}, called Malaysia an underdog whose "
            f"realistic aim was the playoff and a medal &#8220;a stretch but not a fantasy&#8221;. The team beat that "
            f"read. It also expected the Philippines to be the favourites; they lost their quarter-final 1-2 to Indonesia.",
            f"MESF president Naim Al Amin Saharudin told {NST_MESF} on 1 October that MESF will apply to move MLBB from "
            f"the part-time to the full-time Podium Programme, so players have &#8220;more time and space to train "
            f"together and build team synergy&#8221;. That is one official's stated intention, not an approved decision.",
            f"The bronze was one of five esports medals for Malaysia at the Games. For the full count, event by event, "
            f"see <a href=\"{P(SLUG['haul_en'])}\">our esports medal breakdown</a>.",
        ]),
        ("The Central Connection", [
            f"KITAMEN followed this campaign from the Singapore qualifier onward. The earlier pieces are kept online as "
            f"published: the {a(PILLAR_EN, 'road to a medal')}, the {a(SCHED_EN, 'schedule and format guide')} and the "
            f"{a(ODDS_EN, 'pre-event odds read')}, each now carrying a result note at the top.",
        ]),
    ],
    "table": ("Malaysia’s MLBB results at the Asian Games 2026", ["Date and stage", "Result", "Source"], [
        ("29 Sep, Group B", "Malaysia 2-0 Indonesia", RES_G),
        ("29 Sep, Group B", "Malaysia 2-1 Saudi Arabia (Saudi Arabia won game one)", RES_G),
        ("30 Sep, quarter-final", "Malaysia 2-0 Jordan", RES_B),
        ("30 Sep, semi-final", "Myanmar 2-0 Malaysia", RES_B),
        ("1 Oct, final", "Myanmar 4-0 Indonesia; Malaysia and Mongolia share bronze", RES_B),
    ]),
    "faq": [
        ("Did Malaysia win a medal in MLBB at the Asian Games 2026?",
         "Yes. Malaysia won bronze in Mobile Legends: Bang Bang at the Aichi-Nagoya 2026 Asian Games, sharing it with "
         "Mongolia. Malaysia topped Group B, beat Jordan 2-0 in the quarter-final and lost the semi-final 0-2 to Myanmar."),
        ("Who won MLBB gold at the Asian Games 2026?",
         "Myanmar won gold, beating Indonesia 4-0 in the final on 1 October 2026. Indonesia took silver. Malaysia and "
         "Mongolia, the beaten semi-finalists, shared bronze."),
        ("Why did Malaysia get bronze without playing a bronze-medal match?",
         "The MLBB event had no bronze-medal match. According to the official bracket, both beaten semi-finalists "
         "received bronze, which is why Malaysia and Mongolia share the medal."),
        ("Who played for Malaysia in MLBB at the Asian Games 2026?",
         "The squad was Sizkaa, Sekys, Stormie, CikuGais, YumS and Unii, coached by Poon Kok Sing (OzoraVeki), "
         "according to Bernama and Liquipedia. Only Sizkaa was also in the squad that played the June qualifier."),
        ("How did Malaysia qualify for the MLBB event?",
         "Malaysia finished fifth of eight at the Southeast Asian qualifier in Singapore on a 3-4 record and took the "
         "last slot one point ahead of Vietnam, although Vietnam beat Malaysia 2-1 in their meeting on the final day."),
        ("Is this Malaysia’s first esports medal at the Asian Games?",
         "No. Malaysia won a silver in Arena of Valor and a bronze in Dota 2 at the Hangzhou 2022 Asian Games, which "
         "was held in 2023. Mobile Legends was a medal event for the "
         "first time in 2026, so the bronze is Malaysia’s first MLBB medal at the Games."),
    ],
    "cta": "Planning a watch party, a school esports programme or a national-team campaign of your own?",
    "related": [(url(PILLAR_EN), "Malaysia at the Asian Games 2026: The Road to a Historic MLBB Medal"),
                (url(SQUAD_EN), "Meet Malaysia’s MLBB National Team for the Asian Games 2026"),
                (url(ODDS_EN), "Can Malaysia Win an MLBB Medal at the Asian Games 2026?"),
                (P(SLUG["haul_en"]), "Malaysia’s Best Asian Games Esports Haul: 1 Gold, 2 Silver, 2 Bronze")],
    "flip": "Malaysia won bronze in MLBB at the Asian Games 2026, shared with Mongolia because the event had no "
            "bronze-medal match. Malaysia topped Group B, beat Jordan 2-0 and lost the semi-final 0-2 to champions "
            "Myanmar. The squad that medalled differed from the one that qualified in June: only Sizkaa carried over, "
            "and the head coach changed.",
}

# ---------------------------------------------------------------------------------------------
# 1b. BRONZE RECAP (BM)
# ---------------------------------------------------------------------------------------------
ARTS["bronze_ms"] = {
    "title": "Malaysia Raih Gangsa MLBB di Sukan Asia 2026: Begini Kempen Berakhir",
    "slug": SLUG["bronze_ms"], "kw": "gangsa MLBB Sukan Asia", "lang": "ms", "cat": 2,
    "desc": "Malaysia meraih gangsa MLBB di Sukan Asia 2026 selepas mendahului Kumpulan B dan menewaskan Jordan, sebelum tewas 0-2 kepada juara Myanmar di separuh akhir.",
    "summary": [
        "Malaysia memenangi pingat gangsa dalam Mobile Legends: Bang Bang di Sukan Asia Aichi-Nagoya 2026 dan "
        "berkongsinya dengan Mongolia. Acara itu tiada perlawanan perebutan tempat ketiga, jadi kedua-dua pasukan "
        "yang tewas di separuh akhir menerima gangsa.",
        "Perjalanannya: mendahului Kumpulan B (2-0 ke atas Indonesia, 2-1 ke atas Arab Saudi), menewaskan Jordan 2-0 "
        "di suku akhir, kemudian tewas 0-2 kepada Myanmar di separuh akhir. Myanmar menewaskan Indonesia 4-0 untuk "
        "emas pada 1 Oktober.",
        "Skuad yang meraih pingat bukan skuad yang layak pada Jun: hanya seorang daripada enam pemain kelayakan "
        "mengikuti pasukan ke Jepun, dan jurulatih utama bertukar. Sebabnya hanya sebahagian yang direkodkan.",
    ],
    "sections": [
        ("Huraian: Kempen Perlawanan demi Perlawanan", [
            f"MLBB buat julung kali menjadi acara pingat Sukan Asia di Aichi Sky Expo, Tokoname. Peringkat kumpulan "
            f"berlangsung pada <strong>29 September</strong>, suku akhir dan separuh akhir pada <strong>30 September</strong> "
            f"dan perlawanan akhir pada <strong>1 Oktober</strong>, menurut {RES_B}. Iran, salah satu daripada 12 negara "
            f"yang layak, tidak bertanding, justeru sebelas pasukan bertanding dalam empat kumpulan (tiga kumpulan "
            f"berisi tiga pasukan dan satu berisi dua). Dua teratas setiap kumpulan mara ke pusingan kalah mati lapan "
            f"pasukan dalam siri terbaik-daripada-tiga, dengan perlawanan akhir terbaik-daripada-tujuh.",
            f"Malaysia berada dalam Kumpulan B bersama Indonesia dan Arab Saudi, dan menang kedua-dua perlawanan. "
            f"Malaysia menewaskan Indonesia 2-0, kemudian Arab Saudi 2-1 selepas kalah permainan pertama, lalu "
            f"menduduki tempat teratas kumpulan dengan rekod permainan 4-1 ({RES_G}). Ini kali kedua pada 2026 "
            f"Malaysia mengalahkan Indonesia: ia turut menang 2-1 pada kelayakan di Singapura pada Jun ({LIQ}).",
            f"Pusingan kalah mati diputuskan pada 30 September. Malaysia menewaskan Jordan 2-0 di suku akhir, kemudian "
            f"bertemu Myanmar di separuh akhir dan tewas 0-2. Myanmar seterusnya menewaskan Indonesia 4-0 di "
            f"perlawanan akhir untuk emas ({MOONTON_RES}). Tiada perlawanan perebutan tempat ketiga: bracket rasmi "
            f"menunjukkan kedua-dua pasukan yang tewas di separuh akhir, Malaysia dan Mongolia, dianugerahkan gangsa.",
            f"Selepas separuh akhir, Sekys memberitahu {BERNAMA_SF} bahawa Malaysia mendahului dalam permainan kedua "
            f"dan berpeluang memaksa permainan penentu: &#8220;Mungkin kami terlalu teruja kerana mendahului. Kami "
            f"tidak dapat menenangkan satu sama lain dan mengekalkan ketenangan pada pertengahan permainan.&#8221; "
            f"Beliau turut berkata, sebaik Filipina, pemenang kelayakan, tersingkir di suku akhir, pasukan yakin "
            f"mampu meraih emas.",
        ]),
        ("Pandangan Tempatan: Skuad yang Berbeza daripada Skuad Kelayakan", [
            f"Malaysia sampai ke Jepun melalui laluan yang paling tipis. Pasukan menamatkan kedudukan kelima daripada "
            f"lapan di kelayakan Singapura dengan rekod 3-4 dan merebut slot Asia Tenggara terakhir dengan mendahului "
            f"Vietnam satu mata (10 berbanding 9), walaupun Vietnam menewaskan Malaysia 2-1 dalam pertemuan mereka "
            f"pada hari terakhir ({LIQ}).",
            f"Lima minggu kemudian pasukan berubah. {NST_XORN} melaporkan pada 5 September, selepas senarai skuad "
            f"tersebar di media sosial, bahawa Xorn digugurkan. Daripada enam pemain yang beraksi pada kelayakan, "
            f"hanya Sizkaa mengikuti pasukan ke Aichi-Nagoya, dan jurulatih utama bertukar daripada SaintDeLucaz "
            f"kepada Poon Kok Sing yang dikenali sebagai OzoraVeki ({BERNAMA_SQ}). Senarai penuh ada dalam "
            f"{a(SQUAD_BM, 'panduan skuad')} kami.",
            f"Xorn memberitahu NST bahawa beliau dimaklumkan melalui mesej kumpulan WhatsApp dan berkata pemilih "
            f"mahukan prospek pingat yang lebih kukuh, sambil mengakui persembahan pada kelayakan &#8220;tidak "
            f"meyakinkan&#8221;. NST tidak memetik sebarang kenyataan Malaysia Esports Federation (MESF) mengenai "
            f"keputusan itu, kami tidak menemui pengumuman rasmi skuad akhir, dan kami tidak menemui sebab yang "
            f"diterbitkan bagi pertukaran jurulatih. Keputusan di Jepun ialah satu-satunya bukti sama ada rombakan itu "
            f"berkesan: skuad baharu memenangi kumpulannya, sesuatu yang tidak hampir dicapai skuad kelayakan.",
        ]),
        ("Apa Erti Gangsa Ini", [
            f"Analisis kami pada Jun, {a(ODDS_BM, 'Mampukah Malaysia Raih Pingat MLBB?')}, menganggap Malaysia "
            f"pasukan di bawah jangkaan yang matlamat realistiknya ialah peringkat playoff, dan pingat sebagai "
            f"&#8220;cabaran besar tetapi bukan mustahil&#8221;. Pasukan melangkaui bacaan itu. Kami juga menjangka "
            f"Filipina menjadi pilihan utama; mereka tewas 1-2 kepada Indonesia di suku akhir.",
            f"Presiden MESF, Naim Al Amin Saharudin, memberitahu {NST_MESF} pada 1 Oktober bahawa MESF akan memohon "
            f"supaya MLBB dipindahkan daripada separuh masa kepada Program Podium sepenuh masa, supaya pemain "
            f"mempunyai &#8220;lebih masa dan ruang untuk berlatih bersama dan membina sinergi pasukan&#8221;. "
            f"Itu niat yang dinyatakan seorang pegawai, bukan keputusan yang diluluskan.",
            f"Gangsa ini ialah satu daripada lima pingat esukan Malaysia di Sukan Asia. Untuk kiraan penuh mengikut "
            f"acara, lihat <a href=\"{P(SLUG['haul_ms'])}\">rumusan pingat esukan</a> kami.",
        ]),
        ("Kaitan KITAMEN", [
            f"KITAMEN mengikuti kempen ini sejak kelayakan di Singapura. Tulisan terdahulu kekal dalam talian seperti "
            f"asalnya: {a(PILLAR_BM, 'perjalanan ke pingat')}, {a(SCHED_BM, 'panduan jadual dan format')} dan "
            f"{a(ODDS_BM, 'bacaan peluang pra-acara')}, setiap satu kini membawa nota keputusan di bahagian atas.",
        ]),
    ],
    "table": ("Keputusan MLBB Malaysia di Sukan Asia 2026", ["Tarikh dan peringkat", "Keputusan", "Sumber"], [
        ("29 Sep, Kumpulan B", "Malaysia 2-0 Indonesia", RES_G),
        ("29 Sep, Kumpulan B", "Malaysia 2-1 Arab Saudi (Arab Saudi menang permainan pertama)", RES_G),
        ("30 Sep, suku akhir", "Malaysia 2-0 Jordan", RES_B),
        ("30 Sep, separuh akhir", "Myanmar 2-0 Malaysia", RES_B),
        ("1 Okt, akhir", "Myanmar 4-0 Indonesia; Malaysia dan Mongolia berkongsi gangsa", RES_B),
    ]),
    "faq": [
        ("Adakah Malaysia memenangi pingat MLBB di Sukan Asia 2026?",
         "Ya. Malaysia memenangi gangsa dalam Mobile Legends: Bang Bang di Sukan Asia Aichi-Nagoya 2026 dan "
         "berkongsinya dengan Mongolia. Malaysia mendahului Kumpulan B, menewaskan Jordan 2-0 di suku akhir dan tewas "
         "0-2 kepada Myanmar di separuh akhir."),
        ("Siapa meraih emas MLBB di Sukan Asia 2026?",
         "Myanmar memenangi emas selepas menewaskan Indonesia 4-0 di perlawanan akhir pada 1 Oktober 2026. Indonesia "
         "meraih perak. Malaysia dan Mongolia, pasukan yang tewas di separuh akhir, berkongsi gangsa."),
        ("Mengapa Malaysia mendapat gangsa tanpa perlawanan perebutan tempat ketiga?",
         "Acara MLBB tidak mempunyai perlawanan perebutan tempat ketiga. Menurut bracket rasmi, kedua-dua pasukan yang "
         "tewas di separuh akhir menerima gangsa, sebab itu Malaysia dan Mongolia berkongsi pingat tersebut."),
        ("Siapa yang beraksi untuk Malaysia dalam MLBB di Sukan Asia 2026?",
         "Skuadnya ialah Sizkaa, Sekys, Stormie, CikuGais, YumS dan Unii, dilatih Poon Kok Sing (OzoraVeki), menurut "
         "Bernama dan Liquipedia. Hanya Sizkaa turut berada dalam skuad yang beraksi pada kelayakan Jun."),
        ("Bagaimana Malaysia layak ke acara MLBB itu?",
         "Malaysia menamatkan kedudukan kelima daripada lapan di kelayakan Asia Tenggara di Singapura dengan rekod 3-4 "
         "dan merebut slot terakhir dengan mendahului Vietnam satu mata, walaupun Vietnam menewaskan Malaysia 2-1 "
         "dalam pertemuan mereka pada hari terakhir."),
        ("Adakah ini pingat esukan pertama Malaysia di Sukan Asia?",
         "Tidak. Malaysia memenangi perak dalam Arena of Valor dan gangsa dalam Dota 2 di Sukan Asia Hangzhou 2022 "
         "yang berlangsung pada 2023. Mobile Legends menjadi acara pingat buat kali "
         "pertama pada 2026, jadi gangsa ini ialah pingat MLBB pertama Malaysia di Sukan Asia."),
    ],
    "cta": "Merancang tayangan bersama, program esukan sekolah atau kempen pasukan kebangsaan anda sendiri?",
    "related": [(url(PILLAR_BM), "Malaysia di Sukan Asia 2026: Perjalanan ke Pingat MLBB Bersejarah"),
                (url(SQUAD_BM), "Kenali Skuad MLBB Kebangsaan Malaysia untuk Sukan Asia 2026"),
                (url(ODDS_BM), "Mampukah Malaysia Raih Pingat MLBB di Sukan Asia 2026?"),
                (P(SLUG["haul_ms"]), "Rekod Terbaik Pingat Esukan Malaysia di Sukan Asia: 1 Emas, 2 Perak, 2 Gangsa")],
    "flip": "Malaysia won bronze in MLBB at the Asian Games 2026, shared with Mongolia because there was no "
            "bronze-medal match. Malaysia topped Group B, beat Jordan 2-0 and lost the semi-final 0-2 to champions "
            "Myanmar. Only Sizkaa carried over from the June qualifier squad, and the head coach changed.",
}

# ---------------------------------------------------------------------------------------------
# 2. ESPORTS HAUL
# ---------------------------------------------------------------------------------------------
HAUL_ROWS = [  # event, gold, silver, bronze  (Malaysia bolded)
    ("eFootball", "Iran", "<strong>Malaysia</strong>", "Japan; Uzbekistan"),
    ("Gran Turismo 7", "<strong>Malaysia</strong>", "Saudi Arabia", "South Korea"),
    ("Honor of Kings", "China", "<strong>Malaysia</strong>", "Hong Kong; Philippines"),
    ("Naraka: Bladepoint", "China", "Thailand", "Chinese Taipei; Vietnam"),
    ("Puyo Puyo Champions", "Japan", "South Korea", "Thailand; Chinese Taipei"),
    ("Identity V", "China", "Japan", "<strong>Malaysia</strong>; Chinese Taipei"),
    ("League of Legends", "South Korea", "Chinese Taipei", "Vietnam; Saudi Arabia"),
    ("Mobile Legends: Bang Bang", "Myanmar", "Indonesia", "<strong>Malaysia</strong>; Mongolia"),
    ("Pokemon UNITE", "Japan", "Indonesia", "South Korea; Philippines"),
    ("PUBG Mobile", "Thailand", "China", "Pakistan"),
    ("Competitive Martial Arts", "South Korea", "Japan", "Saudi Arabia; Hong Kong"),
]


def _tbl(head, rows):
    t = ["<table>", "<thead><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead>", "<tbody>"]
    t += ["<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows]
    t += ["</tbody>", "</table>"]
    return "".join(t)


TOP_NATIONS = [("China", "3", "1", "0", "4"), ("Japan", "2", "2", "1", "5"), ("South Korea", "2", "1", "2", "5"),
               ("<strong>Malaysia</strong>", "1", "2", "2", "5"), ("Thailand", "1", "1", "1", "3")]

ARTS["haul_en"] = {
    "title": "Malaysia’s Best Asian Games Esports Haul: 1 Gold, 2 Silver, 2 Bronze",
    "slug": SLUG["haul_en"], "kw": "Malaysia Asian Games esports medals", "lang": "en", "cat": 12,
    "desc": "Malaysia won five esports medals at the Asian Games 2026, including its first esports gold in Gran Turismo 7. Every event, every medallist, and the table.",
    "summary": [
        "Malaysia won five esports medals at the Aichi-Nagoya 2026 Asian Games: one gold (Gran Turismo 7), two silver "
        "(eFootball and Honor of Kings) and two bronze (Identity V and Mobile Legends: Bang Bang).",
        "It is Malaysia’s best esports haul at an Asian Games and its first esports gold. At Hangzhou 2022 Malaysia "
        "won one silver and one bronze.",
        "By our count Malaysia finished fourth in the esports medal table by golds, and level with Japan and South "
        "Korea on five medals, the most of any nation.",
    ],
    "sections": [
        ("Deep Dive: The Five Medals", [
            f"The esports programme ran from 22 September to 2 October across 11 events and 13 titles ({WIKI_ES}). "
            f"Malaysia medalled in five of them.",
            "<strong>Gold: Gran Turismo 7.</strong> Taj Izrin Aiman Taj Madira won Malaysia’s first esports gold at an "
            "Asian Games on 23 September, the opening day of the programme.",
            "<strong>Silver: eFootball and Honor of Kings.</strong> The eFootball silver came on 23 September, behind "
            "gold-medallist Iran. In Honor of Kings, Malaysia reached the final on 28 September and lost 0-4 to China.",
            "<strong>Bronze: Identity V and Mobile Legends: Bang Bang.</strong> Both were decided on 30 September. The "
            f"MLBB bronze, shared with Mongolia, is covered in <a href=\"{P(SLUG['bronze_en'])}\">our run-by-run recap</a>.",
            f"Sources for Malaysia’s five medals: {WIKI_MY} and {BERNAMA_MESF}.",
        ]),
        ("Local Insight: How It Compares", [
            f"Malaysia’s previous best was Hangzhou 2022, held in 2023: no golds, one silver (Arena of Valor) and one "
            f"bronze (Dota 2) ({WIKI_22}). Five medals including a gold is a step change on that.",
            "The MESF had said on 19 August it was aiming for at least five medals from nine events "
            f"({BERNAMA_TARGET}); Malaysia won five. NST reported a different, lower target, so we use the MESF’s own figure.",
            f"The MESF’s 2 October statement thanked Sports Minister Dr Mohammed Taufiq Johari and said the results "
            f"validate the full-time Podium Programme ({BERNAMA_MESF}). On 1 October its president said it would "
            f"apply to move MLBB to that programme and propose Honor of Kings ({NST_MESF}). Both are statements of "
            f"intent from the federation, not approved decisions.",
            f"Across all sports, Malaysia finished with nine golds, seven silvers and 16 bronzes, matching its "
            f"Guangzhou 2010 gold record ({STAR_PM}).",
            "<strong>A caution on the ranking.</strong> NST wrote that Malaysia was third overall in esports, but that "
            "was a mid-event snapshot on 1 October. On the completed results, Malaysia is fourth by golds.",
        ]),
        ("Event-by-Event Results and the Medal Table", [
            _tbl(["Event", "Gold", "Silver", "Bronze"], HAUL_ROWS),
            _tbl(["Nation", "Gold", "Silver", "Bronze", "Total"], TOP_NATIONS),
            f"Compiled by KITAMEN from the event results on {WIKI_ES}. We cross-checked the golds and silvers against "
            f"{SIXTH}, {INVEN} and Bernama; some bronze placings for other nations rest on Wikipedia alone. Nations "
            f"are ranked gold-first, then silver, then bronze.",
        ]),
        ("What Comes Next", [
            f"The Olympic Council of Asia said esports will continue &#8220;within the Asian Games&#8221;, and a "
            f"separate Asian E-sports and Mind Sports Games is planned for Kuwait in 2027, per Xinhua via {STAR_OCA}. "
            f"For Malaysia the open question is funding and training time: the MLBB bronze came from a squad that, "
            f"by the MESF’s own account, is still on the part-time programme.",
        ]),
    ],
    "faq": [
        ("How many esports medals did Malaysia win at the Asian Games 2026?",
         "Five: one gold, two silver and two bronze. The gold was in Gran Turismo 7, the silvers in eFootball and "
         "Honor of Kings, and the bronzes in Identity V and Mobile Legends: Bang Bang."),
        ("Who won Malaysia’s esports gold at the Asian Games 2026?",
         "Taj Izrin Aiman Taj Madira won Gran Turismo 7 on 23 September 2026, Malaysia’s first esports gold at an Asian Games."),
        ("Is this Malaysia’s best Asian Games esports result?",
         "Yes. At Hangzhou 2022, held in 2023, Malaysia won no gold, one silver in Arena of Valor and one bronze in "
         "Dota 2. The 2026 haul is five medals including a gold."),
        ("Where does Malaysia rank in the esports medal table?",
         "By KITAMEN’s count from the published results, Malaysia is fourth ranked gold-first, behind China, Japan "
         "and South Korea, and level with Japan and South Korea on five medals in total."),
        ("Will esports stay at the Asian Games?",
         "The Olympic Council of Asia said esports will continue within the Asian Games, according to Xinhua via The "
         "Star. A separate Asian E-sports and Mind Sports Games is planned for Kuwait in 2027."),
    ],
    "cta": "Building an esports programme, school team or tournament in Malaysia?",
    "related": [(P(SLUG["bronze_en"]), "Malaysia Wins MLBB Bronze at the Asian Games 2026: How the Run Ended"),
                (url(PILLAR_EN), "Malaysia at the Asian Games 2026: The Road to a Historic MLBB Medal"),
                (url(SQUAD_EN), "Meet Malaysia’s MLBB National Team for the Asian Games 2026"),
                (url(SCHED_EN), "Asian Games 2026 Esports: Dates, Format and How to Watch")],
    "flip": "Malaysia won five esports medals at the Asian Games 2026: gold in Gran Turismo 7, silver in eFootball "
            "and Honor of Kings, and bronze in Identity V and MLBB. It is Malaysia’s best esports haul and first esports "
            "gold. By our count it is fourth by golds and level on five total medals with Japan and South Korea.",
}

ARTS["haul_ms"] = {
    "title": "Rekod Terbaik Pingat Esukan Malaysia di Sukan Asia: 1 Emas, 2 Perak, 2 Gangsa",
    "slug": SLUG["haul_ms"], "kw": "pingat esukan Malaysia Sukan Asia", "lang": "ms", "cat": 12,
    "desc": "Malaysia meraih lima pingat esukan di Sukan Asia 2026, termasuk emas esukan pertamanya dalam Gran Turismo 7. Setiap acara, setiap pemenang dan jadual pingat.",
    "summary": [
        "Malaysia memenangi lima pingat esukan di Sukan Asia Aichi-Nagoya 2026: satu emas (Gran Turismo 7), dua perak "
        "(eFootball dan Honor of Kings) dan dua gangsa (Identity V dan Mobile Legends: Bang Bang).",
        "Ini perolehan esukan terbaik Malaysia di Sukan Asia dan emas esukan pertamanya. Di Hangzhou 2022, Malaysia "
        "memenangi satu perak dan satu gangsa.",
        "Mengikut kiraan kami, Malaysia menduduki tempat keempat dalam jadual pingat esukan berdasarkan emas, dan "
        "sama dengan Jepun dan Korea Selatan pada lima pingat, jumlah tertinggi mana-mana negara.",
    ],
    "sections": [
        ("Huraian: Lima Pingat Itu", [
            f"Program esukan berlangsung dari 22 September hingga 2 Oktober merentasi 11 acara dan 13 tajuk "
            f"({WIKI_ES}). Malaysia meraih pingat dalam lima daripadanya.",
            "<strong>Emas: Gran Turismo 7.</strong> Taj Izrin Aiman Taj Madira memenangi emas esukan pertama Malaysia "
            "di Sukan Asia pada 23 September, hari pembukaan program.",
            "<strong>Perak: eFootball dan Honor of Kings.</strong> Perak eFootball diperoleh pada 23 September, di "
            "belakang pemenang emas Iran. Dalam Honor of Kings, Malaysia mara ke perlawanan akhir pada 28 September "
            "dan tewas 0-4 kepada China.",
            "<strong>Gangsa: Identity V dan Mobile Legends: Bang Bang.</strong> Kedua-duanya diputuskan pada 30 "
            f"September. Gangsa MLBB, yang dikongsi dengan Mongolia, dihuraikan dalam <a href=\"{P(SLUG['bronze_ms'])}\">"
            f"rumusan perlawanan demi perlawanan</a> kami.",
            f"Sumber bagi lima pingat Malaysia: {WIKI_MY} dan {BERNAMA_MESF}.",
        ]),
        ("Pandangan Tempatan: Bagaimana Perbandingannya", [
            f"Rekod terbaik Malaysia sebelum ini ialah Hangzhou 2022, yang berlangsung pada 2023: tiada emas, satu "
            f"perak (Arena of Valor) dan satu gangsa (Dota 2) ({WIKI_22}). Lima pingat termasuk satu emas ialah "
            f"lonjakan besar berbanding itu.",
            f"MESF menyatakan pada 19 Ogos bahawa ia menyasarkan sekurang-kurangnya lima pingat daripada sembilan "
            f"acara ({BERNAMA_TARGET}); Malaysia memenangi lima. NST melaporkan sasaran lain yang lebih rendah, jadi "
            f"kami menggunakan angka MESF sendiri.",
            f"Kenyataan MESF pada 2 Oktober merakamkan terima kasih kepada Menteri Belia dan Sukan, Dr Mohammed Taufiq "
            f"Johari, dan menyatakan keputusan ini mengesahkan Program Podium sepenuh masa ({BERNAMA_MESF}). Pada 1 "
            f"Oktober, presidennya berkata MESF akan memohon supaya MLBB dipindahkan ke program itu dan mencadangkan "
            f"Honor of Kings ({NST_MESF}). Kedua-duanya kenyataan hasrat persekutuan, bukan keputusan yang diluluskan.",
            f"Merentasi semua sukan, Malaysia menamatkan Sukan dengan sembilan emas, tujuh perak dan 16 gangsa, "
            f"menyamai rekod emas Guangzhou 2010 ({STAR_PM}).",
            "<strong>Peringatan tentang kedudukan.</strong> NST menulis bahawa Malaysia ketiga keseluruhan dalam "
            "esukan, tetapi itu gambaran pertengahan acara pada 1 Oktober. Berdasarkan keputusan lengkap, Malaysia "
            "keempat mengikut jumlah emas.",
        ]),
        ("Keputusan Mengikut Acara dan Jadual Pingat", [
            _tbl(["Acara", "Emas", "Perak", "Gangsa"], HAUL_ROWS),
            _tbl(["Negara", "Emas", "Perak", "Gangsa", "Jumlah"], TOP_NATIONS),
            f"Disusun oleh KITAMEN daripada keputusan acara di {WIKI_ES}. Kami menyemak silang emas dan perak dengan "
            f"{SIXTH}, {INVEN} dan Bernama; sebahagian kedudukan gangsa negara lain bergantung kepada Wikipedia "
            f"sahaja. Negara disusun mengikut emas dahulu, kemudian perak, kemudian gangsa.",
        ]),
        ("Apa Seterusnya", [
            f"Majlis Olimpik Asia menyatakan esukan akan diteruskan &#8220;dalam Sukan Asia&#8221;, dan Sukan "
            f"E-sukan dan Sukan Minda Asia yang berasingan dirancang di Kuwait pada 2027, menurut Xinhua melalui "
            f"{STAR_OCA}. Bagi Malaysia, persoalan yang tinggal ialah pembiayaan dan masa latihan: gangsa MLBB datang "
            f"daripada skuad yang, menurut MESF sendiri, masih dalam program separuh masa.",
        ]),
    ],
    "faq": [
        ("Berapa pingat esukan dimenangi Malaysia di Sukan Asia 2026?",
         "Lima: satu emas, dua perak dan dua gangsa. Emas dalam Gran Turismo 7, perak dalam eFootball dan Honor of "
         "Kings, dan gangsa dalam Identity V serta Mobile Legends: Bang Bang."),
        ("Siapa memenangi emas esukan Malaysia di Sukan Asia 2026?",
         "Taj Izrin Aiman Taj Madira memenangi Gran Turismo 7 pada 23 September 2026, emas esukan pertama Malaysia di "
         "Sukan Asia."),
        ("Adakah ini keputusan esukan terbaik Malaysia di Sukan Asia?",
         "Ya. Di Hangzhou 2022, yang berlangsung pada 2023, Malaysia tidak memenangi emas, hanya satu perak dalam "
         "Arena of Valor dan satu gangsa dalam Dota 2. Perolehan 2026 ialah lima pingat termasuk satu emas."),
        ("Di manakah kedudukan Malaysia dalam jadual pingat esukan?",
         "Mengikut kiraan KITAMEN daripada keputusan yang diterbitkan, Malaysia keempat berdasarkan emas, di belakang "
         "China, Jepun dan Korea Selatan, dan sama dengan Jepun serta Korea Selatan pada lima pingat keseluruhan."),
        ("Adakah esukan akan kekal di Sukan Asia?",
         "Majlis Olimpik Asia menyatakan esukan akan diteruskan dalam Sukan Asia, menurut Xinhua melalui The Star. "
         "Sukan E-sukan dan Sukan Minda Asia yang berasingan dirancang di Kuwait pada 2027."),
    ],
    "cta": "Membina program esukan, pasukan sekolah atau kejohanan di Malaysia?",
    "related": [(P(SLUG["bronze_ms"]), "Malaysia Raih Gangsa MLBB di Sukan Asia 2026: Begini Kempen Berakhir"),
                (url(PILLAR_BM), "Malaysia di Sukan Asia 2026: Perjalanan ke Pingat MLBB Bersejarah"),
                (url(SQUAD_BM), "Kenali Skuad MLBB Kebangsaan Malaysia untuk Sukan Asia 2026"),
                (url(SCHED_BM), "Esukan Sukan Asia 2026: Tarikh, Format dan Cara Tonton")],
    "flip": "Malaysia won five esports medals at the Asian Games 2026: gold in Gran Turismo 7, silver in eFootball "
            "and Honor of Kings, bronze in Identity V and MLBB. It is Malaysia’s best esports haul and first esports "
            "gold. By our count it is fourth by golds and level on five medals with Japan and South Korea.",
}

# ---------------------------------------------------------------------------------------------
# 3. SQUAD REWRITE (in place: #93615 / #93616)
# ---------------------------------------------------------------------------------------------
FINAL6 = [("Sizkaa", "Muhammad Razif Sazali", "EXP lane"), ("Sekys", "Muhammad Haqqullah Ahmad Shahrul Zaman", "Jungler"),
          ("Stormie", "Hazziq Danish Mohamad Rizwan", "Mid lane"), ("CikuGais", "Muhammad Danial Mohamad Fuad", "Gold lane"),
          ("YumS", "Muhammad Qayyum Ariffin Suhairi", "Roamer"), ("Unii", "Muhammad Danish Fitri Razman", "Jungle substitute")]
QUAL6 = [("Sizkaa", "Muhammad Razif Sazali", "EXP lane"), ("Chibi", "Muhammad Nazhan Mohd Nor", "Jungler"),
         ("Martzy", "Ammar Asyraf Abd Rahman", "Mid lane"), ("Loleal", "Ealtond Rayner", "Gold lane"),
         ("Zqeef", "Muhammad Aqif Haiqal Azman", "Roamer"), ("Xorn", "Mohammad Zul Hisham Mohd Noor", "Squad member")]
ROLE_BM = {"EXP lane": "Lorong EXP", "Jungler": "Jungler", "Mid lane": "Lorong tengah", "Gold lane": "Lorong emas",
           "Roamer": "Roamer", "Jungle substitute": "Simpanan jungler", "Squad member": "Ahli skuad"}


def _squad_tbl(rows, bm=False):
    head = ["Pemain (IGN)", "Nama", "Peranan"] if bm else ["Player (IGN)", "Name", "Role"]
    return _tbl(head, [(i, n, ROLE_BM[r] if bm else r) for i, n, r in rows])


def _squad(lang):
    en = lang == "en"
    t = {
        "title": "Meet Malaysia's MLBB National Team for the Asian Games 2026" if en else
                 "Kenali Skuad MLBB Kebangsaan Malaysia untuk Sukan Asia 2026",
        "slug": "malaysia-mlbb-national-team-asian-games-2026" if en else "skuad-mlbb-kebangsaan-malaysia-sukan-asia-2026",
        "kw": None, "lang": lang, "cat": None,
        "published": "2026-06-27", "modified": "2026-10-09",
        "month": "Updated October 2026" if en else "Dikemas kini Oktober 2026",
        "perma": f"https://kitamen.my/2026/06/27/{'malaysia-mlbb-national-team-asian-games-2026' if en else 'skuad-mlbb-kebangsaan-malaysia-sukan-asia-2026'}/",
    }
    if en:
        t.update({
            "desc": "Meet the six players and head coach who took Malaysia to MLBB bronze at the Asian Games 2026, and how the squad differed from the one that qualified.",
            "summary": [
                "Malaysia’s MLBB squad at the Asian Games 2026 was Sizkaa, Sekys, Stormie, CikuGais, YumS and Unii, "
                "coached by Poon Kok Sing (OzoraVeki). They won bronze.",
                "It was not the squad that qualified in June. Only Sizkaa carried over, and the head coach changed.",
                "Roles shown are as listed on Liquipedia. We found no published assistant coach or analyst for the Games.",
            ],
            "sections": [
                ("Deep Dive: The Squad That Went to Japan", [
                    f"Per {BERNAMA_SQ} (6 October), {LIQ} and the {ext('https://en.wikipedia.org/wiki/Esports_at_the_2026_Asian_Games_%E2%80%93_Mobile_Legends:_Bang_Bang', 'Wikipedia event page')}, "
                    f"Malaysia’s six-man MLBB squad at Aichi-Nagoya was:",
                    _squad_tbl(FINAL6),
                    "Roles are as listed on Liquipedia and are not confirmed by a second source. The match reports we "
                    "found do not give per-game line-ups, so we cannot say whether the substitute played.",
                ]),
                ("Local Insight: The Coaching Staff", [
                    f"The head coach for the Games was <strong>Poon Kok Sing, known as OzoraVeki</strong> ({BERNAMA_SQ}, "
                    f"{LIQ}). He told Bernama he returns to Selangor Red Giants as tactical coach after the Games, and "
                    f"that the MPL Malaysia scene &#8220;still has a lot of talent&#8221;. We found no published assistant "
                    f"coach or analyst for the Games, and no published reason for the change from the qualifier’s head "
                    f"coach, SaintDeLucaz. The squad is organised through the Malaysia Esports Federation (MESF).",
                ]),
                ("How They Got Here", [
                    f"Malaysia qualified at the Southeast Asian qualifier at Resorts World Sentosa, Singapore, on "
                    f"<strong>18 to 21 June 2026</strong>. It finished fifth of eight on a 3-4 record, beating Indonesia "
                    f"2-1 and Singapore 2-0 and losing to the Philippines, Myanmar, Cambodia and, on the final day, "
                    f"Vietnam 1-2. It took the fifth and last slot one point ahead of Vietnam, 10 points to 9 ({LIQ}, {BERNAMA_QL}).",
                    "The qualifier squad was:",
                    _squad_tbl(QUAL6),
                    f"The qualifier staff was head coach SaintDeLucaz (Doly Van Pelo Sihotang), assistant coach Haru "
                    f"(Nur Hanis Adlan Adnan) and analyst JIFDEGaming (Jason Yap). {NST_XORN} reported on 5 September "
                    f"that Xorn had been dropped, and Xorn told NST he found out by WhatsApp group message and that the "
                    f"selectors wanted stronger medal prospects. NST quotes no MESF statement on the change.",
                ]),
                ("The Result", [
                    f"The new squad won Group B (2-0 over Indonesia, 2-1 over Saudi Arabia), beat Jordan 2-0 in the "
                    f"quarter-final and lost the semi-final 0-2 to Myanmar, finishing with bronze shared with Mongolia. "
                    f"The full run is in our <a href=\"{P(SLUG['bronze_en'])}\">bronze recap</a>; the "
                    f"{a(PILLAR_EN, 'pre-event road to a medal')} and {a(ODDS_EN, 'odds read')} remain online as published.",
                ]),
            ],
            "faq": [
                ("Who is on Malaysia’s MLBB team for the Asian Games 2026?",
                 "Sizkaa, Sekys, Stormie, CikuGais, YumS and Unii, according to Bernama, Liquipedia and Wikipedia. "
                 "Their full names are Muhammad Razif Sazali, Muhammad Haqqullah Ahmad Shahrul Zaman, Hazziq Danish "
                 "Mohamad Rizwan, Muhammad Danial Mohamad Fuad, Muhammad Qayyum Ariffin Suhairi and Muhammad Danish Fitri Razman."),
                ("Who coaches Malaysia’s MLBB national team?",
                 "Poon Kok Sing, known as OzoraVeki, was head coach at the Asian Games 2026, according to Bernama and "
                 "Liquipedia. The qualifier’s head coach, SaintDeLucaz, is not listed for the Games."),
                ("Why did Malaysia change its MLBB squad after the qualifier?",
                 "No official reason has been published. NST reported that Xorn was dropped and quoted him saying the "
                 "selectors wanted stronger medal prospects. Only Sizkaa carried over from the six qualifier players."),
                ("What roles do Malaysia’s MLBB players play?",
                 "As listed on Liquipedia: Sizkaa is the EXP laner, Sekys the jungler, Stormie the mid laner, CikuGais "
                 "the gold laner, YumS the roamer and Unii a jungle substitute."),
                ("How did Malaysia’s MLBB team do at the Asian Games 2026?",
                 "Malaysia won bronze, shared with Mongolia. It topped Group B, beat Jordan 2-0 in the quarter-final and "
                 "lost the semi-final 0-2 to champions Myanmar."),
                ("Is this a club team or a national team?",
                 "A national team. At the Asian Games the players represent Malaysia under the national flag, selected "
                 "through the country’s federation structure rather than playing for an esports organisation as in MPL Malaysia."),
            ],
            "cta": "Want to talk talent, esports strategy or a national-team style programme?",
            "related": [(url(PILLAR_EN), "Malaysia at the Asian Games 2026: The Road to a Historic MLBB Medal"),
                        (url(ODDS_EN), "Can Malaysia Win an MLBB Medal at the Asian Games 2026?"),
                        (P(SLUG["bronze_en"]), "Malaysia Wins MLBB Bronze at the Asian Games 2026: How the Run Ended"),
                        (url(93695), "Top Malaysian MLBB Players 2026: An Evidence-Based Directory")],
            "flip": "This page profiles the six players and head coach who took Malaysia to bronze in MLBB at the Asian "
                    "Games 2026: Sizkaa, Sekys, Stormie, CikuGais, YumS and Unii, coached by OzoraVeki. The squad differed "
                    "from the June qualifier squad; only Sizkaa carried over.",
        })
    else:
        t.update({
            "desc": "Enam pemain dan jurulatih yang membawa Malaysia meraih gangsa MLBB di Sukan Asia 2026, dan bagaimana skuad itu berbeza daripada skuad yang layak.",
            "summary": [
                "Skuad MLBB Malaysia di Sukan Asia 2026 ialah Sizkaa, Sekys, Stormie, CikuGais, YumS dan Unii, dilatih "
                "Poon Kok Sing (OzoraVeki). Mereka meraih gangsa.",
                "Ini bukan skuad yang layak pada Jun. Hanya Sizkaa kekal, dan jurulatih utama bertukar.",
                "Peranan yang dipaparkan seperti disenaraikan di Liquipedia. Kami tidak menemui penolong jurulatih atau "
                "penganalisis yang diterbitkan untuk Sukan ini.",
            ],
            "sections": [
                ("Huraian: Skuad yang ke Jepun", [
                    f"Menurut {BERNAMA_SQ} (6 Oktober), {LIQ} dan {ext('https://en.wikipedia.org/wiki/Esports_at_the_2026_Asian_Games_%E2%80%93_Mobile_Legends:_Bang_Bang', 'halaman acara Wikipedia')}, "
                    f"skuad MLBB enam pemain Malaysia di Aichi-Nagoya ialah:",
                    _squad_tbl(FINAL6, bm=True),
                    "Peranan seperti disenaraikan di Liquipedia dan belum disahkan sumber kedua. Laporan perlawanan yang "
                    "kami temui tidak memberikan barisan pemain bagi setiap permainan, jadi kami tidak dapat memastikan "
                    "sama ada pemain simpanan beraksi.",
                ]),
                ("Pandangan Tempatan: Barisan Kejurulatihan", [
                    f"Jurulatih utama bagi Sukan ini ialah <strong>Poon Kok Sing, dikenali sebagai OzoraVeki</strong> "
                    f"({BERNAMA_SQ}, {LIQ}). Beliau memberitahu Bernama bahawa beliau kembali ke Selangor Red Giants "
                    f"sebagai jurulatih taktikal selepas Sukan, dan skena MPL Malaysia &#8220;masih mempunyai banyak "
                    f"bakat&#8221;. Kami tidak menemui penolong jurulatih atau penganalisis yang diterbitkan untuk Sukan "
                    f"ini, dan tiada sebab diterbitkan bagi pertukaran daripada jurulatih utama kelayakan, SaintDeLucaz.",
                ]),
                ("Bagaimana Mereka Sampai ke Sini", [
                    f"Malaysia layak di kelayakan Asia Tenggara di Resorts World Sentosa, Singapura, pada "
                    f"<strong>18 hingga 21 Jun 2026</strong>. Pasukan menamatkan kedudukan kelima daripada lapan dengan "
                    f"rekod 3-4, menewaskan Indonesia 2-1 dan Singapura 2-0, dan tewas kepada Filipina, Myanmar, Kemboja "
                    f"serta, pada hari terakhir, Vietnam 1-2. Ia merebut slot kelima dan terakhir dengan mendahului Vietnam "
                    f"satu mata, 10 berbanding 9 ({LIQ}, {BERNAMA_QL}).",
                    "Skuad kelayakan ialah:",
                    _squad_tbl(QUAL6, bm=True),
                    f"Kakitangan kelayakan terdiri daripada jurulatih utama SaintDeLucaz (Doly Van Pelo Sihotang), "
                    f"penolong jurulatih Haru (Nur Hanis Adlan Adnan) dan penganalisis JIFDEGaming (Jason Yap). "
                    f"{NST_XORN} melaporkan pada 5 September bahawa Xorn digugurkan, dan Xorn memberitahu NST beliau "
                    f"dimaklumkan melalui mesej kumpulan WhatsApp serta pemilih mahukan prospek pingat yang lebih kukuh. "
                    f"NST tidak memetik kenyataan MESF mengenai perubahan itu.",
                ]),
                ("Keputusan", [
                    f"Skuad baharu memenangi Kumpulan B (2-0 ke atas Indonesia, 2-1 ke atas Arab Saudi), menewaskan "
                    f"Jordan 2-0 di suku akhir dan tewas 0-2 kepada Myanmar di separuh akhir, lalu menamatkan kempen dengan "
                    f"gangsa yang dikongsi bersama Mongolia. Kempen penuh ada dalam "
                    f"<a href=\"{P(SLUG['bronze_ms'])}\">rumusan gangsa</a> kami; {a(PILLAR_BM, 'perjalanan pra-acara ke pingat')} "
                    f"dan {a(ODDS_BM, 'bacaan peluang')} kekal dalam talian seperti diterbitkan.",
                ]),
            ],
            "faq": [
                ("Siapa dalam pasukan MLBB Malaysia untuk Sukan Asia 2026?",
                 "Sizkaa, Sekys, Stormie, CikuGais, YumS dan Unii, menurut Bernama, Liquipedia dan Wikipedia. Nama penuh "
                 "mereka ialah Muhammad Razif Sazali, Muhammad Haqqullah Ahmad Shahrul Zaman, Hazziq Danish Mohamad "
                 "Rizwan, Muhammad Danial Mohamad Fuad, Muhammad Qayyum Ariffin Suhairi dan Muhammad Danish Fitri Razman."),
                ("Siapa jurulatih pasukan kebangsaan MLBB Malaysia?",
                 "Poon Kok Sing, dikenali sebagai OzoraVeki, ialah jurulatih utama di Sukan Asia 2026, menurut Bernama "
                 "dan Liquipedia. Jurulatih utama kelayakan, SaintDeLucaz, tidak disenaraikan untuk Sukan ini."),
                ("Mengapa Malaysia menukar skuad MLBB selepas kelayakan?",
                 "Tiada sebab rasmi diterbitkan. NST melaporkan Xorn digugurkan dan memetiknya berkata pemilih mahukan "
                 "prospek pingat yang lebih kukuh. Hanya Sizkaa kekal daripada enam pemain kelayakan."),
                ("Apakah peranan pemain MLBB Malaysia?",
                 "Seperti disenaraikan di Liquipedia: Sizkaa ialah pemain lorong EXP, Sekys jungler, Stormie pemain "
                 "lorong tengah, CikuGais pemain lorong emas, YumS roamer dan Unii simpanan jungler."),
                ("Bagaimana prestasi pasukan MLBB Malaysia di Sukan Asia 2026?",
                 "Malaysia meraih gangsa, dikongsi dengan Mongolia. Pasukan mendahului Kumpulan B, menewaskan Jordan 2-0 "
                 "di suku akhir dan tewas 0-2 kepada juara Myanmar di separuh akhir."),
                ("Adakah ini pasukan kelab atau pasukan kebangsaan?",
                 "Pasukan kebangsaan. Di Sukan Asia, para pemain mewakili Malaysia di bawah bendera negara, dipilih "
                 "melalui struktur persekutuan negara dan bukan bermain untuk organisasi esukan seperti dalam MPL Malaysia."),
            ],
            "cta": "Ingin berbincang tentang bakat, strategi esukan atau program gaya pasukan kebangsaan?",
            "related": [(url(PILLAR_BM), "Malaysia di Sukan Asia 2026: Perjalanan ke Pingat MLBB Bersejarah"),
                        (url(ODDS_BM), "Mampukah Malaysia Raih Pingat MLBB di Sukan Asia 2026?"),
                        (P(SLUG["bronze_ms"]), "Malaysia Raih Gangsa MLBB di Sukan Asia 2026: Begini Kempen Berakhir"),
                        (url(93695), "Top Malaysian MLBB Players 2026: An Evidence-Based Directory")],
            "flip": "This page profiles the six players and head coach who took Malaysia to bronze in MLBB at the Asian "
                    "Games 2026: Sizkaa, Sekys, Stormie, CikuGais, YumS and Unii, coached by OzoraVeki. The squad differed "
                    "from the June qualifier squad; only Sizkaa carried over.",
        })
    return t


ARTS["squad_en"] = _squad("en")
ARTS["squad_ms"] = _squad("ms")


def main():
    # Existing OG images for the two rewritten posts are read off the live JSON-LD at build time.
    import urllib.request, base64, os
    A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
    H = {"Authorization": f"Basic {A}", "Accept": "application/json", "User-Agent": "Mozilla/5.0"}
    B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/posts/"
    for key, pid in (("squad_en", SQUAD_EN), ("squad_ms", SQUAD_BM)):
        raw = json.load(urllib.request.urlopen(urllib.request.Request(
            B + f"{pid}?context=edit&_fields=content,meta", headers=H), timeout=60))
        ld = json.loads(re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
                                  raw["content"]["raw"], re.S).group(1))
        ARTS[key]["og"] = ld["image"]
        ARTS[key]["pid"] = pid
        ARTS[key]["kw"] = raw["meta"].get("_yoast_wpseo_focuskw", "")
    for key in ("bronze_en", "bronze_ms", "haul_en", "haul_ms"):
        ARTS[key]["og"] = OG.format(ARTS[key]["slug"])
        ARTS[key]["perma"] = P(ARTS[key]["slug"])
    problems = []
    for k, art in ARTS.items():
        art["html"] = render(art)
        problems += check_built(k, art)
    json.dump(ARTS, open("articles_ag.json", "w"), ensure_ascii=False, indent=1)
    for k, art in ARTS.items():
        print(f"{k:10s} desc={len(art['desc'])} faq={len(art['faq'])} html={len(art['html'])}B")
    if problems:
        print("\nBUILD GATES FAILED:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("\nbuild gates clean ->", "articles_ag.json")


if __name__ == "__main__":
    main()
