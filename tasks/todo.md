# Step 2 — results / recap posts + refreshes (opened 2026-10-09)

Research (verified, with source URLs + CONFIRMED/SINGLE-SOURCE labels): `docs/wp-audit/results-oct2026/`
Pipeline to reuse: `docs/wp-audit/oating/` (`build_*.py` -> `articles_*.json` -> `create` -> `verify` -> `publish`), spec `POST-STRUCTURE.md`.
Every post: EN + BM pair, FAQ parity, JSON-LD, `bm_lint.py`, no emoji, metadesc 140-160, then `enhance_post.py` AFTER publish
(new posts are NOT auto-enhanced — see memory km-enhancer-injector-bug). Draft first, user reviews, then publish.

## Sprint A — Asian Games (finished 1 Oct; freshest, strongest Malaysian angle)
### A0. Corrections to the 27 Jun cluster (published posts that are now WRONG) — do FIRST
- [x] (done 2026-10-09, live) #93615/#93616 roster spokes: list the QUALIFIER squad + SaintDeLucaz; only Sizkaa actually went. Rewrite to actual squad
      (Sizkaa, Sekys, Stormie, CikuGais, YumS, Unii; head coach OzoraVeki / Poon Kok Sing) + keep qualifier roster as history.
- [x] (done, live; applied to the 6 pre-event posts #93613/14/17/18/19/20; squad pair rewritten) All 8 (#93613-93620): "12 teams" -> 11 played (Iran withdrew); programme started 22 Sep not 23 Sep;
      "edged Vietnam on game difference" -> Vietnam won the head-to-head (MY 5th on points 10 v 9); MY beat Indonesia 2-1 at qualifier.
- [x] (done) #93619/#93620 odds/medal-run spokes: add dated result banner (bronze), keep prediction text as "pre-event".
- [x] (done) #93617/#93618 schedule/how-to-watch: past tense banner -> link to recap.
### A1. New posts
- [x] PUBLISHED 2026-10-09 #95168 (EN) / #95169 (BM), verified (200, 32 internal links OK, permalinks match schema). "Malaysia wins MLBB bronze at the Asian Games 2026" — EN + BM. Match table, squad change, SF vs Myanmar, what it means. (cat 2 News)
- [x] PUBLISHED 2026-10-09 #95170 (EN) / #95171 (BM), verified. "Malaysia's best-ever Asian Games esports haul: 1 gold, 2 silver, 2 bronze" — EN + BM. Medal table by event (cat 12 Esports)

## Sprint B — MSC Paris + EWC 2026 results
- [x] PUBLISHED #95228 (EN) / #95229 (BM). "MSC 2026 results: Team Spirit win; SRG and Vamos out" — EN + BM (roadmap #5). (cat 2 News)
- [x] PUBLISHED #95230 (EN) / #95231 (BM). "Esports World Cup 2026 results: every champion + Malaysia's podium" — EN + BM. 25-title table. (cat 12 Esports)
- [x] APPLIED 2026-10-09 (6 posts patched, verified). Also found: BM guide #91662 wrongly says MSC is in EWC 'di Riyadh' (5x) -> Paris. Refresh in place: #91576 (how to watch MSC) + #91577 (EWC guide) -> past-tense banner + link to results;
      #93694 SRG dynasty + #91570 (MPL S17 5-peat) -> add MSC outcome line.

### Extra corrections found while patching (not in the research handoff)
- Pillar #93613/14 said "for the first time, esports is a full medal sport" — FALSE (Hangzhou 2022 had esports medals; Malaysia won 1 silver + 1 bronze there). Fixed.
- Odds post #93619/20 described a "bronze-medal match" as the dream outcome — the event had none (both beaten semi-finalists take bronze). Fixed.
- The 8 posts shipped with JSON-LD author "Kitamen Holdings Sdn. Bhd." (the spec regression) -> now "KITAMEN" on the 6 patched posts; squad pair rebuilt clean.
- Tooling: `docs/wp-audit/results-oct2026/` = lib.py, build_ag.py, patch_preevent.py, pipeline_ag.py, research-*.md. Pre-edit backups in `backups/` (not for commit).

## Guardrails baked in (from the research "DO NOT REPEAT" lists)
- MSC prize pool = "US$3 million" (sources split 3.0M / 3.025M). Spirit = "first team from outside SEA to win an MLBB major" —
  NOT "fourth region" (Thailand won 2017). Spirit led 3-1 and survived a comeback — NOT "came back from 3-1". Don't quote G7 length.
- Do NOT write NST's "third overall" for esports medals. By our count from published results: 4th gold-first, tied 5 total medals.
- Do NOT write "edged Vietnam on head-to-head". Roles for the Games squad are Liquipedia-only -> say "listed as".
- Xorn drop = NST single-source + his own account; attribute, no MESF quote exists. Sekys quote = Bernama, attributed.
- EWC viewership: organizer (850M viewers / 440M hrs) vs Esports Charts (237M hrs) are different scopes — attribute each, never blend.
- Dota 2 winner = PARIVISION (not Wikipedia's "Team Vision"). Closing-ceremony venue + CEO name unverified -> omit.
- Geekay in HoK = Malaysian (EWC release); Geekay in MSC (13-16th) = different, non-Malaysian roster. Don't conflate.
- Vamos Paris lineup is single-source/conflicting -> don't print a five-man list. Sub-podium prizes are from prize ladders, not payout reports.
- Author display name = "KITAMEN" (not the Sdn Bhd) — POST-STRUCTURE.md still says otherwise; build scripts must override.

## Review (fill at end)
- Sprint A shipped 2026-10-09; Sprint B drafts built same day. Rewriting the pre-event posts uncovered 3 claims that were false even when written (first-time medal sport, bronze-medal match, Riyadh for EWC 2026) — the pre-event research handoff did not flag them; reading the posts end-to-end did.

- Sprint B shipped same day: 4 new posts + 6 refreshed; stored-state gates, public 200s, 59 internal links, jsdom runtime and BM lint all pass. Not committed yet.

---
# Rentals SEO (opened 2026-10-09) — goal: top 10 Google MY for PS5 / console / game rental queries
KIV (parked by user 2026-10-09): BM mirrors #41-44. Nothing on the live site has been changed for rentals yet.
- [x] Technical/on-page audit done: `docs/wp-audit/rentals-oct2026/research-rental-audit.md` (27 rental URLs: all indexable, in sitemap, self-canonical).
- [x] SERP/keyword map + competitor teardown DONE (reports were in the session scratchpad)
      (`research-rental-serp.md`, `research-rental-competitors.md`); copy into `docs/wp-audit/rentals-oct2026/` if present, else re-run.
- [ ] DECISIONS NEEDED FROM USER before any rewrite (do not guess): (1) real PS5 price list — own service page says RM800/day (RM1500 with TV) but 7 posts
      say "RM150-250/day" (a competitor range); (2) which products/cities KITAMEN truly rents + delivers (Penang/JB? VR? Switch? PC?);
      (3) Google Business Profile exists? address / hours / phone for LocalBusiness schema; (4) who owns WhatsApp 60164446716 and why wa.me/60122847011 shows "DOJO Shah Alam".
- Audit P0s: price contradiction; head-term cannibalisation (ps5 rental malaysia split over 88057/88492/88498/91206 + /services/ page; sewa ps5 over 91532/88082);
  zero LocalBusiness/Service/Offer schema; no photos/reviews/address. P1: orphaned stale /services/ landing pages, wrong 301 behind Services hub,
  near-duplicates (88492/95/501), titles >60 chars ending in tagline, CTA buried, unverifiable claims (88495/88498/88501/88057).
- Recommended winners: 88057 = EN head term; 88492 = compare; 91532 = BM head; 91283 = racing sim head; merge Penang+JB; 301 the rest.

## Rentals — progress (2026-10-10)
Decisions received 2026-10-09: WhatsApp = DOJO Shah Alam number (60122847011); price "from RM800" for PS5; coverage "across Malaysia, through our network"; GBP link given = HQ listing.
- [x] Phase 1 (one truth): RM150-250 removed from 7 posts, unsourced claims removed, deposit claims -> "in your quote", prefilled WhatsApp, Yoast titles <=60, schema author/dateModified. 24 posts, backups in rentals-oct2026/backups.
- [x] Phase 2 (head pages, rewritten in place): #88057 EN head, #91206 price page, #91532 BM head + Service/Offer schema; 6 legacy /services/ pages fixed.
- [x] SECURITY: hidden pharma-link injection removed from /services/carsimulator-rental/ (#87457) and /services/ps4-rental/ (#37608). Recommend malware scan + admin/plugin audit.
- [ ] Phase 3 LocalBusiness schema: needs DOJO Shah Alam address + hours + its own Maps link.
- [ ] Phase 4: area pages (real areas only), dedicated VR page, Xbox/Switch, BM Switch/Xbox/VR; merge Penang+JB (needs 301 -> install Redirection plugin).
- [ ] Manual (user): meta descriptions for /services pages (Yoast not REST-writable on pages); Yoast site name tagline; GSC export + re-index requests; photos + named clients; GBP posts/products/reviews on DOJO listing.
- [ ] Question: is "free delivery" true? (still stated in #91533/#91534 body + metas, and BM #91532's old title) — left untouched pending answer.
