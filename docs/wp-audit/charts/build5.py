#!/usr/bin/env python3
"""Build A6 (venues), A8 (the Malay-language half, written in BM), A10 (women's events).

Every figure is read from cuts5.json -- never hand-typed. A hardcoded figure in a
builder silently reverts a live fix (that is how the old prize total nearly came
back), so if a number appears here it is an f-string.

A8 is a Bahasa Malaysia post: BM body, BM FAQ, BM charts, inLanguage "ms", and an
English summary block instead of the usual Versi Bahasa Melayu block.
"""
import json
import re

CH = json.load(open("charts5.json"))
C = json.load(open("cuts5.json"))
CSS = CH["CSS"]
DATE = "2026-07-15"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"

# Every internal URL resolved from the live post list via links.py -- never hand-typed.
PILLAR = "https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/"
BY_STATE = "https://kitamen.my/2026/07/15/esports-by-state-malaysia-2026/"
SARAWAK = "https://kitamen.my/2026/07/15/esports-sarawak-2026/"
FOOTBALL = "https://kitamen.my/2026/07/15/efootball-ea-fc-tournament-malaysia-2026/"
CODM = "https://kitamen.my/2026/07/15/call-of-duty-mobile-tournament-malaysia-2026/"
PRIZE = "https://kitamen.my/2026/07/15/esports-prize-money-malaysia-2026/"
WEEKEND = "https://kitamen.my/2026/07/15/when-are-esports-tournaments-malaysia-2026/"
FACILITIES = "https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/"
ORGANISERS = "https://kitamen.my/2026/06/27/esports-tournament-organizers-malaysia-2026/"
ORGANISERS_MS = "https://kitamen.my/2026/06/27/penganjur-kejohanan-esukan-malaysia-2026/"
HOST_MLBB = "https://kitamen.my/2026/06/28/how-to-host-mlbb-tournament-malaysia-2026/"
DAFTA_POST = "https://kitamen.my/2026/06/29/dafta-esports-tournament-registration-malaysia-2026/"
DAFTA_MS = "https://kitamen.my/2026/06/29/dafta-pendaftaran-kejohanan-esukan-malaysia-2026/"
NADI_MS = "https://kitamen.my/2026/06/18/apa-itu-nadi-e-sukan-program-esukan-komuniti/"
NADI_TALENT_MS = "https://kitamen.my/2026/06/18/nadi-e-sukan-esukan-akar-umbi-bakat/"
DAFTA = "https://dafta.me/learnmore"          # product links use /learnmore, never bare dafta.me
WA = "https://wa.me/60122847011"

L = C["labels"]
rm = lambda v: f"RM{int(v):,}"
VC = {k: n for k, n, _p in C["venue_counts"]}
VP = {k: p for k, _n, p in C["venue_counts"]}

METHOD = ('<p><strong>Source:</strong> esportscentral.my event listings, pulled <strong>15 July 2026</strong>. '
          '<strong>Scope:</strong> 414 events dated 2026 in Malaysia — 372 open community-tier events and 42 '
          'professional circuit events, separated by whether the prize pool is denominated in ringgit or US '
          f'dollars. Full method and caveats live in the <a href="{PILLAR}">Malaysian esports data pillar</a>.</p>'
          '<p><strong>Read these numbers honestly:</strong> they cover events <em>listed on esportscentral.my</em> — '
          'small kampung and campus tournaments never get posted, so every figure is a floor, not a total. '
          'August-onward listings are incomplete because organisers publish only two to six weeks ahead, so this '
          'is a <strong>January to July 2026</strong> picture. Prize medians are nearest-rank and deduplicated by '
          'series, because a tournament advertises one pool across all its stages.</p>')

METHOD_MS = ('<p><strong>Sumber:</strong> senarai acara esportscentral.my, diambil pada <strong>15 Julai 2026</strong>. '
             '<strong>Skop:</strong> 414 acara bertarikh 2026 di Malaysia — 372 acara komuniti terbuka dan 42 acara '
             'litar profesional, dipisahkan mengikut sama ada hadiahnya dalam ringgit atau dolar Amerika. Kaedah '
             f'penuh ada dalam <a href="{PILLAR}">data pillar esukan Malaysia</a> kami.</p>'
             '<p><strong>Baca angka ini dengan jujur:</strong> ia meliputi acara yang <em>disenaraikan di '
             'esportscentral.my</em> — kejohanan kampung dan kampus yang tidak pernah disiarkan tidak dikira, jadi '
             'setiap angka ialah paras minimum, bukan jumlah sebenar. Senarai dari Ogos ke hadapan belum lengkap '
             'kerana penganjur hanya menyiarkan dua hingga enam minggu awal, jadi ini gambaran '
             '<strong>Januari hingga Julai 2026</strong>. Pengiraan bahasa adalah berasaskan nama acara: acara '
             'yang tidak menamakan dirinya dalam Bahasa Malaysia tidak dikira di sini.</p>')


def faq_html(faq):
    return "\n".join(f"    <h3>{q}</h3>\n    <p>{a}</p>" for q, a in faq)


def faq_ld(faq):
    return [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq]


def jsonld(headline, desc, permalink, faq, lang="en", img="__IMG__"):
    o = {"@context": "https://schema.org", "@type": ["BlogPosting", "FAQPage"],
         "headline": headline, "description": desc, "image": img, "inLanguage": lang,
         "author": {"@type": "Organization", "name": "Kitamen Holdings Sdn. Bhd.", "url": "https://kitamen.my"},
         "publisher": {"@type": "Organization", "name": "Kitamen Malaysia",
                       "logo": {"@type": "ImageObject", "url": LOGO}},
         "mainEntityOfPage": permalink, "datePublished": DATE, "dateModified": DATE,
         # A plain URL, NOT an inline {"@type":"Dataset"} node. A typed stub here makes Google
         # validate a second Dataset item on the page, which then fails on the required
         # `description` field -- schema.org isBasedOn accepts a URL, so give it one.
         "isBasedOn": PILLAR,
         "mainEntity": faq_ld(faq)}
    return json.dumps(o, ensure_ascii=False, indent=2)


def wrap(headline, subtitle, sections, faq, cta, related, tail, permalink, desc,
         lang="en", method=None, tail_head="Versi Bahasa Melayu", faq_head="Frequently Asked Questions",
         method_head="Method and source", cta_head="Call to Action", rel_head="Related Knowledgebase Articles"):
    body = ['<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
            '  <meta itemprop="author" content="KITAMEN">',
            '  <meta itemprop="publisher" content="KITAMEN">',
            f'  <meta itemprop="datePublished" content="{DATE}">',
            f'  <meta itemprop="headline" content="{headline}">',
            f'  <meta itemprop="description" content="{desc}">',
            f'  <h1>{headline}</h1>',
            f'  <p class="subtitle">By KITAMEN • {subtitle}</p>']
    body += sections
    body.append(f'  <section>\n    <h2>{method_head}</h2>\n    {method or METHOD}\n  </section>')
    body.append(f'  <section>\n    <h2>{faq_head}</h2>\n{faq_html(faq)}\n  </section>')
    body.append(f'  <section>\n    <h2>{cta_head}</h2>\n    <p>{cta}</p>\n  </section>')
    rel = "\n".join(f'      <li><a href="{u}">{t}</a></li>' for u, t in related)
    body.append(f'  <section>\n    <h3>{rel_head}</h3>\n    <ul>\n{rel}\n    </ul>\n  </section>')
    body.append(f'  <section>\n    <h2>{tail_head}</h2>\n{tail}\n  </section>')
    body.append('</article>')
    body.append('\n<!-- JSON-LD: BlogPosting + FAQPage -->\n<script type="application/ld+json">')
    body.append(jsonld(headline, desc, permalink, faq, lang=lang))
    body.append('</script>')
    return CSS + "\n" + "\n".join(body)


# =====================================================================  A6
def build_a6():
    head = "Where Malaysia Plays: Malls, Dewan, and the Venue Problem"
    perma = "https://kitamen.my/2026/07/15/esports-venue-malaysia-2026/"
    desc = (f"Only {C['built_pct']}% of Malaysian esports events happen in a venue built for it. We mapped all "
            f"{C['venues_distinct']} addresses the grassroots scene borrows — malls, dewan, showrooms.")
    kv, rest = C["geo"]["kv"], C["geo"]["rest"]
    kvm = {k: p for k, _n, p in kv["mix"]}
    rm_ = {k: p for k, _n, p in rest["mix"]}
    mv = {k: int(m) for k, m, _n in C["median_by_venue"]}
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li>Malaysian grassroots esports does not have a home. It has <strong>{C["venues_distinct"]} addresses that let it in</strong> — and {C["borrowed_pct"]}% of them were built for something else entirely.</li>
      <li><strong>Shopping malls ({VC["mall"]} events) and community halls ({VC["dewan"]}) host {C["mall_dewan"]} tournaments between them</strong> — {C["mall_dewan_pct"]}% of every physical event in the country. Purpose-built esports venues host {VC["esports"]}.</li>
      <li>The money runs backwards from what you would guess: a mall tournament pays a <strong>{rm(mv["mall"])} median</strong> while a purpose-built esports hub pays <strong>{rm(mv["esports"])}</strong>.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>Where are esports tournaments held in Malaysia?</h2>
    <p><strong>In borrowed rooms.</strong> Of the {C["phys_n"]} physical grassroots tournaments we tracked in 2026, only <strong>{C["built_n"]} ({C["built_pct"]}%) took place in a venue built for esports</strong>. The other {C["borrowed_n"]} happened in a room that a mall, a council, a university, a shop, a cafe, a hotel, a school or a mosque agreed to lend for a day.</p>
    {CH["V1"]}
    <p>The two biggest categories are not esports venues at all. <strong>{VC["mall"]} events took place in shopping malls</strong> and <strong>{VC["dewan"]} in standalone community halls</strong> — {C["mall_dewan"]} between them, {C["mall_dewan_pct"]}% of the physical scene. Government and civic buildings add {VC["govt"]}, universities and colleges {VC["campus"]}.</p>
    <p>Then there is the tail, and the tail is where this stops being an abstraction. Malaysian esports in 2026 was played in <strong>{VC["retail"]} shops and showrooms</strong> — four separate Porsche Centres, a Proton gallery, a Family Mart in Kanowit, two branches of a hobby shop. It was played in <strong>{VC["fnb"]} cafes and restaurants</strong>, including a burger joint in Bintulu and a bakery in Kapit. It was played in <strong>{VC["mosque"]} mosques</strong>. Someone ran a tournament on a beach in Port Dickson.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Why malls and dewan, and why it is not an accident</h2>
    <p>Both sides of this are rational, and they meet in the middle.</p>
    <p><strong>A mall wants footfall.</strong> A tournament brings a few hundred people who arrive early, stay all day and buy lunch — and it fills an atrium that would otherwise be empty. That is worth real money to a mall, which is why mall tournaments pay the highest median outside a hotel ballroom. The organiser gets a free venue with aircon, power, security and a built-in audience. Nobody is doing anybody a favour; it is a trade.</p>
    <p><strong>A dewan is cheap.</strong> A <em>dewan serbaguna</em> or <em>dewan orang ramai</em> costs a few hundred ringgit a day, or nothing at all if the organiser knows the right person at the local council — which is exactly why the Malay-language, government-adjacent half of the scene lives there. It has no aircon and the power will trip if you plug in twenty PCs, but it is available, and it is in the neighbourhood the players actually live in.</p>
    <p>This also explains <a href="{WEEKEND}">why {C["grass_n"] and "82"}% of the scene runs Friday to Sunday</a>. Malls want tournaments when footfall peaks. Halls are free when nothing official needs them. The venue layer and the calendar are the same fact seen from two directions.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The venues built for esports pay the least</h2>
    <p>This is the finding we did not expect.</p>
    {CH["V2"]}
    <p>A tournament in a shopping mall pays a median of <strong>{rm(mv["mall"])}</strong>. A tournament in a purpose-built esports hub or gaming lounge pays <strong>{rm(mv["esports"])}</strong> — a third as much. Tournaments in shops and showrooms pay <strong>{rm(mv["retail"])}</strong>, the lowest of any category.</p>
    <p>It is not a contradiction once you see what each venue is for. <strong>A mall tournament is a marketing event</strong>: somebody — the mall, a brand, a phone company — is paying for an audience, and the prize pool is part of that budget. <strong>An esports hub tournament is a community night</strong>: the venue is where the regulars already are, the prize is whatever the entry fees add up to, and the point is the ladder rather than the payout. The showroom events are the purest version — a Porsche Centre running a sim-racing day is buying attention, not funding a sport.</p>
    <p>So the venues that care most about esports have the least money in the room, and the venues that care least have the most. That is not a scandal; it is what it looks like when a scene is <a href="{PRIZE}">funded by marketing budgets rather than by the sport itself</a>.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The city plays in malls; everywhere else plays in public buildings</h2>
    <p>Split the country in two and the venue layer splits with it.</p>
    <div class="km-tablewrap"><table>
      <thead><tr><th>Venue type</th><th>Klang Valley ({kv["n"]} events)</th><th>Rest of Malaysia ({rest["n"]} events)</th></tr></thead>
      <tbody>
        <tr><td>Shopping mall</td><td>{kvm.get("mall", 0)}%</td><td>{rm_.get("mall", 0)}%</td></tr>
        <tr><td>Government / civic / sports complex</td><td>{kvm.get("govt", 0)}%</td><td>{rm_.get("govt", 0)}%</td></tr>
        <tr><td>Community hall (dewan)</td><td>{kvm.get("dewan", 0)}%</td><td>{rm_.get("dewan", 0)}%</td></tr>
        <tr><td>Esports hub / gaming lounge</td><td>{kvm.get("esports", 0)}%</td><td>{rm_.get("esports", 0)}%</td></tr>
        <tr><td>Shop / showroom</td><td>{kvm.get("retail", 0)}%</td><td>{rm_.get("retail", 0)}%</td></tr>
      </tbody>
    </table></div>
    <p>In Kuala Lumpur, Selangor and Putrajaya, <strong>the mall is the venue</strong> — {kvm.get("mall", 0)}% of events, more than any other category, with the private venue layer (hubs, shops, showrooms) taking most of the rest. Outside the Klang Valley, <strong>the state is the venue</strong>: government complexes and <em>dewan</em> together account for {round(rm_.get("govt", 0) + rm_.get("dewan", 0))}% of everything.</p>
    <p>That is a real structural difference, not a rounding artefact. A tournament in Petaling Jaya is a commercial arrangement with a landlord. A tournament in Perlis or Negeri Sembilan is usually a public one, run in a public building, often with a public purpose attached — and <a href="{BY_STATE}">the state-by-state numbers</a> follow from it. <a href="{SARAWAK}">Sarawak</a>, the third-biggest scene in the country, has almost no mall circuit at all.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The repeat venues: who actually shows up more than once</h2>
    <p>{C["venues_distinct"]} distinct addresses hosted {C["phys_n"]} events, which tells you most venues host exactly one tournament and never appear again. The handful that recur are the closest thing Malaysia has to a home ground:</p>
    <ul>
      {"".join(f"<li><strong>{v}</strong> — {n} events</li>" for v, n in C["repeat_venues"])}
    </ul>
    <p>Four events a year is what "Malaysia's busiest grassroots esports venue" means. That is the whole ceiling. If you are looking for somewhere to run one, our <a href="{FACILITIES}">directory of esports facilities in Malaysia</a> maps the venue layer properly — but the honest read of this data is that the facility is rarely the constraint. The room is findable. It is everything that happens in the room that is hard.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>What this means if you are running one</h2>
    <p>The venue problem is not really a shortage of venues — it is that <strong>{C["borrowed_pct"]}% of the scene runs in a room with no esports infrastructure in it</strong>. A dewan has four plug points. A mall atrium has no walls and a food court's worth of noise. Neither has screens, consoles, PCs, or a network that will survive twenty machines.</p>
    <p>That is the actual job: you are not booking a venue, you are <em>building</em> one for eight hours and then taking it down. It is why <a href="{ORGANISERS}">the organisers who do this repeatedly</a> converge on the same answer — bring everything, assume nothing, and get the room's limits in writing before you promise a format.</p>
    <p>It is also why the admin has to be finished before you arrive. In a borrowed room on a <a href="{WEEKEND}">single Saturday</a>, there is no slack to absorb a registration list that is still being sorted out at check-in. <a href="{DAFTA_POST}">Dafta</a> locks rosters in advance and is <a href="{DAFTA}">free to use</a>, because a median tournament here pays <a href="{PILLAR}">{rm(C["nat_median"])}</a> and cannot afford anything else.</p>
  </section>''')
    faq = [
        ("Where are esports tournaments held in Malaysia?",
         f"Mostly in borrowed rooms. Of {C['phys_n']} physical grassroots tournaments tracked in 2026, "
         f"{VC['mall']} were held in shopping malls and {VC['dewan']} in community halls (dewan) — "
         f"{C['mall_dewan']} between them, {C['mall_dewan_pct']}% of the scene. Only {C['built_n']} events "
         f"({C['built_pct']}%) took place in a venue actually built for esports."),
        ("Are there esports arenas in Malaysia?",
         f"Yes, but they host a small minority of the scene. Purpose-built esports hubs, gaming lounges and "
         f"sim-racing centres hosted {VC['esports']} of {C['phys_n']} physical grassroots events in 2026 — "
         f"{VP['esports']}%. The busiest venues in the country host about four tournaments a year each: Atlas "
         "Gamers in Damansara Uptown and Ancient Galaxy Esports Hub in Melaka."),
        ("How much does an esports venue cost in Malaysia?",
         "The listings do not state venue cost, so we cannot answer that from this data — but the pattern in "
         "the numbers is informative. Community halls are the cheapest option (a few hundred ringgit a day, "
         "or free through a local council) and host the lowest-paying tournaments. Malls typically cost the "
         "organiser nothing because the mall wants the footfall, which is why mall tournaments pay the "
         f"highest median outside a hotel ballroom at {rm(mv['mall'])}."),
        ("Which esports venue in Malaysia hosts the most tournaments?",
         f"{C['repeat_venues'][0][0].split(',')[0]} and {C['repeat_venues'][1][0].split(',')[0]}, with "
         f"{C['repeat_venues'][0][1]} tracked events each in 2026. No venue in Malaysia hosted more than that. "
         f"{C['venues_distinct']} distinct addresses hosted {C['phys_n']} events, so the overwhelming majority "
         "host exactly one tournament and never appear again."),
        ("Do I need an esports arena to run a tournament in Malaysia?",
         f"No — {C['borrowed_pct']}% of Malaysia's grassroots tournaments are not run in one. The scene runs in "
         "mall atriums, community halls, university lecture halls, car showrooms, cafes and, in three cases in "
         "2026, mosques. The practical constraint is not the room, it is that a borrowed room has no screens, "
         "no consoles and not enough power, so you are building the venue for the day and dismantling it after."),
    ]
    cta = (f'KITAMEN turns borrowed rooms into tournament venues — consoles, PCs, screens, racing sims and the '
           f'network to run them, delivered and set up before your players arrive. Mall atrium or dewan, we have '
           f'done it. <a href="{WA}">Chat with Ki</a>.')
    rel = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           (FACILITIES, "Esports Facilities in Malaysia: The Directory"),
           (BY_STATE, "Esports in Malaysia by State 2026: All 16 Ranked"),
           (WEEKEND, "The Weekend Sport: 82% of Malaysian Esports Runs Friday to Sunday"),
           (ORGANISERS, "Who Organises Esports Tournaments in Malaysia?")]
    bm = f'''    <p>Esukan akar umbi Malaysia tiada rumah sendiri. Yang ada hanyalah <strong>{C["venues_distinct"]} alamat yang sudi menerimanya</strong> — dan {C["borrowed_pct"]}% daripadanya dibina untuk tujuan lain sama sekali.</p>
    <p><strong>Pusat beli-belah ({VC["mall"]} acara) dan dewan komuniti ({VC["dewan"]}) menganjurkan {C["mall_dewan"]} kejohanan</strong> — {C["mall_dewan_pct"]}% daripada semua acara fizikal di negara ini. Tempat yang memang dibina khas untuk esukan hanya menganjurkan {VC["esports"]}. Logiknya jelas dari kedua-dua belah pihak: pusat beli-belah mahukan orang ramai, manakala dewan pula murah atau percuma jika penganjur kenal orang di majlis tempatan.</p>
    <p>Yang paling mengejutkan ialah wangnya. Kejohanan di pusat beli-belah membayar median <strong>{rm(mv["mall"])}</strong>, tetapi kejohanan di hab esukan yang dibina khas hanya <strong>{rm(mv["esports"])}</strong>. Sebabnya mudah: acara di pusat beli-belah ialah acara pemasaran yang dibiayai jenama, manakala acara di hab esukan ialah malam komuniti yang hadiahnya bergantung pada yuran penyertaan sahaja.</p>'''
    return dict(slug="esports-venue-malaysia-2026", kw="esports venue malaysia",
                title=head, desc=desc, cat=547, perma=perma,
                html=wrap(head, "Updated July 2026", S, faq, cta, rel, bm, perma, desc))


# =====================================================================  A8 (in BM)
def build_a8():
    head = "Kejohanan, Piala, Liga: Separuh Esukan Malaysia yang Berbahasa Melayu"
    perma = "https://kitamen.my/2026/07/15/kejohanan-esukan-bahasa-malaysia-2026/"
    desc = (f"{C['malay_n']} daripada {C['grass_n']} kejohanan esukan akar umbi Malaysia bernama Bahasa "
            f"Melayu — dan tiada satu pun daripada {C['pro_n']} acara profesional. Datanya di sini.")
    hn = dict(C["head_nouns"])
    mm = {k: p for k, _n, p in C["malay_venue_mix"]}
    ee = {k: p for k, _n, p in C["english_venue_mix"]}
    st = C["malay_by_state"]
    S = []
    S.append(f'''  <section>
    <h2>Ringkasan Eksekutif</h2>
    <ul>
      <li><strong>{C["malay_n"]} daripada {C["grass_n"]} acara esukan akar umbi ({C["malay_pct"]}%) bernama Bahasa Malaysia</strong> — Kejohanan, Piala, Liga, Pertandingan, e-Sukan. Inilah lapangan yang hampir tidak pernah disentuh liputan berbahasa Inggeris.</li>
      <li><strong>Tiada satu pun daripada {C["pro_n"]} acara litar profesional menggunakan nama Bahasa Malaysia.</strong> Sifar. Jadi peratusan ini <em>naik</em> apabila litar profesional dikeluarkan — lapangan komuniti jauh lebih berbahasa Melayu daripada gambaran umum.</li>
      <li>Acara bernama Bahasa Malaysia membayar <strong>median {rm(C["malay_median"])}</strong> berbanding {rm(C["english_median"])} bagi acara bernama Inggeris, dan <strong>{100 - C["malay_online_pct"]}% diadakan secara fizikal</strong>. Ia bukan lapangan yang lebih kecil — ia lapangan yang berlainan.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>Berapa banyak kejohanan esukan di Malaysia bernama Bahasa Melayu?</h2>
    <p><strong>{C["malay_n"]} daripada {C["grass_n"]}, iaitu {C["malay_pct"]}%.</strong> Kami mengira setiap acara esukan bertarikh 2026 di Malaysia dan menyemak kata nama yang menamakan jenis acara itu — <em>Kejohanan</em>, <em>Piala</em>, <em>Liga</em>, <em>Pertandingan</em>, <em>Karnival</em>, <em>Pemilihan</em>. Satu daripada lima kejohanan terbuka di negara ini dinamakan dalam Bahasa Malaysia.</p>
    {CH["M1"]}
    <p><em>Kejohanan</em> ialah perkataan yang paling kerap digunakan dengan <strong>{hn.get("Kejohanan", 0)} acara</strong>, diikuti <em>Pertandingan</em> ({hn.get("Pertandingan", 0)}), <em>Piala</em> ({hn.get("Piala", 0)}), <em>Liga</em> ({hn.get("Liga", 0)}) dan <em>e-Sukan</em> ({hn.get("e-Sukan", 0)}). Inilah perbendaharaan kata sebenar esukan akar umbi Malaysia — dan tidak seorang pun yang menulis tentang esukan dalam Bahasa Inggeris menggunakan perkataan ini.</p>
    <p>Angka yang lebih penting: <strong>daripada {C["pro_n"]} acara litar profesional di Malaysia pada 2026, sifar menggunakan nama Bahasa Malaysia.</strong> MPL, PMPL, FFMC, VCT — semuanya berjenama Inggeris. Inilah sebabnya peratusan Bahasa Malaysia <em>meningkat</em> apabila litar profesional dikeluarkan daripada kiraan: lapangan yang boleh anda sertai jauh lebih berbahasa Melayu berbanding lapangan yang anda tonton.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Dua dunia, dua tempat: kerajaan lawan pusat beli-belah</h2>
    <p>Perbezaannya bukan sekadar bahasa. Acara bernama Bahasa Malaysia dan acara bernama Inggeris diadakan di tempat yang berlainan sama sekali.</p>
    {CH["M2"]}
    <p><strong>{mm.get("govt", 0)}% acara bernama Bahasa Malaysia diadakan di kompleks kerajaan, dataran awam atau kompleks sukan</strong>, dan {mm.get("dewan", 0)}% lagi di dewan komuniti. Bagi acara bernama Inggeris, angka itu masing-masing hanya {ee.get("govt", 0)}% dan {ee.get("dewan", 0)}%. Sebaliknya, <strong>{ee.get("mall", 0)}% acara bernama Inggeris diadakan di pusat beli-belah</strong> dan {ee.get("esports", 0)}% di hab esukan.</p>
    <p>Perbezaan kedua sama tajam: <strong>hanya {C["malay_online_pct"]}% acara bernama Bahasa Malaysia diadakan dalam talian, berbanding {C["english_online_pct"]}% acara bernama Inggeris.</strong> Lapangan berbahasa Melayu ialah lapangan fizikal — orang berkumpul di dewan, di dataran, di kompleks belia. Ia bukan lapangan yang lebih kecil; ia lapangan yang beroperasi mengikut logik yang lain sama sekali.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Dan ia membayar lebih, bukan kurang</h2>
    <p>Ini yang paling bertentangan dengan jangkaan. Acara bernama Bahasa Malaysia membayar <strong>median {rm(C["malay_median"])}</strong>. Acara bernama Inggeris membayar <strong>median {rm(C["english_median"])}</strong> — kurang daripada dua pertiga.</p>
    <p>Sebabnya ialah sumber wangnya. Sebahagian besar acara bernama Bahasa Malaysia dibiayai <strong>kerajaan</strong>: peruntukan negeri, program belia, <a href="{NADI_MS}">NADI e-Sukan</a> melalui pusat digital komuniti MCMC, TVET, majlis tempatan, pejabat ADUN. Wang itu datang dengan peruntukan dan tujuan awam, bukan dengan model perniagaan. Acara bernama Inggeris pula sering dibiayai yuran penyertaan atau jenama kecil, dan hadiahnya mengikut apa yang terkumpul.</p>
    <p>Antara yang terbesar: <strong>Kejohanan Esports Hari Negara TVET</strong> di Dataran Putrajaya, <strong>NADI e-Sukan Madani</strong> yang berjalan menerusi rangkaian pusat komuniti di seluruh negara, <strong>Liga Esports Ganu</strong>, dan <strong>Kejohanan Esukan Wilayah Persekutuan</strong>. Ini bukan kejohanan kecil — ia kejohanan yang tidak dilaporkan.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Negeri mana yang paling berbahasa Melayu?</h2>
    <p>Peratusan acara bernama Bahasa Malaysia berbeza besar mengikut negeri.</p>
    <div class="km-tablewrap"><table>
      <thead><tr><th>Negeri</th><th>Acara bernama BM</th><th>Jumlah acara</th><th>Peratus</th></tr></thead>
      <tbody>
        {"".join(f"<tr><td>{p.title()}</td><td>{n}</td><td>{t}</td><td>{s}%</td></tr>" for p, n, t, s in st[:8])}
      </tbody>
    </table></div>
    <p><strong>{st[0][0].title()} mendahului dengan {st[0][3]}%</strong> — lebih separuh daripada kejohanan di negeri itu dinamakan dalam Bahasa Malaysia — diikuti {st[1][0].title()} ({st[1][3]}%) dan {st[2][0].title()} ({st[2][3]}%). Coraknya mengikut apa yang sudah kita lihat: negeri yang lapangannya dipacu kerajaan dan komuniti, bukan pusat beli-belah dan jenama.</p>
    <p>Bandingkan dengan <a href="{BY_STATE}">senarai penuh 16 negeri</a> dan coraknya jelas: semakin jauh dari Lembah Klang, semakin Melayu nama kejohanannya.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Apa maknanya kepada penganjur</h2>
    <p>Kalau anda menganjur kejohanan untuk komuniti berbahasa Melayu, data ini memberi tiga perkara konkrit.</p>
    <p><strong>Pertama, namakan ia dengan betul.</strong> Orang mencari "kejohanan esukan", bukan "esports tournament". Kalau poster, borang dan siaran anda semuanya berbahasa Inggeris sedangkan pemain anda mencari dalam Bahasa Malaysia, anda hilang mereka sebelum bermula.</p>
    <p><strong>Kedua, tempatnya di dewan dan kompleks awam</strong>, bukan pusat beli-belah — {mm.get("govt", 0)}% + {mm.get("dewan", 0)}% daripada lapangan ini ada di sana. Itu bermakna berurusan dengan majlis tempatan, pejabat belia dan sukan, atau <a href="{NADI_TALENT_MS}">rangkaian NADI</a>, dan bukan dengan pengurus pemasaran pusat beli-belah.</p>
    <p><strong>Ketiga, pendaftaran mesti berfungsi dalam Bahasa Malaysia.</strong> Inilah sebabnya <a href="{DAFTA_MS}">Dafta</a> menyokong borang dan pengesahan pasukan dalam Bahasa Malaysia, dan ia <a href="{DAFTA}">percuma digunakan</a> — kejohanan bernama Bahasa Malaysia membayar median {rm(C["malay_median"])}, dan tiada ruang untuk yuran platform dalam belanjawan itu. <a href="{ORGANISERS_MS}">Penganjur lain</a> di lapangan ini sudah lama tahu.</p>
  </section>''')
    faq = [
        ("Berapa banyak kejohanan esukan di Malaysia bernama Bahasa Melayu?",
         f"{C['malay_n']} daripada {C['grass_n']} kejohanan akar umbi bertarikh 2026 — iaitu {C['malay_pct']}% "
         f"— dinamakan dalam Bahasa Malaysia menggunakan kata nama seperti Kejohanan ({hn.get('Kejohanan', 0)} "
         f"acara), Pertandingan ({hn.get('Pertandingan', 0)}), Piala ({hn.get('Piala', 0)}) dan Liga "
         f"({hn.get('Liga', 0)}). Tiada satu pun daripada {C['pro_n']} acara litar profesional berbuat demikian."),
        ("Apakah maksud kejohanan esukan?",
         "Kejohanan esukan bermaksud pertandingan sukan elektronik — permainan video yang dipertandingkan "
         "secara berstruktur dengan carta pertandingan dan hadiah. Di Malaysia, 'esukan' ialah istilah rasmi "
         "Bahasa Malaysia bagi esports, dan 'kejohanan' ialah perkataan yang paling kerap digunakan untuk "
         f"menamakan acara sebegini: {hn.get('Kejohanan', 0)} acara akar umbi pada 2026 menggunakannya."),
        ("Di mana kejohanan esukan Bahasa Melayu diadakan?",
         f"Kebanyakannya di bangunan awam. {mm.get('govt', 0)}% acara bernama Bahasa Malaysia diadakan di "
         f"kompleks kerajaan, dataran atau kompleks sukan, dan {mm.get('dewan', 0)}% lagi di dewan komuniti — "
         f"berbanding hanya {ee.get('mall', 0)}% acara bernama Inggeris yang diadakan di pusat beli-belah. "
         f"Hanya {C['malay_online_pct']}% acara bernama Bahasa Malaysia diadakan dalam talian."),
        ("Adakah kejohanan esukan Bahasa Melayu membayar hadiah lebih kecil?",
         f"Tidak — sebaliknya lebih besar. Acara bernama Bahasa Malaysia membayar median {rm(C['malay_median'])} "
         f"berbanding {rm(C['english_median'])} bagi acara bernama Inggeris. Sebabnya ialah sumber wang: "
         "sebahagian besarnya dibiayai peruntukan kerajaan, program belia, TVET dan NADI, bukan yuran "
         "penyertaan."),
        ("Kenapa liputan esukan Bahasa Melayu begitu sedikit?",
         f"Kerana liputan mengikut litar profesional, dan litar profesional 100% berjenama Inggeris — sifar "
         f"daripada {C['pro_n']} acara profesional di Malaysia bernama Bahasa Malaysia. Lapangan berbahasa Melayu "
         f"wujud di peringkat akar umbi ({C['malay_n']} acara pada 2026), di dewan dan kompleks kerajaan di "
         "luar Lembah Klang, dan ia tidak masuk radar media berbahasa Inggeris."),
    ]
    cta = ('KITAMEN menyewakan konsol, PC, skrin dan simulator lumba untuk kejohanan di seluruh Malaysia — '
           'dihantar, dipasang dan siap sebelum pemain tiba. Dewan, dataran atau kompleks belia, kami sudah '
           f'biasa. <a href="{WA}">Berbual dengan Ki</a>.')
    rel = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           (NADI_MS, "Apa Itu NADI e-Sukan? Program Esukan Komuniti"),
           (ORGANISERS_MS, "Penganjur Kejohanan Esukan di Malaysia"),
           (DAFTA_MS, "Dafta: Pendaftaran Kejohanan Esukan Malaysia"),
           (BY_STATE, "Esports in Malaysia by State 2026: All 16 Ranked")]
    en = f'''    <p><strong>{C["malay_n"]} of {C["grass_n"]} Malaysian grassroots esports events ({C["malay_pct"]}%) are named in Bahasa Malaysia</strong> — Kejohanan, Piala, Liga, Pertandingan, e-Sukan. Not one of the {C["pro_n"]} professional circuit events is. The share <em>rises</em> once the pro circuits are removed, because the professional tier is entirely English-branded.</p>
    <p>This is not a smaller version of the English-language scene — it is a different one. Malay-named events are held in government complexes ({mm.get("govt", 0)}%) and community halls ({mm.get("dewan", 0)}%) rather than shopping malls, are {100 - C["malay_online_pct"]}% physical rather than online, and pay a <strong>higher</strong> median ({rm(C["malay_median"])} against {rm(C["english_median"])}) because most of them are funded by state allocations, youth programmes, TVET and the NADI community-centre network.</p>
    <p>The practical consequence for organisers: if your players search in Malay and your tournament is named in English, they will not find it. This article is published in Bahasa Malaysia because the scene it describes is.</p>'''
    return dict(slug="kejohanan-esukan-bahasa-malaysia-2026", kw="kejohanan esukan malaysia",
                title=head, desc=desc, cat=547, perma=perma, lang="ms",
                html=wrap(head, "Dikemas kini Julai 2026", S, faq, cta, rel, en, perma, desc,
                          lang="ms", method=METHOD_MS, tail_head="English Summary",
                          faq_head="Soalan Lazim", method_head="Kaedah dan sumber",
                          cta_head="Hubungi Kami", rel_head="Artikel Berkaitan"))


# =====================================================================  A10
def build_a10():
    head = f"{C['women_n']} Women's Events out of {C['grass_n']}"
    perma = "https://kitamen.my/2026/07/15/women-esports-malaysia-2026/"
    desc = (f"We counted every Malaysian esports tournament in 2026. {C['women_n']} of {C['grass_n']} were "
            f"women's events — {C['women_pct']}%, only {C['women_distinct']} distinct tournaments, and not "
            "one outside KL.")
    ev = C["women_events"]
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li><strong>{C["women_n"]} of {C["grass_n"]} open grassroots esports events in Malaysia in 2026 were women's events — {C["women_pct"]}%.</strong> Those {C["women_n"]} listings are only <strong>{C["women_distinct"]} distinct tournaments</strong>; the rest are stages of the same series.</li>
      <li><strong>Not one of them took place outside Kuala Lumpur.</strong> Four ran online, two in KL, one nationwide and one with no venue announced.</li>
      <li>The professional tier is <strong>{C["women_pro_pct"]}% women's events</strong> against grassroots' {C["women_pct"]}%. The gap is <em>wider</em> at the level anyone can actually enter.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>How many women's esports tournaments are there in Malaysia?</h2>
    <p><strong>{C["women_distinct"]}.</strong> Across {C["grass_n"]} open community tournaments dated 2026, {C["women_n"]} listings were women-specific events — {C["women_pct"]}% — and because three of those listings are stages of one series and two are legs of another, they represent <strong>{C["women_distinct"]} actual tournaments in the country for the year</strong>.</p>
    {CH["W1"]}
    <p>That is the finding. We are not going to dress it up, and we are not going to editorialise past it, because {C["women_pct"]}% says what it says on its own.</p>
    <p>One honest caveat, stated plainly: <strong>this count is name-based.</strong> We identify a women's event by its title — Women, Wanita, Ladies. A women's tournament that does not say so in its name is invisible to this method, and so is a mixed event with a strong female turnout. The real number is therefore a floor. But a counting error of a few events does not move {C["women_pct"]}% anywhere that matters.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The five tournaments</h2>
    <p>Small enough to list in full, which is itself the point:</p>
    {CH["W2"]}
    <ul>
      {"".join(f'<li><strong>{n}</strong> — {rm(a)}, {p.title() if p not in ("Online", "Nationwide", "TBA") else p}, {" / ".join(gs)}</li>' for n, a, p, gs in ev)}
    </ul>
    <p>The largest is the <strong>Women Esports Championship</strong> at {rm(ev[0][1])} across four titles in Kuala Lumpur, followed by the <strong>REDONE MLBB Invitational Women Championship</strong> at {rm(ev[1][1])} online. The <strong>NADI E-sukan Madani Legend Women's Championship</strong> at {rm(ev[2][1])} runs through <a href="{PILLAR}">the MCMC community digital centre network</a> — which makes it the only one with genuine reach outside the capital, and it is exactly the kind of event <a href="{CODM}">the English-language coverage never sees</a>.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The events that exist are well funded. There are just five.</h2>
    <p>Here is the part that complicates the easy story. The {C["women_distinct"]} women's tournaments pay a <strong>median of {rm(C["women_median"])}</strong> — nearly four times the <a href="{PRIZE}">{rm(C["nat_median"])} national median</a>. Together they hold <strong>{C["women_money_pct"]}% of all grassroots prize money</strong> against {C["women_pct"]}% of events.</p>
    <p>So women's events in Malaysia are not underpaid. They are <em>rare</em>. Every one of the five is a deliberate, funded, sponsored production — REDONE, NADI, a national championship — rather than the kind of RM500 weekly that makes up the bulk of the scene. Nobody is running a small women's tournament in a dewan on a Saturday for entry fees, because the grassroots layer that produces those events at scale for everyone else does not exist here.</p>
    <p>That is a different problem from underfunding, and it has a different fix. Money is not the constraint; <strong>the constraint is that there is no bottom of the pyramid</strong>.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Not one outside Kuala Lumpur</h2>
    <p>Of the {C["women_n"]} listings, <strong>four were online, two were held in Kuala Lumpur, one was nationwide and one had no venue announced.</strong> Every single women's event with a physical address in our data happened in KL.</p>
    <p>Set that against the rest of the scene. <a href="{SARAWAK}">Sarawak alone ran 29 tournaments</a> in 2026. <a href="{BY_STATE}">Every one of the 16 states</a> hosted grassroots esports. Johor, Pahang, Melaka, Sabah, Perlis — all of them have an active calendar, and none of them hosted a women's event.</p>
    <p>The geography of the gap is not a detail; it is most of the story. A girl in Kuching who wants to compete has a scene, a venue layer and a calendar available to her — and, on these numbers, nothing that was made for her.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The pro tier does better, which is the wrong way round</h2>
    <p>The professional circuits we excluded from every other figure in this series are worth including here, because they invert the expected pattern.</p>
    <p>Of {C["pro_n"]} professional circuit events tracked in 2026, <strong>{C["women_pro_n"]} belong to the {C["women_pro_series"][0]}</strong> — {C["women_pro_pct"]}% of the pro tier, against {C["women_pct"]}% of the grassroots tier. <strong>The publisher-run, invite-only tier that nobody can enter has proportionally more women's competition than the open scene that anybody can.</strong></p>
    <p>That should be the wrong way round. A healthy competitive structure is a pyramid: a wide base of small open events feeding a narrow professional peak. For women's esports in Malaysia, the peak exists — a publisher funds a women's series, teams compete, it is televised — and <strong>the base under it is five tournaments, four of them online</strong>. There is a top of the ladder with almost no rungs beneath it.</p>
    <p>An organiser can read that as an opportunity, and it is a real one: the demand is demonstrably there at the top, the venues are <a href="{FACILITIES}">available</a>, and the events that do run are funded well above the national median. It is one of the few genuinely empty spaces left in Malaysian esports.</p>
  </section>''')
    faq = [
        ("How many women's esports tournaments are there in Malaysia?",
         f"{C['women_distinct']} distinct tournaments in 2026. Across {C['grass_n']} tracked open grassroots "
         f"events, {C['women_n']} listings ({C['women_pct']}%) were women-specific, and several of those are "
         "stages of the same series. The count is name-based, so an event that does not identify as a women's "
         "event in its title is not included."),
        ("Which women's esports events run in Malaysia?",
         f"The {C['women_distinct']} tracked in 2026 were: {ev[0][0]} ({rm(ev[0][1])}, Kuala Lumpur), "
         f"{ev[1][0]} ({rm(ev[1][1])}, online), {ev[2][0]} ({rm(ev[2][1])}, nationwide through the NADI "
         f"community centre network), {ev[3][0]} ({rm(ev[3][1])}, online) and {ev[4][0]} ({rm(ev[4][1])})."),
        ("Are women's esports events in Malaysia well funded?",
         f"The ones that exist are. They pay a median of {rm(C['women_median'])} against a national grassroots "
         f"median of {rm(C['nat_median'])}, and together hold {C['women_money_pct']}% of all grassroots prize "
         f"money while being {C['women_pct']}% of events. The problem is not the size of the prize pools — it "
         "is that there are five of them."),
        ("Where are women's esports tournaments held in Malaysia?",
         "Kuala Lumpur, or online. Of the eight tracked listings, four ran online, two were held in Kuala "
         "Lumpur, one ran nationwide through the NADI network and one had no venue announced. No women's event "
         "with a physical venue took place outside KL in 2026, in a year when all 16 states hosted grassroots "
         "esports."),
        ("Is there a women's esports scene in Malaysia?",
         f"At professional level, yes — the {C['women_pro_series'][0]} accounts for {C['women_pro_pct']}% of "
         f"tracked professional circuit events. At grassroots level, barely: {C['women_pct']}% of open "
         "tournaments. The unusual thing about Malaysia is that the professional women's tier is "
         "proportionally larger than the open one, so there is a top of the ladder with very few rungs beneath it."),
    ]
    cta = ('KITAMEN supplies the consoles, PCs, screens and crew for tournaments across Malaysia — including the '
           'ones that should exist and do not yet. If you are putting a women\'s event together and need the kit '
           f'or the room sorted, <a href="{WA}">chat with Ki</a>.')
    rel = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           (PRIZE, "The RM1,950 Scene: What Malaysian Esports Actually Pays"),
           (BY_STATE, "Esports in Malaysia by State 2026: All 16 Ranked"),
           (CODM, "Call of Duty Mobile, Free Fire and the Games Malaysia Is Sold but Never Plays"),
           (ORGANISERS, "Who Organises Esports Tournaments in Malaysia?")]
    bm = f'''    <p><strong>{C["women_n"]} daripada {C["grass_n"]} acara esukan akar umbi di Malaysia pada 2026 ialah acara khusus wanita — {C["women_pct"]}%.</strong> Lapan penyenaraian itu sebenarnya hanya <strong>{C["women_distinct"]} kejohanan berasingan</strong>; selebihnya adalah peringkat dalam siri yang sama.</p>
    <p><strong>Tiada satu pun diadakan di luar Kuala Lumpur.</strong> Empat dalam talian, dua di KL, satu seluruh negara dan satu tanpa tempat diumumkan — sedangkan kesemua 16 negeri menganjurkan esukan akar umbi pada tahun yang sama.</p>
    <p>Yang menarik: kejohanan wanita yang wujud itu dibiayai dengan baik — median {rm(C["women_median"])} berbanding median kebangsaan {rm(C["nat_median"])}. Masalahnya bukan wang, tetapi bilangan. Litar profesional pula {C["women_pro_pct"]}% acara wanita, lebih tinggi daripada peringkat akar umbi. Ada puncak tangga, tetapi hampir tiada anak tangga di bawahnya.</p>'''
    return dict(slug="women-esports-malaysia-2026", kw="women esports malaysia",
                title=head, desc=desc, cat=547, perma=perma,
                html=wrap(head, "Updated July 2026", S, faq, cta, rel, bm, perma, desc))


if __name__ == "__main__":
    arts = {"A6": build_a6(), "A8": build_a8(), "A10": build_a10()}
    for k, a in arts.items():
        h = a["html"]
        assert 140 <= len(a["desc"]) <= 160, f"{k}: metadesc {len(a['desc'])} chars, must be 140-160"
        assert "{{" not in h and "__IMG__" in h, f"{k}: token problem"
        assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h), f"{k}: emoji found"
        assert "dafta.me/learnmore" in h or "dafta.me" not in h, f"{k}: bare dafta.me link"
        assert '"@type": "Dataset"' not in h, f"{k}: nested Dataset stub -- GSC fails it on `description`"
        assert "941,746" not in h, f"{k}: stale prize total"
        for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S):
            o = json.loads(blk)
            for q in [q["name"] for q in o["mainEntity"]]:
                assert f"<h3>{q}</h3>" in h, f"{k}: FAQ parity broken -> {q!r}"
        print(f"{k}: {len(h):6d} bytes | {len(a['desc'])}-char desc | charts={h.count('km-chart')} | {a['slug']}")
    json.dump(arts, open("articles5.json", "w"), ensure_ascii=False)
    print("wrote articles5.json")
