#!/usr/bin/env python3
"""Phase 2: rewrite the three head-term pages IN PLACE (slug / URL / date / featured image kept).

  #88057  EN head   "PS5 rental malaysia"        (was "Complete Guide to PlayPod PS5 Rental Malaysia", split with 88492/88498/91206)
  #91206  EN price  "PS5 rental price malaysia"  (was RM150-250 market range presented as KITAMEN's price; never stated KITAMEN's price)
  #91532  BM head   "sewa ps5 malaysia"          (head term; kept as event/majlis intent, not the RM50-80 home-rental intent)

Facts used (nothing invented):
  * KITAMEN rates: from RM800/day standalone (console + 2 controllers + selected games), from RM1,500/day with a 4K TV (40-43in),
    custom PlayPod with add-ons quoted. Source: KITAMEN's own PlayPod page / #88057 as published; Hazman confirmed "from RM800" 2026-10-09.
  * Coverage: "across Malaysia, through our network" (Hazman, 2026-10-09). No branch counts, no per-city delivery promises.
  * Market bands: observed on competitors' own pages 2026-10-09 (research-rental-competitors.md), dated and linked rel=nofollow.
  * Console prices: official PlayStation Blog, effective 1 May 2026 (disc RM2,799 / Digital RM2,499 / Pro RM3,999).
  * Deposit / delivery fee / "free delivery": KITAMEN has no published policy -> "stated in your quote". Not claimed.
Schema: BlogPosting+FAQPage (parity-checked) + a separate Service block with Offer minPrice in MYR. No AggregateRating (self-serving
reviews on a business's own page are not eligible).

Usage: build_head.py build | apply | verify
"""
import base64
import html
import json
import os
import re
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "results-oct2026"))
from lib import a, check_built, ext, render, url  # noqa: E402
from rental_fix import wa_href  # noqa: E402

RENT = "/private/tmp/claude-501/-Users-hazman-kitamenweb/5a61c6fa-a339-4746-babc-4507fdab05bb/scratchpad/rent"
TODAY = "2026-10-09"
KL, PENANG, JB, BDAY, CORP, MONTHLY, PRICE, RENTBUY, HOWTO, COMPARE = 90765, 91636, 91637, 91205, 88501, 91207, 91206, 91204, 91226, 88492
RACING, VR, SWITCH, PC, BM_HEAD, BM_KL, BM_PENANG_JB, TRACK = 91283, 91639, 91640, 91641, 91532, 91533, 91642, 91310
PORTFOLIO = ext("https://home.kitamen.my/projects", "portfolio")


def nf(href, text):  # competitor / third-party reference: nofollow
    return f'<a href="{href}" target="_blank" rel="nofollow noopener">{text}</a>'


def tbl(head, rows):
    t = ["<table>", "<thead><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead>", "<tbody>"]
    t += ["<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows]
    t += ["</tbody>", "</table>"]
    return "".join(t)


def wa_link(kind, text="Chat with Ki on WhatsApp"):
    return f'<a href="{wa_href(kind)}" target="_blank" rel="noopener">{text}</a>'


ARTS = {}

# ============================================================================================ EN HEAD
ARTS["head_en"] = {
    "pid": 88057, "lang": "en", "cat": None,
    "title": "PS5 Rental Malaysia (2026): From RM800 a Day for Events, Parties and Offices",
    "yoast_title": "PS5 Rental Malaysia from RM800/Day | KITAMEN",
    "kw": "PS5 rental Malaysia",
    "desc": "PS5 rental in Malaysia from RM800 a day: console, two controllers and selected games, with 4K TV packages, delivered and set up by KITAMEN across Malaysia.",
    "month": "Updated October 2026",
    "summary": [
        "PS5 rental from <strong>RM800 per day</strong>: a PlayStation 5, two controllers and selected games. A package with a 4K TV "
        "starts from RM1,500 per day. Final quotes depend on duration, location and add-ons.",
        "Built for events, not living rooms: KITAMEN delivers, sets up and supports the setup for parties, offices, campuses and brand activations.",
        "We rent across Malaysia through KITAMEN’s network. Send your date and venue on WhatsApp and we confirm availability and the price for your area.",
    ],
    "sections": [
        ("Deep Dive: PS5 Rental Packages and Rates", [
            "These are KITAMEN’s starting rates. Daily, weekend and long-term packages are available, and prices vary with duration, location and add-ons.",
            tbl(["Package", "What you get", "From"], [
                ("<strong>PS5 standalone</strong>", "PlayStation 5 console, 2 controllers, selected games", "<strong>RM800 per day</strong>"),
                ("<strong>PS5 + TV</strong>", "Console, 4K TV (40 to 43 inch), controllers and games", "<strong>RM1,500 per day</strong>"),
                ("<strong>Custom PlayPod</strong>", "Full premium setup with add-ons such as VR, racing simulators and multi-screen experiences", "Quoted per event"),
            ]),
            "Every rental uses PlayStation 5 consoles with DualSense controllers and is delivered, set up and supported by KITAMEN’s "
            f"technical team. {wa_link('ps5')} with your date and venue for an exact quote.",
        ]),
        ("Who Rents a PS5 From KITAMEN", [
            "<ul>"
            f"<li>Corporate team-building and family days: {a(CORP, 'PS5 rental for corporate events')}</li>"
            f"<li>Birthday parties, weddings and private events: {a(BDAY, 'PS5 rental for parties')}</li>"
            "<li>Esports tournaments and campus competitions</li>"
            "<li>Brand activations and product launches</li>"
            f"<li>Offices, cafes and lounges that want a console for a month or more: {a(MONTHLY, 'monthly and long-term rental')}</li>"
            "</ul>",
            f"If you only need a bare console at home for a couple of days, home-delivery listings advertise lower daily rates. Our "
            f"{a(PRICE, 'PS5 rental price guide')} shows what we found in the market on 9 October 2026 and why an event setup costs more.",
        ]),
        ("Local Insight: Across Malaysia, Through Our Network", [
            f"KITAMEN rents across Malaysia through its network, so the same packages and the same WhatsApp line cover most of the country. "
            f"The Klang Valley is the easiest place to start ({a(KL, 'PS5 rental in Kuala Lumpur and the Klang Valley')}); we also take "
            f"bookings for {a(PENANG, 'Penang')} and {a(JB, 'Johor Bahru')}.",
            "Tell us the date, the venue and roughly how many players. We recommend a package, confirm availability for your area and send a quote.",
        ]),
        ("How to Book", [
            "<ol>"
            "<li>Message us on WhatsApp with your date, venue and number of players.</li>"
            "<li>We recommend a package and send a quote. Payment and deposit terms are stated in the quote.</li>"
            "<li>KITAMEN delivers, sets up and tests the console on site, and collects it after your event.</li>"
            "</ol>",
            f"Booking 24 to 48 hours ahead is recommended, and earlier for weekends and festive periods. Same-day rental is sometimes possible "
            f"subject to availability. The full walkthrough is in {a(HOWTO, 'how to rent a PS5 in Malaysia')}.",
        ]),
        ("More Than PS5", [
            f"Planning something bigger? KITAMEN also rents {a(RACING, 'racing simulators')}, {a(VR, 'VR')}, "
            f"{a(SWITCH, 'Nintendo Switch and party consoles')} and {a(PC, 'gaming PC and LAN rigs')}, and runs full tournaments. "
            f"Weighing up owning instead? See {a(RENTBUY, 'rent or buy a PS5')}.",
        ]),
        ("The Central Connection", [
            f"KITAMEN is an esports company, not a console shop. It has collaborated with KBS, MDEC and major universities on grassroots "
            f"esports and premium gaming events. See the brands and events we have powered in our {a(TRACK, 'track record')} and on our {PORTFOLIO}.",
        ]),
    ],
    "faq": [
        ("How much does it cost to rent a PS5 in Malaysia?",
         "KITAMEN’s PS5 rental starts from RM800 per day for a console, two controllers and selected games. A package with a 4K TV starts "
         "from RM1,500 per day. Final quotes depend on duration, location and add-ons."),
        ("What is included in a KITAMEN PS5 rental?",
         "A PlayStation 5 console, two controllers and selected games, delivered, set up and supported by KITAMEN’s technical team. The TV "
         "package adds a 4K TV of 40 to 43 inches."),
        ("Do you rent PS5 across Malaysia?",
         "Yes. KITAMEN rents across Malaysia through its network, including the Klang Valley, Penang and Johor Bahru. Send your date and "
         "venue on WhatsApp to confirm availability and the price for your area."),
        ("Can I rent a PS5 with a TV?",
         "Yes. The PS5 and TV package includes the console, a 4K TV of 40 to 43 inches, controllers and games, from RM1,500 per day."),
        ("How far ahead should I book a PS5 rental?",
         "We recommend 24 to 48 hours ahead, and earlier for weekends and festive periods. Same-day rental is sometimes possible, subject to availability."),
        ("Is KITAMEN a home PS5 rental service?",
         "KITAMEN’s rentals are set up for events, parties, offices and campuses. If you only need a bare console at home for a few days, "
         "marketplace and home-delivery listings advertise lower daily rates; KITAMEN is the choice when you want an event setup delivered, "
         "installed and supported."),
    ],
    "cta": f"Ready for a quote? {wa_link('ps5')} with your date, venue and number of players, or",
    "related": [(url(KL), "PS5 Rental in Kuala Lumpur and the Klang Valley"), (url(PRICE), "PS5 Rental Price in Malaysia: What It Costs, and Why"),
                (url(BDAY), "PS5 Rental for Birthday Parties and Private Events"), (url(CORP), "PS5 Rental for Corporate Events in Malaysia"),
                (url(RENTBUY), "Rent or Buy a PS5 in Malaysia?"), (url(BM_HEAD), "Sewa PS5 Malaysia untuk Acara")],
    "flip": "Sewaan PS5 KITAMEN bermula dari RM800 sehari untuk konsol, dua alat kawalan dan permainan terpilih; pakej dengan TV 4K "
            "bermula dari RM1,500 sehari. Kami menghantar, memasang dan menyokong di seluruh Malaysia melalui rangkaian KITAMEN. "
            "Hubungi kami melalui WhatsApp dengan tarikh dan lokasi anda untuk sebut harga.",
    "service": {"name": "PS5 rental in Malaysia", "desc": "PlayStation 5 rental for events, parties, offices and campuses across Malaysia, delivered, set up and supported by KITAMEN.",
                "offers": [("PS5 standalone rental", "800", "Console, 2 controllers and selected games, per day"),
                           ("PS5 and 4K TV rental", "1500", "Console, 4K TV (40 to 43 inch), controllers and games, per day")]},
}

# ============================================================================================ EN PRICE
SEWAPS5 = nf("https://sewaps5.my/", "sewaps5.my")
CILT = nf("https://cilttech.com/", "Cilt Tech")
RENTA = nf("https://rent-my-ps5-now.lovable.app/", "RentaConsole")
GIG = nf("https://www.gigsmore.com/service/ps4-xbox-wii-gaming/", "Gigsmore")
ART = nf("https://artcagerent.com.my/product/playstation-5/", "Artcage Rent")
CARN = nf("https://carnivalgamesrental.my/product/console-game-station", "Carnival Games Rental")
PSBLOG = nf("https://blog.playstation.com/2026/03/27/20260327-ps/", "PlayStation Blog")

ARTS["price_en"] = {
    "pid": 91206, "lang": "en", "cat": None,
    "title": "PS5 Rental Price in Malaysia (2026): What It Costs, and Why",
    "yoast_title": "PS5 Rental Price Malaysia: From RM800 a Day | KITAMEN",
    "kw": "PS5 rental price Malaysia",
    "desc": "What a PS5 rental costs in Malaysia in 2026: KITAMEN from RM800 a day, home-delivery rates from about RM60, and why a delivered event setup costs more.",
    "month": "Updated October 2026",
    "summary": [
        "KITAMEN’s PS5 rental starts from <strong>RM800 per day</strong> (console, two controllers, selected games); a 4K TV package starts from RM1,500 per day.",
        "Rates in Malaysia fall into two bands. Home-delivery listings we checked on 9 October 2026 advertise about RM60 to RM80 per day. "
        "Event rental companies list about RM1,000 per device per day with a TV and crew included.",
        "The gap is what is included: a console at your door, versus a delivered, installed and supported event setup.",
    ],
    "sections": [
        ("Deep Dive: The Two Price Bands", [
            "We checked the rental companies that show up for PS5 rental searches in Malaysia and read the prices on their own sites on 9 October 2026. "
            "Prices change, so confirm before you book.",
            tbl(["Type", "Rate we saw", "What it covers", "Source"], [
                ("Home delivery", "RM70 per day (3 days RM180, 7 days RM400). Delivery from RM10 each way, charged separately", "Console, 1 controller. Own TV required", SEWAPS5),
                ("Home delivery", "PS5 RM70 per day, PS5 Pro RM80 per day. Weekly RM360 (PS5), RM420 (Pro)", "Console. Booking engine with availability", CILT),
                ("Home delivery", "RM60 per day, 2-day minimum", "Console", RENTA),
                ("Event rental", "About RM1,000 per device per day (RM800 for each subsequent day)", "43-inch TV and crew included, per their listings",
                 f"{GIG}, {ART}, {CARN}"),
                ("<strong>KITAMEN</strong>", "<strong>From RM800 per day</strong>; from RM1,500 per day with a 4K TV", "Console, 2 controllers, selected games; delivered, set up and supported by KITAMEN’s technical team", "KITAMEN"),
            ]),
        ]),
        ("Local Insight: Why an Event Setup Costs More", [
            "A home rental is a console handed over: you supply the TV, set it up and run it. An event rental is a working setup. The KITAMEN "
            "rate covers a console with two controllers and selected games, delivered, installed and tested on site by a technical team, "
            "with a 4K TV available as part of the package.",
            f"That is why KITAMEN does not compete on the RM60 to RM80 band. If you only need a console at home for a few days, marketplace and "
            f"home-delivery listings will be cheaper. If you are running a party, an office day, a campus event or a brand activation, "
            f"compare against the event band instead, and see {a(COMPARE, 'how the providers compare')}.",
        ]),
        ("What Moves Your Quote", [
            "<ul><li>How long you rent: a day, a weekend or a month</li><li>How many consoles and controllers you need</li>"
            "<li>Whether a 4K TV or larger screens are part of the setup</li><li>The games you want available</li>"
            "<li>Add-ons such as VR or racing simulators</li><li>Your venue and date, including weekends and festive periods</li></ul>",
            f"Send your details on WhatsApp for an exact figure: {wa_link('ps5')}. Delivery and on-site setup are arranged by KITAMEN’s team and "
            f"confirmed in your quote for your venue and date.",
        ]),
        ("Rent or Buy", [
            f"Sony’s recommended retail prices in Malaysia from 1 May 2026 are RM2,799 for the PS5 with a disc drive, RM2,499 for the Digital "
            f"edition and RM3,999 for the PS5 Pro ({PSBLOG}). Buying makes sense if you will play most days for years. For an event or a "
            f"weekend, renting avoids that upfront cost; the full comparison is in {a(RENTBUY, 'rent or buy a PS5 in Malaysia')}.",
        ]),
    ],
    "faq": [
        ("How much does a PS5 rental cost in Malaysia?",
         "It depends on the type of rental. Home-delivery listings we checked on 9 October 2026 advertise about RM60 to RM80 per day, while "
         "event rental companies list about RM1,000 per device per day. KITAMEN’s event rental starts from RM800 per day, or from RM1,500 per day with a 4K TV."),
        ("Why is event PS5 rental more expensive than home rental?",
         "An event rental includes delivery, installation and technical support, and often a TV. A home rental is usually a console handed "
         "over for you to set up with your own TV."),
        ("What is included in KITAMEN’s PS5 rental price?",
         "The starting rate of RM800 per day covers a PlayStation 5, two controllers and selected games, delivered, set up and supported by "
         "KITAMEN’s team. The 4K TV package starts from RM1,500 per day."),
        ("Is a deposit required to rent a PS5 from KITAMEN?",
         "Deposit and payment terms depend on the package and the number of units, and they are stated in your quote before you confirm. "
         "Ask on WhatsApp for the terms that apply to your booking."),
        ("Is renting a PS5 cheaper than buying one?",
         "For an event or a few days, yes. A new PS5 costs RM2,499 to RM3,999 in Malaysia from 1 May 2026, according to the PlayStation Blog."),
    ],
    "cta": f"Want an exact price for your date and venue? {wa_link('ps5')}, or",
    "related": [(url(HOWTO), "How to Rent a PS5 in Malaysia, Step by Step"), (url(RENTBUY), "Rent or Buy a PS5 in Malaysia?"),
                (url(COMPARE), "PS5 Rental Providers in Malaysia Compared"), (url(KL), "PS5 Rental in Kuala Lumpur and the Klang Valley"),
                (url(MONTHLY), "Monthly PS5 Rental in Malaysia")],
    "flip": "Sewaan PS5 KITAMEN bermula dari RM800 sehari untuk set acara (konsol, dua alat kawalan dan permainan terpilih), dan dari "
            "RM1,500 sehari dengan TV 4K. Penyenaraian penghantaran ke rumah mengiklankan kira-kira RM60 hingga RM80 sehari; syarikat sewaan acara "
            "menyenaraikan kira-kira RM1,000 sehari bagi setiap peranti.",
}

# ============================================================================================ BM HEAD
ARTS["head_bm"] = {
    "pid": 91532, "lang": "ms", "cat": None,
    "title": "Sewa PS5 Malaysia untuk Acara (2026): Dari RM800 Sehari",
    "yoast_title": "Sewa PS5 Malaysia untuk Acara: Dari RM800 | KITAMEN",
    "kw": "sewa ps5 malaysia",
    "desc": "Sewa PS5 di Malaysia dari RM800 sehari: konsol, dua alat kawalan dan permainan terpilih, pakej TV 4K, dihantar dan dipasang oleh KITAMEN untuk majlis dan acara.",
    "month": "Dikemas kini Oktober 2026",
    "summary": [
        "Sewa PS5 dari <strong>RM800 sehari</strong>: konsol PlayStation 5, dua alat kawalan dan permainan terpilih. Pakej dengan TV 4K bermula dari "
        "RM1,500 sehari. Sebut harga akhir bergantung pada tempoh, lokasi dan tambahan.",
        "Dibina untuk acara, bukan untuk ruang tamu: KITAMEN menghantar, memasang dan menyokong persediaan untuk majlis, pejabat, kampus dan aktivasi jenama.",
        "Kami menyewa di seluruh Malaysia melalui rangkaian KITAMEN. Hantar tarikh dan lokasi anda melalui WhatsApp, dan kami sahkan ketersediaan serta harga untuk kawasan anda.",
    ],
    "sections": [
        ("Huraian: Pakej dan Kadar Sewa PS5", [
            "Ini kadar permulaan KITAMEN. Pakej harian, hujung minggu dan jangka panjang boleh didapati, dan harga berbeza mengikut tempoh, lokasi dan tambahan.",
            tbl(["Pakej", "Apa yang anda dapat", "Bermula dari"], [
                ("<strong>PS5 sahaja</strong>", "Konsol PlayStation 5, 2 alat kawalan, permainan terpilih", "<strong>RM800 sehari</strong>"),
                ("<strong>PS5 + TV</strong>", "Konsol, TV 4K (40 hingga 43 inci), alat kawalan dan permainan", "<strong>RM1,500 sehari</strong>"),
                ("<strong>PlayPod Khas</strong>", "Persediaan premium penuh dengan tambahan seperti VR, simulator lumba dan skrin berbilang", "Sebut harga mengikut acara"),
            ]),
            "Setiap sewaan menggunakan konsol PlayStation 5 dengan alat kawalan DualSense, dihantar, dipasang dan disokong oleh pasukan teknikal "
            f"KITAMEN. {wa_link('ps5_bm', 'Hubungi Ki di WhatsApp')} dengan tarikh dan lokasi anda untuk sebut harga tepat.",
        ]),
        ("Siapa yang Menyewa PS5 daripada KITAMEN", [
            "<ul>"
            "<li>Aktiviti pasukan korporat dan hari keluarga</li>"
            f"<li>Majlis hari jadi, perkahwinan dan acara persendirian: {a(91534, 'sewa PS5 majlis hari jadi dan acara')}</li>"
            "<li>Kejohanan esukan dan pertandingan kampus</li>"
            "<li>Aktivasi jenama dan pelancaran produk</li>"
            "<li>Pejabat, kafe dan lounge yang mahukan konsol untuk sebulan atau lebih</li>"
            "</ul>",
            "Hanya perlukan konsol di rumah selama beberapa hari? Penyenaraian penghantaran ke rumah mengiklankan kadar harian yang lebih rendah. "
            "KITAMEN sesuai apabila anda mahukan persediaan acara yang dihantar, dipasang dan disokong.",
        ]),
        ("Pandangan Tempatan: Seluruh Malaysia, Melalui Rangkaian Kami", [
            f"KITAMEN menyewa di seluruh Malaysia melalui rangkaiannya, jadi pakej dan talian WhatsApp yang sama meliputi kebanyakan negara. "
            f"Lembah Klang ialah tempat paling mudah untuk bermula ({a(BM_KL, 'sewa PS5 Kuala Lumpur dan Lembah Klang')}); kami juga menerima "
            f"tempahan untuk {a(BM_PENANG_JB, 'Pulau Pinang dan Johor Bahru')}.",
            "Beritahu kami tarikh, lokasi dan kira-kira berapa ramai pemain. Kami cadangkan pakej, sahkan ketersediaan untuk kawasan anda dan hantar sebut harga.",
        ]),
        ("Cara Menempah", [
            "<ol>"
            "<li>Hantar mesej WhatsApp dengan tarikh, lokasi dan bilangan pemain.</li>"
            "<li>Kami cadangkan pakej dan hantar sebut harga. Syarat bayaran dan deposit dinyatakan dalam sebut harga.</li>"
            "<li>KITAMEN menghantar, memasang dan menguji konsol di lokasi, kemudian mengutipnya selepas acara anda.</li>"
            "</ol>",
            "Tempah 24 hingga 48 jam lebih awal, dan lebih awal lagi untuk hujung minggu serta musim perayaan. Sewaan pada hari yang sama kadangkala "
            "boleh dilakukan, bergantung pada ketersediaan.",
        ]),
        ("Lebih daripada PS5", [
            f"KITAMEN turut menyewa {a(RACING, 'simulator lumba')}, {a(VR, 'VR')}, {a(SWITCH, 'Nintendo Switch dan konsol parti')} serta "
            f"{a(PC, 'PC permainan dan LAN rig')} (halaman dalam bahasa Inggeris), dan menganjurkan kejohanan penuh. Versi bahasa Inggeris halaman ini: "
            f"{a(88057, 'PS5 rental Malaysia')}.",
        ]),
        ("Kaitan KITAMEN", [
            f"KITAMEN ialah syarikat esukan, bukan kedai konsol. Ia pernah bekerjasama dengan KBS, MDEC dan universiti utama dalam acara esukan akar umbi dan "
            f"acara permainan premium. Lihat jenama dan acara yang kami jayakan dalam {a(TRACK, 'rekod prestasi')} kami (dalam bahasa Inggeris).",
        ]),
    ],
    "faq": [
        ("Berapakah harga sewa PS5 di Malaysia?",
         "Sewaan PS5 KITAMEN bermula dari RM800 sehari untuk konsol, dua alat kawalan dan permainan terpilih. Pakej dengan TV 4K bermula dari "
         "RM1,500 sehari. Sebut harga akhir bergantung pada tempoh, lokasi dan tambahan."),
        ("Apa yang termasuk dalam sewaan PS5 KITAMEN?",
         "Konsol PlayStation 5, dua alat kawalan dan permainan terpilih, dihantar, dipasang dan disokong oleh pasukan teknikal KITAMEN. "
         "Pakej TV menambah TV 4K berukuran 40 hingga 43 inci."),
        ("Adakah anda menyewa PS5 di seluruh Malaysia?",
         "Ya. KITAMEN menyewa di seluruh Malaysia melalui rangkaiannya, termasuk Lembah Klang, Pulau Pinang dan Johor Bahru. Hantar tarikh dan "
         "lokasi anda melalui WhatsApp untuk mengesahkan ketersediaan dan harga bagi kawasan anda."),
        ("Bolehkah saya menyewa PS5 bersama TV?",
         "Boleh. Pakej PS5 dan TV merangkumi konsol, TV 4K berukuran 40 hingga 43 inci, alat kawalan dan permainan, dari RM1,500 sehari."),
        ("Berapa awal saya perlu menempah sewaan PS5?",
         "Kami cadangkan 24 hingga 48 jam lebih awal, dan lebih awal untuk hujung minggu serta musim perayaan. Sewaan pada hari yang sama kadangkala "
         "boleh dilakukan, bergantung pada ketersediaan."),
        ("Adakah KITAMEN menyewa PS5 untuk kegunaan di rumah?",
         "Sewaan KITAMEN disediakan untuk acara, majlis, pejabat dan kampus. Jika anda hanya perlukan konsol kosong di rumah selama beberapa hari, "
         "penyenaraian pasaran dan penghantaran ke rumah mengiklankan kadar harian yang lebih rendah; KITAMEN sesuai apabila anda mahukan persediaan "
         "acara yang dihantar, dipasang dan disokong."),
    ],
    "cta": f"Mahu sebut harga? {wa_link('ps5_bm', 'Hubungi Ki di WhatsApp')} dengan tarikh, lokasi dan bilangan pemain anda, atau",
    "related": [(url(BM_KL), "Sewa PS5 Kuala Lumpur dan Lembah Klang"), (url(91534), "Sewa PS5 untuk Majlis Hari Jadi dan Acara"),
                (url(BM_PENANG_JB), "Sewa PS5 di Pulau Pinang dan Johor Bahru"), (url(88057), "PS5 Rental Malaysia (English)")],
    "flip": "KITAMEN’s PS5 rental starts from RM800 per day for a console, two controllers and selected games, and from RM1,500 per day with a "
            "4K TV. It is built for events, parties, offices and campuses, delivered, set up and supported across Malaysia through KITAMEN’s network.",
}


def service_block(art, perma):
    s = art["service"]
    return json.dumps({
        "@context": "https://schema.org", "@type": "Service", "name": s["name"], "serviceType": "Video game console rental",
        "description": s["desc"], "url": perma,
        "provider": {"@type": "Organization", "name": "KITAMEN", "url": "https://kitamen.my", "telephone": "+60122847011"},
        "areaServed": {"@type": "Country", "name": "Malaysia"},
        "offers": [{"@type": "Offer", "name": n, "description": d, "priceCurrency": "MYR",
                    "priceSpecification": {"@type": "PriceSpecification", "minPrice": p, "priceCurrency": "MYR"}}
                   for n, p, d in s["offers"]],
    }, ensure_ascii=False, indent=2)


def build():
    problems = []
    for k, art in ARTS.items():
        raw = open(f"{RENT}/{art['pid']}.html").read()
        ld = json.loads(re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', raw, re.S).group(1))
        art["perma"] = url(art["pid"])  # older JSON-LD (FAQPage-only) has no mainEntityOfPage; the live permalink is the truth
        art["slug"] = art["perma"].rstrip("/").split("/")[-1]
        art["og"] = ld.get("image") or f"https://kitamen.my/wp-content/uploads/2026/10/{art['slug']}-og.png"  # old posts have none; attach_og uploads + syncs it
        y, m_, d_ = art["perma"].split("/")[3:6]
        art["published"] = f"{y}-{m_}-{d_}"
        art["modified"] = TODAY
        h = render(art)
        if art.get("service"):
            h += "\n\n<!-- JSON-LD: Service -->\n<script type=\"application/ld+json\">\n" + service_block(art, art["perma"]) + "\n</script>"
        art["html"] = h
        problems += check_built(k, art)
        if len(art["yoast_title"]) > 60:
            problems.append(f"{k}: yoast title {len(art['yoast_title'])}")
        left = re.findall(r"RM ?150|refundable|leading|free delivery|percuma", h, re.I)
        if left:
            problems.append(f"{k}: leftover claim {left}")
    json.dump(ARTS, open(os.path.join(HERE, "articles_head.json"), "w"), ensure_ascii=False, indent=1)
    for k, art in ARTS.items():
        print(f"{k:9s} #{art['pid']} desc={len(art['desc'])} faq={len(art['faq'])} html={len(art['html'])}B title={art['title'][:60]!r}")
    if problems:
        print("\nBUILD GATES FAILED:\n - " + "\n - ".join(problems))
        sys.exit(1)
    print("\nbuild gates clean -> articles_head.json")


if __name__ == "__main__":
    {"build": build}[sys.argv[1]]()
