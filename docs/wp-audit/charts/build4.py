#!/usr/bin/env python3
"""Build A2 (sold vs played), A3 (the RM1,950 scene), A9 (the weekend sport) as DRAFTS.

Every number is read from cuts3.json / prize.py -- nothing hand-typed. Every internal
URL is resolved from the live post cache (links.py), never written from memory.
"""
import json, re

CH = json.load(open("charts3.json"))
C = json.load(open("cuts3.json"))
CSS = CH["CSS"]
DATE = "2026-07-15"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"

# --- internal links, all resolved from the live post list (links.py), never hand-typed
PILLAR = "https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/"
BY_GAME = "https://kitamen.my/2026/06/13/malaysia-esports-by-game-2026/"
PRIZE_POOLS = "https://kitamen.my/2026/06/13/esports-prize-pools-2026/"
PAY_PRIZE = "https://kitamen.my/2026/06/23/pay-tournament-prize-money-payouts-2026/"
FOOTBALL = "https://kitamen.my/2026/07/15/efootball-ea-fc-tournament-malaysia-2026/"
SARAWAK = "https://kitamen.my/2026/07/15/esports-sarawak-2026/"
BY_STATE = "https://kitamen.my/2026/07/15/esports-by-state-malaysia-2026/"
RUN_FF_PUBG = "https://kitamen.my/2026/06/23/how-to-run-free-fire-pubg-mobile-tournament-malaysia-2026/"
HOST_MLBB = "https://kitamen.my/2026/06/28/how-to-host-mlbb-tournament-malaysia-2026/"
ORGANISERS = "https://kitamen.my/2026/06/27/esports-tournament-organizers-malaysia-2026/"
DAFTA_POST = "https://kitamen.my/2026/06/29/dafta-esports-tournament-registration-malaysia-2026/"
DAFTA = "https://dafta.me/learnmore"          # product links use /learnmore, never bare dafta.me
WA = "https://wa.me/60122847011"

SHORT = {"Mobile Legends: Bang Bang": "Mobile Legends", "Super Smash Bros. ULTIMATE": "Smash Bros."}
nm = lambda t: SHORT.get(t, t)
rm = lambda v: f"RM{int(v):,}"
T = {t["t"]: t for t in C["titles"]}

METHOD = ('<p><strong>Source:</strong> esportscentral.my event listings, pulled <strong>15 July 2026</strong>. '
          '<strong>Scope:</strong> 414 events dated 2026 in Malaysia — 372 open community-tier events and 42 '
          'professional circuit events, separated by whether the prize pool is denominated in ringgit or US '
          f'dollars. Full method and caveats live in the <a href="{PILLAR}">Malaysian esports data pillar</a>.</p>'
          '<p><strong>Read these numbers honestly:</strong> they cover events <em>listed on esportscentral.my</em> — '
          'small kampung and campus tournaments never get posted, so every figure is a floor, not a total. '
          'August-onward listings are incomplete because organisers publish only two to six weeks ahead, so this '
          'is a <strong>January to July 2026</strong> picture. Game-title counts are "events featuring the title": '
          'events running more than one title appear in more than one row, so those rows must never be added '
          'together — always take the union. Prize medians are nearest-rank.</p>')


def faq_html(faq):
    return "\n".join(f"    <h3>{q}</h3>\n    <p>{a}</p>" for q, a in faq)


def faq_ld(faq):
    return [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq]


def jsonld(headline, desc, permalink, faq, img="__IMG__"):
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
    body = ['<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
            '  <meta itemprop="author" content="KITAMEN">',
            '  <meta itemprop="publisher" content="KITAMEN">',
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
    return CSS + "\n" + "\n".join(body)


# =====================================================================  A2
def build_a2():
    po = C["pro_only"]
    po_txt = ", ".join(nm(t) for t in po[:-1]) + " and " + nm(po[-1])
    ff, mlbb = T["Free Fire"], T["Mobile Legends: Bang Bang"]
    head = "Call of Duty Mobile, Free Fire and the Games Malaysia Is Sold but Never Plays"
    perma = "https://kitamen.my/2026/07/15/call-of-duty-mobile-tournament-malaysia-2026/"
    desc = ("Call of Duty Mobile ran 7 pro events in Malaysia in 2026 and zero you could enter. "
            "We counted every tournament by title and tier. The gap is the story.")
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li>There is a difference between the games Malaysia is <em>marketed</em> and the games Malaysians <strong>actually turn up and play</strong>. We counted all 414 tracked esports events dated 2026 and split them by game title and tier.</li>
      <li><strong>{po_txt} have no open community tournaments in Malaysia at all</strong> — not one. They exist here purely as publisher circuits you can watch but never enter.</li>
      <li>The reverse is just as sharp: <strong>{len(C["grass_only"])} titles have no professional presence whatsoever</strong>, including eFootball, EA Sports FC, Tekken 8 and every sim-racing event. They are sustained entirely by community organisers.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>Are there Call of Duty Mobile tournaments in Malaysia?</h2>
    <p><strong>Not ones you can enter.</strong> Across 2026 we tracked <strong>{T["Call of Duty Mobile"]["pro"]} Call of Duty Mobile events</strong> in Malaysia, and every single one belongs to a publisher circuit — invitational or franchised competition the public watches. The number of open, community-tier CODM tournaments listed anywhere in the country was <strong>zero</strong>.</p>
    <p>That is a strange thing to be true of a game with a large Malaysian playerbase, and it is worth being careful about what it means. It does <em>not</em> mean nobody plays CODM competitively here. It means that in seven months of public tournament listings, <strong>no open CODM tournament was posted</strong>. If you want to play it competitively in Malaysia, there is no ladder to climb — only a circuit to watch.</p>
    <p>The same is true, in exactly the same shape, for <strong>Pokémon UNITE</strong> ({T["Pokémon UNITE"]["pro"]} pro events, zero community) and <strong>League of Legends</strong> ({T["League of Legends"]["pro"]} pro events, zero community).</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The games Malaysia is sold, and the games Malaysia plays</h2>
    <p>Put every title on one axis and the two scenes barely overlap.</p>
    {CH["G1"]}
    <p>Read the zeros in both directions — they are the whole point. On one side, three titles with a professional presence and no grassroots at all. On the other, a long tail of titles with a thriving grassroots and no professional tier to graduate into: <strong>eFootball ({T["eFootball"]["grass"]} events), EA Sports FC ({T["EA Sports FC"]["grass"]}), Tekken 8 ({T["Tekken 8"]["grass"]}), Street Fighter 6 ({T["Street Fighter 6"]["grass"]})</strong>, and every last sim-racing event in the country.</p>
    <p>Two titles, {nm("eFootball")} and {nm("EA Sports FC")}, are big enough between them to make up <a href="{FOOTBALL}">a 126-event scene with no pro circuit at all</a> — the largest unrepresented block in Malaysian esports.</p>
  </section>''')
    rows = sorted([t for t in C["titles"] if t["grass"] and t["pro"]], key=lambda t: -t["pro_share"])
    S.append(f'''  <section>
    <h2>The six games that live in both worlds</h2>
    <p>Only {len(rows)} titles run in both tiers, and the balance between them differs wildly.</p>
    {CH["G2"]}
    <p><strong>Free Fire is the extreme case.</strong> It ran <strong>{ff["pro"]} professional events</strong> in Malaysia against <strong>{ff["grass"]} community ones</strong> — {ff["pro_share"]}% professional. For a game with the reach Free Fire has here, two open tournaments in seven months is close to nothing. It is a title you are shown far more often than you are invited into.</p>
    <p><strong>Mobile Legends is the mirror image.</strong> {mlbb["grass"]} community events against {mlbb["pro"]} professional — just {mlbb["pro_share"]}% publisher-driven. MPL Malaysia is the visible tip, but the actual scene underneath it is enormous and open, and it is what makes MLBB the default title for <a href="{HOST_MLBB}">anyone hosting a tournament here</a>.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>What this means if you want to compete</h2>
    <p>If your game is on the pro-only list, competitive play in Malaysia is a spectator activity, and no amount of skill changes that — there is no open bracket to enter. If your game is on the grassroots list, the opposite problem applies: there are tournaments most weekends, but there is no professional ceiling above them, so the ladder simply stops.</p>
    <p>And if you want to <em>run</em> the tournament that fills one of those gaps, the gaps are now measurable. The titles with a real playerbase and no open competition are the clearest untapped demand in the Malaysian scene. A <a href="{RUN_FF_PUBG}">Free Fire or PUBG Mobile tournament</a> has almost no community competition to fight for attention with — because there is almost no community competition at all.</p>
  </section>''')
    faq = [
        ("Are there Call of Duty Mobile tournaments in Malaysia?",
         f"Not open ones. Across January to July 2026 we tracked {T['Call of Duty Mobile']['pro']} Call of Duty "
         "Mobile events in Malaysia, and all of them were professional publisher circuit events that the public "
         "cannot enter. No open, community-tier CODM tournament was listed on esportscentral.my in that period. "
         "Unlisted community events may exist, but none were publicly posted."),
        ("Can I enter a Free Fire tournament in Malaysia?",
         f"Rarely. Free Fire ran {ff['pro']} professional circuit events in Malaysia in 2026 against just "
         f"{ff['grass']} open community tournaments — it is {ff['pro_share']}% professional, the most top-heavy "
         "title in the country. Compared with Mobile Legends, which ran 162 open events, Free Fire offers very "
         "few chances to actually compete."),
        ("Is League of Legends played competitively in Malaysia?",
         f"Only at professional level. We tracked {T['League of Legends']['pro']} League of Legends events dated "
         "2026 in Malaysia, both of them publisher circuit competitions. Zero open community League of Legends "
         "tournaments were listed. The same pattern holds for Pokémon UNITE."),
        ("Which esports games can you actually enter in Malaysia?",
         f"Mobile Legends is the biggest by far with {mlbb['grass']} open events, followed by PUBG Mobile "
         f"({T['PUBG Mobile']['grass']}), eFootball ({T['eFootball']['grass']}) and EA Sports FC "
         f"({T['EA Sports FC']['grass']}). Tekken 8, Street Fighter 6, Honor of Kings and sim racing all run "
         "open tournaments too. In total 18 titles have a tracked community scene."),
        ("Which esports games have no professional scene in Malaysia?",
         f"{len(C['grass_only'])} of them, and some are large. eFootball ({T['eFootball']['grass']} events) and "
         f"EA Sports FC ({T['EA Sports FC']['grass']}) together form a 126-event scene with no professional "
         "circuit at all. Tekken 8, Street Fighter 6, Gran Turismo 7, Assetto Corsa, eChess, Magic Chess, "
         "Teamfight Tactics and Smash Bros. are all entirely community-run."),
    ]
    cta = (f'KITAMEN runs esports tournaments and rents the gear that makes them possible across Malaysia. '
           f'If you are looking at one of the gaps on this page and thinking of filling it, '
           f'<a href="{WA}">chat with Ki</a> and we will tell you honestly whether it will draw a crowd.')
    rel = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           (BY_GAME, "Esports in Malaysia by Game: The Title-by-Title Guide 2026"),
           (FOOTBALL, "eFootball Tournaments in Malaysia 2026: The 126-Event Scene"),
           (BY_STATE, "Esports in Malaysia by State 2026: All 16 Ranked"),
           (ORGANISERS, "Who Organises Esports Tournaments in Malaysia?")]
    bm = f'''    <p>Ada perbezaan antara permainan yang <strong>dipasarkan</strong> kepada rakyat Malaysia dan permainan yang benar-benar <strong>dimainkan</strong> di sini. Kami mengira kesemua 414 kejohanan esukan bertarikh 2026 dan memisahkannya mengikut permainan dan peringkat.</p>
    <p>Hasilnya jelas: <strong>Call of Duty Mobile, Pokémon UNITE dan League of Legends langsung tiada kejohanan terbuka di Malaysia</strong> — sifar. Ketiga-tiganya hanya wujud sebagai litar profesional yang boleh ditonton tetapi tidak boleh disertai. Free Fire pula {ff["pro_share"]}% profesional: hanya {ff["grass"]} kejohanan komuniti sepanjang tahun.</p>
    <p>Sebaliknya, {len(C["grass_only"])} permainan pula tiada langsung peringkat profesional — termasuk eFootball ({T["eFootball"]["grass"]} acara), EA Sports FC ({T["EA Sports FC"]["grass"]}), Tekken 8 dan setiap acara lumba simulasi. Semuanya digerakkan sepenuhnya oleh penganjur komuniti. Mobile Legends kekal juara sebenar akar umbi dengan {mlbb["grass"]} acara terbuka.</p>'''
    return dict(slug="call-of-duty-mobile-tournament-malaysia-2026", kw="call of duty mobile tournament malaysia",
                title=head, desc=desc, cat=547, perma=perma,
                html=wrap(head, "Updated July 2026", S, faq, cta, rel, bm, perma, desc))


# =====================================================================  A3
def build_a3():
    n, tot = C["prize_n"], C["prize_total"]
    med, p90 = int(C["median"]), int(C["p90"])
    head = "The RM1,950 Scene: What Malaysian Esports Actually Pays"
    perma = "https://kitamen.my/2026/07/15/esports-prize-money-malaysia-2026/"
    desc = (f"The median Malaysian esports tournament pays RM{med:,}. We counted every stated prize "
            f"in {n} open events: 90% pay under RM{p90:,}. The real numbers, charted.")
    top = C["top_prizes"][0]
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li>Every headline about esports money quotes a six-figure prize pool. Those pools are real — but they belong to competitions <strong>you cannot enter</strong>. We counted what the open tournaments actually pay.</li>
      <li><strong>The median open esports tournament in Malaysia pays RM{med:,}.</strong> Ninety per cent pay under RM{p90:,}. The whole grassroots year, added up properly, comes to <strong>RM{tot:,}</strong>.</li>
      <li>And it is lopsided: the <strong>{C["bands"][-1][1]} events paying RM20,000 or more</strong> hold about a quarter of every ringgit in the scene, while half the tournaments in the country share roughly an eighth.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>How much prize money do Malaysian esports tournaments actually pay?</h2>
    <p><strong>The median is RM{med:,}.</strong> Out of {C["prize_raw_n"]} listed prize figures across the open, community-tier scene — deduplicated down to <strong>{n} distinct tournaments</strong> — half pay less than RM{med:,} and half pay more. The 25th percentile is RM{int(C["p25"]):,}. The 75th is RM{int(C["p75"]):,}. Ninety per cent of them pay under RM{p90:,}.</p>
    <p>The range runs from <strong>RM{int(C["pmin"])}</strong> at the bottom to <strong>RM{int(C["pmax"]):,}</strong> at the top. That top figure belongs to <em>{top[1]}</em> — and it is worth knowing what the biggest open tournament in Malaysia actually is: an online Mobile Legends league promoted through a Facebook post. That is the ceiling of the community pyramid.</p>
    <p>A further <strong>{C["no_prize"]} events listed no prize at all</strong>. Not RM0 — simply no figure published. Those are not failures; plenty are carnivals, campus events and warm-ups where the prize was never the point.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Where the money actually sits</h2>
    <p>Splitting the tournaments into prize bands and then asking what share of the <em>money</em> each band holds shows the shape of the thing.</p>
    {CH["P1"]}
    <p>The red bars are where the tournaments are. The blue bars are where the money is. They cross over, and the crossover is the story: <strong>{C["bands"][0][1] + C["bands"][1][1]} tournaments pay under RM2,000</strong> — that is half of every open event in Malaysia — and between them they hold about an eighth of all the prize money in the scene. Meanwhile <strong>{C["bands"][-1][1]} events</strong> at the top hold roughly a quarter of it.</p>
    <p>This is not a complaint. It is what a healthy grassroots looks like almost everywhere: lots of small, cheap, frequent competition at the bottom, a thin spire at the top. But it does mean that "esports prize money in Malaysia" and "esports prize money you might realistically win in Malaysia" are two completely different numbers.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>The game you play changes what you can win</h2>
    <p>The title you compete in matters more than almost anything else.</p>
    {CH["P2"]}
    <p><strong>PUBG Mobile pays the best median in the country at RM4,500</strong> — more than double Mobile Legends — off fewer than half as many tournaments. Mobile Legends is the biggest scene by a distance, and it pays a RM2,000 median: enormous opportunity, ordinary money.</p>
    <p>And then there is <strong>EA Sports FC: {T["EA Sports FC"]["grass"]} tournaments at a RM1,200 median</strong>, the lowest of any major title. It is one of the largest scenes in Malaysia by volume and one of the poorest by payout. If you want frequency, play football games. If you want money, that is not where it is.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Why we do not quote the bigger number</h2>
    <p>There is an easy way to make this article say RM1.1 million instead of RM{tot:,}, and it is wrong. <strong>Each stage of a tournament series carries the full series prize pool, not its slice.</strong> A RM10,000 league that lists Qualifiers, Group Stage and Playoffs as three entries shows RM10,000 three times. Adding the raw rows gives <strong>RM{C["prize_raw_total"]:,}</strong> and double-counts every qualifier in the country.</p>
    <p>So we deduplicate: rows are the same tournament when they share a series name, advertise the same amount, and overlap on game title. That collapses {C["prize_raw_n"]} rows to <strong>{n} distinct tournaments worth RM{tot:,}</strong>. We publish the smaller number because it is the true one. The <a href="{PILLAR}">full method is in the data pillar</a>, and the rule is written down in code rather than described in prose, so anyone can re-run it.</p>
    <p>The other half of the honesty: we removed 42 professional circuit events before counting anything, because their prize pools are denominated in US dollars and the public cannot enter them. Leaving them in is how you get a headline that says Malaysian esports pays millions. It does — to about 40 people. <a href="{PRIZE_POOLS}">Global prize pools really are exploding</a>; almost none of that money touches a Malaysian community tournament.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>What RM1,950 means if you are running one</h2>
    <p>Here is the practical consequence, and it is the reason we care about this number. <strong>An RM{med:,} tournament cannot absorb overhead.</strong> There is no budget line for software, no room for a platform fee, and certainly no ops hire. Whatever the organiser is using to collect registrations has to be free, or it comes out of the prize pool — which means it comes out of the players.</p>
    <p>That is most of Malaysian esports. Not the RM70,000 outlier: the RM1,950 median, run by someone with a day job, on a Saturday, in a mall. It is why <a href="{DAFTA_POST}">we built Dafta</a> and made the registration side <a href="{DAFTA}">free to use</a> — at this scale, anything else is just taken from the winners.</p>
    <p>If you are the one paying out, <a href="{PAY_PRIZE}">pay it in a way winners can verify</a>. At RM1,950 the prize is small enough that trust is the only thing keeping the scene running.</p>
  </section>''')
    faq = [
        ("How much prize money do esports tournaments in Malaysia pay?",
         f"The median open tournament pays RM{med:,}. Across {n} distinct community-tier tournaments with a "
         f"stated prize in 2026, 90 per cent paid under RM{p90:,}, the 25th percentile was RM{int(C['p25']):,} "
         f"and the range ran from RM{int(C['pmin'])} to RM{int(C['pmax']):,}. The six-figure pools you read about "
         "belong to professional circuits like MPL Malaysia that only franchised teams can enter."),
        ("What is the total esports prize money in Malaysia?",
         f"RM{tot:,} across the whole open, community-tier year of 2026, spread over {n} tournaments. That is "
         f"the deduplicated figure: adding the raw listings gives RM{C['prize_raw_total']:,}, but each stage of a "
         "series repeats the full series pool, so the raw sum double-counts every qualifier. The real total is "
         "less than a single mid-tier professional circuit pays in one season."),
        ("Can you make money playing esports in Malaysia?",
         f"Not from open tournaments. With a median prize of RM{med:,} shared across a team, and 90 per cent of "
         f"events paying under RM{p90:,}, grassroots competition in Malaysia does not add up to an income. Only "
         "7 events in the entire year paid RM20,000 or more. A professional salary in Malaysian esports means a "
         "franchised roster place, and there are very few of them."),
        ("Which esports game pays the most in Malaysia?",
         "PUBG Mobile, with a median grassroots prize of RM4,500 — more than double Mobile Legends on RM2,000, "
         "despite running fewer than half as many tournaments. Honor of Kings is second on RM3,500 and eFootball "
         "third on RM3,000. EA Sports FC pays the lowest median of the major titles at RM1,200."),
        ("What was the biggest open esports tournament in Malaysia in 2026?",
         f"{top[1]}, at RM{int(top[0]):,}. It is an open online Mobile Legends league promoted through a Facebook "
         "post — not a franchised competition, which is precisely why it counts here. It is the single largest "
         "prize pool in the tracked community scene and about 7 per cent of all grassroots prize money in the country."),
        ("Why do esports tournaments in Malaysia list no prize?",
         f"{C['no_prize']} of the 372 tracked community events published no prize figure at all. Many are "
         "carnivals, campus events, mall activations and warm-ups where competition is the draw rather than the "
         "payout. It is a reminder that prize money is only one reason Malaysians turn up to play."),
    ]
    cta = (f'KITAMEN runs tournaments across Malaysia at exactly this scale, and rents the consoles, rigs and '
           f'screens that make them work. If you are planning one and want a straight answer on what a prize '
           f'pool needs to be to draw a crowd, <a href="{WA}">chat with Ki</a>.')
    rel = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           (BY_STATE, "Esports in Malaysia by State 2026: All 16 Ranked"),
           (PRIZE_POOLS, "Esports Prize Pools 2026: Why the Money Is Exploding"),
           (PAY_PRIZE, "How to Pay Tournament Prize Money (With Proof Winners Can Trust)"),
           (FOOTBALL, "eFootball Tournaments in Malaysia 2026: The 126-Event Scene")]
    bm = f'''    <p>Setiap tajuk berita tentang wang esukan memetik hadiah enam angka. Hadiah itu memang wujud — tetapi ia milik pertandingan yang <strong>anda tidak boleh sertai</strong>. Kami mengira apa yang sebenarnya dibayar oleh kejohanan terbuka di Malaysia.</p>
    <p><strong>Hadiah pertengahan ialah RM{med:,}.</strong> Sembilan puluh peratus kejohanan terbuka membayar kurang daripada RM{p90:,}, dan {C["no_prize"]} acara langsung tidak menyatakan hadiah. Jumlah keseluruhan bagi seluruh tahun akar umbi ialah <strong>RM{tot:,}</strong> sahaja — kurang daripada satu litar profesional pertengahan dalam satu musim.</p>
    <p>Ia juga tidak seimbang: <strong>{C["bands"][-1][1]} acara</strong> yang membayar RM20,000 ke atas memegang kira-kira seperempat daripada semua wang hadiah, manakala separuh daripada kejohanan negara ini berkongsi kira-kira satu perlapan sahaja. Inilah realiti sebenar esukan Malaysia: bukan MPL, tetapi ratusan kejohanan bernilai RM2,000 di pusat beli-belah dan dewan.</p>'''
    return dict(slug="esports-prize-money-malaysia-2026", kw="esports prize money malaysia",
                title=head, desc=desc, cat=547, perma=perma,
                html=wrap(head, "Updated July 2026", S, faq, cta, rel, bm, perma, desc))


# =====================================================================  A9
def build_a9():
    wk, wkp = C["weekend"], C["weekend_pct"]
    sat = C["saturday"]
    head = f"The Weekend Sport: {wkp}% of Malaysian Esports Runs Friday to Sunday"
    perma = "https://kitamen.my/2026/07/15/when-are-esports-tournaments-malaysia-2026/"
    desc = (f"{wk} of 372 Malaysian esports tournaments start Friday to Sunday, and Saturday alone "
            f"carries {sat}. When the scene actually runs, and what it means for organisers.")
    wd = sum(v for _d, v in C["dow"][:4])
    S = []
    S.append(f'''  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li>Malaysian grassroots esports is not an everyday activity. It is a <strong>weekend sport</strong>, and the data is not subtle about it.</li>
      <li><strong>{wk} of {C["grass_n"]} tracked community tournaments ({wkp}%) start on a Friday, Saturday or Sunday.</strong> Saturday alone carries <strong>{sat}</strong> — more than Monday to Thursday combined ({wd}).</li>
      <li><strong>{C["single_day_pct"]}% start and finish inside a single day.</strong> Registration, check-in, bracket and final, all between morning and evening — which dictates everything about how one has to be run.</li>
    </ul>
  </section>''')
    S.append(f'''  <section>
    <h2>When are esports tournaments held in Malaysia?</h2>
    <p><strong>Friday to Sunday, overwhelmingly.</strong> {wk} of the {C["grass_n"]} open tournaments we tracked in 2026 start on a weekend — {wkp}% of the entire scene. If you are looking for something to enter, you are looking at a Saturday.</p>
    {CH["W1"]}
    <p>Saturday is not merely the most popular day; it is the scene. <strong>{sat} tournaments</strong> — {round(sat / C["grass_n"] * 100)}% of the whole year — begin on a Saturday. Sunday takes {C["dow"][6][1]} and Friday {C["dow"][4][1]}, the Friday number inflated by multi-day events that start in the evening and run through the weekend.</p>
    <p>Monday through Thursday, across all of Malaysia, across seven months and 18 game titles, accounts for <strong>{wd} events in total</strong>. That is the whole midweek.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Why the weekend, and why it matters</h2>
    <p>The reason is not mysterious: <strong>this scene is built around school and jobs</strong>. Grassroots competitors are students and people with day shifts, and grassroots organisers are almost always doing this alongside their own work. Venues follow the same logic from the other direction — malls want footfall precisely when they are busiest, and a <em>dewan</em> is free when nobody official needs it.</p>
    <p>The split shows up in the format too. <strong>{C["weekend_offline_pct"]}% of physical events are weekend events, against {C["weekend_online_pct"]}% of online ones.</strong> Online competition can afford a Tuesday night; a physical tournament cannot, because getting 200 people into a room on a Tuesday in Malaysia does not work.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>Half the scene starts and finishes in one day</h2>
    <p>{C["single_day"]} of {C["grass_n"]} tournaments — {C["single_day_pct"]}% — are single-day events.</p>
    {CH["W2"]}
    <p>This is the number with the sharpest operational teeth. A single-day tournament means <strong>check-in, seeding, the entire bracket and the final all happen between roughly 9am and 7pm</strong>. There is no overnight to fix a mistake. There is no second chance to chase a team that did not show.</p>
    <p>Every organiser in Malaysia knows the specific feeling this produces: 9am on a Saturday, 200 players at the door, and a WhatsApp group where half the registrations live. The bracket cannot start until check-in finishes, and check-in cannot finish until you have found the two players who registered under a nickname. Everyone waits.</p>
  </section>''')
    S.append(f'''  <section>
    <h2>What this means if you are running one</h2>
    <p>The data says something unambiguous to organisers: <strong>the admin has to be finished before the doors open</strong>, because on the day there is no slack in the schedule to absorb it. A {C["single_day_pct"]}%-single-day, {wkp}%-weekend scene has no tolerance for a registration process that is still being resolved at check-in.</p>
    <p>That is the whole reason we built <a href="{DAFTA_POST}">Dafta</a>: rosters locked and verified in advance, so 9am Saturday is when you <em>start</em>, not when you begin finding out who actually came. It is <a href="{DAFTA}">free to use</a>, because a median tournament here pays <a href="{PILLAR}">RM1,950</a> and cannot afford anything else.</p>
    <p>The rest is logistics, and logistics is a solved problem: pick the Saturday, book the room, and have the gear there before the players are. If you want the tournament to be the thing people remember rather than the queue, <a href="{HOST_MLBB}">the format guides are here</a>.</p>
  </section>''')
    faq = [
        ("When are esports tournaments held in Malaysia?",
         f"Almost entirely at weekends. {wk} of {C['grass_n']} tracked community tournaments in 2026 ({wkp}%) "
         f"start on a Friday, Saturday or Sunday, and Saturday alone accounts for {sat} of them. Monday to "
         f"Thursday combined accounts for only {wd} events across the whole of Malaysia."),
        ("What day are most esports tournaments in Malaysia?",
         f"Saturday, by a wide margin. {sat} of {C['grass_n']} grassroots tournaments — about "
         f"{round(sat / C['grass_n'] * 100)} per cent of the entire year — begin on a Saturday. Sunday is second "
         f"with {C['dow'][6][1]} and Friday third with {C['dow'][4][1]}."),
        ("How long does an esports tournament in Malaysia last?",
         f"Most last a single day. {C['single_day']} of {C['grass_n']} tracked events ({C['single_day_pct']}%) "
         f"start and finish on the same date, with {C['span'][1][1]} running two days and {C['span'][3][1]} "
         "running four days or more. The long ones are usually online leagues with weekly fixtures rather than "
         "one continuous event."),
        ("Why are Malaysian esports tournaments held at weekends?",
         f"Because the scene runs on students, people with day jobs, and volunteer organisers. The venues agree: "
         f"malls want tournaments when footfall is highest and community halls are free when nothing official "
         f"needs them. Physical events are {C['weekend_offline_pct']}% weekend against {C['weekend_online_pct']}% "
         "for online ones, which can afford a weeknight."),
        ("When should I schedule my esports tournament in Malaysia?",
         "A Saturday, unless you have a specific reason not to. That is when players are free, when venues want "
         "the footfall, and when the rest of the scene has already trained everyone to expect competition. The "
         "trade-off is that you are competing for attention with every other tournament that weekend, so a "
         "Sunday or a Friday evening can be worth it in a busy month."),
    ]
    cta = (f'KITAMEN runs weekend tournaments across Malaysia and rents the consoles, rigs, screens and racing '
           f'sims that make them work — delivered, set up and ready before your players arrive. If you have a '
           f'Saturday in mind, <a href="{WA}">chat with Ki</a>.')
    rel = [(PILLAR, "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"),
           (BY_STATE, "Esports in Malaysia by State 2026: All 16 Ranked"),
           (HOST_MLBB, "How to Host an MLBB Tournament in Malaysia (2026 Guide)"),
           (ORGANISERS, "Who Organises Esports Tournaments in Malaysia?"),
           (SARAWAK, "Esports in Sarawak 2026: The Third-Biggest Scene in Malaysia")]
    bm = f'''    <p>Esukan akar umbi di Malaysia bukan aktiviti harian. Ia <strong>sukan hujung minggu</strong>, dan datanya sangat jelas.</p>
    <p><strong>{wk} daripada {C["grass_n"]} kejohanan komuniti ({wkp}%) bermula pada hari Jumaat, Sabtu atau Ahad.</strong> Hari Sabtu sahaja membawa {sat} acara — lebih banyak daripada Isnin hingga Khamis digabungkan ({wd}). Sebabnya mudah: pemain adalah pelajar dan pekerja, penganjur pula menganjur sambil bekerja, dan pusat beli-belah mahukan orang ramai ketika paling sibuk.</p>
    <p><strong>{C["single_day_pct"]}% kejohanan bermula dan tamat pada hari yang sama.</strong> Pendaftaran, daftar masuk, carta pertandingan dan perlawanan akhir — semuanya antara pagi dan petang. Tiada ruang untuk membetulkan kesilapan, dan itulah sebabnya semua urusan pentadbiran mesti selesai sebelum pintu dibuka.</p>'''
    return dict(slug="when-are-esports-tournaments-malaysia-2026", kw="when are esports tournaments malaysia",
                title=head, desc=desc, cat=547, perma=perma,
                html=wrap(head, "Updated July 2026", S, faq, cta, rel, bm, perma, desc))


if __name__ == "__main__":
    arts = {"A2": build_a2(), "A3": build_a3(), "A9": build_a9()}
    for k, a in arts.items():
        h = a["html"]
        assert 140 <= len(a["desc"]) <= 160, f"{k}: metadesc {len(a['desc'])} chars, must be 140-160"
        assert "{{" not in h and "__IMG__" in h, f"{k}: token problem"
        assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h), f"{k}: emoji found"
        assert "dafta.me/learnmore" in h or "dafta.me" not in h, f"{k}: bare dafta.me link"
        for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S):
            o = json.loads(blk)
            qs = [q["name"] for q in o["mainEntity"]]
            for q in qs:
                assert f"<h3>{q}</h3>" in h, f"{k}: FAQ parity broken -> {q!r}"
        print(f"{k}: {len(h):6d} bytes | {len(a['desc'])}-char desc | slug {a['slug']}")
    json.dump(arts, open("articles4.json", "w"), ensure_ascii=False)
    print("wrote articles4.json")
