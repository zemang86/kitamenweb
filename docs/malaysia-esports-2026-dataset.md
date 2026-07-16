# Malaysian Grassroots Esports 2026 — Content Handoff Pack

**Compiled:** 2026-07-15 · **Source:** esportscentral.my Strapi CMS (`GET /api/events`) · **Scope:** **372 community-tier Malaysian events dated 2026**, after excluding 42 professional/publisher-circuit rows

This is the raw material for a run of SEO / GEO / AEO articles on KITAMEN. It covers the **grassroots scene** — the open, public tournaments anyone can actually enter. Publisher circuits (MPL, PMPL, FFMC, VCT…) are **excluded by design**: they're invite/franchise events the public watches rather than joins, and their USD prize pools were distorting every average.

**Companion files** (`docs/content/data/`):
- `my-esports-2026-events.csv` — all 414 rows with a **`tier`** column (`grassroots` / `pro`). Filter `tier=grassroots` for everything in this doc. Cite from here.
- `analyze.mjs` / `grassroots.mjs` — extraction + tier-split scripts. Re-runnable; see *Refreshing the data*.

---

## 1. How the pro tier was separated

**The rule: prize pool denominated in USD = professional publisher circuit.**

This isn't arbitrary — it's a real structural signal in Malaysian esports. **Publishers budget in USD; community organisers budget in RM.** The split is clean, and it was verified case by case:

- **All 20 USD series are publisher/regional circuits:** MPL Malaysia S17, PMPL Malaysia, FFMC Spring + Fall, VALORANT Challengers SEA, Garena Masters X + XI, MY Honor of Kings League, Esports Nations Cup, M7 World Championship, HoK Invitational (KIS4), HoK Women's Series 3, Pokémon UNITE WCS, CODM Community Gladiators, OPPO Hyper Legend Cup, PUBGM National Championship, Battle of S.E.A.
- **All 5 foreign-hosted events are USD**, so the rule subsumes them (M7 and KIS4 in Jakarta, Esports Nations Cup in Riyadh). No separate geography filter needed.
- **Every RM event is domestic community, state, or government.**

**42 rows / 20 distinct circuits excluded → 372 grassroots events remain.**

Two judgement calls I made deliberately, both **kept in**:

- **"Invitational" does not mean professional here.** Barudak Syawal Invitational pays RM1,300 and registers via WhatsApp; Rise Up Malaysia SF6 Invitational pays RM1,000. Filtering on the word would have cut real community events.
- **MSL Championship Season 6 (RM70,000)** is the largest grassroots event and stays. It's an open online MLBB league promoted through a Facebook post — the ceiling of the community pyramid, not a franchise. It's the single biggest judgement call in the set; if you disagree, it's one row to drop.

---

## 2. Read this before you write a single number

Three things will make you publish a false claim if you take the data at face value.

### 2.1 Prize pools repeat across stages — never sum the rows

Each stage of a series carries **the full series prize pool**, not its slice. Summing the raw column gives **RM1,108,746** across 272 rows. Deduplicated by series: **RM932,046** across 255 distinct events. Use the dedup figure.

The dedup rule is defined in code — `docs/wp-audit/charts/prize.py`, run against the committed snapshot
`docs/wp-audit/charts/events-2026-07-15.csv`. Two rows are the same tournament when they share a series
root (the name minus its trailing ` - <stage>` segment), advertise the same amount, **and** their game
sets intersect. A name with no ` - ` is never merged (repeated names are genuinely recurring events);
disjoint titles under one banner are never merged (a carnival's FC26 and Tekken 8 mini-challenges are two
RM450 pools, not one).

> ⚠️ **Corrected 2026-07-15.** This previously read "RM941,746 across 257 distinct events", produced by
> `grassroots.mjs` — a pipeline that was **lost before it was committed**. That figure is not re-derivable
> from the surviving snapshot, and an unreproducible number should never be load-bearing. `prize.py`
> states the rule explicitly and reproduces every published percentile **exactly** (median 1,950 · p25
> 1,000 · p75 3,500 · p90 9,000 · min 80 · max 70,000), differing only on the count and total by 1.1%.
> No conclusion changes. The live pillar (#89651) was restated to match. **Every published number in this
> cluster now derives from the committed CSV plus a committed script — keep it that way.**

### 2.2 The Aug–Nov "collapse" is listing lag, not seasonality

| Month | Grassroots events |
|---|---|
| Jan | 24 |
| Feb | 55 |
| Mar | 25 |
| Apr | 47 |
| May | 49 |
| Jun | 76 |
| Jul | **77** |
| Aug | 16 |
| Sep | 1 |
| Oct | 2 |

Data was pulled **15 July 2026**. Organisers list 2–6 weeks out, so August onward simply isn't posted yet. **This is a Jan–Jul dataset** (353 of 372). Never write "esports dies after July." Frame everything as **"first half of 2026"** or **"Jan–Jul 2026."**

### 2.3 Geography is inferred for 27 events

Venues mostly end in an ALL-CAPS state (`Aeon Mall Taman Maluri, KUALA LUMPUR`). Where absent, state was inferred from a landmark (Cyberjaya → Selangor, UPSI → Perak, Sunway Velocity → KL). Those rows carry **`state_inferred = yes`** — filter on it if a claim rests on one event. One venue (`DannyR Esports Studio`) is unresolved.

**And always:** these are events *listed on esportscentral.my*. They undercount the true scene — small kampung and campus events never get posted. Write **"tracked"** or **"listed on esportscentral.my"**, never "all Malaysian esports."

---

## 3. Headline numbers (the citable set)

| Metric | Value |
|---|---|
| Grassroots events tracked, full 2026 | **372** |
| …dated **Jan–Jul 2026** | **353** (the rest is the Aug+ listing tail) |
| Average per month (Jan–Jul) | **~50** |
| Busiest months | June (76), July (77) |
| Distinct game titles | **18** |
| Physical (offline) events | **265** |
| Online events | **95** |
| Offline : online split | **74% : 26%** — of the 360 events whose format is known (other 12 are TBA/nationwide) |
| States/FTs with at least one event | **16 of 16** |
| Total RM prize money (dedup) | **RM932,046** across 255 events (see §2.1) |
| **Median prize pool** | **RM1,950** |
| Prize range | RM80 → RM70,000 |
| p25 / p75 / p90 | RM1,000 / RM3,500 / **RM9,000** |
| Events listing no prize | 97 (+3 at RM0) |
| Weekend events (Fri–Sun) | **306 of 372 (82%)** |
| Multi-title events | 83 |
| Professional rows excluded | 42 (20 circuits) |

**The one-line hook:** *Strip out the pro circuits and Malaysia still ran 353 open, public esports tournaments in seven months — about 50 a month, in all 16 states, with a median prize pool of RM1,950.*

> **90% of grassroots Malaysian esports pays under RM9,000. Half pays under RM1,950.** That is the scene: it isn't MPL, it's hundreds of RM2,000 tournaments in shopping malls and *dewan*.

---

## 4. What changed by removing the pro tier

Worth its own article. The exclusions are small in count but they were bending the picture:

| Metric | All tiers | Grassroots only | Effect |
|---|---|---|---|
| Events | 414 | **372** | −42 |
| Titles | 21 | **18** | 3 titles vanish entirely |
| Median prize | RM2,000 | **RM1,950** | — |
| p90 prize | RM10,000 | **RM9,000** | ceiling drops |
| Offline share | 69% | **74%** | pro circuits are disproportionately online |
| Online events | 122 | **95** | −27 |
| "Prize money" | $6.9M naive / $3.6M dedup | **RM932,046** | the USD headline was ~entirely pro |

**The scene is more physical, more local, and far poorer than the all-tier numbers suggest.**

---

## 5. The data cuts

### 5.1 By game title — and who actually sustains it

| Title | Grassroots | Pro | Pro share |
|---|---:|---:|---:|
| Mobile Legends: Bang Bang | **162** | 8 | 5% |
| PUBG Mobile | **75** | 8 | 10% |
| eFootball | **72** | 0 | **0%** |
| EA Sports FC | **66** | 0 | **0%** |
| Honor of Kings | **30** | 6 | 17% |
| Tekken 8 | **25** | 0 | **0%** |
| Street Fighter 6 | **14** | 0 | **0%** |
| Valorant | **11** | 1 | 8% |
| Gran Turismo 7 | **9** | 0 | **0%** |
| Assetto Corsa | **9** | 0 | **0%** |
| eChess | **6** | 0 | 0% |
| Super Smash Bros. ULTIMATE | **6** | 0 | 0% |
| Magic Chess: Go Go | **5** | 0 | 0% |
| Dota 2 | **5** | 2 | 29% |
| Teamfight Tactics | **3** | 0 | 0% |
| Free Fire | **2** | 6 | **75%** |
| E-Racing GP | **1** | 0 | 0% |
| Formula One | **1** | 0 | 0% |
| Call of Duty Mobile | **0** | 7 | **100%** |
| Pokémon UNITE | **0** | 2 | **100%** |
| League of Legends | **0** | 2 | **100%** |

> ⚠️ Counts are "events *featuring* the title" — 83 events run multiple titles, so the column sums past 372. Never add rows.

**This table is the best story in the dataset.**

> **Three titles have zero grassroots presence: Call of Duty Mobile, Pokémon UNITE, and League of Legends.** In Malaysia they exist *only* as publisher circuits — marketed at the country, not played by it at community level. **Free Fire is 75% pro** — it looks big nationally, but only 2 community events all year.
>
> The inverse: **eFootball (72) and EA Sports FC (66) have zero professional presence** — 126 unique events, 100% community-run. Same for **Tekken 8, Street Fighter 6, and all sim racing**. These are the titles Malaysians actually organise around, and nobody covers them.
>
> **MLBB is 44% of grassroots** and only 5% pro-driven — genuinely community-owned, not publisher-propped.

### 5.2 By state

| State / FT | Events | RM events | Total RM | Median RM |
|---|---:|---:|---:|---:|
| Selangor | 59 | 40 | RM170,500 | RM2,000 |
| Kuala Lumpur | 48 | 32 | RM203,565 | RM3,400 |
| Sarawak | 29 | 18 | RM40,030 | RM2,000 |
| Johor | 20 | 17 | RM47,300 | RM1,800 |
| Pahang | 17 | 15 | RM44,240 | RM1,500 |
| Melaka | 16 | 12 | RM28,250 | RM2,500 |
| Negeri Sembilan | 12 | 10 | RM25,050 | RM1,000 |
| Pulau Pinang | 12 | 10 | RM36,300 | RM3,500 |
| Sabah | 12 | 11 | RM38,300 | RM600 |
| Perak | 9 | 8 | RM15,900 | RM1,800 |
| Perlis | 8 | 7 | RM16,750 | RM2,000 |
| Kedah | 8 | 8 | RM14,000 | RM1,000 |
| Labuan | 5 | 4 | RM10,000 | RM2,500 |
| Terengganu | 5 | 5 | RM52,850 | **RM10,000** |
| Putrajaya | 4 | 4 | RM21,850 | RM4,000 |
| Kelantan | 1 | 1 | RM500 | RM500 |

*(265 state-tagged physical events.)*

> **Klang Valley = 107 of 265 physical events (40%).** Only KL lost events to the pro filter (52→48) — grassroots is *less* centralised than the all-tier view suggested.
>
> **Sarawak is the outlier** — 29 events, 3rd nationally, ahead of Johor and Penang. And it's PUBG Mobile-dominant (20 of 29), a pattern found nowhere else.
>
> **Terengganu's median is RM10,000** — 5× national, off just 5 events. **Perlis: 8 events, pop. ~250k.** **Kelantan: 1** — a genuine white space.

### 5.3 Game preference by state (top 6)

| State | n | Dominant titles |
|---|---:|---|
| Selangor | 59 | MLBB 30, Tekken 8 6, Street Fighter 6 6, EA Sports FC 6, PUBG Mobile 5 |
| Kuala Lumpur | 48 | MLBB 17, EA Sports FC 14, PUBG Mobile 10, eFootball 9 |
| Sarawak | 29 | **PUBG Mobile 20**, MLBB 6, EA Sports FC 6, Tekken 8 3 |
| Johor | 20 | **EA Sports FC 9**, MLBB 8, PUBG Mobile 3, Assetto Corsa 2 |
| Pahang | 17 | MLBB 11, eFootball 8, Honor of Kings 2, Tekken 8 2 |
| Melaka | 16 | MLBB 8, EA Sports FC 3, Gran Turismo 7 2, PUBG Mobile 2, Valorant 2 |

> Regional taste is real and unmapped. **Sarawak is PUBG Mobile country. Johor is a football-game state** — EA Sports FC outranks MLBB, the only state where that happens. **Selangor is the fighting-game capital**: **7 of the 34 unique events featuring Tekken 8 or Street Fighter 6**, more than any other state (KL and Kedah are next on 4).

> ⚠️ **Corrected 2026-07-15.** This section previously said "12 of the country's 39" — that was §2.1's
> own column-sum trap applied to a *state* cut: Tekken 6 + SF6 6 = 12 double-counts the **5 Selangor
> events that run both titles**, and 25 + 14 = 39 double-counts nationally (real union: **34**). KL MLBB
> (19→17), Johor MLBB (7→8) and Pahang MLBB/eFootball (10/7→11/8) were also off. The *conclusions* all
> survived, but **the "never add these rows" rule applies to every game column in this doc, including
> the per-state ones — always take the union.**

### 5.4 Online vs offline by title (grassroots)

| Title | Total | Online | Offline share |
|---|---:|---:|---:|
| Mobile Legends: Bang Bang | 162 | 32 | 80% |
| PUBG Mobile | 75 | 12 | **84%** |
| eFootball | 72 | 16 | 78% |
| EA Sports FC | 66 | 3 | **95%** |
| Honor of Kings | 30 | 14 | 53% |
| Tekken 8 | 25 | 1 | **96%** |
| Street Fighter 6 | 14 | 1 | 93% |
| Valorant | 11 | 5 | 55% |
| Gran Turismo 7 | 9 | 0 | **100%** |
| Assetto Corsa | 9 | 0 | **100%** |

> Console/PC titles are almost entirely offline — you need the hardware in a room. Sim racing is **100% offline, every single event**. Honor of Kings is the most online-native (53%).

### 5.5 Where events actually happen

> **⚠️ Restated 2026-07-16.** The table below is the **reproducible** one. The figures first published
> here (44 mall / 40 *dewan* / 28 hub / 26 govt / 24 campus / 4 school, "categories overlap") came from
> the lost `grassroots.mjs` and **no rule reproduces them** — keyword candidates land anywhere between
> 36 and 59 malls purely on which venue names are in the list. `docs/wp-audit/charts/venues.py` replaces
> the guesswork with a **curated 243-venue map**, auditable line by line, each venue assigned **one**
> category: the **host that lent the room**. Categories therefore **partition** the 265 events and *can*
> be summed — the old overlapping table could not. Live pillar restated; **no conclusion changed**.

Of 265 physical grassroots events (`tier=grassroots`, `kind=state`), one category each:

| Venue type | Events | Share |
|---|---:|---:|
| Shopping mall | 56 | 21% |
| Esports hub / gaming lounge | 37 | 14% |
| Government / civic / sports complex | 35 | 13% |
| University / college | 31 | 12% |
| Community hall (*dewan*) | 28 | 11% |
| Other borrowed space | 25 | 9% |
| Shop / showroom | 20 | 8% |
| Cafe / restaurant | 12 | 5% |
| Hotel / convention centre | 10 | 4% |
| School | 8 | 3% |
| Mosque | 3 | 1% |

**Repeat venues:** Atlas Gamers Damansara Uptown (4), Ancient Galaxy Esports Hub Melaka (4), LG Jumpa Sungei Wang Plaza KL (3), Revo Gaming JB (3).

> Malls + *dewan* = **84 events, a third of all physical grassroots esports** — unchanged from the first
> pass. Only **37 (14%)** happen in a venue built for esports; the other **228 (86%) borrow a room**.
> **The scene runs on borrowed rooms.**

**Why `dewan` moved 40 → 28.** 40 venues have "dewan" in the name, but 12 of those are halls *inside*
another institution — "Dewan Wawasan, **Politeknik Port Dickson**" is a campus lending a hall, "Dewan SK
Santan" is a school. Under the host rule `dewan` means a **standalone** community hall (*dewan serbaguna*
/ *orang ramai* / *balai raya* / *dewan suarah*), which is what the "borrowed rooms" claim is actually
about. Both statements are true of different things; the doc now states the one it means.

**The tail is the story.** 2026 saw tournaments in four Porsche Centres, a Proton gallery, a Family Mart
in Kanowit, a burger joint in Bintulu, a bakery in Kapit, three mosques, and on a beach in Port Dickson.
**Median prize by venue inverts the intuition:** mall RM3,000 · government RM2,500 · *dewan* RM1,575 ·
**esports hub RM1,000** · shop/showroom RM700. The venues built for esports host the cheapest events —
a mall tournament is a marketing spend, a hub tournament is a community night.

### 5.6 Timing

**306 of 372 events (82%) start Friday–Sunday**; Saturday alone accounts for the largest share. Roughly half are single-day. The scene is built around people with school and jobs.

### 5.7 Segments & language

| Signal | Events | Share |
|---|---:|---:|
| Malay-named (Malay tournament-type noun) | **77** | **21%** |
| Women's events | **8** | **2.2%** |
| Student / varsity / TVET / *remaja* | 5 | 1.3% |

> **⚠️ Malay-named restated 2026-07-16: 66 (18%) is DEAD, use 77 (21%).** Also unreproducible — the five
> markers this doc itself lists (*Kejohanan / Piala / Liga / e-Sukan / Terbuka*) give **51**, not 66, and a
> broad "any Malay word" glossary gives **98**. `docs/wp-audit/charts/language.py` is canonical. **The rule:**
> an event is Malay-named when its **tournament-type noun** is Malay (Kejohanan, Piala, Liga, Pertandingan,
> Karnival, Pemilihan…) — that *is* what "named in Bahasa Malaysia" means, and it is immune to the place-name
> trap (`negeri` matches **Negeri Sembilan**; `daerah` matches the English-branded "Selangor Future Cup Daerah
> Hulu Langat"). Text after `sempena` / `anjuran` names the **host event**, not the tournament, so it is
> stripped before matching. One head noun per event → the breakdown **partitions** and sums to 77:
> Kejohanan 24 · Pertandingan 16 · Piala 8 · Liga 6 · e-Sukan 6 · Pemilihan 5 · Karnival 5 · others 7.

> **21% of grassroots events are named in Malay**, and **0 of the 42 professional events are** — not one.
> That is why the share *rises* once pro circuits are removed. English-only content is invisible to that
> intent. This is the argument for the `/ms` mirror.

**They are a different scene, not a smaller one.** Malay-named events pay a **higher** median
(**RM2,500** vs RM1,575 English-named), are **94% offline** (vs 69%), and run in government complexes
(25%) and *dewan* (18%) rather than malls (13%) — English-named events run in malls (24%) and esports
hubs (15%). Most Malay-named events are state/*belia*/TVET/NADI-funded, which is where the money comes
from. By state: Negeri Sembilan 58% · Perlis 50% · Melaka 44% · Johor 35%.

**Women's events: `puteri` is NOT a marker.** It matches the place name **Iskandar Puteri** and pulls in a
non-women's event — the semantic twin of the `USA`-inside-`PUSAT` trap in §2. The 8 rows are only **5
distinct tournaments**, they pay a **RM7,500 median** (~4× national) and **not one ran outside Kuala
Lumpur** (4 online, 2 KL, 1 nationwide, 1 TBA). The pro tier is **9.5%** women's (HoK Women's Series) vs
grassroots **2.2%** — the gap is *wider* at the level anyone can enter.

### 5.8 Biggest grassroots prize pools

| Prize | Date | Venue | Event |
|---|---|---|---|
| RM70,000 | 2026-02-26 | Online | MSL Championship Season 6 |
| RM50,000 | 2026-02-08 | Arena TAR UMT, KL | Team Rey Esports Festival S1 Varsity Championship |
| RM30,000 | 2026-05-09 | Paya Bunga Hotel, Terengganu | Terengganu International Esport Showdown 2026 |
| RM30,000 | 2026-10-10 | Cove Circuit Cyberjaya | Unleashed Youth Simracing C'ship (Castrol) |
| RM25,000 | 2026-03-26 | Lalaport BBCC, KL | eFootball Malaysia Cup 2026 |
| RM20,000 | 2026-05-16 | Medan Niaga Kampung Melayu, JB | Johor Esports Championship 2026 |
| RM20,000 | 2026-06-06 | Online | Team Rey PUBGM Championship 2026 |
| RM15,300 | 2026-08-01 | Dewan Masyarakat Ranau, Sabah | Borneo Esport Tournament 2026 |
| RM15,000 | 2026-03-07 | Sungei Wang Plaza, KL | Piala Esukan Kuala Lumpur 2026 |
| RM15,000 | 2026-06-05 | Dataran Putrajaya | Kejohanan Esports Hari Negara TVET 2026 |

---

## 6. Article briefs

Ten briefs, each with a real finding behind it. Ordered by what I'd ship first.

> **All ten are SHIPPED as of 2026-07-16.** A1 pillar #89651 · A2 #94057 · A3 #94058 · A4 #94031 ·
> A5 #94032 · A7 #94033 · A9 #94059 · **A6 #94088** (`esports-venue-malaysia-2026`) ·
> **A8 #94089** (`kejohanan-esukan-bahasa-malaysia-2026`, written in BM) ·
> **A10 #94090** (`women-esports-malaysia-2026`). The pillar links down to all nine spokes.
> Note A6/A8/A10 shipped on the **restated** §5.5/§5.7 figures — read the ⚠️ blocks there first.

Every article carries: `Event`/`SportsEvent` or `Dataset` schema, an FAQ block with the AEO questions, a "Method & source" footer (source + pull date + the §1/§2 caveats), and a link to the CSV. **State the pro-tier exclusion openly** — "we removed the publisher circuits because the public can't enter them" is a credibility signal, and it's the reason your numbers differ from everyone else's.

---

### A1 — The pillar: *Malaysian Grassroots Esports 2026: 353 Open Tournaments in Seven Months — The Data*

- **Intent:** informational hub. Everything links up to it.
- **Target queries:** "malaysia esports 2026", "esports tournaments malaysia", "esports scene malaysia statistics", "berapa banyak tournament esports malaysia"
- **AEO H2s (answer in one sentence, then elaborate):**
  - *How many esports tournaments are held in Malaysia?* → ~50/month tracked, 353 across Jan–Jul 2026
  - *What is the average esports prize pool in Malaysia?* → median RM1,950; 90% under RM9,000
  - *Which game has the most tournaments in Malaysia?* → MLBB, 162 events (44%)
- **Cite:** §3, §5.1, §5.2. Lead with **353 / Jan–Jul**, not 372.
- **Why it wins:** nobody has published a counted, sourced, tier-separated picture of the scene. This becomes *the* citation.

### A2 — *The Games Malaysia Is Sold vs the Games Malaysia Plays*

- **Intent:** the flagship. Most novel finding in the set — I'd ship this first if not for the pillar.
- **Target queries:** "call of duty mobile tournament malaysia", "free fire tournament malaysia", "league of legends malaysia", "esports community malaysia"
- **Angle:** **CODM, Pokémon UNITE and League of Legends have zero grassroots events in Malaysia** — they exist only as publisher circuits. Free Fire is 75% pro: 2 community events all year. Meanwhile **eFootball, EA Sports FC, Tekken 8, SF6 and every sim-racing event are 100% community-run**, with no pro scene at all. MLBB is the rare title that's both (44% of grassroots, only 5% pro).
- **Cite:** §5.1 in full, §4.
- **Careful:** say "zero *tracked* grassroots events" — an unlisted CODM community event is plausible. The claim is about the *listed* scene.

### A3 — *The RM1,950 Scene: What Malaysian Esports Actually Pays*

- **Intent:** myth-buster, highest shareability.
- **Target queries:** "esports prize money malaysia", "berapa hadiah tournament esports", "can you make money esports malaysia"
- **Angle:** Everyone quotes MPL's $100,000 — an event 8 franchised teams can enter. Among tournaments *you* can actually enter, the median pays **RM1,950**, 90% pay under RM9,000, and 97 list no prize at all. Total across the whole grassroots year: **RM932,046** — less than a single mid-tier pro circuit.
- **Cite:** §3, §4, §5.8. Show the dedup + tier method openly; it's the credibility flex.
- **Dafta hook:** RM1,950 events can't absorb platform fees or an ops hire. That's the entire product thesis — free rails.

### A4 — *Malaysia's Forgotten Esport: Football Games Are a Third of the Grassroots Scene*

- **Intent:** contrarian, near-zero content competition. Cheapest ranking win.
- **Target queries:** "efootball tournament malaysia", "ea fc tournament malaysia", "fifa tournament malaysia", "pertandingan efootball"
- **Angle:** eFootball + EA Sports FC = **126 unique events (34% of grassroots)**, closing on MLBB's 162 — and **zero professional presence**. EA Sports FC is **95% offline**, the most physical major title. Johor is the only state where it beats MLBB.
- **Cite:** §5.1, §5.4, §5.3.

### A5 — *Sarawak Is Malaysia's Third Esports State — and It Plays PUBG Mobile*

- **Intent:** GEO flagship, strong local-press pickup.
- **Target queries:** "esports sarawak", "tournament kuching", "pubg mobile tournament sarawak", "esports borneo"
- **Angle:** 29 events, 3rd nationally, ahead of Johor and Penang despite far lower density. **20 of 29 are PUBG Mobile** — found nowhere else. Sarawak didn't follow the MLBB script.
- **Cite:** §5.2, §5.3. Pull venue cities from the CSV (Kuching, Miri, Sibu, Bintulu).
- **Check:** verify `state_inferred=yes` Sarawak rows before publishing (§2.3).

### A6 — *Where Malaysia Plays: Malls, Dewan, and the Venue Problem*

- **Intent:** GEO + industry analysis.
- **Target queries:** "esports venue malaysia", "tempat tournament esports", "esports arena kuala lumpur"
- **Angle:** 44 mall + 40 *dewan* events = a third of the scene; purpose-built venues ~10%. Grassroots esports runs on borrowed rooms — malls want footfall, *dewan* are cheap. Ties to the 82% weekend figure: that's when malls have traffic and halls are free.
- **Cite:** §5.5, §5.6, repeat-venue list.

### A7 — *Every Malaysian State, Ranked by Grassroots Esports Activity*

- **Intent:** pure GEO. Spawns 16 internal anchors — your link spine.
- **Target queries:** "esports [state]" × 16 — "esports selangor", "esports johor", "esports sabah", "esports kelantan"…
- **Angle:** Klang Valley = 40% of physical events. The interesting rows are the small ones: **Terengganu's RM10,000 median** (5× national) off 5 events; **Perlis: 8 events, pop. 250k**; **Kelantan: 1**.
- **Structure:** one H2 per state → each becomes a future standalone page.
- **Cite:** §5.2, §5.3.

### A8 — *Kejohanan, Piala, Liga: The Malay-Language Half of Malaysian Esports*

- **Intent:** the `/ms` mirror's flagship. **Write this one in Malay.**
- **Target queries:** "kejohanan esports", "pertandingan esports malaysia", "liga esports", "piala esports negeri"
- **Angle:** 66 events (18%) are Malay-named — government, *belia*, TVET, state-level. A parallel scene English coverage never sees: Kejohanan Esports Hari Negara TVET (RM15,000, Dataran Putrajaya), NADI e-Sukan Madani, Liga Esports Ganu, Kejohanan Esukan Wilayah Persekutuan. Note the share *rises* once pro circuits are removed — the community scene is more Malay-language than the headline scene.
- **Cite:** §5.7, §5.5 (NADI/government venues), CSV Malay-pattern rows.

### A9 — *The Weekend Sport: 82% of Malaysian Esports Happens Friday to Sunday*

- **Intent:** organizer-facing, practical. Best Dafta funnel fit.
- **Target queries:** "when are esports tournaments malaysia", "how to organize esports tournament malaysia", "bila tournament esports"
- **Angle:** 306 of 372 weekend; about half single-day. The scene is built around school and jobs — and that dictates everything about registration and check-in. You cannot chase a WhatsApp group at 9am Saturday with 200 players at the door.
- **Cite:** §5.6, §5.5.

### A10 — *8 Women's Events out of 372*

- **Intent:** the gap story. Let the number carry it.
- **Target queries:** "women esports malaysia", "esports wanita", "female esports team malaysia"
- **Angle:** **2.2%.** Named ones: Women Esports Championship (RM12,000, 4 titles), REDONE MLBB Invitational Women Championship (RM10,000), NADI e-Sukan Madani Legend Women's Championship. Note the pro tier had its own women's circuit (HoK Women's Series) — so at community level the gap is *wider* than the all-tier view showed. Report the number; don't editorialise past what 2.2% says.
- **Caveat to state in-piece:** count is name-based, so a women's event not named as such is missed.

---

## 7. Publishing notes

**Schema.org.** The pillar carries `Dataset` schema pointing at the CSV. Event mentions get `SportsEvent` with `location` → `Place` + `addressRegion` (the state) and `offers`/`prizePool`. State articles get `Place`/`AdministrativeArea`. This is what makes the GEO layer machine-readable.

**AEO.** Each brief's questions are phrased as people type them. Answer in an H2, immediately, in one sentence, then elaborate. That shape is what gets lifted into AI answers and snippets.

**Attribution.** Data is esportscentral.my's. Visible source line + pull date on every article. "We counted, here's the method, here's the CSV" is the E-E-A-T signal that makes the pillar citable.

**Framing discipline.** Always "tracked" / "listed on esportscentral.my"; always "Jan–Jul 2026"; always "grassroots/open tournaments" when quoting the RM1,950 median — the pro tier exists, you excluded it on purpose, say so.

**Internal linking.** A1 is the hub. A7 spawns 16 state anchors. A3 and A9 carry the Dafta hook hardest.

---

## 8. Refreshing the data

```bash
cd /Users/hazman/Documents/centralesports/esportscentral
TOKEN=$(grep '^NEXT_PUBLIC_STRAPI_API_TOKEN' web/.env.local | cut -d= -f2)

# -g is required: the [ ] in query params are zsh/curl glob chars.
# The API ignores pageSize and returns everything (meta.limit = 999999).
curl -sS -g -H "Authorization: Bearer $TOKEN" \
  "https://esportscentral.my/api/events?populate[dates]=true&populate[prizepool]=true&populate[games][fields][0]=name&populate[games][fields][1]=slug&pagination[limit]=1000&sort=dates.from:asc" \
  -o events-all.json

jq '[.data[] | select((.dates.from // "") | startswith("2026"))]' events-all.json > e2026.json
node docs/content/data/analyze.mjs      # → rows.json, analysis.json, CSV (with tier column)
node docs/content/data/grassroots.mjs   # → grassroots.json: the tier-split cuts in this doc
```

**Gotchas, learned the hard way:**
- `curl -g` is mandatory (glob chars in `[ ]`).
- The token is **read-only in practice, over-permissioned in theory** — never use `populate=*`, it leaks an admin email + bcrypt hash. Populate named fields only. Token lives in a gitignored `.env.local`; don't commit it.
- **Never substring-match country codes against venue strings.** `USA` matches inside `PUSAT`, `NUSANTARA`, `MUSANG` — this silently mislabelled 4 Malaysian events as foreign on the first pass. `analyze.mjs` now uses word-boundary matching.
- **Don't sum the game-title column** (83 events run multiple titles) and **don't sum prize rows** (stages repeat the pool).
- Corpus grew 546 → 681 total events between 2026-06-20 and 2026-07-15. Actively maintained — re-pull before each article. If a **new USD circuit** appears, it's pro tier; the `tier` column is derived, so just re-run.

**Related:** `docs/esportscentral-strapi-api.md` (full API reference, 27-title catalogue, security notes).
