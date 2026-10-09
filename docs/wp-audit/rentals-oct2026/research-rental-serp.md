# Rental SERP + keyword research: KITAMEN (kitamen.my), Malaysia, 9 Oct 2026

Scope: video-game / console rental queries, English + Bahasa Malaysia. Every claim below names the query and URL it came from. Nothing here is Google ranking data; read section 0 first.

## 0. Method and caveats (read first)

| Source | What I did | What it is / is not |
|---|---|---|
| Google autocomplete (`suggestqueries.google.com`, `gl=my`, `hl=en` and `hl=ms`) | ~600 calls: seeds, A-Z expansion of 17 base phrases, and extras | REAL Google data. Shows that a query exists in Google's suggest index, and its order in the list. It is not a volume number. No volume data from any source. |
| DuckDuckGo Lite SERPs (`kl=my-en`), fetched with curl from a Malaysian IP (Rawang, Selangor, TM; confirmed with ipinfo.io) | 79 queries in full (top 10 each), plus 14 follow-up and probe queries | REAL organic results for Malaysia, but from DuckDuckGo (Bing-backed index), NOT Google. Positions here will not equal Google positions. Only blue-link organics are visible: no local pack, no People Also Ask, no video, no shopping. |
| Google Search directly (curl) | Tried | Blocked. `/search` returns a JS-only shell and `/sorry/` CAPTCHA. I did not try to bypass it. |
| Bing HTML via curl | Tried | Returned visibly corrupted results (e.g. `sewa ps5 kl` returned GitLab install docs; `site:kitamen.my sewa ps5` returned speedtest.net). Discarded entirely. |
| WebSearch tool | 7 queries (standard + 1 extended) | US-only and summarised by a model. For `ps5 rental malaysia`, `ps5 rental kl`, `sewa ps5 kl`, `sewa ps5`, `sewa ps5 murah`, `ps5 rental for event Malaysia` it returned PS5 retail/launch news and the UK Raylo rental, with zero Malaysian rental businesses. Only returned rental firms when I put brand names in the query. Not usable for position data. |
| Page fetches (curl + parser) | ~35 competitor and KITAMEN pages | Title, meta description, H1/H2, RM prices, JSON-LD types, WhatsApp link presence, word count. |

DuckDuckGo started serving its bot challenge (CAPTCHA) twice after ~85 and ~95 queries. I stopped, backed off, and did not solve it. Consequence: `site:` operator checks mostly failed (only `site:kitamen.my ps5 rental`, `site:kitamen.my sewa ps5`, `site:home.kitamen.my rental` returned). I substituted brand-name probe queries to test whether specific KITAMEN pages are indexed (section 3).

What is NOT known and must be checked by a human or in Search Console: Google positions, local pack/map presence, People Also Ask boxes, video carousels, and AI Overviews for any query below. "PAA = not observable" in the tables is literal.

## 1. Headline findings

1. On DuckDuckGo-MY (Bing-backed), KITAMEN is already visible for most PS5 rental queries: at least one kitamen.my URL in the top 10 for 74 of 79 queries checked; #1 for 31, top 3 for 58, top 5 for 68. It usually holds two URLs per SERP (average 1.9 when present). This is a much better position than the brief assumed. Google may differ; verify in Search Console before acting on this.
2. KITAMEN does NOT appear in the top 10 for: `vr rental malaysia`, `gaming pc rental malaysia`, `sewa gaming pc malaysia`, `sewa simulator lumba` (not a real query), `sewa mesin game`. It is weak (#6 to #8) for `ps5 rental shah alam`, `sewa ps5 shah alam`, `sewa nintendo switch` (#6), `sewa xbox` (#8), `vr headset rental malaysia` (#8), `gaming event rental malaysia` (#6).
3. The one hub page, `kitamen.my/services/rental/`, does the heavy lifting: it appears in 53 of 79 SERPs. It shows no prices and its meta description is generic ("top-of-the-line consoles ... We got everything you need!"). Its title is "Rent PS5, PS4, Racing Simulator, VR and more".
4. The competitor set splits into two price/intent tiers that KITAMEN straddles: (a) consumer delivery at roughly RM50 to RM80/day (sewaps5.my "RM70/day", cilttech.com/ms "RM 70 / hari" and "RM 80 / hari", Carousell titles "RM35/day" Xbox Series S and "RM50/day" Switch) and (b) event hire at RM1,000+/device/day (gigsmore.com, artcagerent.com.my, carnivalgamesrental.my "from RM1,000 / device", opusplay.live "RM 1,450/DAY"). KITAMEN publishes two unreconciled bands: blog posts say a standard PS5 is "From RM150-RM250 per day" (`/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/`, `/2026/06/18/ps5-rental-price-malaysia-2026-cost-breakdown/`), while `/services/playpod-ps5-rental-malaysia-2025/` lists PlayPod PS5 standalone at RM800/day (+RM400/day subsequent days) and PlayPod + luxury TV at RM1,500/day, `/services/ps4-rental/` "Starting From Only RM300", `/services/carsimulator-rental/` "Starting From Only RM1800" (RM1500/daily subsequent). The hub `/services/rental/` shows no price at all.
5. Marketplaces and social are 20% (EN) and 28% (BM) of top-10 slots across the 79 SERPs. Whole-SERP marketplace dominance (5 or more of 10) appears for: `sewa ps5 shah alam` (6), `sewa ps5 putrajaya` (6), `sewa vr malaysia` (6), `sewa ps4 kl` (6), `sewa ps5 cyberjaya` (5), `sewa nintendo switch kl` (5), `sewa xbox` (5), `sewa vr` (5), `ps5 rental johor bahru` (5), `ps5 rental shah alam` (5). Those are the weakest-competition SERPs for a real company page.
6. Gaming PC rental has a pure intent gap: all 10 results for `gaming pc rental malaysia` are generic office/IT PC rental firms (irent.com.my/pc-rental/, easyrent.com.my, pcrental.com.my, pcrent.my, ezrental.com.my ...), none about gaming or esports.
7. home.kitamen.my (the Next.js site) has no rental page. `home.kitamen.my/rental`, `/services`, `/services/rental` all return 404, its sitemap lists only /, /projects, /about, /contact, /projects/*, /wiki/*, and its static HTML links only to `kitamen.my/blog`, never to a rental page. All rental ranking comes from the WordPress site.
8. Stale labels: `/services/sewa-ps5-malaysia-2025/` and `/services/playpod-ps5-rental-malaysia-2025/` still carry "2025" in title/H1/slug as of 9 Oct 2026, and the "2025" title shows in results (`playpod rental malaysia` #1, `sewa ps5 bulanan` #3).


## 2. Keyword table

"No volume data" applies to every row: autocomplete gives existence and order only, not search counts. Demand proxies per row:
- Google autocomplete (gl=my): whether Google suggests the exact query, and where. "top-10 for 'X'" means it is one of the 10 suggestions returned when typing X. "only via A-Z expansion" means it did not appear in the first 10 but appeared when a letter was appended (weaker signal). "No suggestion returned" means Google returned nothing for it (long-tail or no data).
- DDG-MY SERP: number of distinct domains in the top 10, and how many of the 10 are Carousell/Facebook/Instagram/Mudah/Shopee/TikTok (a competition-weakness proxy).
- KITAMEN best position among its own URLs in DDG-MY top 10 (not Google).
- PAA: not observable (no Google SERP access).

| Query | Lang | Intent | Google autocomplete (gl=my) | DDG-MY top-10: distinct sites / marketplace+social results | KITAMEN best position (own URLs in top 10) | PAA |
|---|---|---|---|---|---|---|
| ps5 rental malaysia | EN | transactional, national | Yes - #2 of the top 10 suggestions for 'ps5 rental' (hl=en) | 7 / 2 | #1 (2 URLs) | not observable |
| ps5 rental kl | EN | transactional, local | Yes - #3 of the top 10 suggestions for 'ps5 rental' (hl=en) | 7 / 3 | #3 (2 URLs) | not observable |
| ps5 rental kuala lumpur | EN | transactional, local | Yes - only via A-Z expansion of 'ps5 rental' (hl=en) | 8 / 2 | #1 (2 URLs) | not observable |
| rent ps5 malaysia | EN | transactional, national | Yes - #3 of the top 10 suggestions for 'rent ps5' (hl=en) | 9 / 1 | #1 (2 URLs) | not observable |
| rent ps5 kuala lumpur | EN | transactional, local | No suggestion returned | 7 / 2 | #1 (2 URLs) | not observable |
| ps5 rental price malaysia | EN | commercial-investigation (price) | No suggestion returned | 9 / 2 | #1 (2 URLs) | not observable |
| ps5 rental per day | EN | transactional (price/duration) | Yes - Google returns suggestions when the full query is typed (hl=en) | 9 / 2 | #4 (2 URLs) | not observable |
| ps5 rental monthly malaysia | EN | transactional (long-term) | No suggestion returned | 9 / 1 | #1 (2 URLs) | not observable |
| ps5 rental near me | EN | local (map-driven) | Yes - #1 of the top 10 suggestions for 'ps5 rental' (hl=en) | 8 / 4 | #3 (2 URLs) | not observable |
| ps5 rental klang valley | EN | transactional, local | No suggestion returned | 8 / 2 | #2 (2 URLs) | not observable |
| ps5 rental selangor | EN | transactional, local | No suggestion returned | 8 / 4 | #5 (2 URLs) | not observable |
| ps5 rental penang | EN | transactional, local | Yes - only via A-Z expansion of 'ps5 rental' (hl=en) | 7 / 4 | #1 (2 URLs) | not observable |
| ps5 rental johor bahru | EN | transactional, local | No suggestion returned | 7 / 5 | #1 (2 URLs) | not observable |
| ps5 rental jb | EN | transactional, local | Yes - only via A-Z expansion of 'ps5 rental' (hl=en) | 8 / 3 | #2 (2 URLs) | not observable |
| ps5 rental johor | EN | transactional, local | Yes - only via A-Z expansion of 'ps5 rental' (hl=en) | 6 / 6 | #1 (2 URLs) | not observable |
| ps5 rental petaling jaya | EN | transactional, local | No suggestion returned | 9 / 2 | #2 (2 URLs) | not observable |
| ps5 rental shah alam | EN | transactional, local | Yes - Google returns suggestions when the full query is typed (hl=en) | 7 / 5 | #6 (2 URLs) | not observable |
| ps5 rental subang | EN | transactional, local | No suggestion returned | 8 / 1 | #2 (2 URLs) | not observable |
| ps5 rental delivery kl | EN | transactional, local | No suggestion returned | 7 / 2 | #1 (2 URLs) | not observable |
| ps5 rental for event | EN | transactional, event/B2B | No suggestion returned | 9 / 2 | #1 (2 URLs) | not observable |
| ps5 event rental malaysia | EN | transactional, event/B2B | No suggestion returned | 8 / 2 | #1 (2 URLs) | not observable |
| ps5 rental birthday party | EN | transactional, event/consumer | No suggestion returned | 8 / 2 | #1 (2 URLs) | not observable |
| ps5 rental wedding | EN | transactional, event/consumer | No suggestion returned | 8 / 1 | #3 (2 URLs) | not observable |
| ps5 pro rental | EN | transactional (product variant) | Yes - Google returns suggestions when the full query is typed (hl=en) | 8 / 2 | #1 (2 URLs) | not observable |
| ps5 hire malaysia | EN | transactional (UK-style synonym) | No suggestion returned | 9 / 1 | #1 (2 URLs) | not observable |
| rent ps5 games | EN | informational/transactional - game-disc rental (mismatched with console hire) | Yes - #4 of the top 10 suggestions for 'rent ps5' (hl=en) | 10 / 2 | #3 (1 URLs) | not observable |
| ps4 rental malaysia | EN | transactional | No suggestion returned | 7 / 3 | #1 (2 URLs) | not observable |
| playstation rental malaysia | EN | transactional | No suggestion returned | 9 / 0 | #1 (2 URLs) | not observable |
| nintendo switch rental malaysia | EN | transactional | Yes - Google returns suggestions when the full query is typed (hl=en) | 7 / 3 | #3 (2 URLs) | not observable |
| xbox rental malaysia | EN | transactional | No suggestion returned | 8 / 0 | #3 (1 URLs) | not observable |
| game console rental malaysia | EN | transactional, category | No suggestion returned | 7 / 0 | #1 (2 URLs) | not observable |
| console rental for party malaysia | EN | transactional, event | No suggestion returned | 7 / 0 | #1 (2 URLs) | not observable |
| video game rental malaysia | EN | category (ambiguous: disc rental vs hire) | No suggestion returned | 8 / 1 | #1 (2 URLs) | not observable |
| gaming event rental malaysia | EN | transactional, B2B event | No suggestion returned | 8 / 0 | #6 (1 URLs) | not observable |
| vr rental malaysia | EN | transactional (event + home) | Yes - Google returns suggestions when the full query is typed (hl=en) | 8 / 0 | not in top 10 | not observable |
| vr headset rental malaysia | EN | transactional (home/consumer) | Yes - Google returns suggestions when the full query is typed (hl=en) | 9 / 1 | #8 (1 URLs) | not observable |
| racing simulator rental malaysia | EN | transactional, B2B/event | Yes - #6 of the top 10 suggestions for 'racing simulator rental' (hl=en) | 6 / 0 | #4 (2 URLs) | not observable |
| racing simulator rental kl | EN | transactional, local | No suggestion returned | 5 / 0 | #1 (2 URLs) | not observable |
| racing simulator rental penang | EN | transactional, local | No suggestion returned | 7 / 3 | #1 (2 URLs) | not observable |
| sim racing rental event | EN | transactional, B2B/event | No suggestion returned | 7 / 0 | #2 (2 URLs) | not observable |
| gaming pc rental malaysia | EN | transactional (SERP dominated by office-IT PC rental) | Yes - Google returns suggestions when the full query is typed (hl=en) | 9 / 0 | not in top 10 | not observable |
| sewa ps5 | BM | transactional, national | Yes - Google returns suggestions when the full query is typed (hl=ms) | 9 / 2 | #2 (2 URLs) | not observable |
| sewa ps5 near me | BM | local (map-driven) | Yes - #1 of the top 10 suggestions for 'sewa ps5' (hl=ms) | not SERP-checked | not checked | not observable |
| sewa ps5 terdekat | BM | local (map-driven) | Yes - #3 of the top 10 suggestions for 'sewa ps5' (hl=ms) | 9 / 2 | #2 (2 URLs) | not observable |
| sewa ps5 kl | BM | transactional, local | Yes - #3 of the top 10 suggestions for 'sewa ps5' (hl=en) | 8 / 4 | #2 (2 URLs) | not observable |
| sewa ps5 kuala lumpur | BM | transactional, local | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 8 / 3 | #1 (2 URLs) | not observable |
| sewa ps5 selangor | BM | transactional, local | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 7 / 3 | #5 (2 URLs) | not observable |
| sewa ps5 shah alam | BM | transactional, local | Yes - #4 of the top 10 suggestions for 'sewa ps5' (hl=ms) | 6 / 6 | #6 (2 URLs) | not observable |
| sewa ps5 klang | BM | transactional, local | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 7 / 3 | #2 (2 URLs) | not observable |
| sewa ps5 petaling jaya | BM | transactional, local | No suggestion returned | 9 / 1 | #2 (2 URLs) | not observable |
| sewa ps5 subang | BM | transactional, local | No suggestion returned | 7 / 2 | #3 (2 URLs) | not observable |
| sewa ps5 cyberjaya | BM | transactional, local | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 7 / 5 | #4 (2 URLs) | not observable |
| sewa ps5 kajang | BM | transactional, local | No suggestion returned | 8 / 3 | #3 (2 URLs) | not observable |
| sewa ps5 putrajaya | BM | transactional, local | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 6 / 6 | #4 (2 URLs) | not observable |
| sewa ps5 johor bahru | BM | transactional, local | Yes - #9 of the top 10 suggestions for 'sewa ps5' (hl=ms) | 7 / 2 | #1 (2 URLs) | not observable |
| sewa ps5 penang | BM | transactional, local | Yes - #7 of the top 10 suggestions for 'sewa ps5' (hl=ms) | 9 / 3 | #1 (2 URLs) | not observable |
| sewa ps5 ipoh | BM | transactional, local | Yes - #8 of the top 10 suggestions for 'sewa ps5' (hl=ms) | 7 / 4 | #5 (2 URLs) | not observable |
| sewa ps5 melaka | BM | transactional, local | Yes - #6 of the top 10 suggestions for 'sewa ps5' (hl=en) | not SERP-checked | not checked | not observable |
| sewa ps5 kuantan | BM | transactional, local | Yes - #2 of the top 10 suggestions for 'sewa ps5' (hl=ms) | not SERP-checked | not checked | not observable |
| sewa ps5 murah | BM | transactional (price) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 7 / 4 | #4 (2 URLs) | not observable |
| sewa ps5 harian | BM | transactional (duration) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 9 / 3 | #2 (2 URLs) | not observable |
| sewa ps5 sehari | BM | transactional (duration) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 7 / 4 | #1 (2 URLs) | not observable |
| sewa ps5 bulanan | BM | transactional (long-term) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 9 / 1 | #1 (2 URLs) | not observable |
| sewa ps5 mingguan | BM | transactional (duration) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 8 / 2 | #2 (2 URLs) | not observable |
| sewa ps5 per jam | BM | transactional (per-hour; mostly gaming-lounge intent) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 9 / 2 | #2 (2 URLs) | not observable |
| sewa ps5 ke rumah | BM | transactional (delivery) | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 9 / 2 | #2 (2 URLs) | not observable |
| sewa ps5 majlis | BM | transactional, event | No suggestion returned | 8 / 2 | #1 (2 URLs) | not observable |
| sewa ps5 untuk event | BM | transactional, event | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 8 / 3 | #1 (2 URLs) | not observable |
| sewa ps5 kahwin | BM | transactional, event | No suggestion returned | 9 / 1 | #2 (2 URLs) | not observable |
| sewa ps5 birthday | BM | transactional, event | No suggestion returned | 7 / 3 | #1 (2 URLs) | not observable |
| sewa playstation | BM | transactional | Yes - Google returns suggestions when the full query is typed (hl=ms) | 9 / 2 | #2 (2 URLs) | not observable |
| sewa playstation 5 malaysia | BM | transactional | No suggestion returned | 8 / 2 | #1 (2 URLs) | not observable |
| sewa ps5 malaysia | BM | transactional, national | Yes - only via A-Z expansion of 'sewa ps5' (hl=ms) | 9 / 1 | #2 (2 URLs) | not observable |
| sewa game ps5 | BM | transactional (game-disc rental / console) | Yes - Google returns suggestions when the full query is typed (hl=ms) | 8 / 1 | #3 (2 URLs) | not observable |
| sewa konsol game | BM | transactional, category | No suggestion returned | 9 / 1 | #5 (2 URLs) | not observable |
| sewa console game malaysia | BM | transactional, category | No suggestion returned | 8 / 3 | #2 (2 URLs) | not observable |
| sewa ps4 kl | BM | transactional, local | No suggestion returned | 6 / 6 | #1 (2 URLs) | not observable |
| sewa nintendo switch | BM | transactional | Yes - Google returns suggestions when the full query is typed (hl=en) | 8 / 4 | #6 (2 URLs) | not observable |
| sewa nintendo switch kl | BM | transactional, local | Yes - only via A-Z expansion of 'sewa nintendo switch' (hl=ms) | 8 / 5 | #5 (1 URLs) | not observable |
| sewa xbox | BM | transactional (SERP: Xbox Series S marketplace listings) | Yes - Google returns suggestions when the full query is typed (hl=ms) | 8 / 5 | #8 (1 URLs) | not observable |
| sewa vr | BM | transactional | Yes - Google returns suggestions when the full query is typed (hl=ms) | 8 / 5 | #2 (1 URLs) | not observable |
| sewa vr malaysia | BM | transactional | Yes - Google returns suggestions when the full query is typed (hl=ms) | 6 / 6 | #4 (1 URLs) | not observable |
| sewa racing simulator malaysia | BM | transactional, B2B/event | No suggestion returned | 6 / 2 | #1 (2 URLs) | not observable |
| sewa simulator lumba | BM | (not a real query - SERP is junk; no autocomplete) | No suggestion returned | 8 / 2 | not in top 10 | not observable |
| sewa mesin game | BM | transactional, adjacent (arcade/event games) | Yes - Google returns suggestions when the full query is typed (hl=ms) | 8 / 1 | not in top 10 | not observable |
| sewa gaming pc malaysia | BM | transactional | No suggestion returned | 9 / 1 | not in top 10 | not observable |

### 2a. Other real Google suggestions worth knowing (not SERP-checked)

Pulled with `gl=my`. With `hl=ms` the BM suggest list is heavily polluted by Indonesian cities (sewa ps5 jakarta / bandung / surabaya / jogja / bali / bekasi ... dominate beyond the first ten), so only Malaysian modifiers are kept below. With `hl=en` (English UI) the same prefix returns a clean Malaysia-only list.

- Typing `sewa ps5` with hl=en (English UI) returned, in order: near me, shah alam, kl, penang, johor bahru, melaka, kuantan, kulim, alor setar, sungai petani. No Indonesian cities. For an English-UI Malaysian searcher, `sewa ps5 kl` is therefore suggestion #3 and `sewa ps5 shah alam` #2.
- Typing `sewa ps5` (hl=ms) returned, in order: near me (#1), kuantan (#2), terdekat (#3), shah alam (#4), [sewa ps5 itself], bandung, penang (#7), ipoh (#8), johor bahru (#9), johor (#10). Via A-Z expansion: kl, klang, kuala lumpur, selangor, malaysia, murah, harian, bulanan, mingguan, sehari, sehari berapa, per jam, ke rumah, bawa pulang, harga, berapa, pro, untuk event, cyberjaya, putrajaya, nilai, seremban, negeri sembilan, melaka, kulim, alor setar, sungai petani, kedah, perlis, kelantan, kota bharu, terengganu, kuching, kota kinabalu, game ps5, game ps5 digital, controller ps5, cd ps5, disc ps5, "kedai sewa ps5 near me", "tempat sewa ps5".
- Price/duration forms (hl=ms): harga sewa ps5 per hari, harga sewa ps5 per jam, harga sewa ps5 harian, harga sewa ps5 bawa pulang, harga sewa ps5 1 jam, berapa harga sewa ps5, sewa ps5 harian berapa.
- A Google place-style suggestion appears for BM local queries: typing `sewa ps5 kl`, `sewa ps5 murah` and `sewa ps5 kuala lumpur` (hl=ms) returns "sixty eight esport - sewa ps5 murah kl kuala lumpur" (and "... photos"). Suffixes like "photos" are the Google Business Profile style. Inference, not proof: Google has at least one KL GBP entity for these BM queries, so a local pack is likely for `sewa ps5 kl` / `sewa ps5 murah` / `sewa ps5 near me`.
- Typing `ps5 rental` (hl=en, gl=my): near me (#1), malaysia (#2), kl (#3), price (#4), then Indian/UK/Gulf cities. Malaysia-specific variants only via A-Z expansion: ps5 rental kuala lumpur, penang, jb, johor, brunei(out of scope), per hour, monthly, "ps5 daily rental", "ps5 event rental", "ps5 rent for a day/week/month", "ps5 rent per month", "ps5 rental games", "ps5 rental terdekat", "rental ps5 subang", "ps5 rental shah alam".
- `sewa nintendo switch` (hl=ms): kl, shah alam appear (plus many Indonesian cities). `sewa xbox`: only "sewa xbox series s/x", and a false friend: "sewa xmax" (Yamaha motorbike) shows up for Malaysian cities.
- `sewa vr` (hl=ms): sewa vr headset, sewa vr console, sewa vr console malaysia.
- EN event-adjacent: `game rental malaysia` (hl=en) returns game equipment rental malaysia, board game rental malaysia, carnival games rental malaysia, event games rental malaysia, arcade games rental malaysia, nintendo switch game rental malaysia. `racing simulator rental` returns racing simulator rental malaysia (#6), "racing simulator event hire". `vr rental malaysia` returns vr headset rental malaysia, and the typo-adjacent "rv rental malaysia" (an RV query, not relevant).
- Question-form suggestions (informational proxies): "can you rent ps5", "how much to rent a ps5", "is it worth renting a ps5", "can you rent ps5 games" are US/UK/India-skewed; none were Malaysia-specific in English. No Malay question forms beyond "berapa harga sewa ps5", "sewa ps5 harian berapa", "sewa ps5 sehari berapa".
- Returned nothing at all (long-tail or not searched): ps5 rental price malaysia, ps5 rental for event, ps5 rental birthday party, ps5 rental wedding, ps5 rental johor bahru, ps5 rental petaling jaya, xbox rental malaysia, game console rental malaysia, video game rental malaysia, sewa konsol game, sewa simulator lumba, sewa ps5 majlis, sewa ps5 kahwin, sewa ps5 birthday, sewa ps5 petaling jaya, sewa ps5 subang, sewa playstation malaysia. These can still be good targets because the page ranks on topic match, but there is no Google suggest evidence of demand.



## 3. Top-10 organic results (DuckDuckGo-MY via Malaysian IP, 9 Oct 2026)

Caveats that apply to every table below: not Google; positions are DDG/Bing-style and will differ on Google; blue-link organics only, so local pack, PAA, video and shopping features are NOT shown and cannot be claimed either way. Titles are as DDG displayed them (some competitors show different titles in different queries, e.g. sewaps5.my displays as "Sewa PS5", "Sewa PS5 - RENT A" or "Sewa PS5 | PS5 Rental from RM70/day + Delivery from RM10"). 35 SERPs follow (28 core + 7 follow-ups). The other 51 queries' SERPs are summarised in the keyword table above and saved as JSON (appendix).


#### `ps5 rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more - Malaysia Esports Compan **<- KITAMEN** |
| 2 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 3 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day . **<- KITAMEN** |
| 4 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 5 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 6 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 7 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 8 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch / PS5 / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 9 | carousell.com.my/p/ps5-gamebox-rent-1432032668/ | marketplace (Carousell) | PS5 Gamebox [rent], Video Gaming, Video Game Consoles ... - Carousell |
| 10 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |

#### `ps5 rental kl`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 2 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 3 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day . **<- KITAMEN** |
| 4 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 5 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 6 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 7 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 8 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch / PS5 / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 9 | carousell.com.my/p/ps5-rental-1165853139/ | marketplace (Carousell) | PS5 Rental, Video Gaming, Video Game Consoles, PlayStation ... - Carou |
| 10 | facebook.com/groups/1194217783974712/posts/25154526220850533/ | social/marketplace (Facebook) | SERVICE RENTAL PS5 ‼️ / Facebook |

#### `ps5 rental kuala lumpur`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day . **<- KITAMEN** |
| 2 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 3 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 4 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 5 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 6 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 7 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 8 | carousell.com.my/p/ps5-rental-plug-play-1423335852/ | marketplace (Carousell) | PS5 Rental - Plug & Play, Video Gaming, Video Game Consoles ... - Caro |
| 9 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 10 | rentsmartasia.com/product/playstation-5-for-rents | rental marketplace | RentSmart Asia / Renting Is The New Buying |

#### `rent ps5 malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more - Malaysia Esports Compan **<- KITAMEN** |
| 2 | kitamen.my/2026/06/18/how-to-rent-ps5-malaysia-2026/ | KITAMEN blog-post page | How to Rent a PS5 in Malaysia (2026): A Simple Step-by-Step Guide **<- KITAMEN** |
| 3 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 4 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 5 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 6 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 7 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 8 | cilttech.com/ | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 9 | rentsmartasia.com/product/playstation-5-for-rents | rental marketplace | RentSmart Asia / Renting Is The New Buying |
| 10 | mobilewholesalecity.com/products/gosewabeli-sony-playstation%C2%AE5-disc-console-slim-flex... | retail shop listing (rent-to-own) | [GoSewaBeli - Sewa Miliki] Sony PlayStation®5 Disc Console ~ Slim ... |

#### `ps5 rental price malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/18/ps5-rental-price-malaysia-2026-cost-breakdown/ | KITAMEN blog-post page | PS5 Rental Price in Malaysia (2026): A Full Cost Breakdown **<- KITAMEN** |
| 2 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 3 | kitamen.my/2026/06/18/rent-or-buy-ps5-malaysia-2026/ | KITAMEN blog-post page | Rent or Buy a PS5 in Malaysia (2026)? The Honest Cost Comparison **<- KITAMEN** |
| 4 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 5 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 6 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 7 | rentsmartasia.com/product/playstation-5-for-rents | rental marketplace | RentSmart Asia / Renting Is The New Buying |
| 8 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 9 | facebook.com/groups/handphone2ndmalaysia/posts/26026252147073049/ | social/marketplace (Facebook) | Handphone Secondhand Malaysia / PS5 Rental Available - Facebook |
| 10 | mobilewholesalecity.com/products/gosewabeli-sony-playstation%C2%AE5-disc-console-slim-flex... | retail shop listing (rent-to-own) | [GoSewaBeli - Sewa Miliki] Sony PlayStation®5 Disc Console ~ Slim ... |

#### `ps5 rental per day`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 / PS5 Rental from RM70/day + Delivery from RM10 |
| 2 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 3 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 4 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 5 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day . **<- KITAMEN** |
| 6 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 7 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 8 | rentsmartasia.com/product/playstation-5-for-rents | rental marketplace | RentSmart Asia / Renting Is The New Buying |
| 9 | opusplay.live/ | company homepage | Opus.Play — Premium Esports Rentals in Malaysia |
| 10 | facebook.com/marketplace/item/1052451917329210/ | social/marketplace (Facebook) | PS5 RENTAL - Video Game Consoles - Shah Alam, Malaysia - Facebook |

#### `ps5 rental penang`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/20/ps5-rental-penang-2026/ | KITAMEN blog-post page | PS5 Rental in Penang (2026): Delivery, Setup and Event Packages **<- KITAMEN** |
| 2 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 3 | kchapgaming.com/ | company homepage | Kedai Game Malaysia / KChap Gaming - Game Shop Penang / PS4/PS5 Rental |
| 4 | facebook.com/antzgamingstudio/ | social/marketplace (Facebook) | antz_gamingstudio - Facebook |
| 5 | gamehubpg.com/ | company homepage | GameHub — PS5 Gaming Rooms in Penang / Bayan Lepas |
| 6 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 7 | instagram.com/ps4penang/ | social (Instagram) | Sewa Playstation Penang (@ps4penang) - Instagram |
| 8 | kchapgaming.com/category/ps5 | company landing/product page | KChap Gaming - Game Shop Penang / Kedai Game Malaysia / PS4/PS5 Rental |
| 9 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 10 | instagram.com/antzgamingstudio/ | social (Instagram) | by antz success studio (@antzgamingstudio) - Instagram |

#### `ps5 rental johor bahru`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/20/ps5-rental-johor-bahru-2026/ | KITAMEN blog-post page | PS5 Rental in Johor Bahru (2026): Delivery, Setup and Event Packages **<- KITAMEN** |
| 2 | carousell.com.my/p/rent-ps5-console-rental-with-games-1229536137/ | marketplace (Carousell) | (RENT) PS5 CONSOLE RENTAL WITH GAMES - Carousell |
| 3 | carousell.com.my/p/ps4-ps5-rental-omz-rental-johor-bahru-1443131058/ | marketplace (Carousell) | PS4 & PS5 Rental - OMZ Rental Johor Bahru - Carousell |
| 4 | kitamen.my/2026/06/20/sewa-ps5-pulau-pinang-johor-bahru-2026/ | KITAMEN blog-post page | Sewa PS5 di Pulau Pinang dan Johor Bahru 2026: Penghantaran, Persediaa **<- KITAMEN** |
| 5 | facebook.com/GameSpaceLarkin/ | social/marketplace (Facebook) | Game Space Larkin Johor / Johor Bahru - Facebook |
| 6 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 7 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 8 | shop.archwizard.tech/products/playstation-5-psvr2-ps5-rental | company landing/product page | PlayStation 5 & PSVR2 with Games (Rental) - ArchWizard |
| 9 | instagram.com/anugerahrentalps5/ | social (Instagram) | Anugerah Rental Ps5 (@anugerahrentalps5) - Instagram |
| 10 | facebook.com/people/Jansen-Gameshop/100064515887077/ | social/marketplace (Facebook) | Jansen Gameshop / Johor Bahru - Facebook |

#### `ps5 rental shah alam`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 2 | carousell.com.my/p/ps5-disc-edition-rental-sewa-1453516041/ | marketplace (Carousell) | PS5 disc edition rental/sewa - Carousell |
| 3 | carousell.com.my/p/playstation-5-ps5-for-rent-1448611223/ | marketplace (Carousell) | Playstation 5 (PS5) For Rent - Carousell |
| 4 | facebook.com/marketplace/item/1052451917329210/ | social/marketplace (Facebook) | PS5 RENTAL - Video Game Consoles - Shah Alam, Malaysia - Facebook |
| 5 | facebook.com/marketplace/item/1290667406294740/ | social/marketplace (Facebook) | SEWA PS5 - Video Game Consoles - Shah Alam, Malaysia - Facebook |
| 6 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day . **<- KITAMEN** |
| 7 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 8 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 9 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 10 | instagram.com/rbgaminghub/ | social (Instagram) | RB Gaming Hub / Sewa Ps5 Murah (@rbgaminghub) - Instagram |

#### `ps5 rental for event`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/18/ps5-rental-birthday-parties-private-events-malaysia-2026/ | KITAMEN blog-post page | PS5 Rental for Birthday Parties & Private Events in Malaysia (2026) **<- KITAMEN** |
| 2 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 3 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 4 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 5 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 6 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 7 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 8 | opusplay.live/ | company homepage | Opus.Play — Premium Esports Rentals in Malaysia |
| 9 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 10 | facebook.com/marketplace/item/1272582727721914/ | social/marketplace (Facebook) | Sewa PS5 - TV's - Ampang, Kuala Lumpur - Facebook |

#### `ps5 rental birthday party`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/18/ps5-rental-birthday-parties-private-events-malaysia-2026/ | KITAMEN blog-post page | PS5 Rental for Birthday Parties & Private Events in Malaysia (2026) **<- KITAMEN** |
| 2 | kitamen.my/2026/06/18/sewa-ps5-majlis-hari-jadi-acara-2026/ | KITAMEN blog-post page | Sewa PS5 untuk Majlis Hari Jadi & Acara Persendirian 2026 **<- KITAMEN** |
| 3 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 4 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 5 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 6 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 7 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch / PS5 / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 8 | facebook.com/sixtyeightesports/photos/macam-mana-nak-sewa-ps4ps5-dari-sixtyeigh... | social/marketplace (Facebook) | Sixtyeight - "Macam mana nak sewa PS4/PS5 dari Sixtyeight ... - Facebo |
| 9 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 10 | opusplay.live/ | company homepage | Opus.Play — Premium Esports Rentals in Malaysia |

#### `nintendo switch rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch - Artcage Rent Sdn Bhd |
| 2 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 3 | kitamen.my/2026/06/20/nintendo-switch-party-console-rental-malaysia-2026/ | KITAMEN blog-post page | Nintendo Switch and Party Console Rental in Malaysia (2026): For Event **<- KITAMEN** |
| 4 | carousell.com.my/video-gaming/nintendo/rent-nintendo-switch/q-6004/ | marketplace (Carousell) | Rent nintendo switch For Sale / Nintendo / Carousell Malaysia |
| 5 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 6 | carousell.com.my/p/sewa-rent-nintendo-switch-v2-with-new-games-1339987992/ | marketplace (Carousell) | Sewa/Rent - Nintendo Switch V2 With (New) Games |
| 7 | artcagerent.com.my/product-tag/nintendo/ | company landing/product page | Nintendo - Artcage Rent Sdn Bhd |
| 8 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more - Malaysia Esports Compan **<- KITAMEN** |
| 9 | klnow.com.my/hana-game-store-rental-nintendo-switch-play-station-games/ | directory/aggregator | 【游戏必须玩得尽兴!】Hana Game Store游戏租赁公司 • 一次性享有免押金免运费! - KL NOW 就在吉隆坡 |
| 10 | shopee.com.my/hanagamestore | marketplace (Shopee) | Hana Game Store, Online Shop / Shopee Malaysia |

#### `xbox rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | jitu-unggul.com/e-games/ | company landing/product page | E-Games Rental Service in Malaysia since 2009 / Jitu Unggul |
| 2 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 3 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more - Malaysia Esports Compan **<- KITAMEN** |
| 4 | x-boxzone.com/ | company homepage | XboxZone - Pusat Hiburan Konsol Premium di Malaysia |
| 5 | jitu-unggul.com/ | company homepage | Rental Service for Simulators and VR, Esport Management/ Jitu Unggul |
| 6 | rentsmartasia.com/product/xbox-360-for-rent | rental marketplace | RentSmart Asia / Renting Is The New Buying |
| 7 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch / PS5 / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 8 | jitu-unggul.weebly.com/ | company homepage | Jitu Unggul - Jitu Unggul |
| 9 | rentori.weebly.com/ | company homepage | RENTORI - Home |
| 10 | artcagerent.com.my/product-tag/xbox/ | company landing/product page | XBOX - Artcage Rent Sdn Bhd |

#### `game console rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more - Malaysia Esports Compan **<- KITAMEN** |
| 2 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 3 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 4 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch / PS5 / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 5 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 6 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 7 | kitamen.my/services/ps4-rental/ | KITAMEN service page | PS4 Rental in Malaysia » Malaysia Esports Company **<- KITAMEN** |
| 8 | carnivalgamesrental.my/category/simulator | company landing/product page | Simulator & Console Games / Carnival Games Rental |
| 9 | z-gtech.com/ps4-rental-malaysia/ | company landing/product page | Ps4 Rental Malaysia - G Tech Rental Solution |
| 10 | jitu-unggul.com/e-games/ | company landing/product page | E-Games Rental Service in Malaysia since 2009 / Jitu Unggul |

#### `vr rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | jitu-unggul.com/virtual-reality/ | company landing/product page | VR Rental Service For Virtual Reality Gaming / Jitu Unggul |
| 2 | tenthouz.com/vr-gaming-rental/ | company landing/product page | VR Gaming Rental Malaysia / TentHouz |
| 3 | carnivalgamesrental.my/product/vr-gaming | company landing/product page | Virtual Reality (VR) Gaming - Carnival Games Rental |
| 4 | shop.vrplus.com.my/home-vr-rental/ | company landing/product page | HOME VR RENTAL - VR+Zone |
| 5 | gigsmore.com/service/vr-slide-rental-malaysia/ | company landing/product page | VR Slide Rental / Games Hire for KL & Malaysia / Gigsmore |
| 6 | jitu-unggul.com/ | company homepage | Rental Service for Simulators and VR, Esport Management/ Jitu Unggul |
| 7 | sidefx.com.my/rental-services/virtual-reality-rental/ | company landing/product page | Virtual Reality (VR) Rental - 3D ANIMATION / NEW MEDIA / TRAINING |
| 8 | vrlab.my/ | company homepage | VR Lab - Virtual Reality Game, Equipment and Solutions |
| 9 | gigsmore.com/service/virtual-reality-vr-gaming/ | company landing/product page | Virtual Reality (VR) Gaming Rental / Hire Gaming Equipment / Gigsmore |
| 10 | twistcreatives.com/virtual-reality-vr-gaming-system-rental-kl/ | company landing/product page | Virtual Reality (VR) and Gaming System - twistcreatives.com |

#### `racing simulator rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | bluesteelracing.my/ | company homepage | F1 Show Car & Racing Simulator Rental Malaysia / Blue Steel Racing |
| 2 | bluesteelracing.my/activations/sim-racing-events-nationwide-malaysia/ | company landing/product page | Racing Simulator Rental Across Malaysia / Blue Steel Racing |
| 3 | gigsmore.com/service/car-racing-simulator/ | company landing/product page | Car Racing Simulator Rental / Games Hire for KL & Malaysia / Gigsmore |
| 4 | kitamen.my/services/carsimulator-rental/ | KITAMEN service page | Car / Racing Simulator Rental in Malaysia **<- KITAMEN** |
| 5 | carnivalgamesrental.my/product/car-racing-simulator | company landing/product page | Car Racing Simulator - Carnival Games Rental |
| 6 | kitamen.my/2026/06/18/racing-simulator-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | Racing Simulator Rental in Kuala Lumpur & Klang Valley (2026): Deliver **<- KITAMEN** |
| 7 | gigsmore.com/service/remote-control-car-racing-simulator/ | company landing/product page | Remote Control Car Racing Simulator Rental / KL & Malaysia |
| 8 | vertexprod.com/equipment-rental | company landing/product page | Pro-Grade Racing Simulator & Equipment Rental Malaysia / Vertex |
| 9 | artcagerent.com.my/product/arcade-car-racing-simulator/ | company landing/product page | Arcade Car Racing Simulator - Artcage Rent Sdn Bhd |
| 10 | carnivalgamesrental.my/product/rc-car-racing-simulator | company landing/product page | Remote Control Car Racing Simulator - Carnival Games Rental |

#### `gaming pc rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | irent.com.my/pc-rental/ | company landing/product page | PC Rental - iRent |
| 2 | easyrent.com.my/ | company homepage | EasyRent: Laptop Rental & PC Rent (sewa laptop & sewa PC) Malaysia ... |
| 3 | pcrental.com.my/ | company homepage | PC RENTAL & COMPUTER SERVICES SDN BHD - ICT Rental, Sales & Solution |
| 4 | irent.my/product-category/pc-rental/ | company landing/product page | PC Rental - iRent |
| 5 | pcrent.my/pc-rental/ | company landing/product page | PC Rental - PC Rent |
| 6 | ezrental.com.my/computer-pc-rental/ | company landing/product page | Computer & PC Rental Solutions Provider in Malaysia / EzRental |
| 7 | pcrent.com.my/ | company homepage | PC Rent & Services |
| 8 | maxrental.my/ | company homepage | Max Rental - Home - MMX Solutions |
| 9 | ezrental.com.my/ | company homepage | EzRental / A One-Stop IT Equipment Rental Company in Malaysia |
| 10 | apr-es.com/pc-rental/ | company landing/product page | PC Rental - APR Electronic |

#### `sewa ps5`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 |
| 2 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 3 | carousell.com.my/video-gaming/playstation/ps5-sewa/q-6003/ | marketplace (Carousell) | Ps5 sewa For Sale / PlayStation / Carousell Malaysia |
| 4 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 5 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 6 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 7 | facebook.com/marketplace/item/1290667406294740/ | social/marketplace (Facebook) | SEWA PS5 - Video Game Consoles - Shah Alam, Malaysia - Facebook |
| 8 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |
| 9 | cilttech.com/ | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 10 | sewagame.com/ | company homepage | Sewa Game PS5 & PC — SewaGame |

#### `sewa ps5 kl`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 |
| 2 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | KITAMEN blog-post page | PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day . **<- KITAMEN** |
| 3 | kitamen.my/2026/06/18/sewa-ps5-kuala-lumpur-lembah-klang-2026/ | KITAMEN blog-post page | Sewa PS5 Kuala Lumpur & Lembah Klang 2026 » Malaysia Esports Company **<- KITAMEN** |
| 4 | carousell.com.my/video-gaming/playstation/ps5-sewa/q-6003/ | marketplace (Carousell) | Ps5 sewa For Sale / PlayStation / Carousell Malaysia |
| 5 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 6 | facebook.com/groups/1194217783974712/posts/25154526220850533/ | social/marketplace (Facebook) | SERVICE RENTAL PS5 ‼️ / Facebook |
| 7 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 8 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 9 | facebook.com/marketplace/item/1272582727721914/ | social/marketplace (Facebook) | Sewa PS5 - TV's - Ampang, Kuala Lumpur - Facebook |
| 10 | mudah.my/ps5-rent-115530384.htm | marketplace (Mudah) | ps5 (rent) - Games & Consoles for sale in Ampang, Kuala Lumpur |

#### `sewa ps5 murah`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 |
| 2 | carousell.com.my/video-gaming/playstation/ps5-sewa/q-6003/ | marketplace (Carousell) | Ps5 sewa For Sale / PlayStation / Carousell Malaysia |
| 3 | carousell.com.my/p/%F0%9F%94%A5-ps5-for-rent-%E2%80%93-affordable-gaming-anytime-%F... | marketplace (Carousell) | PS5 FOR RENT - Affordable Gaming Anytime! - Carousell |
| 4 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 5 | facebook.com/marketplace/item/1290667406294740/ | social/marketplace (Facebook) | SEWA PS5 - Video Game Consoles - Shah Alam, Malaysia - Facebook |
| 6 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 7 | facebook.com/groups/1194217783974712/posts/25154526220850533/ | social/marketplace (Facebook) | SERVICE RENTAL PS5 ‼️ / Facebook |
| 8 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 9 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |
| 10 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |

#### `sewa ps5 harian`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 |
| 2 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 3 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 4 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |
| 5 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 6 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 7 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 8 | facebook.com/groups/1194217783974712/posts/25154526220850533/ | social/marketplace (Facebook) | SERVICE RENTAL PS5 ‼️ / Facebook |
| 9 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 10 | instagram.com/spacegame.playstation/ | social (Instagram) | RENTAL HARIAN PS3 PS4 PS5 : SPACEGAME (@spacegame.playstation ... |

#### `sewa ps5 shah alam`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 |
| 2 | facebook.com/marketplace/item/1290667406294740/ | social/marketplace (Facebook) | SEWA PS5 - Video Game Consoles - Shah Alam, Malaysia - Facebook |
| 3 | carousell.com.my/p/ps5-disc-edition-rental-sewa-1453516041/ | marketplace (Carousell) | PS5 disc edition rental/sewa - Carousell |
| 4 | facebook.com/marketplace/item/2900784070278015/ | social/marketplace (Facebook) | PS5 SEWA - Video Game Consoles - Shah Alam, Malaysia - Facebook |
| 5 | carousell.com.my/p/playstation-5-ps5-for-rent-1448611223/ | marketplace (Carousell) | Playstation 5 (PS5) For Rent - Carousell |
| 6 | kitamen.my/2026/06/18/sewa-ps5-kuala-lumpur-lembah-klang-2026/ | KITAMEN blog-post page | Sewa PS5 Kuala Lumpur & Lembah Klang 2026 » Malaysia Esports Company **<- KITAMEN** |
| 7 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 8 | instagram.com/p/Cu4AS4gSq69/ | social (Instagram) | Sewa Ps5 Murah / SEWA PS4 & PS5 Murah - Instagram |
| 9 | instagram.com/p/Cu68ONXSfSp/ | social (Instagram) | Sewa Ps5 Murah / SEWA PS4 & PS5 Murah - Instagram |
| 10 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |

#### `sewa ps5 johor bahru`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/20/sewa-ps5-pulau-pinang-johor-bahru-2026/ | KITAMEN blog-post page | Sewa PS5 di Pulau Pinang dan Johor Bahru 2026: Penghantaran, Persediaa **<- KITAMEN** |
| 2 | kitamen.my/2026/06/20/ps5-rental-johor-bahru-2026/ | KITAMEN blog-post page | PS5 Rental in Johor Bahru (2026): Delivery, Setup and Event Packages **<- KITAMEN** |
| 3 | carousell.com.my/p/rent-ps5-console-rental-with-games-1229536137/ | marketplace (Carousell) | (RENT) PS5 CONSOLE RENTAL WITH GAMES - Carousell |
| 4 | cilttech.com/ms/sewaan | company landing/product page | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 5 | mobilewholesalecity.com/products/gosewabeli-sony-playstation%C2%AE5-disc-console-slim-flex... | retail shop listing (rent-to-own) | [GoSewaBeli - Sewa Miliki] Sony PlayStation®5 Disc Console ~ Slim ... |
| 6 | sewaps5.my/ | company homepage | Sewa PS5 |
| 7 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |
| 8 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 9 | cilttech.com/ms/sewaan/sewaan-ps5 | company landing/product page | PlayStation 5 - Cilt Tech Gaming Consoles for Rent |
| 10 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |

#### `sewa ps5 penang`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/20/ps5-rental-penang-2026/ | KITAMEN blog-post page | PS5 Rental in Penang (2026): Delivery, Setup and Event Packages **<- KITAMEN** |
| 2 | kitamen.my/2026/06/20/sewa-ps5-pulau-pinang-johor-bahru-2026/ | KITAMEN blog-post page | Sewa PS5 di Pulau Pinang dan Johor Bahru 2026: Penghantaran, Persediaa **<- KITAMEN** |
| 3 | kchapgaming.com/ | company homepage | Kedai Game Malaysia / KChap Gaming - Game Shop Penang / PS4/PS5 Rental |
| 4 | facebook.com/antzgamingstudio/ | social/marketplace (Facebook) | antz_gamingstudio - Facebook |
| 5 | sewaps5.my/ | company homepage | Sewa PS5 |
| 6 | instagram.com/ps4penang/ | social (Instagram) | Sewa Playstation Penang (@ps4penang) - Instagram |
| 7 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 8 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 9 | cilttech.com/ms/sewaan | company landing/product page | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 10 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |

#### `sewa nintendo switch`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch - Artcage Rent Sdn Bhd |
| 2 | carousell.com.my/video-gaming/nintendo/rent-nintendo-switch/q-6004/ | marketplace (Carousell) | Rent nintendo switch For Sale / Nintendo / Carousell Malaysia |
| 3 | carousell.com.my/video-gaming/nintendo/sewa-nintendo/q-6004/ | marketplace (Carousell) | Sewa nintendo For Sale / Nintendo / Carousell Malaysia |
| 4 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 5 | instagram.com/switchy.id/ | social (Instagram) | SEWA NINTENDO SWITCH (@switchy.id) - Instagram |
| 6 | kitamen.my/2026/06/20/nintendo-switch-party-console-rental-malaysia-2026/ | KITAMEN blog-post page | Nintendo Switch and Party Console Rental in Malaysia (2026): For Event **<- KITAMEN** |
| 7 | rentaru.my/2025/08/nintendo-switch-oled.html | company landing/product page | Need it? Rent it. Simple.: Nintendo Switch - OLED |
| 8 | facebook.com/dengkugaming/posts/perkhidmatan-sewa-nintendo-switch-oled-%EF%B8%8... | social/marketplace (Facebook) | Perkhidmatan Sewa Nintendo Switch... - DengKu Gaming Zone / Facebook |
| 9 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 10 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Gigsmore.com |

#### `sewa xbox`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | carousell.com.my/p/sewa-xbox-series-s-rm35-kl-%E2%80%93-sept-dec-2025-1403281666/ | marketplace (Carousell) | Sewa Xbox Series S RM35 KL - Sept - Dec 2025 - Carousell |
| 2 | facebook.com/marketplace/item/1469548991188815/ | social/marketplace (Facebook) | Xbox series S sewa - Video Game Consoles - Kuala Lumpur, Malaysia ... |
| 3 | carousell.com.my/p/sewa-xbox-series-s-rm35-day-kl-1412284074/ | marketplace (Carousell) | Sewa Xbox Series S - RM35/day - KL - Carousell |
| 4 | facebook.com/marketplace/item/1601796628306637/ | social/marketplace (Facebook) | Sewa Xbox Series S - RM35/day - KL - Video Game Consoles - Facebook |
| 5 | mudah.my/malaysia/all?.. | marketplace (Mudah) | 117 Xbox For Sale / Buy, Sell, Find or Rent Anything Easily in Malaysi |
| 6 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 7 | noname.my.id/sewa-console | company landing/product page | Noname Prodaction - Sewa Console |
| 8 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 9 | jitu-unggul.com/e-games/ | company landing/product page | E-Games Rental Service in Malaysia since 2009 / Jitu Unggul |
| 10 | sewaperalatanbayi.com/sewa-xbox-series-x.html | company landing/product page | Xbox Series X - Tacanglala |

#### `sewa vr`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | facebook.com/p/Sewa-Vr-Console-Malaysia-61557501235954/ | social/marketplace (Facebook) | Sewa Vr Console Malaysia - Facebook |
| 2 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 3 | visualinteraktif.com/portfolio/vr/ | company landing/product page | Visual Interaktif- Our Services |
| 4 | facebook.com/profile.php/?.. | social/marketplace (Facebook) | Sewa Vr Console Malaysia - Facebook |
| 5 | sidefx.com.my/rental-services/virtual-reality-rental/ | company landing/product page | Virtual Reality (VR) Rental - 3D ANIMATION / NEW MEDIA / TRAINING |
| 6 | instagram.com/sewa_vr_console_malaysia/ | social (Instagram) | Sewa VR Console Malaysia (@sewa_vr_console_malaysia) - Instagram |
| 7 | instagram.com/sewa.vr/ | social (Instagram) | SEWA VR INDONESIA / METAVERSE (@sewa.vr) - Instagram |
| 8 | gigsmore.com/service/virtual-reality-vr-gaming/ | company landing/product page | Virtual Reality (VR) Gaming Rental / Hire Gaming Equipment / Gigsmore |
| 9 | carousell.com.my/p/sewa-vr-vr-for-rent-1413162361/ | marketplace (Carousell) | Sewa VR (VR For Rent), Video Gaming, Gaming Accessories, Virtual ... |
| 10 | shop.vrplus.com.my/home-vr-rental/ | company landing/product page | HOME VR RENTAL - VR+Zone |

#### `sewa ps5 majlis`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 2 | kitamen.my/2026/06/18/sewa-ps5-majlis-hari-jadi-acara-2026/ | KITAMEN blog-post page | Sewa PS5 untuk Majlis Hari Jadi & Acara Persendirian 2026 **<- KITAMEN** |
| 3 | sewaps5.my/ | company homepage | Sewa PS5 |
| 4 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 5 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 6 | artcagerent.com.my/product/nintendo-switch/ | company landing/product page | Nintendo Switch / PS5 / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 7 | carousell.com.my/video-gaming/playstation/rent-ps5/q-6003/ | marketplace (Carousell) | Rent ps5 For Sale / PlayStation / Carousell Malaysia |
| 8 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 9 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |
| 10 | facebook.com/sixtyeightesports/photos/macam-mana-nak-sewa-ps4ps5-dari-sixtyeigh... | social/marketplace (Facebook) | Sixtyeight - "Macam mana nak sewa PS4/PS5 dari Sixtyeight ... - Facebo |

#### `racing simulator rental penang`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/20/racing-simulator-rental-penang-johor-bahru-2026/ | KITAMEN blog-post page | Racing Simulator Rental in Penang and Johor Bahru (2026): Delivery and **<- KITAMEN** |
| 2 | bluesteelracing.my/activations/sim-racing-events-nationwide-malaysia/ | company landing/product page | Racing Simulator Rental in Johor Bahru, Penang & Nationwide / Blue ... |
| 3 | kitamen.my/services/carsimulator-rental/ | KITAMEN service page | Car / Racing Simulator Rental in Malaysia **<- KITAMEN** |
| 4 | bluesteelracing.my/ | company homepage | F1 Show Car & Racing Simulator Rental Malaysia / Blue Steel Racing |
| 5 | facebook.com/p/Panthers-Esports-Studio-61567005942402/ | social/marketplace (Facebook) | Panthers Esports Studio / George Town - Facebook |
| 6 | facebook.com/groups/simulatorracingmarketplace/ | social/marketplace (Facebook) | SIMULATOR RACING (SIM RACING) MARKETPLACE - MALAYSIA - Facebook |
| 7 | artcagerent.com.my/product-category/racing-simulators-games/ | company landing/product page | Racing Simulators Games - Artcage Rent Sdn Bhd |
| 8 | jitu-unggul.com/ | company homepage | Rental Service for Simulators and VR, Esport Management/ Jitu Unggul |
| 9 | vertexprod.com/equipment-rental | company landing/product page | Pro-Grade Racing Simulator & Equipment Rental Malaysia / Vertex |
| 10 | instagram.com/panthers.esportstudio/ | social (Instagram) | Panthers Esports Studio (@panthers.esportstudio) - Instagram |

#### `sewa ps5 terdekat`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | sewaps5.my/ | company homepage | Sewa PS5 |
| 2 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 3 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 4 | cilttech.com/ms | company homepage | PlayStation 5 Pro - Cilt Tech Gaming Consoles for Rent |
| 5 | gigsmore.com/service/ps4-xbox-wii-gaming/ | company landing/product page | Rent PS5, Wii, Nintendo Console Game / KL, Selangor & Malaysia |
| 6 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 7 | carousell.com.my/video-gaming/playstation/ps5-sewa/q-6003/ | marketplace (Carousell) | Ps5 sewa For Sale / PlayStation / Carousell Malaysia |
| 8 | carnivalgamesrental.my/product/console-game-station | company landing/product page | PS5 / Wii / Nintendo Switch Console Game - Carnival Games Rental |
| 9 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |
| 10 | facebook.com/groups/handphone2ndmalaysia/posts/26026252147073049/ | social/marketplace (Facebook) | Handphone Secondhand Malaysia / PS5 Rental Available - Facebook |

#### `playpod rental malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/services/playpod-ps5-rental-malaysia-2025/ | KITAMEN service page | PlayPod PS5 Rental Malaysia 2025 » Malaysia Esports Company **<- KITAMEN** |
| 2 | kitamen.my/2025/07/30/sewa-playpod-ps5-malaysia-2025-pengalaman-gaming-premium/ | KITAMEN blog-post page | Sewa PlayPod PS5 Malaysia 2026: Pengalaman Gaming Premium **<- KITAMEN** |
| 3 | tutti.com.my/pod-rental/ | company landing/product page | Pod Rental - tutti.com.my |
| 4 | sewaps5.my/ | company homepage | Sewa PS5 - RENT A |
| 5 | playpod.id/index.php | company landing/product page | PLAYPOD Zone Online Booking |
| 6 | jitu-unggul.com/ | company homepage | Rental Service for Simulators and VR, Esport Management/ Jitu Unggul |
| 7 | meloood.my/ | company homepage | Party Supplies & Event Solutions Malaysia / MELOOOD |
| 8 | rentalsupplier.com/product-category/musical-instrument/ | company landing/product page | Music Instrument Rental Malaysia / Rental Supplier |
| 9 | gigsmore.com/event-type/game-equipment-rental/ | company landing/product page | Game Equipment Rental / KL, Selangor & Malaysia / Gigsmore |
| 10 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |

#### `ps5 rental johor`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | kitamen.my/2026/06/20/ps5-rental-johor-bahru-2026/ | KITAMEN blog-post page | PS5 Rental in Johor Bahru (2026): Delivery, Setup and Event Packages **<- KITAMEN** |
| 2 | carousell.com.my/p/rent-ps5-console-rental-with-games-1229536137/ | marketplace (Carousell) | (RENT) PS5 CONSOLE RENTAL WITH GAMES - Carousell |
| 3 | kitamen.my/services/rental/ | KITAMEN service page | Rent PS5, PS4, Racing Simulator, VR and more **<- KITAMEN** |
| 4 | facebook.com/marketplace/item/978224215038900/ | social/marketplace (Facebook) | SEWA PS5 - Video Game Consoles - Layang-Layang, Johor - Facebook |
| 5 | carousell.com.my/p/ps4-ps5-rental-omz-rental-johor-bahru-1443131058/ | marketplace (Carousell) | PS4 & PS5 Rental - OMZ Rental Johor Bahru - Carousell |
| 6 | facebook.com/marketplace/item/1685244982435538/ | social/marketplace (Facebook) | PS5 Rental - Video Game Consoles - Jorak, Johor, Malaysia - Facebook |
| 7 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 8 | instagram.com/nielsgamingstations/ | social (Instagram) | Rental Sewa PS5, PS4, PS3 N.G.S (@nielsgamingstations) - Instagram |
| 9 | iklinicgadget.com/2026/07/02/ansuran-ps5-di-johor-bahru-cara-memiliki-playstation-5-... | company landing/product page | Ansuran PS5 Di Johor Bahru, Cara Memiliki PlayStation 5 Tanpa Bayaran  |
| 10 | instagram.com/anugerahrentalps5/ | social (Instagram) | Anugerah Rental Ps5 (@anugerahrentalps5) - Instagram |

#### `vr rental for event malaysia`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | jitu-unggul.com/virtual-reality/ | company landing/product page | VR Rental Service For Virtual Reality Gaming / Jitu Unggul |
| 2 | tenthouz.com/vr-gaming-rental/ | company landing/product page | VR Gaming Rental Malaysia / TentHouz |
| 3 | twistcreatives.com/virtual-reality-vr-gaming-system-rental-kl/ | company landing/product page | Virtual Reality (VR) and Gaming System - twistcreatives.com |
| 4 | carnivalgamesrental.my/product/vr-gaming | company landing/product page | Virtual Reality (VR) Gaming - Carnival Games Rental |
| 5 | jitu-unggul.com/ | company homepage | Rental Service for Simulators and VR, Esport Management/ Jitu Unggul |
| 6 | kitamen.my/2026/06/20/vr-rental-malaysia-events-2026/ | KITAMEN blog-post page | VR Rental in Malaysia for Events (2026): Immersive Experiences That .. **<- KITAMEN** |
| 7 | gigsmore.com/service/vr-slide-rental-malaysia/ | company landing/product page | VR Slide Rental / Games Hire for KL & Malaysia / Gigsmore |
| 8 | sidefx.com.my/rental-services/virtual-reality-rental/ | company landing/product page | Virtual Reality (VR) Rental - 3D ANIMATION / NEW MEDIA / TRAINING |
| 9 | gigsmore.com/service/virtual-reality-vr-gaming/ | company landing/product page | Virtual Reality (VR) Gaming Rental / Hire Gaming Equipment / Gigsmore |
| 10 | vrhub.com.my/event-hardware-solution/ | company landing/product page | Event & Hardware Solution - VR HUB Malaysia |

#### `sewa ps5 ipoh`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | facebook.com/groups/707396937861579/posts/1363430402258226/ | social/marketplace (Facebook) | PS5 BOX RENTAL / IPOH & SERI ISKANDAR - Facebook |
| 2 | carousell.com.my/p/rent-ps5-slim-disc-edition-ipoh-great-games-included-1455154293/ | marketplace (Carousell) | Rent PS5 Slim Disc Edition IPOH - Great Games Included! |
| 3 | sewaps5.my/ | company homepage | Sewa PS5 |
| 4 | facebook.com/marketplace/item/1559221869030251/ | social/marketplace (Facebook) | HAZEEM RENTAL PS5 IPOH - Video Games - Ipoh, Perak - Facebook |
| 5 | kitamen.my/services/sewa-ps5-malaysia-2025/ | KITAMEN service page | Sewa PS5 Malaysia 2025 » Malaysia Esports Company **<- KITAMEN** |
| 6 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | KITAMEN blog-post page | Sewa PS5 Malaysia 2026: Harga, Pakej & Penghantaran Percuma **<- KITAMEN** |
| 7 | carousell.com.my/video-gaming/playstation/ps5-sewa/q-6003/ | marketplace (Carousell) | Ps5 sewa For Sale / PlayStation / Carousell Malaysia |
| 8 | opusplay.live/ | company homepage | Opus.Play — Premium Esports Rentals in Malaysia |
| 9 | artcagerent.com.my/product/playstation-5/ | company landing/product page | PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Ren |
| 10 | psperlis.com/ | company homepage | psperlis.com — Sewa PS4 & PS5 di Malaysia |

#### `site:home.kitamen.my rental`

| # | URL (domain + path) | Page type | Title (truncated) |
|---|---|---|---|
| 1 | home.kitamen.my/contact | KITAMEN service page | Contact — KITAMEN **<- KITAMEN** |
| 2 | home.kitamen.my/projects/gegaria | KITAMEN service page | Gegaria Fest — KITAMEN **<- KITAMEN** |
| 3 | home.kitamen.my/projects | KITAMEN service page | Works — KITAMEN **<- KITAMEN** |
| 4 | home.kitamen.my/about | KITAMEN service page | About — KITAMEN **<- KITAMEN** |
| 5 | home.kitamen.my/wiki/orgs/axle-sports | KITAMEN service page | Axle Sports — KITAMEN **<- KITAMEN** |
| 6 | home.kitamen.my/projects/tgr | KITAMEN service page | Toyota Gazoo Racing — KITAMEN **<- KITAMEN** |
| 7 | home.kitamen.my/wiki/tournaments | KITAMEN service page | Malaysia Esports Tournaments — KITAMEN **<- KITAMEN** |
| 8 | home.kitamen.my/wiki/orgs | KITAMEN service page | Malaysia Esports Organisations & Bodies — KITAMEN **<- KITAMEN** |
| 9 | home.kitamen.my/wiki/tournaments/asian-games-2026 | KITAMEN service page | Esports at the 2026 Asian Games — KITAMEN **<- KITAMEN** |
| 10 | home.kitamen.my/wiki/tournaments/vct-pacific | KITAMEN service page | VCT Pacific — KITAMEN **<- KITAMEN** |


## 4. Where kitamen.my appears

Evidence base: the 79 core DDG-MY SERPs (39 EN, 40 BM) plus 14 follow-up and probe queries. All positions are DuckDuckGo-MY, not Google.

### 4a. Summary

| Metric (79 core queries) | EN (39) | BM (40) | Total |
|---|---|---|---|
| At least one kitamen.my URL in top 10 | 37 | 37 | 74 |
| #1 | 20 | 11 | 31 |
| Top 3 | 31 | 27 | 58 |
| Top 5 | 34 | 34 | 68 |

Not in the top 10: `vr rental malaysia`, `gaming pc rental malaysia`, `sewa gaming pc malaysia`, `sewa mesin game`, `sewa simulator lumba` (the last is not a real query; its top 10 is horse-racing tracks, Poki games and baby-bedding). Positions 6 to 8: `ps5 rental shah alam` #6, `sewa ps5 shah alam` #6, `gaming event rental malaysia` #6, `sewa nintendo switch` #6, `vr headset rental malaysia` #8, `sewa xbox` #8. Notable #1s: `ps5 rental malaysia`, `ps5 rental kuala lumpur`, `rent ps5 malaysia`, `ps5 rental price malaysia`, `ps5 rental penang`, `ps5 rental johor bahru`, `sewa ps5 johor bahru`, `sewa ps5 penang`, `sewa ps5 majlis`, `sewa ps5 bulanan`, `sewa ps5 kuala lumpur`, `sewa racing simulator malaysia`, `racing simulator rental kl`, `racing simulator rental penang`, `playstation rental malaysia`, `game console rental malaysia`, `video game rental malaysia`, `ps4 rental malaysia`, `sewa ps4 kl`.

### 4b. Which KITAMEN URLs surfaced (number of the 79 SERPs each appeared in)

| Count | URL | Type |
|---|---|---|
| 53 | kitamen.my/services/rental/ | hub page (WPBakery page) |
| 19 | kitamen.my/2026/06/18/ps5-rental-kuala-lumpur-klang-valley-2026/ | post |
| 18 | kitamen.my/2026/06/18/sewa-ps5-malaysia-2026-harga-pakej-penghantaran/ | post (BM) |
| 8 | kitamen.my/2026/06/18/ps5-rental-birthday-parties-private-events-malaysia-2026/ | post |
| 7 | kitamen.my/services/ps4-rental/ | service page |
| 5 | kitamen.my/2026/06/18/sewa-ps5-kuala-lumpur-lembah-klang-2026/ | post (BM) |
| 4 | kitamen.my/2026/06/20/nintendo-switch-party-console-rental-malaysia-2026/ | post |
| 4 | kitamen.my/services/sewa-ps5-malaysia-2025/ | service page (BM, "2025") |
| 3 each | .../2026/06/20/ps5-rental-johor-bahru-2026/ ; .../2026/06/20/sewa-ps5-pulau-pinang-johor-bahru-2026/ ; .../2026/06/18/sewa-ps5-majlis-hari-jadi-acara-2026/ ; /services/carsimulator-rental/ ; .../2026/06/18/racing-simulator-rental-kuala-lumpur-klang-valley-2026/ | mixed |
| 2 | .../2026/06/20/ps5-rental-penang-2026/ | post |
| 1 each | how-to-rent-ps5-malaysia-2026 ; ps5-rental-price-malaysia-2026-cost-breakdown ; rent-or-buy-ps5-malaysia-2026 ; racing-simulator-rental-malaysia-2026 ; monthly-long-term-ps5-rental-malaysia-2026 | posts |
| 2 | kitamenshahalam.com/services/rentals | different domain, legacy "Kitamen Shah Alam" outlet site (PS4-era rental copy) |

KITAMEN usually holds two slots in the same SERP (hub + post). That is good coverage, but it also means pages overlap: the same two or three URLs rotate across 40+ different queries instead of each query having its own best-match page (e.g. `sewa ps5 shah alam` shows the KL post and the generic Malaysia BM post; `ps5 rental shah alam` the KL post and the hub).

### 4c. Index checks

| Check | Result |
|---|---|
| `site:kitamen.my ps5 rental` (DDG-MY, first 10; paging blocked) | /services/rental/, KL post, home.kitamen.my/, home.kitamen.my/contact, birthday post, sewa-ps5-malaysia-2026-harga, monthly-long-term, how-to-rent, sewa-ps5-kuala-lumpur-lembah-klang, ps5-rental-packages-in-malaysia-2025 post |
| `site:kitamen.my sewa ps5` | /services/sewa-ps5-malaysia-2025/, sewa-ps5-malaysia-2026-harga, home.kitamen.my/, home.kitamen.my/contact, /services/rental/, birthday post, sewa-ps5-kuala-lumpur-lembah-klang, sewa-ps5-majlis-hari-jadi-acara, KL post, how-to-rent |
| `site:home.kitamen.my rental` | /contact, /projects/gegaria, /projects, /about, /wiki/orgs/axle-sports, /projects/tgr, /wiki/tournaments, /wiki/orgs, /wiki/tournaments/asian-games-2026, /wiki/tournaments/vct-pacific. No rental page, because none exists. |
| Brand probe `kitamen vr rental malaysia events 2026` | VR post #1, hub #2, kitamenshahalam.com/services/rentals #4, home.kitamen.my/ #7, facebook.com/kitamen/ #10 |
| Brand probe `kitamen gaming pc lan rig rental tournaments malaysia` | gaming-pc-lan-rig-rental-tournaments-malaysia-2026 post #1, kitamen.my/services/ #2 |
| Brand probe `kitamen racing simulator rental penang johor bahru` | racing-simulator-rental-penang-johor-bahru-2026 post #1, /services/carsimulator-rental/ #2 |
| Brand probe `kitamen corporate sim racing tournament malaysia` | corporate-sim-racing-tournament-malaysia-2026 #1, racing-simulator-rental-corporate-events-malaysia-2026 #2 |
| Coverage | Of 33 rental/sim/VR/PC-related URLs in the Yoast sitemaps, 27 were seen in at least one DDG result. Never seen (may still be indexed): `/2025/07/30/playpod-ps5-rental-malaysia-2025/`, `/2025/08/05/ps5-rental-for-corporate-events-in-malaysia-elevate-engagement-in-2025/`, `/2025/08/05/ps5-rental-services-in-malaysia-2025-comparing-providers-why-kitamen-sets-the-standard/`, `/2025/08/05/why-cheap-ps5-rentals-may-cost-you-more-in-malaysia-2025-guide/`, `/2026/06/18/racing-simulator-rental-price-malaysia-2026/`, and an off-topic tournament-hosting post. |
| Technical | The audited pages return 200 with `meta robots: index, follow, max-image-preview:large` (hub, KL post, /services/sewa-ps5-malaysia-2025/). robots.txt is `Allow: /`. Yoast sitemap_index.xml lists post-sitemap (lastmod 2026-10-09), page-sitemap, category, tag. |
| Other KITAMEN-family properties that surface | `kitamenshahalam.com/services/rentals` (ranks #9 `sim racing rental event`, #6 `ps4 rental malaysia`), `kitamen.framer.website`, `kitamen.github.io`, `facebook.com/kitamen/`. |

Google index status: not verified. I could not query Google and I did not use Search Console (no access in this session).

Note on my own access: partway through, kitamen.my began answering my curl with an Imunify360 "One moment, please..." interstitial, so later fetches of KITAMEN pages used the repo's documented read-only REST worker (`wordpress.hazman-3ba.workers.dev/wp-json/wp/v2/...`). All KITAMEN page facts above (titles, schema, prices) were captured before the block or via that GET-only route. No writes were made.

## 5. Patterns of the pages that rank (non-KITAMEN)

Across 790 top-10 slots in the 79 core SERPs: company service/product pages 36%, company homepages 20%, Carousell 11%, Facebook 7%, Instagram 3%, rental marketplaces/directories/retail listings about 3%, Mudah/Shopee 1%, KITAMEN 17%. Third-party editorial/blog posts are essentially absent (one: iklinicgadget.com "Ansuran PS5 Di Johor Bahru" at #9 for `ps5 rental johor`, which is an instalment-buying article, not rental). The SERP is a "find a supplier" SERP, not an informational one.

| Pattern | Evidence (query, URL) |
|---|---|
| Dedicated per-product pages, short descriptive slugs | artcagerent.com.my/product/playstation-5/ and /product/nintendo-switch/ (`ps5 rental malaysia`, `nintendo switch rental malaysia`); carnivalgamesrental.my/product/console-game-station and /product/vr-gaming; gigsmore.com/service/ps4-xbox-wii-gaming/ and /service/car-racing-simulator/; tenthouz.com/vr-gaming-rental/; jitu-unggul.com/virtual-reality/. One page per rental category, each owning its own query family. |
| Homepage-as-landing for consumer delivery operators | sewaps5.my/ (single page, ~1,084 words, 55 of 79 SERPs); cilttech.com/ms and cilttech.com/ (32 of 79); psperlis.com/ (25 of 79, only ~213 words, no schema, WhatsApp link). Thin pages can still rank. |
| Racing sim specialist uses a keyword slug plus location/FAQ sub-pages | bluesteelracing.my/racing-simulator-rental-malaysia/, /activations/sim-racing-events-nationwide-malaysia/ (#2 `racing simulator rental malaysia`, #2 `racing simulator rental penang`), /activations/racing-simulator-rental-faq/ (`racing simulator rental kl` #7). Homepage ~1,750 words with LocalBusiness + Service + OfferCatalog + FAQPage JSON-LD. |
| Bilingual structure | cilttech.com/ms, /ms/sewaan, /ms/sewaan/sewaan-ps5, /rentals/ps5-rental all rank across `sewa ps5 johor bahru`, `sewa ps5 subang`, `sewa ps5 kajang` etc. BM copy on a `/ms/` path rather than a separate domain. |
| Title formulas | (a) `Verb + product list | geo`: "Rent PS5, Wii, Nintendo Console Game | KL, Selangor & Malaysia" (gigsmore). (b) `PRODUCT LIST RENTAL FOR EVENT USE - Brand`: "PS5 / Nintendo Switch / WII CONSOLE RENTAL FOR EVENT USE - Artcage Rent Sdn Bhd". (c) `Service Rental Malaysia | Brand`: "VR Gaming Rental Malaysia | TentHouz", "F1 Show Car & Racing Simulator Rental Malaysia | Blue Steel Racing". (d) price-in-title: "Sewa PS5 | PS5 Rental from RM70/day + Delivery from RM10" (sewaps5.my, shown on `ps5 rental per day`, `ps5 rental delivery kl`, `ps5 hire malaysia`). KITAMEN's own: "PS5 Rental in Kuala Lumpur & Klang Valley (2026): Delivery, Same-Day Setup & Packages » Malaysia Esports Company". |
| Prices visible on page | sewaps5.my: Basic RM70/day, 3 days RM180, 7 days RM400, delivery+pickup from RM10 each way (also in meta description). carnivalgamesrental.my: "from RM1,000 / device" in meta description. artcagerent.com.my/product/playstation-5/: lines of RM1,000.00 and RM800.00 per unit, RM200.00 per head (game marshals), outstation "RM1,800.00 per round" and "RM2,500.00 per round". gigsmore.com: RM1000/Device, RM2000/VR, RM3100/Booth. opusplay.live: RM 1,450/DAY. Prices NOT shown: tenthouz.com (has a "Pricing" H2, no RM figure in HTML), jitu-unggul.com, z-gtech.com, kitamen.my/services/rental/. |
| Locations named on page | sewaps5.my lists 11 areas (Kuala Lumpur, Petaling Jaya, Subang Jaya, Shah Alam, Klang, Puchong, Cheras, Kepong, Setapak, Damansara, Ampang) with LocalBusiness + GeoCoordinates. tenthouz.com H1 names KL, Selangor, Penang, Johor. bluesteelracing.my names Johor Bahru, Penang, Nationwide in a title. |
| Reviews / ratings | sewaps5.my and cilttech.com/ms show on-page customer reviews ("What Players Say", "Ulasan daripada penyewa"). No fetched competitor page exposed Review or AggregateRating types in JSON-LD (checked sewaps5.my, cilttech.com, carnivalgamesrental.my, artcagerent.com.my, tenthouz.com, bluesteelracing.my, gigsmore.com). No rating stars should be expected as a differentiator in blue links. |
| WhatsApp CTA | Present in the HTML of sewaps5.my, cilttech.com, gigsmore.com, artcagerent.com.my, carnivalgamesrental.my, tenthouz.com, bluesteelracing.my, gamehubpg.com, z-gtech.com, psperlis.com and all KITAMEN rental pages. Table stakes, not a differentiator. Not detected on opusplay.live or jitu-unggul.com (instant-quote form / contact page instead). |
| Structured data | sewaps5.my: LocalBusiness + OfferCatalog + Offer + OpeningHoursSpecification + GeoCoordinates. cilttech.com/ms: LocalBusiness + Product + Offer + FAQPage + Article. carnivalgamesrental.my: Product + Offer + FAQPage + Organization. artcagerent.com.my: Product + Offer + UnitPriceSpecification. tenthouz.com: LocalBusiness + Service + FAQPage. KITAMEN rental posts: Article + Organization + Person + WebPage with Question/Answer nodes; FAQPage type detected on the two `/services/...-2025/` pages. (Detection was by regex on `@type` strings; array-typed nodes may be missed.) None of KITAMEN's rental pages carry LocalBusiness, Service, Offer or Product markup. |
| Page length | gigsmore 581, tenthouz 855, carnival 908, sewaps5 1,084, artcage 1,118, cilttech 1,151, bluesteel 1,750 words; KITAMEN posts 667 to 1,176; KITAMEN /services pages 279 (BM) to 856 (sim). |
| Messaging | "door-to-door delivery and full setup", "400+ games with PS Plus Extra", "delivery and pickup from RM10", "free delivery", "TV with TV stand, dismantle and collection included". Delivery + setup are the selling point in every consumer and event listing. |
| Marketplace/social share by language | EN SERPs 20% marketplace/social slots, BM SERPs 28%. Local operators (Instagram: rbgaminghub, sixtyeightesports, ps4penang, playbox.blew, ferjulgames, nielsgamingstations, anugerahrentalps5, gamingrental.my; Facebook groups/Marketplace items) own suburb queries. |
| Directories / aggregators | cybo.com and poidata.io for `video game rental malaysia`; rentsmartasia.com (rental marketplace) in 11 SERPs; sewa.games/direktori (Indonesian-flavoured directory) for `sewa konsol game` #2; klnow.com.my for `nintendo switch rental malaysia` #9. |
| Indonesian-locale pages leaking into MY results | playboximy.id (`sewa playstation` #6), wolurentalps.com (`sewa playstation` #10), noname.my.id (`sewa xbox` #7), switchy.id Instagram (`sewa nintendo switch` #5), seneng.web.id/rental-ps/subang (`ps5 rental subang` #10). Weak, beatable results. |

## 6. Gaps and opportunities (evidence-based, ranked by my recommendation)

Recommendation up front: do not build more PS5 city/blog pages until Search Console confirms where Google actually ranks the existing ~25. The DuckDuckGo-MY data says PS5 coverage is largely won; the clearest wins are the non-PS5 categories and the consolidation/hygiene items below.

1. Verify on Google first (cheap, decisive). Export Search Console Performance for kitamen.my (Country = Malaysia, last 3 months, Queries x Pages) and compare to section 4. Eyeball these 10 on google.com.my from a Malaysian connection, because they decide whether a local pack or PAA is present: `sewa ps5 near me`, `sewa ps5 kl`, `sewa ps5 murah`, `ps5 rental kl`, `ps5 rental penang`, `sewa nintendo switch kl`, `vr rental malaysia`, `racing simulator rental malaysia`, `gaming pc rental malaysia`, `sewa ps5 shah alam`. Also run URL Inspection on the five rental URLs never seen in any result (section 4c).
2. VR: dedicated service page missing. `vr rental malaysia` top 10 = jitu-unggul.com/virtual-reality/, tenthouz.com/vr-gaming-rental/, carnivalgamesrental.my/product/vr-gaming, shop.vrplus.com.my/home-vr-rental/, gigsmore.com (2 pages), sidefx.com.my, vrlab.my, twistcreatives.com. KITAMEN is absent (VR post is dated-blog-URL and appears only at #6 for `vr rental for event malaysia`, #1 for the brand probe). Two intents are mixed in this SERP: event hire (tenthouz, carnival, gigsmore) and home/consumer rental (shop.vrplus.com.my "HOME VR RENTAL", Facebook "Sewa Vr Console Malaysia", Carousell). BM `sewa vr` / `sewa vr malaysia` are 5 to 6 of 10 marketplace/social (KITAMEN hub #2 / #4).
3. Gaming PC / LAN rig: pure intent gap. `gaming pc rental malaysia` and `sewa gaming pc malaysia` return only generic office-IT PC rental firms (irent.com.my/pc-rental/, easyrent.com.my, ezrental.com.my, pcrent.my, pcrental.com.my, maxrental.my, apr-es.com, rental.smarter.com.my) plus a Mudah gaming-PC for-sale search. KITAMEN has the content (gaming-pc-lan-rig-rental-tournaments-malaysia-2026) but it is not in the top 10 and no competitor targets gaming/esports. A "gaming PC and LAN rig rental" service page would face weak, off-intent competition.
4. Nintendo Switch and Xbox: competition is thin and mostly marketplace. `sewa xbox`: 5 of 10 Carousell/Facebook/Mudah (Xbox Series S RM35/day KL listings); the only companies are gigsmore.com and jitu-unggul.com; KITAMEN hub at #8; no KITAMEN Xbox page exists in the sitemap. `sewa nintendo switch` / `sewa nintendo switch kl`: Artcage's /product/nintendo-switch/ is #1 in both, Carousell RM33 to RM50/day listings below it, KITAMEN #5 to #6 via the English "party console" post. No BM-language Switch/Xbox/VR page exists on KITAMEN.
5. Consolidate rather than multiply PS5 pages. The same 3 to 4 URLs rotate across 70+ queries. Stale/duplicated items observed: `/services/sewa-ps5-malaysia-2025/` and `/services/playpod-ps5-rental-malaysia-2025/` (title still "2025" on 9 Oct 2026; the second is #1 for `playpod rental malaysia` with that 2025 title); a post twin `/2025/07/30/playpod-ps5-rental-malaysia-2025/` that was never seen in results; `kitamenshahalam.com/services/rentals` (PS4-era copy) ranking in non-brand SERPs (#6 `ps4 rental malaysia`, #9 `sim racing rental event`).
6. Put a price on the hub. `kitamen.my/services/rental/` is in 53 of 79 SERPs but its meta description is generic and the page shows no price. The #1 BM competitor (sewaps5.my) leads with "from RM70/day + delivery from RM10"; event competitors lead with "from RM1,000 / device". The published KITAMEN bands (RM150 to RM250 standard, RM800 PlayPod, RM1,500 PlayPod + TV) are not reconciled on any single page.
7. Add the schema that competitors use and KITAMEN lacks: LocalBusiness (with areaServed / GeoCoordinates), Service or Product + Offer. Every competitor page that I fetched and that outranked KITAMEN on a category query carries at least one of these (sewaps5.my, cilttech.com, carnival, artcage, tenthouz, bluesteel).
8. Local/near-me: Google suggests `sewa ps5 near me` (#1 in both hl=ms and hl=en) and, in hl=ms only, `sewa ps5 terdekat` (#3) for the prefix `sewa ps5`, and `ps5 rental near me` is #1 for `ps5 rental`. These are map-driven. DDG cannot show a local pack, so whether KITAMEN has a Google Business Profile for KL/Selangor, Penang and JB, with the rental service listed, is unverified. DDG-MY `sewa ps5 near me` / `sewa ps5 terdekat` results: sewaps5.my #1, KITAMEN hub #2 (`terdekat`), cilttech.com, Artcage, Carousell, Facebook groups.
9. Suburb coverage (weak competition, Google-suggested): `sewa ps5 shah alam` is autocomplete #4 for `sewa ps5` (hl=ms; #2 in hl=en) and its DDG SERP is 6 of 10 marketplace/social, KITAMEN #6 to #7. Same pattern for `sewa ps5 putrajaya` (6 of 10), `sewa ps5 cyberjaya` (5 of 10), `sewa ps5 kajang` (Instagram #1), `sewa ps4 kl` (6 of 10). Because those SERPs are dominated by individual sellers, a single well-built Klang Valley page with real suburb sections (or, at most, a few suburb pages with unique content) should be enough; the existing KL pages already reach #2 to #4 for `ps5 rental petaling jaya`, `ps5 rental subang`, `sewa ps5 klang`. Avoid thin one-line-per-suburb duplication.
10. JB and Penang: already #1 for `ps5 rental penang`, `ps5 rental johor bahru`, `ps5 rental johor`, `sewa ps5 penang`, `sewa ps5 johor bahru` on DDG-MY. Remaining competition is Carousell, Facebook, Instagram and small shops (kchapgaming.com, gamehubpg.com gaming rooms, shop.archwizard.tech, OMZ Rental on Carousell). `racing simulator rental penang` has KITAMEN #1 and #3 against bluesteelracing.my.
11. BM vs EN: BM SERPs are weaker (28% marketplace/social vs 20%, more thin sites such as psperlis.com at 213 words). KITAMEN BM pages exist only for PS5 (4 posts + the 2025 service page). `sewa racing simulator malaysia` is won (#1) by an English-language service page. BM autocomplete is Indonesia-contaminated: use Malay-only cues (harian, sehari, bawa pulang, majlis, kenduri, murah, RM, Malaysian place names) and the Malaysian word order `sewa ps5 <place>`; avoid the Indonesian pattern `rental ps5 di <place>`.
12. Wrong-intent queries to avoid or handle separately: `rent ps5 games` (GameFly US #1, Shopee and Meesh Games game-disc rental), `sewa game ps5` and `sewa ps5 per jam` (hourly gaming lounges such as akaargamecenter.com), `video game rental malaysia` (Cybo/poidata directories), `sewa simulator lumba` (not a real query).
13. Internal linking: the kitamen.my root is a splash page whose static HTML links only to home.kitamen.my and kitamen.my/blog; home.kitamen.my (/, /about, /contact) links to kitamen.my/blog and nothing rental. `home.kitamen.my/rental`, `/services`, `/services/rental` return 404. The brand site's main surface passes no link equity to the rental hub; this is based on static HTML only, so JavaScript-rendered nav was not inspected.

## 7. What I could not do (explicit)

- No Google SERP data: CAPTCHA/JS wall. Bing HTML was unusable. DuckDuckGo throttled after ~85 queries.
- No local pack, PAA, video or shopping observation for any query.
- No search-volume or CPC data (no keyword-tool access in this session; Ahrefs / Similarweb / Supermetrics connectors were present but unauthenticated and I did not authenticate them).
- `site:` paging beyond the first 10 results failed (bot challenge), so indexed-page counts are lower bounds.
- Competitor price/word-count/schema figures come from a single fetch of each page on 9 Oct 2026.

## Appendix: raw data (scratchpad)

`/private/tmp/claude-501/-Users-hazman-kitamenweb/5a61c6fa-a339-4746-babc-4507fdab05bb/scratchpad/ac/`
- `all.json`, `alpha.json`, `extra.json`: Google autocomplete outputs (seed lists, A-Z expansions, extras).
- `ddg_en.json`, `ddg_bm.json`, `more.json`: DuckDuckGo-MY top-10 results (title, URL, snippet) for 79 + 10 queries.
- `../summary.json`: per-query KITAMEN position and competition counts. `../kitamen_rental_inventory.txt`: title and description of KITAMEN's rental URLs.
