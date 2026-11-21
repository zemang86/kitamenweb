# Ledger: How to Pitch an Esports Sponsorship Proposal to a Malaysian Brand (2026)

Published 2026-11-21 on Hazman's go, the same day the drafts were created; the review points below went out unchanged:
- #95473 (EN): https://kitamen.my/2026/11/21/esports-sponsorship-proposal-malaysia-2026/, keyword "esports sponsorship proposal"
- #95474 (BM): https://kitamen.my/2026/11/21/cadangan-penajaan-esukan-malaysia-2026/, keyword "cadangan penajaan esukan"

Live check 2026-11-21: both 200, index/follow, own canonical, one followed niles.biz link each, both in post-sitemap.xml; `verify_niles.py` passes on the published state.

Both are in category 545 (Brands & Sponsors). Banners are media 95477 (EN) and 95478 (BM). JSON-LD dates and permalinks are baked for 2026-11-21.

**Why this post:** Hazman asked for a KITAMEN piece that links to Niles (niles.biz, the AI sales coach KITAMEN's founder builds). Niles needs inbound links: Google gives niles.biz almost no crawl demand. KITAMEN's sponsorship posts are all written for the buyer (why brands should sponsor, how to buy esports safely). Nothing covered the seller: the team, organiser or creator pitching a brand. That gap is a sales job, which is where Niles fits. No post owned the topic or either keyword (checked against all 510 posts, publish and draft).

**How Niles appears:**
- One disclosure at the top and in the last FAQ: "KITAMEN's founder builds Niles, an AI sales coach."
- One followed link per article, to https://niles.biz/blog/just-send-me-a-proposal. It sits on step 4, the step that guide covers.
- Serenitilabs is not named, following the Dragonfly precedent.
- The Pharaoh's Pitch and Ivan Yong are not mentioned. Niles' editorial rules require verbatim, checked book quotes and nothing about the author beyond the landing page. Steering clear of both keeps those checks out of scope.
- The build and verify scripts enforce all of this.
- Next KITAMEN piece naming Niles: not before March 2027.

## Sources

Every link returned 200 when checked 2026-11-21.

**Esports Charts** (text, not linked; its site returns 403 to scripts). Figures reused from `livestream/ledger.md`, read 2026-11-20:
- MPL MY S18 peak: 774,127 on 1 Nov 2026.
- Community co-streams carried 43.2% of S18 watch time.
- Its methodology PDF warns against treating views as viewers.

**KITAMEN's own census** (esportscentral.my data, pulled 15 Jul 2026), via live posts:
- #94058 *What Malaysian Esports Actually Pays*: median open-tournament prize RM1,950, 90% under RM9,000.
- #89651 *Esports Tournaments in Malaysia 2026*: 306 of 372 events (82%) start Friday to Sunday.

**KITAMEN's own record:**
- #91337 PTPTN case study: the 2024 Bulan Menabung SSPN Mobile Legends challenge, with a RM50 deposit to enter.
- #91310 track record: PTPTN, and the Toyota Gazoo Racing sim booth at Super GT Sepang.
- "Since 2018" follows the livestream post's wording.

**KITAMEN's buyer-side posts:**
- #88976 *Sponsor Playbook*: warns of flashy decks, exaggerated numbers and missing post-event reports; tells brands to ask for a KPI report and put data delivery in the contract.
- #88985 *Pakej Penaja* (BM equivalent): doubtful viewership figures, missing KPI reports, a KPI clause in the agreement.

**Niles' published guides** (the sales advice in the steps is adapted from these, no quotes):
- just-send-me-a-proposal: three questions, one-page summary, book the walk-through first.
- selling-to-malaysian-and-singapore-buyers: buying group, champion, giving face, holiday and budget calendar.
- your-price-is-too-high: hold the price, change the scope.

## For Hazman's review

- **No source behind this claim:** "At that size the buyer is rarely a sponsorship department... more often a brand or marketing manager with a campaign budget." This is KITAMEN's view, offered as experience. Cut it if you don't agree.
- **The step examples are advice, not reported cases:** a Raya plan locked two weeks early; one qualifier instead of three; an online stage instead of a mall final.
- **The two Esports Charts figures are a day old.** They were read 2026-11-20 for the livestream piece and not re-read.

## To publish

1. If it goes live on a day other than 2026-11-21:
   - run `python3 redate_niles.py 2026-11-21 <day>`;
   - rebuild with `PUBLISH_DATE=<day> python3 build_niles.py`.
2. Run `python3 publish_niles.py`. It asserts that each live permalink matches its JSON-LD.
3. Run `python3 verify_niles.py`.
4. Then, in Niles, note the link in its project memory and check later that Google lists it as a referring page.

Sentence changes to the drafts go through `patch_niles.py` (en|bm "old" "new"), with the same change made in `build_niles.py`.
