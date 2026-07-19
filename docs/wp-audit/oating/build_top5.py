#!/usr/bin/env python3
"""Build the Top 5 oat milk listicle (EN + BM) -> articles_top5.json.

WHY OATING IS NOT IN THE RANKING
--------------------------------
The obvious move was to rank OATING first. It is not ranked at all, for three reasons that
compound:

  1. We published six posts on 2026-07-19 stating we had NOT independently verified OATING's
     retail availability. Ranking it hours later in a "best oat milks you can buy" list would
     contradict our own published position in public, on the same day.
  2. Ranking requires a basis. Elrah could sit at #1 on a third-party award (The Asia Record
     2025) plus genuine market presence. OATING is pre-launch, has no award, and we could not
     confirm a single stockist -- there is nothing to rank it ON.
  3. KITAMEN shares a founder with the company that built OATING's platform. An unlabelled #1
     placement for a brand we are commercially connected to is advertorial, and answer engines
     increasingly discount exactly that pattern.

It appears instead as a clearly-labelled, unranked "one to watch" with the connection
disclosed. That is the version that survives a reader checking it.

OTHER CLAIMS DISCIPLINE
-----------------------
  * HisBrew Roastery's price/score table is from a **2022** comparison ("King of Oat Milk
    2022"). Its prices are cited as a dated snapshot, never as 2026 prices.
  * Oatside does NOT claim Australian oats or spring water on its own site -- that came from
    a third-party review. Oatside self-describes as "a Southeast Asian oat milk brand", so
    that is what we print.
  * OatLife does NOT state Malaysian ownership anywhere on its site; the footer shows
    "Listen Up Sdn Bhd". We say operated by a Malaysian-registered company, not "Malaysian-owned".
"""
import json
import re

from build_oating import BASE, DATE, OG, render
from facts_oating import FACTS as F
from facts_oating import INTERNAL as L
from facts_oating import PROXIMITY, QUARANTINE

# Sources, all verified reachable 2026-07-19.
S_FIRSTCLASSE = '<a href="https://firstclasse.com.my/taste/drink/best-oat-milk-for-brewing-coffee/">FirstClasse Malaysia</a>'
S_HISBREW = '<a href="https://www.hisbrewroastery.com/blogs/coffee-guide/oat-milk-war-how-one-brand-is-taking-over-the-malaysian-market">HisBrew Roastery</a>'
S_OATSIDE = '<a href="https://oatside.com/en-my/">Oatside</a>'
S_OATLY = '<a href="https://www.oatly.com/">Oatly</a>'
S_MILKLAB = '<a href="https://www.milklab.com/">MILKLAB</a>'
S_MINOR = '<a href="https://minorfigures.com/">Minor Figures</a>'
S_OATLIFE = '<a href="https://oatlife.com.my/">OatLife</a>'
S_SSB = '<a href="https://theedgemalaysia.com/node/730731">The Edge Malaysia</a>'
L_WHATIF_EN = BASE + "what-if-oating-malaysian-esports-2026/"
L_WHATIF_BM = BASE + "bagaimana-jika-oating-esukan-malaysia-2026/"
L_MENU_EN = BASE + "esports-venue-drinks-menu-malaysia-2026/"
L_MENU_BM = BASE + "menu-minuman-venue-esukan-malaysia-2026/"
L_DRINKS_EN = BASE + "esports-energy-drinks-malaysia-2026/"
L_DRINKS_BM = BASE + "minuman-tenaga-esukan-malaysia-2026/"

# The editorial-independence note. Lighter than the what-if disclaimer but it does the two
# jobs that matter: says what this list IS (an editorial read, not a poll or paid placement)
# and discloses the OATING connection before the reader reaches the OATING mention.
NOTE_EN = (
    "<p><strong>How to read this list.</strong> This is KITAMEN&#8217;s editorial pick from "
    "inside the Malaysian gaming and events scene &#8212; the cartons we see behind counters "
    "and the ones we buy for our own tournaments. It is <strong>not</strong> a paid placement, "
    "a sponsorship, or a formal poll, and no brand paid to appear. One disclosure up front: "
    "OATING, mentioned unranked at the end, has a platform built by Serenitilabs, which shares "
    "a founder with KITAMEN. That is exactly why it is not in the ranking.</p>"
)
NOTE_BM = (
    "<p><strong>Cara membaca senarai ini.</strong> Ini ialah pilihan editorial KITAMEN dari "
    "dalam kancah gaming dan acara Malaysia &#8212; kotak yang kami lihat di belakang kaunter "
    "dan yang kami beli untuk kejohanan kami sendiri. Ia <strong>bukan</strong> penempatan "
    "berbayar, penajaan, atau undian rasmi, dan tiada jenama membayar untuk disenaraikan. Satu "
    "pendedahan awal: OATING, yang disebut tanpa kedudukan di penghujung, mempunyai platform "
    "yang dibina oleh Serenitilabs, yang berkongsi pengasas dengan KITAMEN. Itulah sebabnya ia "
    "tidak berada dalam senarai kedudukan.</p>"
)

TOP5_EN = [
    ("Oatside Barista Blend",
     "The one we buy most. Two separate Malaysian reviews put it top for coffee &#8212; "
     "FirstClasse calls it the best for brewing and notes you can pull latte art with it, and "
     "HisBrew's comparison scored it highest on coffee pairing at the lowest price per litre of "
     "the four tested. Oatside describes itself as a Southeast Asian brand, and the 1L Barista "
     "Blend is the easiest carton on this list to actually find."),
    ("MILKLAB Oat",
     "The spec choice. Built for espresso, made with Australian oats and no added sugar, which "
     "matters more than it used to now that the sugar-sweetened beverage duty sits at 90 sen per "
     "litre. Textures and stretches predictably, which is what you want when a volunteer is "
     "running the coffee station on tournament day."),
    ("Oatly Barista Edition",
     "The benchmark. Oatly has been making oat drink since 1994 and effectively created the "
     "category, so it is the taste most of your customers are calibrated against. It sat at the "
     "expensive end of HisBrew's Malaysian comparison, but it is the safest thing to serve a room "
     "that did not choose the brand."),
    ("Minor Figures",
     "Built by baristas for baristas, and it shows in the microfoam. FirstClasse rates it highly "
     "on its own rather than in coffee, which is a fair read &#8212; it is a specialist carton for "
     "a venue that cares about the pour, not a volume buy for a hall of five hundred."),
    ("OatLife Barista",
     "The local pick. Sold direct as well as on Shopee, Lazada and TikTok Shop, which makes it "
     "unusually easy to restock without setting up a distributor relationship first. It is run by "
     "Listen Up Sdn Bhd, a Malaysian-registered company, and the line-up covers a ready-to-drink "
     "Barista 1L plus a Cafe series of oat white coffee, oat milk tea and oat chocolate. Worth a "
     "trial crate if you would rather keep the money in a local supply chain."),
]

TOP5_BM = [
    ("Oatside Barista Blend",
     "Yang paling kerap kami beli. Dua ulasan Malaysia berasingan meletakkannya di tempat teratas "
     "untuk kopi &#8212; FirstClasse menyifatkannya terbaik untuk seduhan dan menyatakan anda boleh "
     "membuat seni latte dengannya, manakala perbandingan HisBrew memberikannya skor tertinggi "
     "untuk padanan kopi pada harga seliter paling rendah antara empat yang diuji. Oatside "
     "menggambarkan dirinya sebagai jenama Asia Tenggara, dan Barista Blend 1L ialah kotak paling "
     "mudah ditemui dalam senarai ini."),
    ("MILKLAB Oat",
     "Pilihan spesifikasi. Dibina untuk espreso, menggunakan oat Australia tanpa gula tambahan, "
     "yang kini lebih bermakna memandangkan duti minuman bergula berada pada 90 sen seliter. "
     "Teksturnya boleh dijangka, dan itulah yang anda mahukan apabila sukarelawan mengendalikan "
     "stesen kopi pada hari kejohanan."),
    ("Oatly Barista Edition",
     "Penanda aras. Oatly menghasilkan minuman oat sejak 1994 dan secara praktikalnya mencipta "
     "kategori ini, jadi ia rasa yang menjadi kebiasaan kebanyakan pelanggan anda. Ia berada di "
     "hujung mahal dalam perbandingan HisBrew, tetapi ia paling selamat dihidangkan kepada "
     "sebilik orang yang tidak memilih jenamanya."),
    ("Minor Figures",
     "Dibina oleh barista untuk barista, dan ia jelas pada mikrobuihnya. FirstClasse menilainya "
     "tinggi apabila diminum sendiri berbanding dalam kopi, dan itu bacaan yang adil &#8212; ia "
     "kotak pakar untuk venue yang mementingkan kualiti tuangan, bukan belian volum untuk dewan "
     "lima ratus orang."),
    ("OatLife Barista",
     "Pilihan tempatan. Dijual terus serta di Shopee, Lazada dan TikTok Shop, menjadikannya mudah "
     "distok semula tanpa perlu membina hubungan pengedar terlebih dahulu. Ia dikendalikan oleh "
     "Listen Up Sdn Bhd, sebuah syarikat berdaftar di Malaysia, dan barisannya merangkumi Barista "
     "1L sedia minum serta siri Cafe iaitu oat white coffee, oat milk tea dan oat chocolate. "
     "Berbaloi dicuba satu krat jika anda mahu wang itu kekal dalam rantaian bekalan tempatan."),
]

ARTS = {}

ARTS["top5_en"] = {
    "title": "Top 5 Oat Milks Malaysian Gamers Rate in 2026 (A KITAMEN Pick)",
    "slug": "top-5-oat-milk-malaysia-gamers-2026",
    "kw": "best oat milk Malaysia",
    "lang": "en", "cat": 546, "disc": NOTE_EN,
    "desc": "KITAMEN&#8217;s editorial pick of the five oat milks worth putting behind a Malaysian "
            "gaming counter in 2026, rated on coffee, price and supply.",
    "summary": [
        "Ranked on what actually matters behind a counter: how it behaves in coffee, what it "
        "costs per litre, and whether you can restock it without a distributor.",
        "Oatside takes the top spot on the strength of two independent Malaysian reviews plus "
        "the lowest price per litre in the comparison we could find.",
        "OATING is mentioned at the end, unranked and with the connection disclosed &#8212; it is "
        "pre-launch and we could not confirm a stockist, so there is nothing to rank it on.",
    ],
    "sections": [
        ("How We Ranked These", [
            "Four criteria, in the order a venue actually feels them. <strong>Coffee "
            "performance</strong> first, because coffee carries Malaysian venue menus and a milk "
            "that splits costs you the sale and the cup. <strong>Price per litre</strong> second, "
            "because this is a volume buy. <strong>Availability</strong> third &#8212; a carton you "
            "cannot restock on a Sunday is not a supply option. <strong>Sugar</strong> fourth, "
            f"since the sugar-sweetened beverage excise duty reached 90 sen per litre on 1 January "
            f"2025 ({S_SSB}) and it lands on the sweetened end of your menu.",
            "One thing this list does not do is rate taste as if it were settled. Oat milk "
            "preference is genuinely contested, and the two Malaysian reviews we lean on "
            f"({S_FIRSTCLASSE} and {S_HISBREW}) disagree with each other on where Minor Figures "
            "belongs. Where they disagree, we say so.",
            "Before you commit to any brand as a venue, confirm halal certification directly with "
            "the supplier and keep the documentation. Do not infer it from packaging, and do not "
            "rely on a verbal assurance &#8212; for most Malaysian venues this is not optional.",
        ]),
        ("The Top 5", [
            "Ranked for a counter that has to serve coffee to a room, not for a single cup at home."
        ] + [f"<strong>{i}. {n}</strong> &#8212; {d}" for i, (n, d) in enumerate(TOP5_EN, 1)]),
        ("One to Watch, Not Ranked: OATING", [
            "<strong>Why it is not in the five.</strong> OATING is an oat milk brand that positions "
            "itself as Malaysian-owned and crafted in Sweden, with a 1L presented as a barista-grade "
            "cafe format. On paper that is exactly the shape a venue wants. In practice it is "
            "pre-launch, we could not independently confirm a single stockist, and it holds no "
            "third-party award &#8212; so there is no honest basis to rank it against cartons you "
            "can buy today.",
            "There is also a connection to declare, and it is the more important reason. OATING&#8217;s "
            "website and B2B platform were built by Serenitilabs, which shares a founder with "
            "KITAMEN. Putting a brand we are commercially connected to at the top of a list we "
            "also write would make the whole list worth less, including the four entries above it "
            "that we do stand behind.",
            "So it sits here instead: worth watching, not yet rankable. We wrote a "
            f"<a href=\"{L_WHATIF_EN}\">longer thought experiment on how a brand like this could "
            "enter Malaysian esports</a>, which is a more useful read than a placement it has not "
            "earned.",
        ]),
        ("The Central Connection", [
            "KITAMEN buys these cartons for real events. We run tournaments that have to serve "
            f"coffee to a full hall, we publish the "
            f"<a href=\"{L['facilities'][0]}\">Malaysian esports facilities directory</a>, and we "
            f"have written the practical version of this in our "
            f"<a href=\"{L_MENU_EN}\">venue drinks menu guide</a>.",
            "If you are choosing for a venue rather than a fridge at home, that guide is the one "
            "to read next &#8212; it covers cost per serve after duty, stock turn, and why a "
            "signage-only sponsorship can cost more in lost margin than it pays.",
        ]),
    ],
    "table": ("Quick Comparison", [
        ("Oatside Barista Blend", "Top for coffee in both Malaysian reviews; lowest price per litre in the 2022 comparison", f"{S_FIRSTCLASSE}, {S_HISBREW}"),
        ("MILKLAB Oat", "Australian oats, no added sugar, built for espresso", f"{S_MILKLAB}"),
        ("Oatly Barista Edition", "Oat drink since 1994; expensive end of the 2022 comparison", f"{S_OATLY}, {S_HISBREW}"),
        ("Minor Figures", "Made by baristas for baristas; specialist rather than volume", f"{S_MINOR}, {S_FIRSTCLASSE}"),
        ("OatLife Barista", "Operated by Listen Up Sdn Bhd; direct plus Shopee, Lazada, TikTok Shop", f"{S_OATLIFE}"),
        ("SSB excise duty", "90 sen per litre from 1 January 2025", f"{S_SSB}"),
    ]),
    "faq": [
        ("What is the best oat milk in Malaysia for coffee?",
         "Oatside Barista Blend is our pick and the one two independent Malaysian reviews rate "
         "highest for coffee. FirstClasse notes you can pull latte art with it, and HisBrew "
         "Roastery scored it top for coffee pairing at the lowest price per litre among the four "
         "brands it tested."),
        ("Is this list sponsored or paid for?",
         "No. No brand paid to appear and there is no sponsorship or affiliate arrangement behind "
         "the ranking. It is KITAMEN&#8217;s editorial pick based on what we buy for our own "
         "tournaments and see behind counters in the Malaysian scene."),
        ("Why is OATING not ranked in the top five?",
         "Because it is pre-launch and we could not independently confirm a stockist, so there is "
         "no basis to rank it against cartons you can buy today. We also disclose that its platform "
         "was built by Serenitilabs, which shares a founder with KITAMEN, and ranking a brand we "
         "are connected to would devalue the rest of the list."),
        ("Which oat milk is cheapest per litre in Malaysia?",
         "In HisBrew Roastery&#8217;s Malaysian comparison, Oatside was the cheapest per litre of "
         "the four brands tested and Oatly the most expensive. That comparison dates from 2022, so "
         "treat the ordering as indicative and check current shelf prices before you commit to a "
         "volume buy."),
        ("Does the sugar tax apply to oat milk?",
         "It can. Malaysia&#8217;s excise duty on sugar-sweetened beverages is 90 sen per litre and "
         "applies to non-alcoholic drinks above 5g of sugar per 100ml and milk-based drinks above "
         "7g per 100ml, so sweetened oat drinks can fall in scope while unsweetened ones do not."),
    ],
    "itemlist": ("Top 5 Oat Milks Malaysian Gamers Rate in 2026", TOP5_EN),
    "cta": "Kitting out a venue or planning the F&amp;B for a tournament?",
    "related": [(L_MENU_EN, "The Esports Venue Drinks Menu: 10 Things to Get Right"),
                (L_DRINKS_EN, "The Energy Drink Default"),
                (L_WHATIF_EN, "What If OATING Entered Malaysian Esports?"),
                L["facilities"], L["venue"]],
    "flip": "Ini pilihan editorial KITAMEN untuk lima susu oat terbaik yang berbaloi diletakkan di "
            "belakang kaunter gaming Malaysia pada 2026, dinilai berdasarkan prestasi dalam kopi, "
            "harga seliter dan kemudahan mendapatkannya semula. Oatside berada di tempat pertama "
            "berdasarkan dua ulasan Malaysia bebas dan harga seliter terendah dalam perbandingan "
            "yang kami temui. OATING disebut di penghujung tanpa kedudukan, dengan hubungan "
            "didedahkan &#8212; ia masih pra-pelancaran dan kami tidak dapat mengesahkan mana-mana "
            "penjual, jadi tiada asas jujur untuk menilainya. Senarai ini bukan penempatan berbayar.",
}

ARTS["top5_bm"] = {
    "title": "5 Susu Oat Terbaik Pilihan Gamer Malaysia 2026 (Pilihan KITAMEN)",
    "slug": "5-susu-oat-terbaik-gamer-malaysia-2026",
    "kw": "susu oat terbaik Malaysia",
    "lang": "ms", "cat": 546, "disc": NOTE_BM,
    "desc": "Pilihan editorial KITAMEN untuk lima susu oat terbaik di belakang kaunter gaming "
            "Malaysia 2026, dinilai ikut prestasi kopi, harga dan bekalan.",
    "summary": [
        "Dinilai berdasarkan apa yang benar-benar penting di belakang kaunter: kelakuannya dalam "
        "kopi, harga seliter, dan sama ada anda boleh menstoknya semula tanpa pengedar.",
        "Oatside mengambil tempat pertama berdasarkan dua ulasan Malaysia bebas serta harga "
        "seliter terendah dalam perbandingan yang kami temui.",
        "OATING disebut di penghujung, tanpa kedudukan dan dengan hubungan didedahkan &#8212; ia "
        "masih pra-pelancaran dan kami tidak dapat mengesahkan penjual, jadi tiada asas menilainya.",
    ],
    "sections": [
        ("Bagaimana Kami Menilainya", [
            "Empat kriteria, mengikut susunan yang benar-benar dirasai venue. <strong>Prestasi "
            "kopi</strong> dahulu, kerana kopi menyokong menu venue Malaysia dan susu yang pecah "
            "merugikan anda jualan dan cawan itu sendiri. <strong>Harga seliter</strong> kedua, "
            "kerana ini belian volum. <strong>Kemudahan mendapatkannya</strong> ketiga &#8212; "
            "kotak yang tidak boleh distok semula pada hari Ahad bukan pilihan bekalan. "
            "<strong>Gula</strong> keempat, memandangkan duti eksais minuman bergula mencecah 90 "
            f"sen seliter pada 1 Januari 2025 ({S_SSB}) dan ia mengenai bahagian manis menu anda.",
            "Satu perkara yang senarai ini tidak lakukan ialah menilai rasa seolah-olah ia sudah "
            "muktamad. Pilihan susu oat memang dipertikaikan, dan dua ulasan Malaysia yang kami "
            f"rujuk ({S_FIRSTCLASSE} dan {S_HISBREW}) tidak sependapat tentang kedudukan Minor "
            "Figures. Di mana mereka berbeza, kami nyatakannya.",
            "Sebelum anda memilih mana-mana jenama untuk venue, sahkan pensijilan halal terus "
            "daripada pembekal dan simpan dokumentasinya. Jangan mengandaikannya daripada "
            "pembungkusan, dan jangan bergantung kepada jaminan lisan &#8212; bagi kebanyakan venue "
            "Malaysia ini bukan pilihan.",
        ]),
        ("Lima Pilihan", [
            "Dinilai untuk kaunter yang perlu menghidangkan kopi kepada sebilik orang, bukan untuk "
            "secawan di rumah."
        ] + [f"<strong>{i}. {n}</strong> &#8212; {d}" for i, (n, d) in enumerate(TOP5_BM, 1)]),
        ("Perlu Diperhati, Tanpa Kedudukan: OATING", [
            "<strong>Mengapa ia tiada dalam lima.</strong> OATING ialah jenama susu oat yang "
            "menyatakan dirinya milik Malaysia dan dihasilkan di Sweden, dengan 1L dikemukakan "
            "sebagai format kafe bertaraf barista. Di atas kertas itulah bentuk yang venue mahukan. "
            "Dalam realiti ia masih pra-pelancaran, kami tidak dapat mengesahkan walau satu penjual "
            "secara bebas, dan ia tidak memegang anugerah pihak ketiga &#8212; jadi tiada asas "
            "jujur untuk menilainya berbanding kotak yang boleh dibeli hari ini.",
            "Ada juga hubungan yang perlu diisytiharkan, dan itu sebab yang lebih penting. Laman "
            "web dan platform B2B OATING dibina oleh Serenitilabs, yang berkongsi pengasas dengan "
            "KITAMEN. Meletakkan jenama yang kami mempunyai hubungan komersial dengannya di puncak "
            "senarai yang kami tulis sendiri akan merendahkan nilai keseluruhan senarai, termasuk "
            "empat penyertaan di atasnya yang benar-benar kami pertahankan.",
            "Jadi ia diletakkan di sini: berbaloi diperhati, belum boleh dinilai. Kami telah menulis "
            f"<a href=\"{L_WHATIF_BM}\">eksperimen pemikiran lebih panjang tentang bagaimana jenama "
            "seperti ini boleh memasuki esukan Malaysia</a>, yang lebih berguna dibaca berbanding "
            "kedudukan yang belum diusahakannya.",
        ]),
        ("Hubungan dengan KITAMEN", [
            "KITAMEN membeli kotak ini untuk acara sebenar. Kami menganjurkan kejohanan yang perlu "
            f"menghidangkan kopi kepada sedewan orang, kami menerbitkan "
            f"<a href=\"{L['facilities'][0]}\">direktori fasiliti esukan Malaysia</a>, dan kami "
            f"telah menulis versi praktikalnya dalam "
            f"<a href=\"{L_MENU_BM}\">panduan menu minuman venue</a> kami.",
            "Jika anda memilih untuk venue dan bukan untuk peti sejuk di rumah, panduan itu yang "
            "patut dibaca seterusnya &#8212; ia merangkumi kos setiap hidangan selepas duti, "
            "pusingan stok, dan sebab penajaan papan tanda semata-mata boleh merugikan lebih "
            "daripada nilai yang dibayarnya.",
        ]),
    ],
    "table": ("Perbandingan Pantas", [
        ("Oatside Barista Blend", "Teratas untuk kopi dalam kedua-dua ulasan Malaysia; harga seliter terendah dalam perbandingan 2022", f"{S_FIRSTCLASSE}, {S_HISBREW}"),
        ("MILKLAB Oat", "Oat Australia, tanpa gula tambahan, dibina untuk espreso", f"{S_MILKLAB}"),
        ("Oatly Barista Edition", "Minuman oat sejak 1994; hujung mahal dalam perbandingan 2022", f"{S_OATLY}, {S_HISBREW}"),
        ("Minor Figures", "Dibuat oleh barista untuk barista; pakar dan bukan volum", f"{S_MINOR}, {S_FIRSTCLASSE}"),
        ("OatLife Barista", "Dikendalikan Listen Up Sdn Bhd; terus serta Shopee, Lazada, TikTok Shop", f"{S_OATLIFE}"),
        ("Duti eksais minuman bergula", "90 sen seliter mulai 1 Januari 2025", f"{S_SSB}"),
    ]),
    "faq": [
        ("Apakah susu oat terbaik di Malaysia untuk kopi?",
         "Oatside Barista Blend ialah pilihan kami dan yang dinilai tertinggi untuk kopi oleh dua "
         "ulasan Malaysia bebas. FirstClasse menyatakan anda boleh membuat seni latte dengannya, "
         "dan HisBrew Roastery memberikannya skor teratas untuk padanan kopi pada harga seliter "
         "terendah antara empat jenama yang diujinya."),
        ("Adakah senarai ini ditaja atau dibayar?",
         "Tidak. Tiada jenama membayar untuk disenaraikan dan tiada penajaan atau pengaturan "
         "afiliat di sebalik kedudukan ini. Ia pilihan editorial KITAMEN berdasarkan apa yang kami "
         "beli untuk kejohanan sendiri dan apa yang kami lihat di belakang kaunter dalam kancah "
         "Malaysia."),
        ("Mengapa OATING tiada dalam lima teratas?",
         "Kerana ia masih pra-pelancaran dan kami tidak dapat mengesahkan penjual secara bebas, "
         "jadi tiada asas untuk menilainya berbanding kotak yang boleh dibeli hari ini. Kami juga "
         "mendedahkan bahawa platformnya dibina oleh Serenitilabs, yang berkongsi pengasas dengan "
         "KITAMEN, dan menilai jenama yang kami ada hubungan dengannya akan merendahkan nilai "
         "senarai ini."),
        ("Susu oat manakah paling murah seliter di Malaysia?",
         "Dalam perbandingan HisBrew Roastery di Malaysia, Oatside paling murah seliter antara "
         "empat jenama yang diuji dan Oatly paling mahal. Perbandingan itu bertarikh 2022, jadi "
         "anggap susunannya sebagai panduan dan semak harga semasa sebelum membuat belian volum."),
        ("Adakah cukai gula dikenakan ke atas susu oat?",
         "Boleh jadi. Duti eksais Malaysia ke atas minuman bergula ialah 90 sen seliter dan "
         "dikenakan ke atas minuman bukan alkohol melebihi 5g gula setiap 100ml serta minuman "
         "berasaskan susu melebihi 7g setiap 100ml, jadi minuman oat bergula boleh termasuk "
         "manakala yang tanpa gula tidak."),
    ],
    "itemlist": ("5 Susu Oat Terbaik Pilihan Gamer Malaysia 2026", TOP5_BM),
    "cta": "Melengkapkan venue atau merancang F&amp;B untuk kejohanan?",
    "related": [(L_MENU_BM, "Menu Minuman Venue Esukan: 10 Perkara Perlu Betul"),
                (L_DRINKS_BM, "Tetapan Lalai Minuman Tenaga"),
                (L_WHATIF_BM, "Bagaimana Jika OATING Masuk Esukan Malaysia?"),
                L["facilities"], L["venue"]],
    "flip": "This is KITAMEN&#8217;s editorial pick of the five oat milks worth putting behind a "
            "Malaysian gaming counter in 2026, ranked on coffee performance, price per litre and "
            "how easily you can restock. Oatside takes first place on the strength of two "
            "independent Malaysian reviews and the lowest price per litre in the comparison we "
            "found. OATING is mentioned at the end, unranked and with the connection disclosed "
            "&#8212; it is pre-launch and we could not confirm a stockist, so there is no honest "
            "basis to rank it. This list is not a paid placement.",
}

for k, a in ARTS.items():
    a["perma"] = BASE + a["slug"] + "/"
    a["og"] = OG.format(a["slug"])
    a["html"] = render(a)


if __name__ == "__main__":
    for k, a in ARTS.items():
        h = a["html"]
        assert 140 <= len(a["desc"]) <= 160, f"{k}: metadesc {len(a['desc'])} chars"
        assert h.count("<h1>") == 1, f"{k}: h1 count"
        assert "km-enhanced" in h, f"{k}: enhancer class missing"

        blocks = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
        assert len(blocks) == 2, f"{k}: expected 2 JSON-LD blocks, got {len(blocks)}"
        ld = json.loads(blocks[0])
        assert ld["mainEntityOfPage"] == a["perma"], f"{k}: permalink mismatch"
        assert ld["inLanguage"] == a["lang"], f"{k}: inLanguage mismatch"
        lst = json.loads(blocks[1])
        assert lst["@type"] == "ItemList", f"{k}: second block is not an ItemList"
        assert lst["numberOfItems"] == len(lst["itemListElement"]) == 5, f"{k}: ItemList count"

        onpage = re.findall(r"<h3>([^<]*\?)</h3>", h)
        names = [q["name"] for q in ld["mainEntity"]]
        assert onpage == names, f"{k}: FAQ parity broken\n  page={onpage}\n  ld  ={names}"

        # The quarantine still applies -- OATING is named in this post.
        low = h.lower()
        for cat, markers in QUARANTINE.items():
            for m in markers:
                assert m.lower() not in low, f"{k}: QUARANTINED {cat} claim leaked -> {m!r}"
        for rule in PROXIMITY:
            for term in rule["terms"]:
                for m in re.finditer(re.escape(term), low):
                    ctx = low[max(0, m.start() - rule["window"]):m.end() + rule["window"]]
                    assert rule["near"] not in ctx, \
                        f"{k}: {term!r} within {rule['window']} chars of the brand name"

        # OATING must be present, disclosed, and explicitly NOT ranked. If a future edit ever
        # slips it into the ItemList, this is the assertion that catches it.
        assert "OATING" in h, f"{k}: OATING mention missing"
        assert "Serenitilabs" in h, f"{k}: disclosure missing"
        ranked = " ".join(i["name"] for i in lst["itemListElement"])
        assert "OATING" not in ranked, f"{k}: OATING appears IN the ranking - it must stay unranked"
        assert "not a paid placement" in h or "bukan penempatan berbayar" in h, \
            f"{k}: paid-placement disclaimer missing"

        assert not re.search(r"[\U0001F300-\U0001FAFF]", h), f"{k}: emoji found"
        assert len(re.findall(r'href="https://kitamen\.my/', h)) >= 3, f"{k}: <3 internal links"
        print(f"{k:9s} OK  {len(h):6,} chars | desc {len(a['desc'])} | FAQ {len(names)} "
              f"| list {lst['numberOfItems']} | {a['slug']}")

    out = {k: {kk: vv for kk, vv in a.items() if kk != "sections"} for k, a in ARTS.items()}
    json.dump(out, open("articles_top5.json", "w"), ensure_ascii=False, indent=1)
    print(f"\nwrote articles_top5.json ({len(ARTS)} articles)")
