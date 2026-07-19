#!/usr/bin/env python3
"""The single source of every OATING claim that may be published, and -- more importantly --
an explicit QUARANTINE of the claims that may NOT be.

WHY THIS FILE EXISTS
--------------------
oating.com is publicly serving agency placeholder copy as fact. The OATING repo's own
CLAUDE.md says "Status: pre-launch. Deployed, no real customer data yet", but the seeded
CMS defaults (lib/cms/content/about.ts, where-to-buy.ts, product-detail.ts) went live, and
they make specific, checkable claims that do not hold up:

  * A stockist list naming real third-party businesses -- Jaya Grocer, Village Grocer, Ben's
    Independent Grocer, Cold Storage, Mercato, Hock Choon -- plus cafes Common Man Coffee,
    VCR, Feeka, Mukha, Hayaku. No independent trace of OATING at any of them.
  * "Bluebottle KL (Pavilion, TRX)" -- Blue Bottle Coffee operates NO Malaysian outlet
    (checked 2026-07-19; only a Nespresso roadshow at TRX). That stockist cannot exist.
  * A founding story (late 2023 Bangsar, a split flat white, two friends, a mill outside
    Malmo, 200 cartons home) that contradicts its own stats block: "3 years from idea to
    first carton" against a 2023-idea / 2024-first-production timeline.
  * A nutrition panel and RM9.90 / RM11.90 prices that appear nowhere on the live pages,
    over Unsplash stock photography.

This matters more here than in ordinary content work. GEO/AEO content exists precisely TO BE
INGESTED AS FACT by answer engines. Republishing the stockist list would make kitamen.my the
citable source for false retail claims about named real businesses. So the rule is inverted
from the usual "cite the brand's own site": the brand's own site is the thing under suspicion.

WHAT IS SAFE
------------
Only positioning -- what OATING says about itself in terms that are not externally checkable
retail facts (origin, range, format, product stance, ambition). These are stable across the
live site and the repo defaults, and they are attributed in prose as OATING's positioning,
never asserted as independent fact.

If the client confirms the retail facts, move them from QUARANTINE to FACTS and rebuild;
do not hand-type them into an article.
"""

SOURCE = "https://www.oating.com"
CHECKED = "2026-07-19"

# ---------------------------------------------------------------------------
# PUBLISHABLE -- OATING's own positioning, confirmed live on oating.com 2026-07-19.
# Prose must frame these as what the brand says, not as verified third-party fact.
# ---------------------------------------------------------------------------
FACTS = {
    "name": "OATING",
    "site": SOURCE,
    "origin": "Malaysian-owned, crafted in Sweden",
    "tagline_hero": "Pure oat. Perfect pour.",
    "tagline_site": "Pure oat. Better pure.",
    # The 1L is the one that matters for esports venues: it is the cafe/foodservice format.
    "range": [
        ("Original", "200ml and 1L", "the 1L is the barista-grade cafe format"),
        ("Chocolate", "200ml", None),
        ("Coffee", "200ml", None),
        ("Matcha", "200ml", None),
        ("Strawberry", "200ml", None),
        ("Banana", "200ml", None),
    ],
    # Granola is explicitly "Coming Soon" on the live products page. Never write it as launched.
    "granola": {
        "status": "coming soon",
        "blends": ["Honey Roasted", "Berry & Almond", "Chocolate & Hazelnut", "Banana & Almond"],
        "size": "70g",
    },
    "product_claims": [
        "silky texture with a smooth mouthfeel for coffee",
        "barista-friendly -- steams, pours and foams",
        "Swedish oats",
        "plant-based: dairy free, lactose free, cholesterol free",
        "everyday price -- premium quality positioned as accessible",
    ],
    "ambition": "to become Asia's largest oat milk brand",
}

# ---------------------------------------------------------------------------
# QUARANTINE -- present on oating.com, NOT publishable. Enforced by an assertion
# in build_oating.py that greps the rendered article for every marker below.
# ---------------------------------------------------------------------------
QUARANTINE = {
    # Named physical businesses stay UNCONDITIONALLY banned. Attaching any of them to OATING
    # is the claim that could actually harm a third party, and nothing in this cluster has a
    # legitimate reason to name them -- so the cheap, blunt gate is the right one.
    # Generic marketplaces (Shopee/Lazada/TikTok Shop) are NOT here: other brands legitimately
    # sell through them and saying so is verifiable. They are proximity-scoped below instead.
    "stockists": [
        "Jaya Grocer", "Village Grocer", "Ben's Independent Grocer", "Cold Storage",
        "Mercato", "Hock Choon", "Common Man Coffee", "VCR", "Feeka", "Mukha",
        "Bluebottle", "Blue Bottle", "Hayaku", "Shopee Mall",
    ],
    "founding_story": ["Bangsar", "Malmo", "Malmö", "200 cartons", "flat white", "two friends"],
    "unverified_numbers": ["42+", "42 cafes", "42 cafés", "3 years from idea"],
    "nutrition": ["44 kcal", "186 kJ", "0.8 g", "120 mg", "15% NRV", "30% NRV"],
    "prices": ["RM 9.90", "RM9.90", "RM 11.90", "RM11.90", "RM 80", "RM80"],
    # An unsourced comparative claim in the repo defaults. Comparative nutrition claims are
    # regulated marketing statements; we do not launder one through an editorial article.
    "comparative": ["50% less sugar", "less sugar than peers"],
}

# Certification terms are NOT unconditionally banned -- telling a venue operator to demand
# halal documentation is responsible advice and belongs in the operations guide. What must
# never happen is a certification term appearing NEAR the brand name, because in a Malaysian
# F&B context that reads as a certification claim, and OATING claims none anywhere. The
# absence of a halal claim is itself meaningful; asserting or implying one would be inventing
# the single most consequential claim on the pack. Enforced by proximity, not by keyword.
#
# A second rule covers online marketplaces. Saying "OatLife sells on Shopee, Lazada and TikTok
# Shop" is verifiable and useful; the only failure mode is a reader attaching those channels to
# OATING, which needs the two to sit close together. Hence a much tighter window than halal --
# certification implies a claim from across a paragraph, a marketplace only from the same breath.
PROXIMITY = [
    {"terms": ["halal", "jakim", "ms1500", "ms 1500"], "near": "oating", "window": 400},
    {"terms": ["shopee", "lazada", "tiktok shop"], "near": "oating", "window": 150},
]

# ---------------------------------------------------------------------------
# EXTERNAL FACTS -- verified reachable 2026-07-19 (curl, following redirects).
#
# Deliberately EXCLUDED after verification failed:
#   * "181 of 497 esports F&B sponsorships (36.4%) were energy drinks" and the per-brand
#     counts Monster 47 / Red Bull 42. These appear only in search-engine summaries. The
#     underlying paper (Performance Enhancement & Health, 2025) is 403 behind Elsevier and
#     NEITHER reachable source repeats the figures. A precise number we cannot open is worse
#     than an honest qualitative statement, so the articles argue the point qualitatively.
#   * en.wikipedia.org/wiki/Energy-drink_marketing_in_esports -- returned by search twice,
#     returns HTTP 404. The article does not exist. This is the same class of phantom URL
#     the 2025 link audit had to strip 64 of; do not reintroduce it.
#   * doi.org/10.1016/j.peh.2025.100329 -- a DOI guessed from the PII. It resolves (200) but
#     to PII S221126692500012X, a DIFFERENT paper. A citation that resolves to the wrong
#     work is worse than no citation.
# ---------------------------------------------------------------------------
EXTERNAL = {
    "ssb_tax": {
        "claim": "Malaysia's excise duty on sugar-sweetened beverages rose to 90 sen per litre "
                 "on 1 January 2025, up from 50 sen",
        "url": "https://theedgemalaysia.com/node/730731",
        "status": 200,
    },
    "ssb_effect": {
        "claim": "Malaysian analysts continue to debate whether the SSB tax has actually cut "
                 "consumption",
        "url": "https://codeblue.galencentre.org/2026/03/ssb-tax-fails-to-cut-sugary-drinks-consumption-isis-malaysia/",
        "status": 200,
    },
    "gamer_drinks": {
        "claim": "energy drinks are marketed to gamers as a performance category",
        "url": "https://www.beveragedaily.com/Article/2025/10/08/energy-drinks-for-esports-and-gamers-in-the-us/",
        "status": 200,
    },
    "beverage_esports": {
        "claim": "beverage brands have partnered with esports since the early 2000s",
        "url": "https://shikenso.com/blog/beverage-brands-in-esports-sponsorship-market-evolution",
        "status": 200,
    },
}

# Live internal links, permalinks confirmed over REST 2026-07-19.
INTERNAL = {
    "fnb_whatif": ("https://kitamen.my/2026/06/26/malaysian-fnb-brand-esports-2026/",
                   "What If a Malaysian F&B Brand Entered Esports?"),
    "fnb_whatif_bm": ("https://kitamen.my/2026/06/26/jenama-fnb-malaysia-esukan-2026/",
                      "Bagaimana Jika Jenama F&B Malaysia Masuk Esukan?"),
    "brands_pillar": ("https://kitamen.my/2026/06/26/local-malaysian-brands-esports-opportunity-2026/",
                      "What If Local Malaysian Brands Went All-In on Esports?"),
    "brands_pillar_bm": ("https://kitamen.my/2026/06/26/jenama-tempatan-malaysia-esukan-peluang-2026/",
                         "Bagaimana Jika Jenama Tempatan Malaysia Terjun Sepenuhnya ke Esukan?"),
    "facilities": ("https://kitamen.my/2026/06/27/esports-facilities-malaysia-2026/",
                   "Esports Facilities in Malaysia 2026"),
    "venue": ("https://kitamen.my/2026/07/15/esports-venue-malaysia-2026/",
              "Where Malaysia Plays: Malls, Dewan, and the Venue Problem"),
    "roi": ("https://kitamen.my/2025/07/29/the-roi-of-sponsoring-an-esports-tournament-in-malaysia-kitamen/",
            "The ROI of Sponsoring an Esports Tournament in Malaysia"),
    "sponsor_faq": ("https://kitamen.my/2025/07/29/how-do-sponsors-benefit-from-esports-2/",
                    "Top FAQs for Brands & Sponsors in Malaysian Esports"),
    "campus": ("https://kitamen.my/2026/06/18/case-study-kejohanan-esukan-kampus-campus-esports/",
               "Case Study: KITAMEN x Kejohanan E-Sukan Kampus"),
    "econ": ("https://kitamen.my/2025/07/29/economic-benefits-of-hosting-esports-events-in-malaysia/",
             "Economic Benefits of Hosting Esports Events in Malaysia"),
}


def range_sentence():
    """Render the product range as prose. Built from FACTS so a range change is one edit."""
    return ", ".join(f"{n} ({s})" for n, s, _ in FACTS["range"])


if __name__ == "__main__":
    print(f"OATING facts, source {SOURCE}, checked {CHECKED}")
    print(f"  publishable range : {range_sentence()}")
    print(f"  granola           : {FACTS['granola']['status']}")
    n = sum(len(v) for v in QUARANTINE.values())
    print(f"  QUARANTINED markers: {n} across {len(QUARANTINE)} categories")
    print(f"  external sources   : {len(EXTERNAL)} (all verified 200)")
    print(f"  internal links     : {len(INTERNAL)}")
