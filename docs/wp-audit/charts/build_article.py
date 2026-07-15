#!/usr/bin/env python3
"""Rebuild post #89651 as the Malaysian grassroots esports data pillar.
In-place: keeps slug / permalink / focus keyword so the existing rankings hold.
"""
import json, re
from prize import load, dedup

P = json.load(open("charts.json"))

# Prize figures are DERIVED, never hand-typed: this article and chart C4 must move
# together, and a hardcoded total here would silently revert the published pillar
# the next time anyone re-runs this script. See prize.py for the dedup rule.
_PRIZE = sorted(a for _r, a in dedup(load()))
PRIZE_N = len(_PRIZE)                       # 255 tournaments with a stated RM pool
PRIZE_TOTAL = f"{int(sum(_PRIZE)):,}"       # RM932,046
PRIZE_RAW_TOTAL = "1,108,746"               # the naive row-sum, cited as the trap

PID = 89651
PERMALINK = "https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/"
HEADLINE = "Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter"
DATE_PUB = "2026-06-13"
DATE_MOD = "2026-07-15"
METADESC = ("We counted every esports tournament listed in Malaysia for 2026: 353 open events in "
            "seven months, all 16 states, median prize RM1,950. The data, charted.")
FOCUSKW = "esports tournament malaysia"

# One FAQ list -> both the visible <h3>/<p> and the JSON-LD mainEntity, so parity cannot drift.
# Curly punctuation only (wptexturize curls the visible copy but not the JSON-LD).
FAQ = [
    ("How many esports tournaments are held in Malaysia?",
     "About 50 a month. Across January to July 2026 we counted 353 open, community-tier esports "
     "tournaments listed on esportscentral.my, plus a further 42 professional circuit events the "
     "public cannot enter. The busiest months were June (76) and July (77)."),
    ("What is the average esports prize pool in Malaysia?",
     "The median open tournament in Malaysia pays RM1,950. Ninety per cent pay under RM9,000, and "
     "97 of the 372 tracked events list no prize at all. Only seven events in the whole year paid "
     "RM20,000 or more. The frequently quoted six-figure prize pools belong to publisher circuits "
     "like MPL Malaysia, which only franchised teams can enter."),
    ("Which game has the most tournaments in Malaysia?",
     "Mobile Legends: Bang Bang, with 162 grassroots events — 44 per cent of the tracked community "
     "scene. PUBG Mobile is second with 75, followed by eFootball (72) and EA Sports FC (66). "
     "Together the two football titles account for 126 unique events."),
    ("Which Malaysian state has the most esports tournaments?",
     "Selangor, with 59 physical events, ahead of Kuala Lumpur on 48. Sarawak is third nationally "
     "with 29, ahead of both Johor and Pulau Pinang. All 16 states and federal territories hosted "
     "at least one tracked event in 2026."),
    ("Can anyone enter an esports tournament in Malaysia?",
     "Yes. The 372 grassroots events we tracked in 2026 are open, public tournaments that anyone "
     "can register for, most of them through a form or a WhatsApp group. The professional circuits "
     "— MPL Malaysia, PMPL, FFMC, VALORANT Challengers — are invitational or franchised, so the "
     "public watches those rather than joins them."),
    ("Where are esports tournaments held in Malaysia?",
     "Mostly in borrowed rooms. Of 265 physical events, 44 were held in shopping malls and 40 in "
     "community halls (dewan) — together a third of the scene. Purpose-built esports hubs hosted "
     "about 10 per cent, university campuses 24 events and schools just four."),
]

TILES = P["TILES"]


def faq_html():
    out = []
    for q, a in FAQ:
        out.append(f"    <h3>{q}</h3>\n    <p>{a}</p>")
    return "\n".join(out)


def faq_jsonld():
    return [{"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]


BODY = f"""<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">
  <meta itemprop="author" content="KITAMEN">
  <meta itemprop="publisher" content="KITAMEN">
  <meta itemprop="datePublished" content="{DATE_PUB}">
  <meta itemprop="headline" content="{HEADLINE}">
  <meta itemprop="description" content="An original count of every esports tournament listed in Malaysia for 2026, separated into the professional circuits you watch and the open tournaments you can enter.">

  <h1>{HEADLINE}</h1>
  <p class="subtitle">By KITAMEN • Updated July 2026</p>

  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li>Everyone writes about MPL Malaysia. Almost nobody counts the tournaments you can actually sign up for — so we did, one by one, from the public listings on esportscentral.my.</li>
      <li><strong>353 open esports tournaments ran in Malaysia between January and July 2026</strong> — roughly 50 a month, across all 16 states and federal territories, spread over 18 game titles.</li>
      <li>The scene is far poorer and far more physical than the headlines suggest: <strong>the median prize pool is RM1,950</strong>, 90% pay under RM9,000, and three quarters of events happen in a real room — usually a shopping mall or a <em>dewan</em>.</li>
    </ul>
  </section>

  <section>
    <h2>How many esports tournaments are held in Malaysia?</h2>
    <p>About <strong>50 a month</strong>. We tracked <strong>414 esports events</strong> dated 2026 in Malaysia, then split them into two very different scenes: <strong>42 professional circuit events</strong> that only invited or franchised teams can enter, and <strong>372 open, community-tier tournaments</strong> that anyone can register for. Of those 372, <strong>353 fall between January and July 2026</strong>.</p>
    {TILES}
    {P['C1']}
    <p>Read the tail honestly: the data was pulled on <strong>15 July 2026</strong>, and Malaysian organisers typically publish a tournament only two to six weeks before it runs. August onward is not a collapse in the scene — it is simply the future, not yet posted. Every figure on this page is therefore a <strong>January to July 2026</strong> figure.</p>
  </section>

  <section>
    <h2>Why we removed 42 events from the count</h2>
    <p>Most published numbers about Malaysian esports are inflated by a single mistake: they mix the professional circuits in with everything else. MPL Malaysia and the community tournament in a Kuching mall are not the same activity, and averaging them together produces a picture that describes neither.</p>
    <p>We separated them on a structural signal rather than a judgement call: <strong>publishers budget in US dollars, community organisers budget in ringgit</strong>. Every one of the 20 USD-denominated series in the data is a publisher or regional circuit — MPL Malaysia S17, PMPL, FFMC, VALORANT Challengers SEA, Garena Masters, the Honor of Kings league, M7, the Esports Nations Cup. Every ringgit event is domestic community, state or government. The rule is clean, and it also happens to catch all five foreign-hosted events without needing a separate geography filter.</p>
    <p>That exclusion is small in count but it was bending everything:</p>
    <div class="km-tablewrap"><table>
      <thead><tr><th>Metric</th><th>All tiers</th><th>Open tournaments only</th><th>Effect</th></tr></thead>
      <tbody>
        <tr><td>Events</td><td>414</td><td><strong>372</strong></td><td>−42</td></tr>
        <tr><td>Game titles</td><td>21</td><td><strong>18</strong></td><td>3 titles vanish entirely</td></tr>
        <tr><td>Median prize</td><td>RM2,000</td><td><strong>RM1,950</strong></td><td>broadly unchanged</td></tr>
        <tr><td>90th-percentile prize</td><td>RM10,000</td><td><strong>RM9,000</strong></td><td>the ceiling drops</td></tr>
        <tr><td>Offline share</td><td>69%</td><td><strong>74%</strong></td><td>pro circuits are disproportionately online</td></tr>
        <tr><td>Headline prize money</td><td>$3.6M</td><td><strong>RM{PRIZE_TOTAL}</strong></td><td>the USD headline was almost entirely pro</td></tr>
      </tbody>
    </table></div>
    <p>Strip the professional tier out and the scene reads as <strong>more physical, more local, and far poorer</strong> than the all-tier numbers suggest. That is the real Malaysian esports scene, and the rest of this page is about it.</p>
  </section>

  <section>
    <h2>Which games have the most tournaments in Malaysia?</h2>
    <p>Mobile Legends: Bang Bang, and it is not close — <strong>162 grassroots events, 44% of the entire community scene</strong>. But the more interesting story is what sits underneath it.</p>
    {P['C2']}
    <p>Three titles have <strong>zero tracked grassroots events</strong>: Call of Duty Mobile, League of Legends and Pokémon UNITE. In Malaysia they exist only as publisher circuits — marketed at the country rather than played by it at community level. Free Fire is the starkest case of all: it looks enormous nationally, but across the whole of 2026 we found just <strong>two community events</strong> against six professional ones.</p>
    <p>Now invert the same data and ask what share of each title is publisher-run:</p>
    {P['C3']}
    <p>The inverse is where the opportunity is. <strong>eFootball (72 events) and EA Sports FC (66) have no professional presence in Malaysia at all</strong> — 126 unique events, entirely community-run, and almost nobody covers them. The same is true of Tekken 8, Street Fighter 6 and every single sim-racing event. Meanwhile Mobile Legends is only <strong>5% publisher-driven</strong>, which makes it the rare title that is genuinely community-owned rather than publisher-propped.</p>
    <p>If you are choosing a title to build an event around, this chart is the argument: the crowded titles are crowded, and the football and fighting games have an audience with no competition for their attention. Our <a href="https://kitamen.my/2026/06/13/malaysia-esports-by-game-2026/">title-by-title guide to esports in Malaysia</a> goes deeper on each.</p>
  </section>

  <section>
    <h2>What is the average esports prize pool in Malaysia?</h2>
    <p>The median open tournament in Malaysia pays <strong>RM1,950</strong>. Not RM100,000. Not five figures. Under two thousand ringgit.</p>
    {P['C4']}
    <p>Across the entire grassroots year, the total prize money on offer was <strong>RM{PRIZE_TOTAL}</strong> — less than a single mid-tier professional circuit pays out in a season. A further <strong>97 events listed no prize at all</strong>, and the range runs from RM80 to RM70,000. The largest open event of the year, MSL Championship Season 6 at RM70,000, is an online MLBB league promoted through a Facebook post. That is the ceiling of the community pyramid.</p>
    <p>One methodological note, because it is the easiest way to publish a false number here: <strong>each stage of a tournament series carries the full series prize pool, not its slice</strong>. Adding the raw rows gives RM{PRIZE_RAW_TOTAL} and double-counts every qualifier. Deduplicated by series, the real figure is RM{PRIZE_TOTAL} across {PRIZE_N} distinct events. We use the deduplicated figure throughout.</p>
    <p>This is the number that should shape expectations. Malaysian esports at community level is not a payday — it is a scene. If you are weighing it as an income, our <a href="https://kitamen.my/2026/06/27/is-esports-a-real-career-malaysia-2026/">honest look at esports as a career in Malaysia</a> covers what the money actually looks like.</p>
  </section>

  <section>
    <h2>Which Malaysian states host the most esports?</h2>
    <p>Every single one of them hosts esports. <strong>All 16 states and federal territories</strong> recorded at least one tracked event in 2026 — including Kelantan, with exactly one.</p>
    {P['C5']}
    <p>The Klang Valley is the centre of gravity, as expected: Selangor and Kuala Lumpur together account for <strong>107 of 265 physical events, about 40%</strong>. But grassroots esports is noticeably <em>less</em> centralised than the all-tier view suggests — only KL lost events to the professional filter.</p>
    <p>The outlier is <strong>Sarawak</strong>. Twenty-nine events puts it third nationally, ahead of Johor and Pulau Pinang despite far lower population density — and <strong>20 of those 29 are PUBG Mobile</strong>, a concentration found nowhere else in the country. Sarawak simply did not follow the Mobile Legends script.</p>
    <p>Regional taste turns out to be real and almost entirely unmapped. <strong>Johor is a football-game state</strong> — EA Sports FC outranks Mobile Legends there, the only state where that happens. <strong>Selangor is the fighting-game capital</strong>, hosting 12 of the country's 39 Tekken 8 and Street Fighter 6 events. And <strong>Terengganu posts a RM10,000 median</strong>, five times the national figure, off just five events — a small number of serious, well-funded tournaments rather than a busy scene.</p>
  </section>

  <section>
    <h2>Where do Malaysian esports tournaments actually happen?</h2>
    <p>In borrowed rooms. Of the 265 physical events, the two biggest venue categories are not esports venues at all.</p>
    {P['C6']}
    <p><strong>Shopping malls (44) and community halls (40) together host 84 events — a third of all physical grassroots esports in Malaysia.</strong> Purpose-built esports hubs and gaming lounges account for roughly 10%. The logic is plain enough on both sides: malls want the footfall a tournament brings, and a <em>dewan</em> is cheap or free if you know the right people at the local council.</p>
    <p>The repeat venues are worth knowing if you are scouting: Atlas Gamers Damansara Uptown (4 events), Ancient Galaxy Esports Hub Melaka (4), LG Jumpa Sungei Wang Plaza KL (3) and Revo Gaming JB (3). Our <a href="https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/">directory of esports facilities in Malaysia</a> maps the venue layer in full.</p>
  </section>

  <section>
    <h2>When are esports tournaments held in Malaysia?</h2>
    <p>At the weekend, overwhelmingly. <strong>306 of 372 events — 82% — start between Friday and Sunday</strong>, with Saturday taking the single largest share. Roughly half are single-day events.</p>
    <p>That one number explains more about Malaysian esports operations than any other. The scene is built around people with school and jobs, which means the entire tournament compresses into one Saturday: registration closes, teams arrive, check-in happens, brackets run and prizes are handed out in a single afternoon. There is no slack in that day. It is also why the admin fails the way it does — you cannot chase a WhatsApp group for roster confirmations at 9am on a Saturday with 200 players already queuing at the door.</p>
  </section>

  <section>
    <h2>Local Insight: the Malay-language half nobody covers</h2>
    <p><strong>66 of the 372 grassroots events — 18% — are named in Bahasa Malaysia</strong>: <em>Kejohanan</em>, <em>Piala</em>, <em>Liga</em>, <em>e-Sukan</em>, <em>Terbuka</em>. And that share <em>rises</em> once the professional circuits are removed, because pro circuits are English-branded almost without exception. The community scene is more Malay-language than the headline scene.</p>
    <p>This is a whole parallel tier that English-only coverage never sees: Kejohanan Esports Hari Negara TVET at Dataran Putrajaya (RM15,000), NADI e-Sukan Madani running through the MCMC community digital centres, Liga Esports Ganu, Kejohanan Esukan Wilayah Persekutuan, Piala Esukan Kuala Lumpur at Sungei Wang (RM15,000). Government, <em>belia</em>, TVET and state-level events, organised in Malay, listed in Malay, and effectively invisible to anyone searching in English.</p>
    <p>Two other segments deserve their numbers stated plainly. <strong>Women-specific events: 8 of 372, or 2.2%</strong> — the named ones include Women Esports Championship (RM12,000, four titles) and REDONE MLBB Invitational Women Championship (RM10,000). Note the professional tier has its own women's circuit, so at community level the gap is <em>wider</em> than an all-tier count would show. <strong>Student, varsity and TVET events: 5, or 1.3%</strong> — strikingly low for a country with this many campuses.</p>
  </section>

  <section>
    <h3>Quick Data Snapshot</h3>
    <div class="km-tablewrap"><table>
      <thead><tr><th>Metric</th><th>Value (2026)</th><th>Source</th></tr></thead>
      <tbody>
        <tr><td>Open tournaments tracked, Jan–Jul</td><td><strong>353</strong></td><td>esportscentral.my</td></tr>
        <tr><td>Open tournaments tracked, full 2026 to date</td><td>372</td><td>esportscentral.my</td></tr>
        <tr><td>Average per month (Jan–Jul)</td><td>~50</td><td>esportscentral.my</td></tr>
        <tr><td>Busiest months</td><td>June (76), July (77)</td><td>esportscentral.my</td></tr>
        <tr><td>Distinct game titles</td><td>18</td><td>esportscentral.my</td></tr>
        <tr><td>Physical vs online split</td><td>74% : 26%</td><td>of the 360 events with a known format</td></tr>
        <tr><td>States and FTs with at least one event</td><td>16 of 16</td><td>esportscentral.my</td></tr>
        <tr><td>Total prize money (deduplicated)</td><td>RM{PRIZE_TOTAL}</td><td>{PRIZE_N} events with a stated RM prize</td></tr>
        <tr><td>Median prize pool</td><td><strong>RM1,950</strong></td><td>{PRIZE_N} events with a stated RM prize</td></tr>
        <tr><td>Prize range</td><td>RM80 – RM70,000</td><td>esportscentral.my</td></tr>
        <tr><td>Events listing no prize</td><td>97</td><td>esportscentral.my</td></tr>
        <tr><td>Weekend events (Fri–Sun)</td><td>306 of 372 (82%)</td><td>esportscentral.my</td></tr>
        <tr><td>Malay-named events</td><td>66 (18%)</td><td>name-pattern match</td></tr>
        <tr><td>Women-specific events</td><td>8 (2.2%)</td><td>name-pattern match</td></tr>
        <tr><td>Professional events excluded</td><td>42 (20 circuits)</td><td>USD-denominated prize pools</td></tr>
      </tbody>
    </table></div>
  </section>

  <section>
    <h2>How to find and enter one</h2>
    <p>The practical payoff of all this: there are roughly 50 open tournaments a month in Malaysia and most players never hear about them, because listings are scattered across Facebook posts, WhatsApp groups and organiser pages. <strong><a href="https://esportscentral.my/">EsportsCentral.my</a></strong> is where the events on this page were listed — it is the closest thing the country has to a single public calendar, and it is where we counted from.</p>
    <p>Two honest caveats before you treat any of these numbers as gospel. First, these are events <em>listed on esportscentral.my</em> — the true scene is bigger, because small kampung and campus tournaments never get posted anywhere. Every figure here is a floor, not a total. Second, for 27 events the state had to be inferred from a landmark rather than read from the venue string, so any claim resting on a single event is worth checking.</p>
    <p>If you are on the other side of the table and want to <em>run</em> one, the operational reality is the RM1,950 median: an event at that level cannot absorb software fees or an ops hire, which is exactly why most of the scene still runs on Google Forms and a spreadsheet. Start with our <a href="https://kitamen.my/2026/06/18/how-to-organize-esports-tournament-malaysia-2026/">step-by-step guide to organising an esports tournament in Malaysia</a> and the companion breakdown of <a href="https://kitamen.my/2026/06/18/cost-to-run-esports-tournament-malaysia-2026/">what it actually costs to run one</a>.</p>
  </section>

  <section>
    <h2>Method and source</h2>
    <p><strong>Source:</strong> esportscentral.my event listings. <strong>Pulled:</strong> 15 July 2026. <strong>Scope:</strong> 414 events dated 2026 in Malaysia, of which 372 are community-tier and 42 professional.</p>
    <p><strong>How the tiers were split:</strong> prize pool denominated in USD = professional publisher circuit; ringgit = domestic community, state or government event. Verified circuit by circuit across all 20 USD series.</p>
    <p><strong>Counting rules:</strong> prize totals are deduplicated by series, because each stage of a series repeats the full pool. Game-title counts are "events featuring the title" — 83 events run more than one title, so those rows sum past 372 and must never be added. Percentile figures use nearest-rank. Two deliberate inclusions: MSL Championship Season 6 (RM70,000) is kept as grassroots because it is an open online league, not a franchise; and "Invitational" in a name does not imply professional here — several pay four figures and register over WhatsApp.</p>
    <p><strong>Known limits:</strong> August-onward listings are incomplete (see the first chart); state was inferred from a landmark for 27 events; one venue is unresolved; the women's and Malay-language counts are name-based, so an event not named as such is missed. Corpus grew from 546 to 681 total events between 20 June and 15 July 2026 — it is actively maintained, and these figures are a snapshot.</p>
  </section>

  <section>
    <h2>Frequently Asked Questions</h2>
{faq_html()}
  </section>

  <section>
    <h2>Call to Action</h2>
    <p>KITAMEN runs esports events across Malaysia — the kind counted on this page, and the corporate and brand activations that fund them. If you want to put on a tournament and would rather not learn the RM1,950 lesson the hard way, <a href="mailto:hello@kitamen.my">contact KITAMEN</a> or explore <a href="https://kitamen.my/services/">our services</a>. Organisers running their own event can take registration, entry-fee verification and QR check-in off the spreadsheet with <a href="https://dafta.me/learnmore">Dafta</a>, which is free to use.</p>
  </section>

  <section>
    <h3>Related Knowledgebase Articles</h3>
    <ul>
      <li><a href="https://kitamen.my/2026/06/27/esports-tournament-organizers-malaysia-2026/">Who Organises Esports Tournaments in Malaysia? The 2026 Directory</a></li>
      <li><a href="https://kitamen.my/2026/06/13/malaysia-esports-by-game-2026/">Esports in Malaysia by Game: The Title-by-Title Guide 2026</a></li>
      <li><a href="https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/">Esports Facilities in Malaysia 2026: Gaming Hubs, Arenas and Venues</a></li>
      <li><a href="https://kitamen.my/2026/06/18/how-to-organize-esports-tournament-malaysia-2026/">How to Organize an Esports Tournament in Malaysia (2026)</a></li>
      <li><a href="https://kitamen.my/2026/06/18/cost-to-run-esports-tournament-malaysia-2026/">How Much Does It Cost to Run an Esports Tournament in Malaysia?</a></li>
      <li><a href="https://kitamen.my/2026/06/14/top-10-esports-games-malaysia-2026/">Top 10 Esports Games in Malaysia 2026</a></li>
    </ul>
  </section>

  <section>
    <h2>Versi Bahasa Melayu</h2>
    <p>Kami mengira setiap kejohanan esukan yang tersenarai di Malaysia untuk tahun 2026, seorang demi seorang, daripada senarai awam di esportscentral.my. Hasilnya: <strong>353 kejohanan terbuka berlangsung antara Januari dan Julai 2026</strong> — kira-kira 50 sebulan, merentasi kesemua 16 negeri dan wilayah persekutuan, menggunakan 18 tajuk permainan.</p>
    <p>Kami mengasingkan 42 acara litar profesional seperti MPL Malaysia dan PMPL daripada kiraan ini, kerana orang awam tidak boleh menyertainya. Penanda yang digunakan mudah dan jelas: penerbit permainan menetapkan hadiah dalam dolar Amerika, manakala penganjur komuniti menggunakan ringgit.</p>
    <p>Angka yang paling penting: <strong>hadiah pertengahan hanyalah RM1,950</strong>. Sembilan puluh peratus kejohanan terbuka membayar kurang daripada RM9,000, dan 97 acara langsung tidak menyatakan hadiah. Jumlah keseluruhan wang hadiah bagi seluruh tahun akar umbi ialah RM{PRIZE_TOTAL} sahaja. Inilah realiti sebenar esukan Malaysia di peringkat komuniti — bukan MPL, tetapi ratusan kejohanan bernilai RM2,000 di pusat beli-belah dan dewan.</p>
    <p>Mobile Legends: Bang Bang mendahului dengan 162 acara (44%), diikuti PUBG Mobile (75), eFootball (72) dan EA Sports FC (66). Tiga tajuk pula <strong>tiada langsung acara akar umbi</strong>: Call of Duty Mobile, League of Legends dan Pokémon UNITE — di Malaysia ia wujud hanya sebagai litar penerbit. Sebaliknya, eFootball, EA Sports FC, Tekken 8 dan semua acara simulasi perlumbaan pula tiada litar profesional langsung; kesemuanya dianjurkan oleh komuniti.</p>
    <p>Selangor mencatat acara terbanyak (59), diikuti Kuala Lumpur (48) dan Sarawak (29). Sarawak ialah kejutan sebenar: 20 daripada 29 acaranya ialah PUBG Mobile, corak yang tidak ditemui di mana-mana negeri lain. Sebanyak 82% acara berlangsung pada hujung minggu, dan sepertiga daripada semua acara fizikal diadakan di pusat beli-belah atau dewan komuniti.</p>
    <p>Nota kaedah: semua angka ini berdasarkan acara yang <em>tersenarai</em> di esportscentral.my dan diambil pada 15 Julai 2026. Acara kampung dan kampus yang kecil sering tidak disenarai, jadi angka sebenar lebih tinggi. Senarai bagi Ogos dan seterusnya masih belum lengkap kerana penganjur biasanya mengumumkan kejohanan dua hingga enam minggu lebih awal sahaja.</p>
  </section>
</article>

<!-- JSON-LD: BlogPosting + FAQPage -->
<script type="application/ld+json">
{{JSONLD_MAIN}}
</script>

<!-- JSON-LD: Dataset (the original count behind this article) -->
<script type="application/ld+json">
{{JSONLD_DATASET}}
</script>
"""

MAIN = {
    "@context": "https://schema.org",
    "@type": ["BlogPosting", "FAQPage"],
    "headline": HEADLINE,
    "description": METADESC,
    "image": "{{IMG}}",
    "inLanguage": "en",
    "author": {"@type": "Organization", "name": "Kitamen Holdings Sdn. Bhd.", "url": "https://kitamen.my"},
    "publisher": {"@type": "Organization", "name": "Kitamen Malaysia",
                  "logo": {"@type": "ImageObject",
                           "url": "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"}},
    "mainEntityOfPage": PERMALINK,
    "datePublished": DATE_PUB,
    "dateModified": DATE_MOD,
    "mainEntity": faq_jsonld(),
}

DATASET = {
    "@context": "https://schema.org",
    "@type": "Dataset",
    "name": "Malaysian grassroots esports tournaments 2026",
    "description": ("An original count of 414 esports events dated 2026 in Malaysia, separated into "
                    "372 open community-tier tournaments and 42 professional publisher-circuit "
                    "events. Covers date, venue, state, format, game titles and prize pool. "
                    "Compiled from public listings on esportscentral.my, pulled 15 July 2026."),
    "url": PERMALINK,
    "inLanguage": "en",
    "creator": {"@type": "Organization", "name": "Kitamen Malaysia", "url": "https://kitamen.my"},
    "isBasedOn": {"@type": "WebSite", "name": "EsportsCentral.my", "url": "https://esportscentral.my/"},
    "temporalCoverage": "2026-01-01/2026-07-15",
    "spatialCoverage": {"@type": "Country", "name": "Malaysia"},
    "datePublished": DATE_MOD,
    "measurementTechnique": ("Census of public event listings; professional tier separated by "
                            "USD-denominated prize pool; prize totals deduplicated by series."),
    "variableMeasured": [
        {"@type": "PropertyValue", "name": "Open tournaments, Jan-Jul 2026", "value": 353},
        {"@type": "PropertyValue", "name": "Open tournaments tracked, 2026", "value": 372},
        {"@type": "PropertyValue", "name": "Professional circuit events excluded", "value": 42},
        {"@type": "PropertyValue", "name": "Distinct game titles", "value": 18},
        {"@type": "PropertyValue", "name": "States and federal territories with at least one event", "value": 16},
        {"@type": "PropertyValue", "name": "Median prize pool (RM)", "value": 1950},
        {"@type": "PropertyValue", "name": "Total prize money, deduplicated (RM)", "value": int(sum(_PRIZE))},
    ],
}


def render(image_url):
    # BODY is an f-string, so the {{TOKEN}} placeholders above are already collapsed
    # to single braces by the time we get here. Substitute the single-brace form.
    main = json.dumps(MAIN, ensure_ascii=False, indent=2).replace("{{IMG}}", image_url)
    body = BODY.replace("{JSONLD_MAIN}", main)
    body = body.replace("{JSONLD_DATASET}", json.dumps(DATASET, ensure_ascii=False, indent=2))
    assert "JSONLD_MAIN" not in body and "JSONLD_DATASET" not in body, "JSON-LD token not substituted"
    assert "{{IMG}}" not in body, "image placeholder not substituted"
    assert body.count('application/ld+json') == 2, "expected exactly 2 JSON-LD blocks"
    for blk in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', body, re.S):
        json.loads(blk)  # raises if the emitted schema is not valid JSON
    return P["CSS"] + "\n" + body


if __name__ == "__main__":
    import sys
    img = sys.argv[1] if len(sys.argv) > 1 else "https://kitamen.my/placeholder.png"
    out = render(img)
    open("article.html", "w").write(out)
    print("article.html", len(out), "bytes")
    print("metadesc len:", len(METADESC))
    print("FAQ count:", len(FAQ))
