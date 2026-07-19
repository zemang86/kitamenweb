# oating.com — content defects found while sourcing the KITAMEN cluster

Found 2026-07-19 while verifying OATING facts for the kitamen.my articles. These are defects
on **oating.com itself**, not in the KITAMEN content. Raised because several are publicly
live and name third parties.

Root cause is one thing: the seeded CMS defaults in `lib/cms/content/*` were written as
placeholder copy, then seeded to the production DB and served as real content. The OATING
repo's own `CLAUDE.md` still says *"Status: pre-launch. Deployed, no real customer data yet."*

## Priority 1 — names real third parties as stockists

`/where-to-buy` publishes a specific retail and cafe list:

- **Supermarkets:** Jaya Grocer (12 outlets), Village Grocer (8), Ben's Independent Grocer (5),
  Cold Storage, Mercato (3), Hock Choon
- **Cafes:** Common Man Coffee, VCR, Feeka Coffee Bar, Mukha Cafe, Hayaku
- **Online:** Shopee Mall official store, Lazada official store, TikTok Shop `@oating.my`

No independent trace of OATING at any of them. Publishing a named business as a stockist when
it is not one is a false statement about that business, and the outlet counts make it specific
enough to be checkable by anyone.

**`Bluebottle KL (Pavilion, TRX)` is verifiably impossible** — Blue Bottle Coffee operates no
Malaysian outlet (checked 2026-07-19; the only TRX presence was a Nespresso roadshow). That
entry cannot be a stale fact; it was invented.

## Priority 2 — a dev placeholder shipped to production

`/where-to-buy` ends with *"Coming soon: an actual map."* — an internal note about unbuilt
functionality, rendered to visitors as body copy.

## Priority 3 — the founding story is unverifiable and self-contradicting

`/about` publishes a specific origin narrative: late 2023 in Bangsar, a split flat white, two
friends, a first run from a mill outside Malmo, 200 cartons brought home, first cafe in 2025,
42+ cafe partners by 2026.

It contradicts its own stats block on the same page: **"3 years from idea to first carton"**
against a timeline showing the idea in 2023 and first production in 2024. Both cannot be true.

## Priority 4 — product data that appears nowhere on the live pages

`lib/cms/content/product-detail.ts` carries a full nutrition panel (44 kcal, 0.8g protein,
120mg calcium, 15% NRV...), prices of RM9.90 / RM11.90, an allergen statement, and a
`50% less sugar than peers` claim on the Chocolate SKU. Comparative nutrition claims are
regulated marketing statements and this one is unsourced.

Product gallery images are Unsplash stock photography (`images.unsplash.com` URLs in the
`gallery` arrays), as are the range-card backgrounds on the homepage.

## Priority 5 — a SKU in the defaults that is not in the live range

The defaults define a separate **Barista** product. The live `/products` page instead presents
`Original 1L` as *"Barista-grade, cafe format"*. Whichever is correct, the two disagree.

## What KITAMEN did about it

Nothing from Priorities 1, 3, 4 or 5 appears in the kitamen.my articles. The cluster is built
only on positioning claims that are stable and not externally checkable as retail facts
(origin, range and formats, product stance, stated ambition), and it says in the body that
retail availability was not independently verified.

The exclusions are enforced in code, not by care: `facts_oating.py` holds a `QUARANTINE` of
every marker above, and both `build_oating.py` and `verify_oating.py` fail if any of them
appears in a draft or in the stored post.

Note also that OATING claims **no halal certification** anywhere on the live site. For a
Malaysian F&B brand that absence is meaningful, so the cluster never places a certification
term near the brand name — enforced by a proximity gate rather than a keyword ban, so that
generic "ask your supplier for halal documentation" advice still passes.
