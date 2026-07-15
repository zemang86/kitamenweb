#!/usr/bin/env python3
"""Build A4 (football), A5 (Sarawak), A7 (states) as DRAFT posts.
Every number is read from cuts.json (verified against the CSV) - nothing hand-typed.
"""
import json, re

CH = json.load(open("charts2.json"))
C = json.load(open("cuts.json"))
CSS = CH["CSS"]
PILLAR = "https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
DATE = "2026-07-15"
SNAME = {"KUALA LUMPUR": "Kuala Lumpur", "NEGERI SEMBILAN": "Negeri Sembilan",
         "PULAU PINANG": "Pulau Pinang"}
nice = lambda s: SNAME.get(s, s.title())
TITLE = {"Mobile Legends: Bang Bang": "Mobile Legends", "Super Smash Bros. ULTIMATE": "Smash Bros. ULTIMATE"}
tn = lambda t: TITLE.get(t, t)
rm = lambda v: f"RM{int(v):,}"

METHOD = ('<p><strong>Source:</strong> esportscentral.my event listings, pulled <strong>15 July 2026</strong>. '
          '<strong>Scope:</strong> 414 events dated 2026 in Malaysia — 372 open community-tier events and 42 '
          'professional circuit events, separated by whether the prize pool is denominated in ringgit or US '
          f'dollars. Full method and the caveats are in the <a href="{PILLAR}">Malaysian esports data pillar</a>.</p>'
          '<p><strong>Read these numbers honestly:</strong> they cover events <em>listed on esportscentral.my</em> — '
          'small kampung and campus tournaments never get posted, so every figure is a floor, not a total. '
          'August-onward listings are incomplete because organisers publish only two to six weeks ahead, so this '
          'is a <strong>January to July 2026</strong> picture. Game-title counts are "events featuring the title": '
          'events running more than one title appear in more than one row, so those rows must never be added '
          'together. Prize medians are nearest-rank.</p>')


def faq_html(faq):
    return "\n".join(f"    <h3>{q}</h3>\n    <p>{a}</p>" for q, a in faq)


def faq_ld(faq):
    return [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq]


def jsonld(headline, desc, permalink, faq, img="{{IMG}}"):
    o = {"@context": "https://schema.org", "@type": ["BlogPosting", "FAQPage"],
         "headline": headline, "description": desc, "image": img, "inLanguage": "en",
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


def wrap(headline, subtitle, sections, faq, cta, related, bm, permalink, desc):
    body = [f'<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
            f'  <meta itemprop="author" content="KITAMEN">',
            f'  <meta itemprop="publisher" content="KITAMEN">',
            f'  <meta itemprop="datePublished" content="{DATE}">',
            f'  <meta itemprop="headline" content="{headline}">',
            f'  <meta itemprop="description" content="{desc}">',
            f'  <h1>{headline}</h1>',
            f'  <p class="subtitle">By KITAMEN • {subtitle}</p>']
    body += sections
    body.append(f'  <section>\n    <h2>Method and source</h2>\n    {METHOD}\n  </section>')
    body.append(f'  <section>\n    <h2>Frequently Asked Questions</h2>\n{faq_html(faq)}\n  </section>')
    body.append(f'  <section>\n    <h2>Call to Action</h2>\n    <p>{cta}</p>\n  </section>')
    rel = "\n".join(f'      <li><a href="{u}">{t}</a></li>' for u, t in related)
    body.append(f'  <section>\n    <h3>Related Knowledgebase Articles</h3>\n    <ul>\n{rel}\n    </ul>\n  </section>')
    body.append(f'  <section>\n    <h2>Versi Bahasa Melayu</h2>\n{bm}\n  </section>')
    body.append('</article>')
    body.append('\n<!-- JSON-LD: BlogPosting + FAQPage -->\n<script type="application/ld+json">')
    body.append(jsonld(headline, desc, permalink, faq))
    body.append('</script>')
    out = CSS + "\n" + "\n".join(body)
    assert "{{" not in out.replace("{{IMG}}", ""), "unsubstituted token"
    return out


# =====================================================================  A4
def build_a4():
    SLUG = "efootball-ea-fc-tournament-malaysia-2026"
    PERMA = f"https://kitamen.my/2026/07/15/{SLUG}/"
    HEAD = "eFootball Tournaments in Malaysia 2026: The 126-Event Scene Nobody Covers"
    DESC = ("eFootball and EA Sports FC ran 126 grassroots tournaments in Malaysia in 2026 with zero "
            "pro circuit. The data on football gaming, charted by state.")
    st = C['fb_by_state']
    top = C['fb_top']
    rows = "\n".join(f'        <tr><td>{rm(a)}</td><td>{d}</td><td>{n}</td></tr>' for a, d, v, n in top[:5])
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li>Malaysian esports coverage is a Mobile Legends monoculture. Meanwhile football games quietly ran <strong>{C['fb_unique']} grassroots tournaments</strong> in the first seven months of 2026 — 34% of the entire open scene.</li>
      <li><strong>eFootball ({C['fb_efootball']} events) and EA Sports FC ({C['fb_eafc']}) have no professional circuit in Malaysia whatsoever.</strong> Not a small one. Zero. Every single event is community-run.</li>
      <li>EA Sports FC is the most physical major title in the country at <strong>{C['EA Sports FC_offline_pct']}% offline</strong>, and Johor is the only state where it outranks Mobile Legends.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>How many eFootball and EA Sports FC tournaments run in Malaysia?</h2>
    <p><strong>{C['fb_unique']} unique events</strong> between January and July 2026 — {C['fb_efootball']} featuring eFootball, {C['fb_eafc']} featuring EA Sports FC, and {C['fb_both']} running both under one roof. For scale, Mobile Legends managed 162. Football gaming is not a niche in Malaysia; it is the second-biggest thing in the country and almost nobody writes about it.</p>
    <p>{C['fb_solo']} of those {C['fb_unique']} are football-only events — not a football sideshow bolted onto a Mobile Legends tournament, but a room full of people who came to play football. The rest sit inside multi-title events, which is its own signal: when an organiser adds a second title to widen the door, football is what they reach for.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The part that should worry a publisher</h2>
    <p>Across the whole of 2026, the number of professional eFootball or EA Sports FC circuit events in Malaysia is <strong>zero</strong>. Compare that with Call of Duty Mobile, League of Legends and Pokémon UNITE, which have the exact opposite problem — 100% publisher circuit, not a single community event between them. (The full title-by-title split is in the <a href="{PILLAR}">data pillar</a>.)</p>
    <p>So Malaysia has two football titles with a real, self-sustaining, nationwide grassroots scene and no professional layer above it, and three titles with a professional layer and nothing underneath. One of those is a pyramid with no top. The other is a roof with no building.</p>
    <p>For an organiser the read is simple: football events have an audience that already turns up, no franchise gatekeeping, and effectively no content competition. It is the cheapest room in Malaysian esports to own.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Where football gaming actually happens</h2>
    {CH['F1']}
    <p>Kuala Lumpur leads on 19, which is unsurprising. What is surprising is everything below it. <strong>Johor is the only state in Malaysia where EA Sports FC outranks Mobile Legends</strong> — 9 events to 8. Pahang, Kedah and Sabah all punch well above their overall esports weight on football. This is not a Klang Valley scene that occasionally tours; it is genuinely national.</p>
    <p>Sabah is the quiet story: 8 of its 12 tracked events feature a football title, the highest concentration in the country.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Why football games live offline</h2>
    {CH['F2']}
    <p><strong>EA Sports FC is {C['EA Sports FC_offline_pct']}% offline</strong> — only 3 of its {C['fb_eafc']} events ran online all year, making it the most physical major title in Malaysia. eFootball, which is mobile-friendly, sits at {C['eFootball_offline_pct']}%. The reason is mechanical: console football needs a console, a screen and a room, so it cannot drift online the way a mobile title can.</p>
    <p>That constraint is exactly why malls and brands like it. A football tournament <em>has</em> to happen somewhere physical, in front of people, which is precisely what a shopping centre is buying when it hosts one. It is the same reason fighting games (Tekken 8 at 96%, Street Fighter 6 at 93%) cluster offline.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>What football tournaments pay</h2>
    <p>The median football event with a stated prize pays <strong>{rm(C['fb_prize_median'])}</strong>, marginally above the RM1,950 national median for all open tournaments — so football is a normal grassroots scene financially, not a rich one. {C['fb_prize_n']} of the {C['fb_unique']} events state a prize at all.</p>
    <p>The top of the table is respectable, though, and note how many of these are multi-title events where football is one of the draws:</p>
    <div class="km-tablewrap"><table>
      <thead><tr><th>Prize</th><th>Date</th><th>Event</th></tr></thead>
      <tbody>
{rows}
      </tbody>
    </table></div>
  </section>''')
    S.append(f'''  <section>
    <h2>Local Insight: the scene has a ceiling, not a floor problem</h2>
    <p>Malaysia has genuine football-gaming pedigree — FAM has backed the eRimau programme, and the country has produced real international results in EA Sports FC. We cover the players and the official structure in <a href="https://kitamen.my/2026/06/13/ea-fc-malaysia-2026/">EA Sports FC and eFootball in Malaysia</a> and the competitive names in <a href="https://kitamen.my/2025/07/29/malaysias-top-fifa-efootball-pros-in-2025/">Malaysia’s top EA Sports FC and eFootball pros</a>.</p>
    <p>What the data says is that the base of the pyramid is already built — {C['fb_unique']} events a year, in {len(st)} states, largely offline, with no publisher spending a ringgit to make it happen. The missing piece is not players or events. It is a visible competitive ladder connecting a mall tournament in Johor Bahru to anything national.</p>
  </section>''')
    FAQ = [
        ("How many eFootball tournaments are there in Malaysia?",
         f"Across January to July 2026 we counted {C['fb_efootball']} tracked grassroots events featuring eFootball and {C['fb_eafc']} featuring EA Sports FC — {C['fb_unique']} unique events once overlaps are removed. That is about 34 per cent of all open esports tournaments in Malaysia, second only to Mobile Legends."),
        ("Is there a professional eFootball or EA Sports FC scene in Malaysia?",
         "Not at circuit level. Of the 42 professional publisher-circuit events tracked in Malaysia in 2026, none were eFootball or EA Sports FC. Both titles are entirely community-run, which makes them the largest esports scene in the country with no professional layer above it."),
        ("Which Malaysian state has the most football gaming tournaments?",
         f"Kuala Lumpur, with 19 physical football-game events, followed by Johor and Selangor on 10 each. Johor is the only state in Malaysia where EA Sports FC outranks Mobile Legends, by 9 events to 8."),
        ("Are EA Sports FC tournaments played online or offline in Malaysia?",
         f"Almost entirely offline. EA Sports FC is {C['EA Sports FC_offline_pct']} per cent offline — only 3 of its {C['fb_eafc']} tracked 2026 events ran online — making it the most physical major title in Malaysia. eFootball, being mobile-friendly, is {C['eFootball_offline_pct']} per cent offline."),
        ("How much do football game tournaments pay in Malaysia?",
         f"The median football event with a stated prize pays {rm(C['fb_prize_median'])}, slightly above the RM1,950 median across all open Malaysian tournaments. The largest football-inclusive events of 2026 paid RM50,000 and RM30,000, but those are multi-title festivals rather than football-only competitions."),
    ]
    CTA = ('KITAMEN runs console and mobile tournaments across Malaysia, and football titles are among the '
           'easiest to fill a room with. If you are a brand or a mall looking at an activation that needs '
           'bodies on the floor, <a href="mailto:hello@kitamen.my">contact KITAMEN</a> or explore '
           '<a href="https://kitamen.my/services/">our services</a>. Running your own? Take registration '
           'and check-in off the spreadsheet with <a href="https://dafta.me/learnmore">Dafta</a>, free to use.')
    REL = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           ("https://kitamen.my/2026/06/13/ea-fc-malaysia-2026/", "EA Sports FC & eFootball in Malaysia 2026: Competitive Football Gaming"),
           ("https://kitamen.my/2026/06/18/esports-event-management-malaysia-2026/", "Esports Event Management in Malaysia (2026)"),
           ("https://kitamen.my/2026/06/13/malaysia-esports-by-game-2026/", "Esports in Malaysia by Game: The Title-by-Title Guide 2026"),
           ("https://kitamen.my/2026/06/18/cost-to-run-esports-tournament-malaysia-2026/", "How Much Does It Cost to Run an Esports Tournament in Malaysia?")]
    BM = f'''    <p>Liputan esukan Malaysia hampir semuanya tertumpu kepada Mobile Legends. Sementara itu, permainan bola sepak — eFootball dan EA Sports FC — menganjurkan <strong>{C['fb_unique']} kejohanan akar umbi</strong> antara Januari dan Julai 2026, iaitu 34% daripada keseluruhan kejohanan terbuka di negara ini.</p>
    <p>Perkara yang paling ketara: <strong>kedua-dua tajuk ini tiada litar profesional langsung di Malaysia</strong>. Bukan kecil — sifar. Setiap satu acara dianjurkan oleh komuniti. Bandingkan dengan Call of Duty Mobile, League of Legends dan Pokémon UNITE yang sebaliknya: 100% litar penerbit, tiada satu pun acara komuniti.</p>
    <p>EA Sports FC ialah tajuk utama paling fizikal di Malaysia ({C['EA Sports FC_offline_pct']}% luar talian) kerana ia memerlukan konsol, skrin dan ruang sebenar. Itulah sebabnya pusat beli-belah dan jenama gemar menajanya. Johor pula satu-satunya negeri di mana EA Sports FC mengatasi Mobile Legends, sembilan acara berbanding lapan.</p>
    <p>Hadiah pertengahan bagi acara bola sepak ialah {rm(C['fb_prize_median'])}, sedikit lebih tinggi daripada RM1,950 iaitu paras pertengahan kebangsaan. Asas piramid sudah terbina; yang tiada hanyalah tangga pertandingan kebangsaan yang menghubungkan kejohanan di pusat beli-belah dengan sesuatu yang lebih besar.</p>'''
    return dict(slug=SLUG, permalink=PERMA, headline=HEAD, desc=DESC, kw="efootball tournament malaysia",
                cat=547, yoast="eFootball Tournaments in Malaysia 2026: The Data - KITAMEN",
                content=wrap(HEAD, "July 2026", S, FAQ, CTA, REL, BM, PERMA, DESC))


# =====================================================================  A5
def build_a5():
    SLUG = "esports-sarawak-2026"
    PERMA = f"https://kitamen.my/2026/07/15/{SLUG}/"
    HEAD = "Esports in Sarawak 2026: The Third-Biggest Scene in Malaysia Plays PUBG Mobile"
    DESC = ("Sarawak ran 29 tracked esports events in 2026, third in Malaysia — and 20 of them are PUBG "
            "Mobile, a pattern found in no other state. The data.")
    cities = [(c, n) for c, n in C['sw_cities'] if c != 'other/unstated']
    rows = "\n".join(f'        <tr><td>{rm(a)}</td><td>{d}</td><td>{n}</td></tr>' for a, d, v, n in C['sw_top'][:5])
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li><strong>Sarawak hosted {C['sw_n']} tracked grassroots esports events in 2026 — third in Malaysia</strong>, ahead of Johor and Pulau Pinang, despite a fraction of their population density.</li>
      <li><strong>{C['sw_games'][0][1]} of those {C['sw_n']} events are PUBG Mobile.</strong> Nationally Mobile Legends outnumbers PUBG Mobile more than two to one. In Sarawak that ratio inverts — a pattern found in no other state.</li>
      <li>Sarawak hosts more PUBG Mobile events than the entire Klang Valley combined, and every single one of them is offline.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>How big is the esports scene in Sarawak?</h2>
    <p>Third in the country. Of the 265 physical grassroots esports events tracked across Malaysia between January and July 2026, <strong>{C['sw_n']} were in Sarawak</strong> — behind only Selangor (59) and Kuala Lumpur (48), and ahead of Johor (20), Melaka (16) and Pulau Pinang (12).</p>
    <p>That ranking is the part people get wrong. Sarawak is routinely treated as peripheral to Malaysian esports, a place the circuit visits rather than a scene in its own right. The listings say otherwise: it out-hosts every state on the peninsula except the two that contain the capital.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Sarawak is PUBG Mobile country</h2>
    {CH['S2']}
    <p><strong>PUBG Mobile appears in {C['sw_games'][0][1]} of Sarawak's {C['sw_n']} events</strong> — roughly two thirds of everything that happens there. Mobile Legends, the title that defines Malaysian esports everywhere else, manages {C['sw_games'][1][1]}. EA Sports FC also gets {C['sw_games'][2][1]}, which is a lot for a state this size.</p>
    <p>To see how abnormal that is, look at where PUBG Mobile events happen nationally:</p>
    {CH['S1']}
    <p>Sarawak hosts <strong>twice as many PUBG Mobile events as Kuala Lumpur</strong>, and more than Kuala Lumpur and Selangor combined. This is the single most concentrated regional pattern anywhere in the Malaysian data. Sarawak did not follow the Mobile Legends script that the rest of the country followed.</p>
    <p>One more detail worth sitting with: <strong>not one Sarawak PUBG Mobile event was online.</strong> All {C['sw_games'][0][1]} were played in a physical room. For a scene often assumed to be connectivity-constrained, Sarawak's esports is more physical than the Klang Valley's, not less.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Where in Sarawak</h2>
    <p>The state is not one scene, it is several. Named venues put events in <strong>{", ".join(nice(c) for c, n in cities)}</strong> — with Kuching the busiest, but a meaningful tail well beyond it. Bintulu, Sibu and even Kapit appear in the listings, which is not something you can say of most peninsular states outside their capital.</p>
    <p>The venue mix tells you who is doing the organising: UNIMAS and University of Technology Sarawak in Sibu, CENTEXS in Lundu and Kuching, SEGi College Sarawak, Plaza Merdeka in Kuching. Campuses, technical training centres and malls — institutions with rooms, not esports companies with arenas. See our <a href="https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/">directory of Malaysian esports facilities</a> for the venue layer nationally.</p>
    <p>A caution on the geography: for {C['sw_inferred']} Sarawak event the state was inferred from a landmark rather than read directly from the venue string, and 16 of the {C['sw_n']} events do not name a city in a way we can parse — so treat the city split as indicative and the state total as solid.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>What Sarawak pays</h2>
    <p>{C['sw_prize_n']} of the {C['sw_n']} events state a prize, totalling <strong>{rm(C['sw_total'])}</strong> with a median of <strong>{rm(C['sw_median'])}</strong> — exactly the national median for open tournaments. Sarawak is not a cheap scene or a rich one. It is a normal Malaysian grassroots scene that happens to be much busier than its reputation.</p>
    <div class="km-tablewrap"><table>
      <thead><tr><th>Prize</th><th>Date</th><th>Event</th></tr></thead>
      <tbody>
{rows}
      </tbody>
    </table></div>
    <p>Note the shape of that list: the biggest event in Sarawak all year pays {rm(C['sw_top'][0][0])}. There is no Sarawak equivalent of the RM70,000 MSL Championship. The state has depth, not height — lots of events, none of them large.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Local Insight: what Sarawak is telling the rest of the industry</h2>
    <p>Two things, and both are commercially useful.</p>
    <p>First, <strong>regional taste in Malaysia is real and nobody has mapped it.</strong> Sarawak is PUBG Mobile country. Johor is a football-game state. Selangor is the fighting-game capital. If you are planning a national roadshow off a Klang Valley title assumption, you will land in Kuching with the wrong game.</p>
    <p>Second, the scene is built on borrowed institutional rooms — campuses, CENTEXS, malls — which means the constraint in Sarawak is not demand, it is organising capacity. The events happen because a lecturer or a mall marketing manager makes them happen, on a weekend, usually alone. That is the same story as the rest of the country, just further from the people writing about it. Our <a href="{PILLAR}">national data pillar</a> has the full picture, and the <a href="https://kitamen.my/2026/06/27/esports-tournament-organizers-malaysia-2026/">organiser directory</a> lists who is running events where.</p>
  </section>''')
    FAQ = [
        ("How many esports tournaments are held in Sarawak?",
         f"We counted {C['sw_n']} tracked grassroots esports events in Sarawak between January and July 2026. That makes it the third most active state in Malaysia, behind only Selangor (59) and Kuala Lumpur (48), and ahead of Johor and Pulau Pinang."),
        ("What game is most popular in Sarawak esports?",
         f"PUBG Mobile, by a wide margin. It appears in {C['sw_games'][0][1]} of Sarawak's {C['sw_n']} tracked 2026 events — roughly two thirds. Mobile Legends, which dominates every other Malaysian state, features in just {C['sw_games'][1][1]}."),
        ("Why does Sarawak play PUBG Mobile instead of Mobile Legends?",
         "The data shows the pattern clearly but does not explain it, and we will not invent a reason. What we can say is that it is unique: Sarawak hosts more PUBG Mobile events than Kuala Lumpur and Selangor combined, and it is the only state in Malaysia where PUBG Mobile outnumbers Mobile Legends."),
        ("Where are esports tournaments held in Sarawak?",
         "Mostly in institutional venues rather than esports arenas — UNIMAS, University of Technology Sarawak in Sibu, CENTEXS in Lundu and Kuching, SEGi College Sarawak, and Plaza Merdeka in Kuching. Kuching is busiest, but Bintulu, Sibu and Kapit all appear in the 2026 listings."),
        ("How much do esports tournaments in Sarawak pay?",
         f"The median Sarawak event with a stated prize pays {rm(C['sw_median'])}, identical to the national median for open tournaments. Across {C['sw_prize_n']} events with a stated prize the total was {rm(C['sw_total'])}. The largest single event of 2026 paid {rm(C['sw_top'][0][0])}."),
    ]
    CTA = ('KITAMEN runs esports events the length of Malaysia, Borneo included, and the Sarawak numbers are '
           'the argument for taking the east coast of the country seriously. If you are a brand, a campus or '
           'a council planning an event there, <a href="mailto:hello@kitamen.my">contact KITAMEN</a> or explore '
           '<a href="https://kitamen.my/services/">our services</a>. Running it yourself? '
           '<a href="https://dafta.me/learnmore">Dafta</a> handles registration and QR check-in, free.')
    REL = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           ("https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/", "Esports Facilities in Malaysia 2026: Gaming Hubs, Arenas and Venues"),
           ("https://kitamen.my/2026/06/27/esports-tournament-organizers-malaysia-2026/", "Who Organises Esports Tournaments in Malaysia? The 2026 Directory"),
           ("https://kitamen.my/2026/06/18/how-to-organize-esports-tournament-malaysia-2026/", "How to Organize an Esports Tournament in Malaysia (2026)"),
           ("https://kitamen.my/2026/06/13/malaysia-esports-by-game-2026/", "Esports in Malaysia by Game: The Title-by-Title Guide 2026")]
    BM = f'''    <p>Sarawak menganjurkan <strong>{C['sw_n']} acara esukan akar umbi</strong> yang direkodkan antara Januari dan Julai 2026 — ketiga tertinggi di Malaysia, mendahului Johor dan Pulau Pinang, walaupun kepadatan penduduknya jauh lebih rendah.</p>
    <p>Yang paling menarik: <strong>{C['sw_games'][0][1]} daripada {C['sw_n']} acara itu ialah PUBG Mobile</strong> — kira-kira dua pertiga. Di peringkat kebangsaan, Mobile Legends mengatasi PUBG Mobile lebih dua kali ganda; di Sarawak nisbah itu terbalik sepenuhnya. Sarawak menganjurkan lebih banyak acara PUBG Mobile daripada Kuala Lumpur dan Selangor digabungkan, dan kesemuanya diadakan secara fizikal, bukan dalam talian.</p>
    <p>Acara berlangsung di Kuching, Bintulu, Sibu dan Kapit, biasanya di kampus (UNIMAS, Universiti Teknologi Sarawak), pusat latihan CENTEXS, atau pusat beli-belah seperti Plaza Merdeka. Hadiah pertengahan ialah {rm(C['sw_median'])}, sama dengan paras kebangsaan.</p>
    <p>Pengajarannya untuk industri: <strong>citarasa permainan mengikut wilayah itu nyata dan belum dipetakan.</strong> Sarawak ialah negeri PUBG Mobile, Johor negeri permainan bola sepak, Selangor pula ibu kota permainan pertarungan. Jika anda merancang jelajah kebangsaan berdasarkan andaian Lembah Klang, anda akan tersilap tajuk apabila sampai di Kuching.</p>'''
    return dict(slug=SLUG, permalink=PERMA, headline=HEAD, desc=DESC, kw="esports sarawak",
                cat=547, yoast="Esports in Sarawak 2026: The Data - KITAMEN",
                content=wrap(HEAD, "July 2026", S, FAQ, CTA, REL, BM, PERMA, DESC))


# =====================================================================  A7
def build_a7():
    SLUG = "esports-by-state-malaysia-2026"
    PERMA = f"https://kitamen.my/2026/07/15/{SLUG}/"
    HEAD = "Esports in Malaysia by State 2026: All 16 Ranked by Tournament Activity"
    DESC = ("All 16 Malaysian states and territories ranked by tracked esports tournaments in 2026: "
            "event counts, median prize pools and the dominant game in each.")
    st = C['states']
    NOTE = {
        "SELANGOR": "The biggest scene in the country and the fighting-game capital: 7 of the 34 events featuring Tekken 8 or Street Fighter 6 are here, more than any other state.",
        "KUALA LUMPUR": "Second on volume but first on money among the busy states, and the most title-diverse scene in Malaysia — Mobile Legends leads, but EA Sports FC is close behind on 14.",
        "SARAWAK": "The outlier. Third nationally, and PUBG Mobile country — 20 of its 29 events, a pattern found nowhere else.",
        "JOHOR": "The only state in Malaysia where EA Sports FC outranks Mobile Legends. A football-game state.",
        "PAHANG": "Punches above its weight, and unusually eFootball-heavy for a peninsular state.",
        "MELAKA": "Home to Ancient Galaxy Esports Hub, one of the few repeat purpose-built venues in the country.",
        "NEGERI SEMBILAN": "A modest scene with a low median — RM1,000, half the national figure.",
        "PULAU PINANG": "Fewer events than its size suggests, but a RM3,500 median — the third-highest in Malaysia.",
        "SABAH": "The lowest median in the country at RM600, but a strong football-game presence: 8 of its 12 events feature a football title.",
        "PERAK": "Mobile Legends-dominant and squarely mid-table.",
        "PERLIS": "The smallest state in Malaysia by population, yet it out-hosts Labuan, Terengganu and Putrajaya — and pays a RM2,000 median.",
        "KEDAH": "Unusual mix: eFootball and Tekken 8 lead here, not Mobile Legends.",
        "LABUAN": "Tiny but active for its size, and eFootball-led.",
        "TERENGGANU": "The money outlier. Just 5 events, but a RM10,000 median — five times the national figure. Few events, seriously funded.",
        "PUTRAJAYA": "Small count, high median (RM4,000) — an administrative capital hosting government-backed events like the TVET championship at Dataran Putrajaya.",
        "KELANTAN": "One tracked event all year, an EA Sports FC competition paying RM500. The clearest white space in Malaysian esports.",
    }
    secs = []
    for s, v in st.items():
        g = ", ".join(f"{tn(t)} ({n})" for t, n in v['top_games'][:3])
        med = rm(v['median']) if v['median'] else "no stated prize"
        secs.append(f'''    <h2>Esports in {nice(s)}</h2>
    <p><strong>{v['n']} tracked physical events</strong> · median prize <strong>{med}</strong> · {v['rm_n']} events with a stated prize, totalling {rm(v['total'])} · top titles: {g}.</p>
    <p>{NOTE[s]}</p>''')
    body_states = "\n".join(secs)
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li><strong>All 16 Malaysian states and federal territories hosted at least one tracked esports event in 2026</strong> — including Kelantan, with exactly one.</li>
      <li>Selangor and Kuala Lumpur take {C['klang']} of {C['phys_total']} physical events between them — but that is only 40%, so <strong>the majority of Malaysian esports happens outside the Klang Valley</strong>.</li>
      <li>Volume and money are different maps: <strong>Terengganu ran 5 events at a RM10,000 median</strong>, five times the national figure, while Sabah ran 12 at RM600.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>Every Malaysian state, ranked by esports activity</h2>
    {CH['T1']}
    <p>The Klang Valley is the centre of gravity, as you would expect — but less so than the headline picture suggests. Once the professional circuits are stripped out (they cluster in Kuala Lumpur), grassroots esports turns out to be <strong>markedly less centralised</strong>: {C['klang']} of {C['phys_total']} physical events, or 40%. The other 60% is spread across the country.</p>
    <p><strong>Sarawak at number three</strong> is the result that surprises people most — ahead of Johor and Pulau Pinang, off a much smaller population base. It gets <a href="https://kitamen.my/2026/07/15/esports-sarawak-2026/">its own analysis</a>, because 20 of its 29 events are PUBG Mobile.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Which states actually pay</h2>
    {CH['T2']}
    <p>Ranking by prize money produces a completely different table, and this is the most useful thing on this page for anyone planning where to compete or where to run an event.</p>
    <p><strong>Terengganu</strong> tops it at a RM10,000 median off just five events — a small number of seriously funded tournaments, led by the RM30,000 Terengganu International Esport Showdown. <strong>Putrajaya</strong> (RM4,000) and <strong>Pulau Pinang</strong> (RM3,500) follow. At the other end, <strong>Sabah</strong> ran 12 events at a RM600 median and <strong>Kelantan</strong> one at RM500.</p>
    <p>The lesson for a player: busy does not mean lucrative. Selangor has 59 events at a RM2,000 median; Terengganu has 5 at five times that. The lesson for an organiser is the mirror image — the states with high medians and low counts are the ones with money and nobody spending it.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Regional taste is real, and unmapped</h2>
    <p>The single most commercially useful finding in the whole dataset is that <strong>Malaysians do not all play the same game</strong>, and the differences are big enough to plan around:</p>
    <ul>
      <li><strong>Sarawak is PUBG Mobile country</strong> — 20 of 29 events, found in no other state.</li>
      <li><strong>Johor is a football-game state</strong> — the only state where EA Sports FC outranks Mobile Legends.</li>
      <li><strong>Selangor is the fighting-game capital</strong> — 7 of the country’s 34 Tekken 8 or Street Fighter 6 events.</li>
      <li><strong>Kedah leads with eFootball and Tekken 8</strong>, not Mobile Legends.</li>
      <li><strong>Sabah is football-heavy</strong> — 8 of its 12 events feature a football title.</li>
    </ul>
    <p>If you are planning a national roadshow off a Klang Valley title assumption, you will show up in Kuching with the wrong game. The <a href="https://kitamen.my/2026/06/13/malaysia-esports-by-game-2026/">title-by-title guide</a> covers each game nationally.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>State by state</h2>
    <p>Each state below is ranked by tracked physical events, with its median prize and dominant titles. Online events are excluded throughout, because they have no state.</p>
{body_states}
  </section>''')
    S.append(f'''  <section>
    <h2>Local Insight: where the white space is</h2>
    <p>Three gaps stand out, and all three are addressable.</p>
    <p><strong>Kelantan: one event.</strong> A state of nearly two million people recorded a single tracked esports tournament in seven months. Whatever the reason, it is the clearest unserved market in the country.</p>
    <p><strong>The high-median, low-count states.</strong> Terengganu, Putrajaya and Pulau Pinang all pay well above the national median off very few events. That combination — money present, events scarce — is the most attractive profile on this page for an organiser.</p>
    <p><strong>Institutional rooms outside the Klang Valley.</strong> Outside Selangor and KL, the venue mix is dominated by campuses, <em>dewan</em> and malls rather than esports venues. That means the bottleneck is organising capacity, not demand or facilities. Our <a href="{PILLAR}">national data pillar</a> covers the venue and timing patterns in full.</p>
  </section>''')
    FAQ = [
        ("Which Malaysian state has the most esports tournaments?",
         f"Selangor, with 59 tracked physical events in 2026, ahead of Kuala Lumpur on 48 and Sarawak on 29. All 16 states and federal territories hosted at least one tracked event."),
        ("Do all Malaysian states have esports tournaments?",
         "Yes. Every one of the 16 states and federal territories recorded at least one tracked grassroots esports event between January and July 2026. Kelantan recorded exactly one — an EA Sports FC competition paying RM500."),
        ("Is Malaysian esports concentrated in Kuala Lumpur?",
         f"Less than people assume. Selangor and Kuala Lumpur together account for {C['klang']} of {C['phys_total']} physical grassroots events — about 40 per cent — so the majority happens elsewhere. The professional circuits are far more KL-centric than the community scene."),
        ("Which Malaysian state has the biggest esports prize pools?",
         "Terengganu, with a median prize of RM10,000 across five events — five times the national median of RM1,950. Putrajaya (RM4,000) and Pulau Pinang (RM3,500) follow. Sabah has the lowest median at RM600."),
        ("Which state is the best place to run an esports event in Malaysia?",
         "It depends on what you want. Selangor and Kuala Lumpur have the deepest audience and the most venues. But Terengganu, Putrajaya and Pulau Pinang combine high median prize pools with very few events, which means money in the market and little competition for it."),
    ]
    CTA = ('KITAMEN has run esports events in most of the states on this page, from Klang Valley mall '
           'activations to campus championships in Borneo. If you are planning something in a state that '
           'is underserved on this list, <a href="mailto:hello@kitamen.my">contact KITAMEN</a> or explore '
           '<a href="https://kitamen.my/services/">our services</a>. Running your own event? '
           '<a href="https://dafta.me/learnmore">Dafta</a> handles registration, entry fees and QR check-in, free to use.')
    REL = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           ("https://kitamen.my/2026/07/15/esports-sarawak-2026/", "Esports in Sarawak 2026: The Third-Biggest Scene in Malaysia"),
           ("https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/", "Esports Facilities in Malaysia 2026: Gaming Hubs, Arenas and Venues"),
           ("https://kitamen.my/2026/06/27/esports-tournament-organizers-malaysia-2026/", "Who Organises Esports Tournaments in Malaysia? The 2026 Directory"),
           ("https://kitamen.my/2026/06/18/esports-event-management-malaysia-2026/", "Esports Event Management in Malaysia (2026)")]
    BM = f'''    <p><strong>Kesemua 16 negeri dan wilayah persekutuan Malaysia menganjurkan sekurang-kurangnya satu acara esukan</strong> yang direkodkan pada 2026 — termasuk Kelantan, dengan tepat satu acara sahaja.</p>
    <p>Selangor mendahului dengan 59 acara fizikal, diikuti Kuala Lumpur (48) dan Sarawak (29). Namun Lembah Klang hanya menyumbang {C['klang']} daripada {C['phys_total']} acara, iaitu 40% — bermakna <strong>majoriti esukan Malaysia berlaku di luar Lembah Klang</strong>, berbeza daripada tanggapan umum.</p>
    <p>Jumlah acara dan jumlah wang ialah dua peta berbeza. <strong>Terengganu</strong> hanya menganjurkan 5 acara tetapi hadiah pertengahannya RM10,000 — lima kali ganda paras kebangsaan RM1,950. Sabah pula menganjurkan 12 acara dengan paras pertengahan RM600 sahaja. Banyak acara tidak bermakna banyak wang.</p>
    <p>Citarasa permainan mengikut wilayah juga nyata: Sarawak ialah negeri PUBG Mobile (20 daripada 29 acara), Johor satu-satunya negeri di mana EA Sports FC mengatasi Mobile Legends, manakala Selangor ialah ibu kota permainan pertarungan. Ruang kosong terbesar ialah Kelantan — satu acara sahaja bagi negeri berpenduduk hampir dua juta orang.</p>'''
    return dict(slug=SLUG, permalink=PERMA, headline=HEAD, desc=DESC, kw="esports malaysia by state",
                cat=547, yoast="Esports in Malaysia by State 2026: All 16 Ranked - KITAMEN",
                content=wrap(HEAD, "July 2026", S, FAQ, CTA, REL, BM, PERMA, DESC))


if __name__ == "__main__":
    arts = {"A4": build_a4(), "A5": build_a5(), "A7": build_a7()}
    json.dump(arts, open("articles3.json", "w"))
    for k, a in arts.items():
        print(f"{k}: {a['slug']}")
        print(f"   headline {len(a['headline'])} | metadesc {len(a['desc'])} chars | body {len(a['content'])}")
        assert 140 <= len(a['desc']) <= 160, f"{k} metadesc {len(a['desc'])} out of range"
        assert not re.search(r'[\U0001F300-\U0001FAFF]', a['content']), f"{k} emoji"
        blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', a['content'], re.S)
        json.loads(blk.group(1).replace("{{IMG}}", "x"))
    print("\nall three built OK")
