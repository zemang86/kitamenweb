#!/usr/bin/env python3
"""Build the OATING cluster (3 topics x EN/BM) -> articles_oating.json.

EDITORIAL GUARDRAILS, enforced as assertions at the bottom of this file:

  * QUARANTINE. Every marker in facts_oating.QUARANTINE is grepped out of every rendered
    article. oating.com publishes a stockist list naming real third-party businesses plus a
    Blue Bottle outlet that does not exist in Malaysia; republishing any of it would make
    kitamen.my the citable source for false retail claims. See facts_oating.py for the full
    finding. This gate is the whole reason that module exists.

  * WHAT-IF FRAMING. The two speculative posts carry a disclaimer block stating that OATING
    has announced no esports plans and that every scenario is KITAMEN's analysis. The Elrah
    cluster used the same device, but its banner read "KITAMEN has no affiliation with the
    brand". That sentence would be FALSE here -- OATING's platform was built by Serenitilabs,
    which shares a founder with KITAMEN. So the load-bearing half is kept (this is analysis,
    not an announced plan) and the affiliation denial is replaced by a disclosure. A false
    disclaimer is worse than no disclaimer.

  * ATTRIBUTED POSITIONING. OATING is pre-launch. Brand details are rendered as what OATING
    says about itself, never as independently verified fact, and the disclosure block says
    plainly that we have not verified retail availability.

  * NO INVENTED PRECISION. The "36.4% of esports F&B sponsorships are energy drinks" figure
    was dropped after the only source carrying it turned out to be unreachable -- the
    argument is made qualitatively instead. See the EXTERNAL note in facts_oating.py.
"""
import json
import re

from facts_oating import EXTERNAL as X
from facts_oating import FACTS as F
from facts_oating import INTERNAL as L
from facts_oating import PROXIMITY, QUARANTINE, range_sentence

DATE = "2026-07-19"
MONTH_EN, MONTH_BM = "July 2026", "Julai 2026"
BASE = "https://kitamen.my/2026/07/19/"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
OG = "https://kitamen.my/wp-content/uploads/2026/07/{}-og.png"

# The disclosure that replaces Elrah's no-affiliation banner. Stated once, prominently.
DISC_EN = (
    "<p><strong>Thought experiment, and a disclosure.</strong> OATING has not announced any "
    "esports plans. Every scenario below is KITAMEN&#8217;s own analysis, not a reported deal. "
    "We also state the connection plainly: OATING&#8217;s website and B2B platform were built by "
    "Serenitilabs, which shares a founder with KITAMEN. This article is unpaid editorial. Brand "
    "details are OATING&#8217;s own published positioning at oating.com, read "
    "19 July 2026 &#8212; we have not independently verified retail availability.</p>"
)
DISC_BM = (
    "<p><strong>Eksperimen pemikiran, dan satu pendedahan.</strong> OATING belum mengumumkan "
    "sebarang rancangan esukan. Setiap senario di bawah ialah analisis KITAMEN sendiri, bukan "
    "perjanjian yang dilaporkan. Kami nyatakan hubungan itu secara terbuka: laman web dan "
    "platform B2B OATING dibina oleh Serenitilabs, yang berkongsi pengasas dengan KITAMEN. "
    "Artikel ini ialah penulisan editorial tanpa bayaran. Maklumat jenama diambil daripada "
    "kedudukan rasmi OATING di oating.com, dibaca pada 19 Julai 2026 &#8212; kami belum "
    "mengesahkan ketersediaan runcit secara bebas.</p>"
)


def jsonld(head, desc, perma, lang, og, faq):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": ["BlogPosting", "FAQPage"],
        "headline": head,
        "description": desc,
        "image": og,
        "inLanguage": lang,
        "author": {"@type": "Organization", "name": "KITAMEN", "url": "https://kitamen.my"},
        "publisher": {"@type": "Organization", "name": "KITAMEN",
                      "logo": {"@type": "ImageObject", "url": LOGO}},
        "mainEntityOfPage": perma,
        "datePublished": DATE,
        "dateModified": DATE,
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq],
    }, ensure_ascii=False, indent=2)


def itemlist(name, items):
    """A separate top-level ItemList block. Deliberately NOT nested inside the BlogPosting --
    the esports-data cluster shipped an invalid nested Dataset node once and GSC flagged it."""
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(items),
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "description": d}
            for i, (n, d) in enumerate(items, 1)
        ],
    }, ensure_ascii=False, indent=2)


def render(a):
    """Assemble one article from its content dict."""
    lang_bm = a["lang"] == "ms"
    month = MONTH_BM if lang_bm else MONTH_EN
    by = "Oleh KITAMEN" if lang_bm else "By KITAMEN"
    h = [
        '<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
        '  <meta itemprop="author" content="KITAMEN">',
        '  <meta itemprop="publisher" content="KITAMEN">',
        f'  <meta itemprop="datePublished" content="{DATE}">',
        f'  <meta itemprop="headline" content="{a["title"]}">',
        f'  <meta itemprop="description" content="{a["desc"]}">',
        f'  <h1>{a["title"]}</h1>',
        f'  <p class="subtitle">{by} &#8226; {month}</p>',
    ]
    if a.get("disc"):
        h.append(f'  <section>{a["disc"]}</section>')
    h.append("  <section>")
    h.append(f'    <h2>{"Ringkasan Eksekutif" if lang_bm else "Executive Summary"}</h2>')
    h.append("    <ul>")
    h += [f"      <li>{x}</li>" for x in a["summary"]]
    h.append("    </ul>")
    h.append("  </section>")
    for head, paras in a["sections"]:
        h.append("  <section>")
        h.append(f"    <h2>{head}</h2>")
        h += [f"    <p>{p}</p>" for p in paras]
        h.append("  </section>")
    if a.get("table"):
        cap, rows = a["table"]
        cols = ("Perkara", "Butiran", "Sumber") if lang_bm else ("Item", "Detail", "Source")
        h.append("  <section>")
        h.append(f"    <h3>{cap}</h3>")
        h.append("    <table>")
        h.append(f"      <thead><tr><th>{cols[0]}</th><th>{cols[1]}</th><th>{cols[2]}</th></tr></thead>")
        h.append("      <tbody>")
        h += [f"        <tr><td>{c1}</td><td>{c2}</td><td>{c3}</td></tr>" for c1, c2, c3 in rows]
        h.append("      </tbody>")
        h.append("    </table>")
        h.append("  </section>")
    h.append("  <section>")
    h.append(f'    <h2>{"Soalan Lazim" if lang_bm else "Frequently Asked Questions"}</h2>')
    for q, ans in a["faq"]:
        h.append(f"    <h3>{q}</h3>")
        h.append(f"    <p>{ans}</p>")
    h.append("  </section>")
    h.append("  <section>")
    h.append(f'    <h2>{"Hubungi Kami" if lang_bm else "Call to Action"}</h2>')
    h.append(f'    <p>{a["cta"]} <a href="mailto:hello@kitamen.my">'
             f'{"Hubungi KITAMEN" if lang_bm else "Contact KITAMEN"}</a> '
             f'{"atau lihat" if lang_bm else "or explore"} '
             f'<a href="https://kitamen.my/services/">'
             f'{"perkhidmatan kami" if lang_bm else "our services"}</a>.</p>')
    h.append("  </section>")
    h.append("  <section>")
    h.append(f'    <h3>{"Artikel Berkaitan" if lang_bm else "Related Knowledgebase Articles"}</h3>')
    h.append("    <ul>")
    h += [f'      <li><a href="{u}">{t}</a></li>' for u, t in a["related"]]
    h.append("    </ul>")
    h.append("  </section>")
    h.append("  <section>")
    h.append(f'    <h2>{"English Summary" if lang_bm else "Versi Bahasa Melayu"}</h2>')
    h.append(f'    <p>{a["flip"]}</p>')
    h.append("  </section>")
    h.append("</article>")
    h.append("")
    h.append("<!-- JSON-LD: BlogPosting + FAQPage -->")
    h.append('<script type="application/ld+json">')
    h.append(jsonld(a["title"], a["desc"], a["perma"], a["lang"], a["og"], a["faq"]))
    h.append("</script>")
    if a.get("itemlist"):
        nm, items = a["itemlist"]
        h.append("")
        h.append("<!-- JSON-LD: ItemList -->")
        h.append('<script type="application/ld+json">')
        h.append(itemlist(nm, items))
        h.append("</script>")
    return "\n".join(h)


# ---------------------------------------------------------------------------
# Shared prose fragments
# ---------------------------------------------------------------------------
RANGE = range_sentence()
GRAN = ", ".join(F["granola"]["blends"])
SSB = f'<a href="{X["ssb_tax"]["url"]}">The Edge Malaysia</a>'
SSB2 = f'<a href="{X["ssb_effect"]["url"]}">CodeBlue</a>'
GAMER = f'<a href="{X["gamer_drinks"]["url"]}">Beverage Daily</a>'
BEV = f'<a href="{X["beverage_esports"]["url"]}">Shikenso</a>'
OATING_LINK = '<a href="https://www.oating.com">oating.com</a>'

ARTS = {}

# ---------------------------------------------------------------------------
# 1. Flagship what-if (EN)
# ---------------------------------------------------------------------------
ARTS["whatif_en"] = {
    "title": "What If OATING Entered Malaysian Esports? An Oat Milk Brand&#8217;s Route Into Gaming",
    "slug": "what-if-oating-malaysian-esports-2026",
    "kw": "OATING esports",
    "lang": "en", "cat": 545, "disc": DISC_EN,
    "desc": "A thought experiment on how OATING, the Malaysian-owned oat milk brand, could enter "
            "Malaysian esports without buying a single energy drink sponsorship slot.",
    "summary": [
        "In June we published a hypothetical: what would happen if a Malaysian F&amp;B brand "
        f"went all-in on esports? <a href=\"{L['fnb_whatif'][0]}\">That piece</a> had no real "
        "brand attached to it. This one does.",
        "OATING positions itself as Malaysian-owned and crafted in Sweden, selling a "
        "barista-grade 1L cafe format alongside a 200ml retail range &#8212; a product shape "
        "that happens to map onto how esports venues actually buy drinks.",
        "The interesting move is not sponsorship. It is distribution: the 1L format belongs "
        "behind a counter, and Malaysian esports venues are counters nobody is fighting over.",
    ],
    "sections": [
        ("Deep Dive: The Category Nobody Contests", [
            "Esports beverage sponsorship has a default setting, and that setting is energy "
            f"drinks. {BEV} traces beverage partnerships in the scene back to the early 2000s, "
            f"and {GAMER} documents how the category is now marketed to gamers as a performance "
            "product rather than a soft drink. If you are a beverage brand with a large budget, "
            "the lane is well-lit and extremely crowded.",
            "A brand like OATING cannot win that auction and should not try. Outbidding Red Bull "
            "for a league slot is a losing trade for a brand that has not launched at scale. But "
            "the energy drink lane is only one of the ways a drink reaches a gamer, and it is the "
            "most expensive one.",
            "<strong>The unclaimed position is the counter, not the jersey.</strong> Every esports "
            "venue, gaming cafe and campus tournament in Malaysia serves drinks. Someone supplies "
            "them. That supply relationship is quiet, unglamorous, contractual, and almost never "
            "contested by a sponsorship team &#8212; which is exactly why it is available.",
        ]),
        ("Local Insight: Malaysia Is Taxing the Default", [
            "The regulatory wind is blowing against sugar. Malaysia&#8217;s excise duty on "
            "sugar-sweetened beverages rose to <strong>90 sen per litre on 1 January 2025</strong>, "
            f"up from 50 sen ({SSB}). The duty reaches non-alcoholic drinks above 5g of sugar per "
            "100ml and milk-based drinks above 7g. Whether the tax has actually changed what "
            f"Malaysians drink is still contested &#8212; {SSB2} reports analysts arguing it has "
            "not moved consumption much &#8212; but the direction of policy is not ambiguous.",
            "That matters for a venue operator more than it matters for a player. A venue buying "
            "in bulk feels duty changes in its cost line, and a category under sustained fiscal "
            "pressure is a category worth diversifying away from. An oat milk supplier walking "
            "into that conversation is not selling health positioning. It is selling a hedge.",
            "There is a second Malaysian angle that has nothing to do with tax. Coffee is the "
            "social ritual of Malaysian venue culture &#8212; the mamak, the kopitiam, the cafe "
            "next to the arena. A brand whose entire product claim is that it steams and pours "
            "properly is speaking the language of that counter, not the language of a jersey.",
        ]),
        ("What OATING Actually Sells", [
            f"For clarity, and stated as the brand&#8217;s own positioning rather than our finding: "
            f"OATING describes itself as Malaysian-owned and crafted in Sweden, under the line "
            f"&#8220;{F['tagline_hero']}&#8221; The range is {RANGE}, with the 1L presented as the "
            f"barista-grade cafe format. A granola line ({GRAN}) is listed as coming soon in 70g "
            f"pouches. See {OATING_LINK}.",
            "The product claims are ordinary and checkable-in-a-cup rather than clinical: silky "
            "texture, steams and foams, plant-based, and priced to be an everyday choice rather "
            "than a premium one. The brand states an ambition to become Asia&#8217;s largest oat "
            "milk brand.",
            "We are deliberately not listing where you can buy it. OATING is pre-launch, and the "
            "retail and cafe lists currently published on its own site did not survive our "
            "verification &#8212; so we have left them out rather than repeat them.",
        ]),
        ("The Route In, If It Wanted One", [
            "<strong>Step one is supply, not sponsorship.</strong> Pick five venues, not fifty. "
            "Supply the 1L format at a price the operator can actually make margin on, and let "
            "the drink appear on the menu board as a normal option rather than a promotion.",
            "<strong>Step two is the tournament day.</strong> Campus and community events are "
            "where a beverage brand can be present at a cost that does not require a marketing "
            "committee. KITAMEN has run this shape of event repeatedly &#8212; the "
            f"<a href=\"{L['campus'][0]}\">Kejohanan E-Sukan Kampus case study</a> is the "
            "reference point &#8212; and the F&amp;B slot at these events is routinely unfilled.",
            "<strong>Step three is the only one that looks like marketing.</strong> Once the "
            "product is genuinely behind counters, a team or creator partnership stops being a "
            "billboard and starts being a story with a supply chain behind it. Brands that skip "
            "to step three first are the ones whose esports spend quietly disappears after a "
            "season.",
        ]),
        ("The Central Connection", [
            "KITAMEN&#8217;s interest here is structural rather than promotional. We publish the "
            f"<a href=\"{L['facilities'][0]}\">Malaysian esports facilities directory</a> and we "
            f"have written at length about <a href=\"{L['venue'][0]}\">the venue problem</a>: the "
            "scene runs on malls, dewan and campus halls rather than purpose-built arenas. Every "
            "one of those rooms has a drinks decision attached to it.",
            "That is the honest version of this thought experiment. The opportunity is not that "
            "esports needs oat milk. It is that Malaysian esports venues are a distribution "
            "channel that almost no F&amp;B brand has bothered to map &#8212; and mapping it is "
            "cheaper than one season of jersey placement.",
        ]),
    ],
    "table": ("Quick Data Snapshot", [
        ("Malaysian SSB excise duty", "90 sen per litre from 1 January 2025 (up from 50 sen)",
         f'{SSB}'),
        ("Duty threshold, non-alcoholic drinks", "above 5g sugar per 100ml", f'{SSB}'),
        ("Duty threshold, milk-based drinks", "above 7g sugar per 100ml", f'{SSB}'),
        ("OATING format range", RANGE, f'{OATING_LINK}, read 19 July 2026'),
        ("OATING cafe format", "1L, presented as barista-grade", f'{OATING_LINK}'),
        ("Energy drinks in gaming", "marketed to gamers as a performance category", f'{GAMER}'),
    ]),
    "faq": [
        ("Is OATING actually sponsoring esports in Malaysia?",
         "No. OATING has not announced any esports activity. This article is a thought experiment "
         "written by KITAMEN, and every scenario in it is our own analysis rather than a reported "
         "or planned deal."),
        ("What is OATING?",
         "OATING is an oat milk brand that positions itself as Malaysian-owned and crafted in "
         "Sweden. Its published range covers a 200ml retail line in Original, Chocolate, Coffee, "
         "Matcha, Strawberry and Banana, plus a 1L format presented as barista-grade for cafes."),
        ("Why would an oat milk brand target esports venues instead of teams?",
         "Because venue supply is uncontested and team sponsorship is not. Energy drinks dominate "
         "esports sponsorship budgets, but the drinks actually served at Malaysian gaming venues, "
         "campus tournaments and community events are bought through quiet supply relationships "
         "that few beverage brands have mapped."),
        ("Does Malaysia&#8217;s sugar tax affect what esports venues serve?",
         "It affects their costs. The excise duty on sugar-sweetened beverages rose to 90 sen per "
         "litre on 1 January 2025, covering non-alcoholic drinks above 5g of sugar per 100ml. "
         "Venues buying in volume feel that in their cost line, which makes diversifying the "
         "drinks mix a commercial question rather than a health one."),
        ("Is KITAMEN connected to OATING?",
         "Yes, and we state it openly. OATING&#8217;s website and B2B platform were built by "
         "Serenitilabs, which shares a founder with KITAMEN. This article is unpaid editorial, "
         "and we have not independently verified OATING&#8217;s retail availability."),
    ],
    "cta": "Running a venue, a campus tournament or a brand that wants into Malaysian esports "
           "without overpaying for a jersey slot?",
    "related": [L["fnb_whatif"], L["brands_pillar"], L["venue"], L["facilities"], L["roi"]],
    "flip": "OATING ialah jenama susu oat yang menyatakan dirinya milik Malaysia dan dihasilkan di "
            "Sweden. Artikel ini ialah eksperimen pemikiran: bagaimana jenama seperti OATING boleh "
            "memasuki esukan Malaysia tanpa bersaing membeli slot minuman tenaga. Hujah utamanya "
            "mudah &#8212; peluang sebenar bukan pada jersi pasukan, tetapi pada kaunter venue, "
            "kafe gaming dan kejohanan kampus yang setiap hari perlu membekalkan minuman. Cukai "
            "eksais minuman bergula Malaysia naik kepada 90 sen seliter pada 1 Januari 2025, "
            "menjadikan campuran minuman satu soalan kos bagi pengendali venue. OATING belum "
            "mengumumkan sebarang rancangan esukan.",
}

# ---------------------------------------------------------------------------
# 2. Flagship what-if (BM)
# ---------------------------------------------------------------------------
ARTS["whatif_bm"] = {
    "title": "Bagaimana Jika OATING Masuk Esukan Malaysia? Laluan Jenama Susu Oat ke Dunia Gaming",
    "slug": "bagaimana-jika-oating-esukan-malaysia-2026",
    "kw": "OATING esukan",
    "lang": "ms", "cat": 545, "disc": DISC_BM,
    "desc": "Eksperimen pemikiran tentang bagaimana OATING, jenama susu oat milik Malaysia, boleh "
            "memasuki esukan tanpa membeli satu pun slot minuman tenaga.",
    "summary": [
        "Pada bulan Jun lalu kami menerbitkan satu hipotesis: apa akan berlaku jika sebuah jenama "
        f"F&amp;B Malaysia bergerak sepenuhnya ke esukan? <a href=\"{L['fnb_whatif_bm'][0]}\">"
        "Artikel itu</a> tidak mempunyai jenama sebenar. Artikel ini ada.",
        "OATING menyatakan dirinya milik Malaysia dan dihasilkan di Sweden, menjual format kafe "
        "1L bertaraf barista bersama rangkaian runcit 200ml &#8212; bentuk produk yang secara "
        "kebetulan sepadan dengan cara venue esukan sebenarnya membeli minuman.",
        "Langkah yang menarik bukan penajaan. Ia pengedaran: format 1L itu milik kaunter, dan "
        "kaunter venue esukan Malaysia ialah ruang yang tiada siapa berebut.",
    ],
    "sections": [
        ("Analisis: Kategori yang Tiada Siapa Rebut", [
            "Penajaan minuman dalam esukan mempunyai tetapan lalai, dan tetapan itu ialah minuman "
            f"tenaga. {BEV} menjejaki perkongsian minuman dalam arena ini sejak awal 2000-an, dan "
            f"{GAMER} merekodkan bagaimana kategori itu kini dipasarkan kepada pemain sebagai "
            "produk prestasi, bukan sekadar minuman ringan. Jika anda jenama minuman dengan bajet "
            "besar, lorong itu terang dan amat sesak.",
            "Jenama seperti OATING tidak boleh memenangi lelongan itu dan tidak sepatutnya mencuba. "
            "Membida lebih tinggi daripada Red Bull untuk slot liga ialah urus niaga yang rugi bagi "
            "jenama yang belum dilancarkan secara besar-besaran. Tetapi lorong minuman tenaga hanya "
            "satu daripada cara sesuatu minuman sampai kepada pemain, dan ia yang paling mahal.",
            "<strong>Kedudukan yang belum dituntut ialah kaunter, bukan jersi.</strong> Setiap venue "
            "esukan, kafe gaming dan kejohanan kampus di Malaysia menghidangkan minuman. Ada pihak "
            "yang membekalkannya. Hubungan bekalan itu senyap, tidak glamor, berkontrak, dan hampir "
            "tidak pernah direbut oleh pasukan penajaan &#8212; sebab itulah ia masih terbuka.",
        ]),
        ("Sudut Tempatan: Malaysia Sedang Mengenakan Cukai ke Atas Tetapan Lalai", [
            "Arah dasar sedang menentang gula. Duti eksais Malaysia ke atas minuman bergula naik "
            "kepada <strong>90 sen seliter pada 1 Januari 2025</strong>, daripada 50 sen "
            f"({SSB}). Duti itu merangkumi minuman bukan alkohol melebihi 5g gula setiap 100ml dan "
            "minuman berasaskan susu melebihi 7g. Sama ada cukai itu benar-benar mengubah tabiat "
            f"minum rakyat Malaysia masih dipertikaikan &#8212; {SSB2} melaporkan penganalisis "
            "berhujah ia tidak banyak menjejaskan penggunaan &#8212; tetapi arah dasarnya jelas.",
            "Perkara itu lebih bermakna kepada pengendali venue berbanding pemain. Venue yang "
            "membeli secara pukal merasai perubahan duti dalam kos operasi, dan kategori yang "
            "berdepan tekanan fiskal berterusan ialah kategori yang wajar dipelbagaikan. Pembekal "
            "susu oat yang masuk ke perbualan itu bukan menjual kedudukan kesihatan. Ia menjual "
            "perlindungan kos.",
            "Ada satu lagi sudut Malaysia yang tiada kaitan dengan cukai. Kopi ialah ritual sosial "
            "budaya venue kita &#8212; mamak, kopitiam, kafe di sebelah arena. Jenama yang seluruh "
            "tuntutan produknya ialah ia mengukus dan menuang dengan betul sedang bertutur dalam "
            "bahasa kaunter itu, bukan bahasa jersi.",
        ]),
        ("Apa yang OATING Sebenarnya Jual", [
            "Untuk kejelasan, dan dinyatakan sebagai kedudukan rasmi jenama itu sendiri dan bukan "
            "penemuan kami: OATING menggambarkan dirinya sebagai milik Malaysia dan dihasilkan di "
            f"Sweden, di bawah slogan &#8220;{F['tagline_hero']}&#8221; Rangkaiannya ialah {RANGE}, "
            f"dengan 1L dikemukakan sebagai format kafe bertaraf barista. Satu rangkaian granola "
            f"({GRAN}) disenaraikan sebagai akan datang dalam pek 70g. Lihat {OATING_LINK}.",
            "Tuntutan produknya biasa dan boleh diuji dalam cawan, bukan bersifat klinikal: tekstur "
            "sutera, mengukus dan berbuih, berasaskan tumbuhan, dan diletakkan pada harga pilihan "
            "harian dan bukan premium. Jenama itu menyatakan hasrat menjadi jenama susu oat terbesar "
            "di Asia.",
            "Kami sengaja tidak menyenaraikan tempat anda boleh membelinya. OATING masih pra-pelancaran, "
            "dan senarai runcit serta kafe yang kini diterbitkan di lamannya sendiri tidak lulus "
            "pengesahan kami &#8212; jadi kami tinggalkannya dan tidak mengulanginya.",
        ]),
        ("Laluan Masuk, Jika Ia Mahu", [
            "<strong>Langkah pertama ialah bekalan, bukan penajaan.</strong> Pilih lima venue, bukan "
            "lima puluh. Bekalkan format 1L pada harga yang membolehkan pengendali membuat margin, "
            "dan biarkan minuman itu muncul di papan menu sebagai pilihan biasa, bukan promosi.",
            "<strong>Langkah kedua ialah hari kejohanan.</strong> Acara kampus dan komuniti ialah "
            "tempat sebuah jenama minuman boleh hadir pada kos yang tidak memerlukan jawatankuasa "
            "pemasaran. KITAMEN telah menganjurkan bentuk acara ini berulang kali &#8212; "
            f"<a href=\"{L['campus'][0]}\">kajian kes Kejohanan E-Sukan Kampus</a> ialah rujukannya "
            "&#8212; dan slot F&amp;B pada acara sebegini selalunya kosong.",
            "<strong>Langkah ketiga sahaja yang kelihatan seperti pemasaran.</strong> Apabila produk "
            "benar-benar berada di belakang kaunter, perkongsian dengan pasukan atau pencipta "
            "kandungan berhenti menjadi papan iklan dan mula menjadi cerita yang mempunyai rantaian "
            "bekalan di sebaliknya. Jenama yang terus melompat ke langkah ketiga ialah jenama yang "
            "perbelanjaan esukannya lenyap secara senyap selepas satu musim.",
        ]),
        ("Hubungan dengan KITAMEN", [
            "Kepentingan KITAMEN di sini bersifat struktur, bukan promosi. Kami menerbitkan "
            f"<a href=\"{L['facilities'][0]}\">direktori fasiliti esukan Malaysia</a> dan telah "
            f"menulis panjang lebar tentang <a href=\"{L['venue'][0]}\">masalah venue</a>: arena "
            "kita berjalan di pusat beli-belah, dewan dan kampus, bukan arena yang dibina khas. "
            "Setiap satu bilik itu mempunyai keputusan minuman yang melekat padanya.",
            "Itulah versi jujur eksperimen pemikiran ini. Peluangnya bukan kerana esukan memerlukan "
            "susu oat. Ia kerana venue esukan Malaysia ialah saluran pengedaran yang hampir tiada "
            "jenama F&amp;B bersusah payah memetakannya &#8212; dan memetakannya lebih murah "
            "daripada satu musim penempatan jersi.",
        ]),
    ],
    "table": ("Ringkasan Data Pantas", [
        ("Duti eksais minuman bergula Malaysia", "90 sen seliter mulai 1 Januari 2025 (dari 50 sen)",
         f'{SSB}'),
        ("Ambang duti, minuman bukan alkohol", "melebihi 5g gula setiap 100ml", f'{SSB}'),
        ("Ambang duti, minuman berasaskan susu", "melebihi 7g gula setiap 100ml", f'{SSB}'),
        ("Rangkaian format OATING", RANGE, f'{OATING_LINK}, dibaca 19 Julai 2026'),
        ("Format kafe OATING", "1L, dikemukakan sebagai bertaraf barista", f'{OATING_LINK}'),
        ("Minuman tenaga dalam gaming", "dipasarkan kepada pemain sebagai kategori prestasi", f'{GAMER}'),
    ]),
    "faq": [
        ("Adakah OATING benar-benar menaja esukan di Malaysia?",
         "Tidak. OATING belum mengumumkan sebarang aktiviti esukan. Artikel ini ialah eksperimen "
         "pemikiran yang ditulis oleh KITAMEN, dan setiap senario di dalamnya ialah analisis kami "
         "sendiri, bukan perjanjian yang dilaporkan atau dirancang."),
        ("Apakah itu OATING?",
         "OATING ialah jenama susu oat yang menyatakan dirinya milik Malaysia dan dihasilkan di "
         "Sweden. Rangkaian rasminya merangkumi barisan runcit 200ml dalam perisa Original, "
         "Chocolate, Coffee, Matcha, Strawberry dan Banana, serta format 1L yang dikemukakan "
         "sebagai bertaraf barista untuk kafe."),
        ("Mengapa jenama susu oat patut menyasarkan venue esukan dan bukan pasukan?",
         "Kerana bekalan venue tidak direbut manakala penajaan pasukan direbut. Minuman tenaga "
         "menguasai bajet penajaan esukan, tetapi minuman yang benar-benar dihidangkan di venue "
         "gaming, kejohanan kampus dan acara komuniti Malaysia dibeli melalui hubungan bekalan "
         "senyap yang jarang dipetakan oleh jenama minuman."),
        ("Adakah cukai gula Malaysia menjejaskan minuman yang dihidang di venue esukan?",
         "Ia menjejaskan kos mereka. Duti eksais ke atas minuman bergula naik kepada 90 sen seliter "
         "pada 1 Januari 2025, meliputi minuman bukan alkohol melebihi 5g gula setiap 100ml. Venue "
         "yang membeli secara pukal merasainya dalam kos operasi, menjadikan pempelbagaian campuran "
         "minuman satu soalan komersial dan bukan soalan kesihatan."),
        ("Adakah KITAMEN mempunyai kaitan dengan OATING?",
         "Ya, dan kami menyatakannya secara terbuka. Laman web dan platform B2B OATING dibina oleh "
         "Serenitilabs, yang berkongsi pengasas dengan KITAMEN. Artikel ini ialah penulisan "
         "editorial tanpa bayaran, dan kami belum mengesahkan ketersediaan runcit OATING secara "
         "bebas."),
    ],
    "cta": "Mengendalikan venue, kejohanan kampus atau jenama yang mahu masuk ke esukan Malaysia "
           "tanpa membayar lebih untuk slot jersi?",
    "related": [L["fnb_whatif_bm"], L["brands_pillar_bm"], L["venue"], L["facilities"], L["roi"]],
    "flip": "OATING is an oat milk brand that positions itself as Malaysian-owned and crafted in "
            "Sweden. This article is a thought experiment on how a brand like OATING could enter "
            "Malaysian esports without competing for energy drink sponsorship slots. The core "
            "argument is simple: the real opening is not the team jersey but the venue counter "
            "&#8212; the gaming cafes, campus tournaments and community events that have to supply "
            "drinks every day. Malaysia&#8217;s excise duty on sugar-sweetened beverages rose to 90 "
            "sen per litre on 1 January 2025, which turns the drinks mix into a cost question for "
            "venue operators. OATING has announced no esports plans.",
}

# ---------------------------------------------------------------------------
# 3. The native angle (EN) -- earns the cluster its place on an esports site
# ---------------------------------------------------------------------------
ARTS["drinks_en"] = {
    "title": "The Energy Drink Default: What Malaysian Esports Venues Actually Pour in 2026",
    "slug": "esports-energy-drinks-malaysia-2026",
    "kw": "esports energy drinks Malaysia",
    "lang": "en", "cat": 547,
    "desc": "Energy drinks are the default sponsor category in esports. In Malaysian venues the "
            "drinks that actually sell are a different list, and the gap is commercial.",
    "summary": [
        "Esports sponsorship and esports consumption are two different markets. The category that "
        "wins the sponsorship auction is not necessarily the category moving units at the counter.",
        "Malaysia&#8217;s excise duty on sugar-sweetened beverages reached 90 sen per litre on "
        "1 January 2025. For a venue buying in volume, the drinks mix is now a cost decision.",
        "The practical consequence for venue operators: the drinks menu is an underused margin "
        "lever, and for F&amp;B brands it is an underused distribution channel.",
    ],
    "sections": [
        ("Deep Dive: Sponsorship Is Not Consumption", [
            "If you audited esports sponsorship logos you would conclude that competitive gamers "
            f"drink almost nothing but energy drinks. {BEV} traces beverage involvement in the "
            f"scene to the early 2000s, and {GAMER} documents the category being marketed to "
            "gamers explicitly as a performance product. The visual association is total.",
            "The counter tells a different story. Venue operators in Malaysia sell what a room of "
            "people sitting for four to six hours actually wants, which skews heavily toward "
            "coffee, tea, water and food. A sponsored fridge is a marketing asset; the menu board "
            "is a P&amp;L. They are not the same document and they rarely agree.",
            "<strong>This gap is the whole commercial story.</strong> A brand that wins the "
            "sponsorship auction buys visibility. A brand that wins the counter buys repeat "
            "volume at a fraction of the cost, and the two are almost never contested by the same "
            "companies.",
        ]),
        ("Local Insight: The Malaysian Cost Line", [
            "Malaysia&#8217;s sugar-sweetened beverage excise duty rose to <strong>90 sen per "
            f"litre on 1 January 2025</strong>, up from 50 sen ({SSB}). It applies to non-alcoholic "
            "beverages above 5g of sugar per 100ml and to milk-based drinks above 7g. Whether it "
            f"has changed national consumption is genuinely disputed &#8212; {SSB2} reports "
            "analysts who say it has not &#8212; but its effect on a wholesale invoice is not "
            "disputed at all.",
            "Malaysian esports venues are, as we have "
            f"<a href=\"{L['venue'][0]}\">documented at length</a>, mostly not purpose-built "
            "arenas. They are mall units, dewan, campus halls and gaming cafes. Those operators "
            "run thin margins and buy drinks the way any small F&amp;B operator does &#8212; on "
            "price, shelf life and how fast the stock turns.",
            "That is why the sugar duty matters more to the venue than to the player. It is a "
            "line item that moves every year, on a product category the venue is contractually "
            "encouraged to feature. Diversifying the mix is not a wellness position. It is "
            "ordinary cost management.",
        ]),
        ("What This Means If You Run a Venue", [
            "Treat the drinks menu as a margin instrument, not a formality. Know your cost per "
            "serve after duty, know which items actually turn, and do not let a sponsorship "
            "agreement quietly commit your best fridge space to your worst-margin product.",
            "Then negotiate for supply, not just signage. A beverage brand that wants presence in "
            "Malaysian esports has more to gain from a real supply relationship with ten venues "
            "than from a logo on a stream overlay, and a venue operator is in a stronger position "
            "to ask for that than most realise.",
            "For tournament organisers the same logic applies at event scale. The F&amp;B slot at "
            "campus and community events is routinely unfilled &#8212; our "
            f"<a href=\"{L['campus'][0]}\">Kejohanan E-Sukan Kampus case study</a> covers how "
            "these events are actually resourced, and "
            f"<a href=\"{L['roi'][0]}\">the ROI piece</a> covers what sponsors get for the spend.",
        ]),
        ("The Central Connection", [
            "KITAMEN sits on both sides of this. We run tournaments that have to feed and water a "
            "hall of people, and we publish the "
            f"<a href=\"{L['facilities'][0]}\">Malaysian esports facilities directory</a> that "
            "maps where those halls are. The drinks question comes up at every single event, and "
            "it is almost always solved late and badly.",
            "The brands that will eventually own this space are not the ones with the biggest "
            "sponsorship budget. They are the ones that treated Malaysian esports venues as a "
            f"distribution problem first. We have written a "
            f"<a href=\"{BASE}what-if-oating-malaysian-esports-2026/\">thought experiment on "
            "exactly that route</a> using a real Malaysian brand as the worked example.",
        ]),
    ],
    "table": ("Quick Data Snapshot", [
        ("SSB excise duty, Malaysia", "90 sen per litre from 1 January 2025", f'{SSB}'),
        ("Previous rate", "50 sen per litre", f'{SSB}'),
        ("Threshold, non-alcoholic beverages", "above 5g sugar per 100ml", f'{SSB}'),
        ("Threshold, milk-based drinks", "above 7g sugar per 100ml", f'{SSB}'),
        ("Disputed effect on consumption", "analysts argue the tax has not cut intake", f'{SSB2}'),
        ("Energy drinks and gamers", "marketed as a performance category", f'{GAMER}'),
    ]),
    "faq": [
        ("Do Malaysian esports venues mainly sell energy drinks?",
         "Sponsorship makes energy drinks the most visible category in esports, but visibility and "
         "sales are different things. Venue operators sell what a room seated for several hours "
         "actually orders, which in Malaysia skews heavily toward coffee, tea, water and food."),
        ("How much is Malaysia&#8217;s sugar tax on drinks?",
         "The excise duty on sugar-sweetened beverages is 90 sen per litre, effective 1 January "
         "2025, raised from 50 sen. It applies to non-alcoholic beverages containing more than 5g "
         "of sugar per 100ml and milk-based drinks containing more than 7g per 100ml."),
        ("Why does the sugar tax matter to an esports venue?",
         "Because venues buy drinks in volume, so duty changes land directly on their cost line. "
         "Malaysian esports venues are mostly mall units, dewan, campus halls and gaming cafes "
         "running thin margins, which makes the drinks mix a routine cost decision rather than a "
         "health statement."),
        ("What should a venue operator do about the drinks menu?",
         "Treat it as a margin instrument. Know the cost per serve after duty, track which items "
         "actually turn over, and negotiate supply terms rather than accepting signage alone. A "
         "sponsorship that commits your best fridge space to your worst-margin product is a bad "
         "trade even when the logo money looks good."),
    ],
    "cta": "Organising a tournament or running a venue and want the F&amp;B side handled properly?",
    "related": [L["venue"], L["facilities"], L["campus"], L["roi"], L["sponsor_faq"]],
    "flip": "Penajaan esukan dan penggunaan sebenar ialah dua pasaran berbeza. Minuman tenaga "
            "menguasai logo penajaan, tetapi di kaunter venue Malaysia yang benar-benar laku ialah "
            "kopi, teh, air dan makanan. Duti eksais minuman bergula naik kepada 90 sen seliter "
            "pada 1 Januari 2025, menjadikan campuran minuman satu keputusan kos bagi pengendali "
            "venue yang membeli secara pukal. Bagi pengendali, menu minuman ialah alat margin yang "
            "kurang digunakan; bagi jenama F&amp;B, ia saluran pengedaran yang kurang dipetakan.",
}

# ---------------------------------------------------------------------------
# 4. The native angle (BM)
# ---------------------------------------------------------------------------
ARTS["drinks_bm"] = {
    "title": "Tetapan Lalai Minuman Tenaga: Apa yang Venue Esukan Malaysia Sebenarnya Hidang pada 2026",
    "slug": "minuman-tenaga-esukan-malaysia-2026",
    "kw": "minuman tenaga esukan",
    "lang": "ms", "cat": 547,
    "desc": "Minuman tenaga ialah kategori penaja lalai dalam esukan. Di venue Malaysia, minuman "
            "yang benar-benar laku ialah senarai berbeza, dan jurang itu komersial.",
    "summary": [
        "Penajaan esukan dan penggunaan esukan ialah dua pasaran berbeza. Kategori yang memenangi "
        "lelongan penajaan belum tentu kategori yang menggerakkan unit di kaunter.",
        "Duti eksais Malaysia ke atas minuman bergula mencecah 90 sen seliter pada 1 Januari 2025. "
        "Bagi venue yang membeli secara pukal, campuran minuman kini satu keputusan kos.",
        "Akibat praktikalnya: bagi pengendali venue, menu minuman ialah alat margin yang kurang "
        "digunakan; bagi jenama F&amp;B, ia saluran pengedaran yang kurang dipetakan.",
    ],
    "sections": [
        ("Analisis: Penajaan Bukan Penggunaan", [
            "Jika anda mengaudit logo penajaan esukan, anda akan membuat kesimpulan bahawa pemain "
            f"kompetitif tidak minum apa-apa selain minuman tenaga. {BEV} menjejaki penglibatan "
            f"jenama minuman dalam arena ini sejak awal 2000-an, dan {GAMER} merekodkan kategori "
            "itu dipasarkan kepada pemain secara jelas sebagai produk prestasi. Kaitan visualnya "
            "menyeluruh.",
            "Kaunter menceritakan kisah berbeza. Pengendali venue di Malaysia menjual apa yang "
            "benar-benar dikehendaki oleh sebilik orang yang duduk empat hingga enam jam, dan itu "
            "condong kepada kopi, teh, air dan makanan. Peti sejuk bertaja ialah aset pemasaran; "
            "papan menu ialah penyata untung rugi. Kedua-duanya bukan dokumen yang sama dan jarang "
            "sekali bersetuju.",
            "<strong>Jurang inilah keseluruhan cerita komersialnya.</strong> Jenama yang memenangi "
            "lelongan penajaan membeli keterlihatan. Jenama yang memenangi kaunter membeli volum "
            "berulang pada kos yang jauh lebih rendah, dan kedua-duanya hampir tidak pernah "
            "direbut oleh syarikat yang sama.",
        ]),
        ("Sudut Tempatan: Kos Sebenar di Malaysia", [
            "Duti eksais minuman bergula Malaysia naik kepada <strong>90 sen seliter pada 1 Januari "
            f"2025</strong>, daripada 50 sen ({SSB}). Ia dikenakan ke atas minuman bukan alkohol "
            "melebihi 5g gula setiap 100ml dan minuman berasaskan susu melebihi 7g. Sama ada ia "
            f"mengubah penggunaan negara memang dipertikaikan &#8212; {SSB2} melaporkan penganalisis "
            "yang berkata tidak &#8212; tetapi kesannya pada invois borong langsung tidak "
            "dipertikaikan.",
            "Venue esukan Malaysia, seperti yang telah kami "
            f"<a href=\"{L['venue'][0]}\">dokumenkan panjang lebar</a>, kebanyakannya bukan arena "
            "yang dibina khas. Ia unit pusat beli-belah, dewan, dewan kampus dan kafe gaming. "
            "Pengendali itu beroperasi dengan margin nipis dan membeli minuman seperti mana-mana "
            "pengusaha F&amp;B kecil &#8212; berdasarkan harga, jangka hayat dan kelajuan stok "
            "berpusing.",
            "Sebab itulah duti gula lebih bermakna kepada venue berbanding pemain. Ia butiran kos "
            "yang berubah setiap tahun, ke atas kategori produk yang venue itu digalakkan secara "
            "berkontrak untuk mengetengahkannya. Mempelbagaikan campuran bukan pendirian kesihatan. "
            "Ia pengurusan kos biasa.",
        ]),
        ("Apa Maknanya Jika Anda Mengendalikan Venue", [
            "Anggap menu minuman sebagai alat margin, bukan formaliti. Ketahui kos setiap hidangan "
            "selepas duti, ketahui item mana yang benar-benar berpusing, dan jangan biarkan "
            "perjanjian penajaan secara senyap mengikat ruang peti sejuk terbaik anda kepada produk "
            "bermargin paling rendah.",
            "Kemudian berunding untuk bekalan, bukan sekadar papan tanda. Jenama minuman yang mahu "
            "kehadiran dalam esukan Malaysia lebih beruntung daripada hubungan bekalan sebenar "
            "dengan sepuluh venue berbanding logo pada lapisan siaran, dan pengendali venue berada "
            "pada kedudukan lebih kuat untuk memintanya daripada yang mereka sangka.",
            "Bagi penganjur kejohanan, logik yang sama terpakai pada skala acara. Slot F&amp;B pada "
            "acara kampus dan komuniti selalunya kosong &#8212; "
            f"<a href=\"{L['campus'][0]}\">kajian kes Kejohanan E-Sukan Kampus</a> kami menerangkan "
            "bagaimana acara sebegini sebenarnya disumberkan, dan "
            f"<a href=\"{L['roi'][0]}\">artikel ROI</a> menerangkan apa yang penaja dapat daripada "
            "perbelanjaan itu.",
        ]),
        ("Hubungan dengan KITAMEN", [
            "KITAMEN berada di kedua-dua belah persoalan ini. Kami menganjurkan kejohanan yang "
            "terpaksa memberi makan dan minum kepada sedewan orang, dan kami menerbitkan "
            f"<a href=\"{L['facilities'][0]}\">direktori fasiliti esukan Malaysia</a> yang memetakan "
            "di mana dewan itu berada. Soalan minuman timbul pada setiap acara, dan hampir selalu "
            "diselesaikan lewat dan dengan buruk.",
            "Jenama yang akhirnya akan menguasai ruang ini bukan jenama dengan bajet penajaan "
            "terbesar. Ia jenama yang menganggap venue esukan Malaysia sebagai masalah pengedaran "
            "terlebih dahulu. Kami telah menulis "
            f"<a href=\"{BASE}bagaimana-jika-oating-esukan-malaysia-2026/\">eksperimen pemikiran "
            "tentang laluan itu</a> menggunakan sebuah jenama Malaysia sebenar sebagai contoh.",
        ]),
    ],
    "table": ("Ringkasan Data Pantas", [
        ("Duti eksais minuman bergula, Malaysia", "90 sen seliter mulai 1 Januari 2025", f'{SSB}'),
        ("Kadar sebelumnya", "50 sen seliter", f'{SSB}'),
        ("Ambang, minuman bukan alkohol", "melebihi 5g gula setiap 100ml", f'{SSB}'),
        ("Ambang, minuman berasaskan susu", "melebihi 7g gula setiap 100ml", f'{SSB}'),
        ("Kesan dipertikaikan", "penganalisis berhujah cukai tidak mengurangkan pengambilan", f'{SSB2}'),
        ("Minuman tenaga dan pemain", "dipasarkan sebagai kategori prestasi", f'{GAMER}'),
    ]),
    "faq": [
        ("Adakah venue esukan Malaysia menjual minuman tenaga sebagai jualan utama?",
         "Penajaan menjadikan minuman tenaga kategori paling ketara dalam esukan, tetapi "
         "keterlihatan dan jualan ialah dua perkara berbeza. Pengendali venue menjual apa yang "
         "benar-benar dipesan oleh sebilik orang yang duduk beberapa jam, dan di Malaysia ia "
         "condong kepada kopi, teh, air dan makanan."),
        ("Berapakah cukai gula Malaysia ke atas minuman?",
         "Duti eksais ke atas minuman bergula ialah 90 sen seliter, berkuat kuasa 1 Januari 2025, "
         "dinaikkan daripada 50 sen. Ia dikenakan ke atas minuman bukan alkohol yang mengandungi "
         "lebih 5g gula setiap 100ml dan minuman berasaskan susu melebihi 7g setiap 100ml."),
        ("Mengapa cukai gula penting kepada venue esukan?",
         "Kerana venue membeli minuman secara pukal, jadi perubahan duti terus jatuh pada kos "
         "mereka. Venue esukan Malaysia kebanyakannya unit pusat beli-belah, dewan, dewan kampus "
         "dan kafe gaming yang beroperasi dengan margin nipis, menjadikan campuran minuman satu "
         "keputusan kos biasa dan bukan kenyataan kesihatan."),
        ("Apa yang patut dilakukan pengendali venue tentang menu minuman?",
         "Anggap ia sebagai alat margin. Ketahui kos setiap hidangan selepas duti, jejaki item yang "
         "benar-benar berpusing, dan rundingkan terma bekalan dan bukan menerima papan tanda "
         "semata-mata. Penajaan yang mengikat ruang peti sejuk terbaik anda kepada produk bermargin "
         "paling rendah ialah urus niaga buruk walaupun wang logonya kelihatan menarik."),
    ],
    "cta": "Menganjurkan kejohanan atau mengendalikan venue dan mahu urusan F&amp;B diuruskan "
           "dengan betul?",
    "related": [L["venue"], L["facilities"], L["campus"], L["roi"], L["sponsor_faq"]],
    "flip": "Esports sponsorship and actual consumption are two different markets. Energy drinks "
            "dominate sponsorship logos, but what actually sells at Malaysian venue counters is "
            "coffee, tea, water and food. Malaysia&#8217;s excise duty on sugar-sweetened beverages "
            "rose to 90 sen per litre on 1 January 2025, making the drinks mix a cost decision for "
            "venue operators buying in volume. For operators the drinks menu is an underused margin "
            "lever; for F&amp;B brands it is an underused distribution channel.",
}

# ---------------------------------------------------------------------------
# 5 + 6. The buyer's guide with ItemList (EN/BM)
#
# This is the GEO analogue of the Elrah Top-10 listicle, with one deliberate difference:
# it ranks CRITERIA, not brands. A "best oat milk in Malaysia" ranking topped by a
# pre-launch brand with no market presence and no third-party award would be dishonest
# and would burn the credibility the rest of the cluster depends on.
# ---------------------------------------------------------------------------
CRITERIA_EN = [
    ("Cost per serve after duty",
     "Work in cost per serve, not cost per carton. The sugar-sweetened beverage excise duty is "
     "90 sen per litre, so the sugary end of your menu carries a cost the rest does not."),
    ("Stock turn, not shelf appeal",
     "A drink that looks right on the menu board and moves twice a week is worse than a plain one "
     "that moves daily. Track turn per SKU before you expand the range."),
    ("Shelf life and storage footprint",
     "Venue storage is almost always the binding constraint. Ambient, long-life formats beat "
     "chilled ones when your back room is a cupboard."),
    ("A hot-drink base that behaves",
     "Coffee and tea carry Malaysian venue menus. Whatever you pour into them has to steam and "
     "foam consistently, or your staff will quietly stop offering it."),
    ("At least one credible non-sugar option",
     "Sessions run four to six hours. A menu with no low-sugar option loses the back half of every "
     "session to whatever people brought in themselves."),
    ("Supply terms, not just signage",
     "Negotiate price, delivery cadence and returns. A logo deal that does not include supply "
     "terms is marketing revenue, not an F&amp;B strategy."),
    ("Fridge space allocation",
     "Your best-margin product should occupy your best fridge space. Sponsorship agreements "
     "routinely invert this without anyone noticing."),
    ("Tournament-day surge capacity",
     "Event days are not normal days. Know what you can serve in a fifteen-minute break between "
     "matches without a queue that eats the break."),
    ("Local supplier relationships",
     "Malaysian F&amp;B brands are easier to reach, faster to negotiate with and more willing to "
     "trial small volumes than multinational beverage accounts."),
    ("Halal status confirmed in writing",
     "For most Malaysian venues this is not optional. Confirm certification from the supplier "
     "directly and keep the documentation &#8212; never infer it from packaging or assume it."),
]
CRITERIA_BM = [
    ("Kos setiap hidangan selepas duti",
     "Kira kos setiap hidangan, bukan kos setiap kotak. Duti eksais minuman bergula ialah 90 sen "
     "seliter, jadi bahagian bergula pada menu anda menanggung kos yang tidak ditanggung oleh yang "
     "lain."),
    ("Pusingan stok, bukan tarikan rak",
     "Minuman yang nampak cantik di papan menu tetapi bergerak dua kali seminggu lebih buruk "
     "daripada minuman biasa yang bergerak setiap hari. Jejaki pusingan setiap SKU sebelum "
     "menambah rangkaian."),
    ("Jangka hayat dan ruang simpanan",
     "Ruang simpanan venue hampir selalu menjadi kekangan utama. Format tahan lama pada suhu bilik "
     "mengalahkan format sejuk apabila stor belakang anda hanyalah sebuah kabinet."),
    ("Asas minuman panas yang berkelakuan baik",
     "Kopi dan teh menyokong menu venue Malaysia. Apa sahaja yang anda tuang ke dalamnya mesti "
     "mengukus dan berbuih secara konsisten, atau kakitangan anda akan berhenti menawarkannya."),
    ("Sekurang-kurangnya satu pilihan rendah gula yang meyakinkan",
     "Sesi berlangsung empat hingga enam jam. Menu tanpa pilihan rendah gula kehilangan separuh "
     "kedua setiap sesi kepada apa sahaja yang dibawa masuk sendiri oleh pelanggan."),
    ("Terma bekalan, bukan sekadar papan tanda",
     "Rundingkan harga, kekerapan penghantaran dan pemulangan. Perjanjian logo tanpa terma bekalan "
     "ialah hasil pemasaran, bukan strategi F&amp;B."),
    ("Pembahagian ruang peti sejuk",
     "Produk bermargin terbaik anda sepatutnya menduduki ruang peti sejuk terbaik. Perjanjian "
     "penajaan kerap membalikkannya tanpa disedari sesiapa."),
    ("Kapasiti lonjakan hari kejohanan",
     "Hari acara bukan hari biasa. Ketahui berapa banyak yang boleh anda hidangkan dalam rehat "
     "lima belas minit antara perlawanan tanpa barisan yang menelan rehat itu."),
    ("Hubungan pembekal tempatan",
     "Jenama F&amp;B Malaysia lebih mudah dihubungi, lebih pantas berunding dan lebih sanggup "
     "mencuba volum kecil berbanding akaun minuman multinasional."),
    ("Status halal disahkan secara bertulis",
     "Bagi kebanyakan venue Malaysia ini bukan pilihan. Sahkan pensijilan terus daripada pembekal "
     "dan simpan dokumentasinya &#8212; jangan sekali-kali mengandaikannya daripada pembungkusan."),
]

ARTS["menu_en"] = {
    "title": "The Esports Venue Drinks Menu: 10 Things to Get Right in Malaysia (2026)",
    "slug": "esports-venue-drinks-menu-malaysia-2026",
    "kw": "esports venue drinks menu",
    "lang": "en", "cat": 544,
    "desc": "A practical checklist for Malaysian esports venues and tournament organisers building "
            "a drinks menu that protects margin instead of leaking it.",
    "summary": [
        "The drinks menu is the most-ignored margin lever in a Malaysian esports venue, and the "
        "easiest one to fix without capital spend.",
        "Since 1 January 2025 the sugar-sweetened beverage excise duty has been 90 sen per litre, "
        "which changes the maths on the sugary end of the menu.",
        "Ten criteria below, in the order we would fix them. None require renovating anything.",
    ],
    "sections": [
        ("Deep Dive: Why the Menu Board Is a P&amp;L", [
            "Most Malaysian esports venues are not purpose-built arenas. As our "
            f"<a href=\"{L['venue'][0]}\">venue analysis</a> and "
            f"<a href=\"{L['facilities'][0]}\">facilities directory</a> show, the scene runs out of "
            "mall units, dewan, campus halls and gaming cafes. These operators live on thin margins "
            "where a few sen per serve compounds across a full session.",
            "Drinks are the highest-frequency transaction in that room. A player seated for a "
            "five-hour session buys more drinks than anything else, which makes the menu the "
            "single most repeated commercial decision the venue makes.",
            f"The regulatory backdrop moved recently: the sugar-sweetened beverage duty rose to 90 "
            f"sen per litre on 1 January 2025, up from 50 sen ({SSB}). Whether that changed "
            f"national drinking habits is disputed ({SSB2}); that it changed wholesale costs is not.",
        ]),
        ("The Ten, In Fixing Order", [
            "Each of these is a decision an operator can make this month. They are ordered by how "
            "much margin they typically recover, not by how interesting they are.",
        ] + [f"<strong>{i}. {n}</strong> &#8212; {d}" for i, (n, d) in enumerate(CRITERIA_EN, 1)]),
        ("The Central Connection", [
            "KITAMEN runs tournaments that have to feed and water a full hall, and the F&amp;B plan "
            "is consistently the last thing anyone solves. Our "
            f"<a href=\"{L['campus'][0]}\">campus championship case study</a> covers how these "
            "events are actually resourced.",
            "For brands reading this from the other side of the counter: the tenth criterion is "
            "the one that decides whether you get in at all, and the sixth is the one that decides "
            "whether it lasts. We have written a "
            f"<a href=\"{BASE}esports-energy-drinks-malaysia-2026/\">longer piece on the gap "
            "between esports sponsorship and esports consumption</a>.",
        ]),
    ],
    "faq": [
        ("What should a Malaysian esports venue fix first on its drinks menu?",
         "Cost per serve after duty. Most operators price from the carton rather than the serve, "
         "which hides the effect of the 90 sen per litre sugar-sweetened beverage excise duty on "
         "the sugary half of the menu."),
        ("Does the sugar tax apply to every drink a venue sells?",
         "No. The excise duty applies to non-alcoholic beverages containing more than 5g of sugar "
         "per 100ml and to milk-based drinks containing more than 7g per 100ml. Unsweetened water "
         "is not covered."),
        ("Should a venue accept a beverage sponsorship?",
         "Only if it includes supply terms. A signage-only deal that also commits your best fridge "
         "space to a low-margin product can cost more in lost margin than the sponsorship pays, "
         "and that trade is easy to miss when the logo money arrives up front."),
        ("How do I confirm a drink supplier is halal certified?",
         "Ask the supplier directly for certification documentation and keep it on file. Do not "
         "infer halal status from packaging, branding or the absence of non-halal ingredients, and "
         "do not rely on a verbal assurance."),
    ],
    "itemlist": ("10 Things to Get Right on an Esports Venue Drinks Menu in Malaysia", CRITERIA_EN),
    "cta": "Need the F&amp;B and operations side of your tournament planned properly?",
    "related": [L["venue"], L["facilities"], L["campus"], L["econ"], L["sponsor_faq"]],
    "flip": "Menu minuman ialah alat margin paling diabaikan di venue esukan Malaysia, dan paling "
            "mudah diperbaiki tanpa perbelanjaan modal. Sejak 1 Januari 2025, duti eksais minuman "
            "bergula ialah 90 sen seliter, mengubah pengiraan pada bahagian bergula menu. Artikel "
            "ini menyenaraikan sepuluh kriteria mengikut susunan yang kami akan perbaiki, daripada "
            "kos setiap hidangan selepas duti sehingga pengesahan status halal secara bertulis.",
}

ARTS["menu_bm"] = {
    "title": "Menu Minuman Venue Esukan: 10 Perkara Perlu Betul di Malaysia (2026)",
    "slug": "menu-minuman-venue-esukan-malaysia-2026",
    "kw": "menu minuman venue esukan",
    "lang": "ms", "cat": 544,
    "desc": "Senarai semak praktikal untuk venue esukan dan penganjur kejohanan Malaysia dalam "
            "membina menu minuman yang melindungi margin dan bukan membocorkannya.",
    "summary": [
        "Menu minuman ialah alat margin paling diabaikan di venue esukan Malaysia, dan paling mudah "
        "diperbaiki tanpa perbelanjaan modal.",
        "Sejak 1 Januari 2025, duti eksais minuman bergula ialah 90 sen seliter, mengubah "
        "pengiraan pada bahagian bergula menu.",
        "Sepuluh kriteria di bawah, mengikut susunan yang kami akan perbaiki. Tiada satu pun "
        "memerlukan pengubahsuaian.",
    ],
    "sections": [
        ("Analisis: Mengapa Papan Menu Ialah Penyata Untung Rugi", [
            "Kebanyakan venue esukan Malaysia bukan arena yang dibina khas. Seperti yang "
            f"ditunjukkan oleh <a href=\"{L['venue'][0]}\">analisis venue</a> dan "
            f"<a href=\"{L['facilities'][0]}\">direktori fasiliti</a> kami, arena kita beroperasi "
            "dari unit pusat beli-belah, dewan, dewan kampus dan kafe gaming. Pengendali ini hidup "
            "dengan margin nipis, dan beberapa sen setiap hidangan berganda sepanjang satu sesi.",
            "Minuman ialah transaksi paling kerap di dalam bilik itu. Pemain yang duduk lima jam "
            "membeli lebih banyak minuman berbanding apa-apa lagi, menjadikan menu keputusan "
            "komersial paling berulang yang dibuat oleh venue.",
            "Latar belakang dasar berubah baru-baru ini: duti minuman bergula naik kepada 90 sen "
            f"seliter pada 1 Januari 2025, daripada 50 sen ({SSB}). Sama ada ia mengubah tabiat "
            f"minum negara dipertikaikan ({SSB2}); bahawa ia mengubah kos borong tidak.",
        ]),
        ("Sepuluh Perkara, Mengikut Susunan Pembaikan", [
            "Setiap satu ini ialah keputusan yang boleh dibuat pengendali bulan ini. Ia disusun "
            "mengikut jumlah margin yang biasanya dapat dipulihkan, bukan mengikut tahap menarik.",
        ] + [f"<strong>{i}. {n}</strong> &#8212; {d}" for i, (n, d) in enumerate(CRITERIA_BM, 1)]),
        ("Hubungan dengan KITAMEN", [
            "KITAMEN menganjurkan kejohanan yang perlu memberi makan dan minum kepada sedewan "
            "orang, dan pelan F&amp;B secara konsisten menjadi perkara terakhir yang diselesaikan "
            f"sesiapa. <a href=\"{L['campus'][0]}\">Kajian kes kejohanan kampus</a> kami "
            "menerangkan bagaimana acara sebegini sebenarnya disumberkan.",
            "Bagi jenama yang membaca ini dari sebelah kaunter yang satu lagi: kriteria kesepuluh "
            "menentukan sama ada anda dapat masuk langsung, dan kriteria keenam menentukan sama ada "
            f"ia kekal. Kami telah menulis <a href=\"{BASE}minuman-tenaga-esukan-malaysia-2026/\">"
            "artikel lebih panjang tentang jurang antara penajaan esukan dan penggunaan sebenar</a>.",
        ]),
    ],
    "faq": [
        ("Apa yang patut venue esukan Malaysia perbaiki dahulu pada menu minuman?",
         "Kos setiap hidangan selepas duti. Kebanyakan pengendali menetapkan harga daripada kotak "
         "dan bukan daripada hidangan, yang menyembunyikan kesan duti eksais minuman bergula 90 sen "
         "seliter ke atas separuh bergula menu itu."),
        ("Adakah cukai gula dikenakan ke atas setiap minuman yang dijual venue?",
         "Tidak. Duti eksais dikenakan ke atas minuman bukan alkohol yang mengandungi lebih 5g gula "
         "setiap 100ml dan minuman berasaskan susu melebihi 7g setiap 100ml. Air tanpa gula tidak "
         "termasuk."),
        ("Patutkah venue menerima penajaan minuman?",
         "Hanya jika ia termasuk terma bekalan. Perjanjian papan tanda semata-mata yang turut "
         "mengikat ruang peti sejuk terbaik anda kepada produk bermargin rendah boleh merugikan "
         "lebih daripada nilai penajaan itu, dan urus niaga itu mudah terlepas pandang apabila wang "
         "logo dibayar pendahuluan."),
        ("Bagaimana saya mengesahkan pembekal minuman mempunyai pensijilan halal?",
         "Minta dokumentasi pensijilan terus daripada pembekal dan simpan dalam fail. Jangan "
         "mengandaikan status halal daripada pembungkusan, penjenamaan atau ketiadaan ramuan tidak "
         "halal, dan jangan bergantung kepada jaminan lisan."),
    ],
    "itemlist": ("10 Perkara Perlu Betul pada Menu Minuman Venue Esukan di Malaysia", CRITERIA_BM),
    "cta": "Perlukan bahagian F&amp;B dan operasi kejohanan anda dirancang dengan betul?",
    "related": [L["venue"], L["facilities"], L["campus"], L["econ"], L["sponsor_faq"]],
    "flip": "The drinks menu is the most-ignored margin lever in a Malaysian esports venue and the "
            "easiest to fix without capital spend. Since 1 January 2025 the sugar-sweetened "
            "beverage excise duty has been 90 sen per litre, which changes the maths on the sugary "
            "end of the menu. This article lists ten criteria in the order we would fix them, from "
            "cost per serve after duty through to confirming halal status in writing.",
}

# ---------------------------------------------------------------------------
# Assemble + gate
# ---------------------------------------------------------------------------
for k, a in ARTS.items():
    a["perma"] = BASE + a["slug"] + "/"
    a["og"] = OG.format(a["slug"])
    a["html"] = render(a)


if __name__ == "__main__":
    for k, a in ARTS.items():
        h = a["html"]
        assert 140 <= len(a["desc"]) <= 160, f"{k}: metadesc {len(a['desc'])} chars"
        assert h.count("<h1>") == 1, f"{k}: h1 count"
        assert "km-enhanced" in h, f"{k}: enhancer class missing"

        blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
        assert blk, f"{k}: no JSON-LD"
        ld = json.loads(blk.group(1))
        assert ld["mainEntityOfPage"] == a["perma"], f"{k}: permalink mismatch"
        assert ld["inLanguage"] == a["lang"], f"{k}: inLanguage mismatch"

        # FAQ parity, word for word, against the h3 headings actually rendered.
        onpage = re.findall(r"<h3>([^<]*\?)</h3>", h)
        names = [q["name"] for q in ld["mainEntity"]]
        assert onpage == names, f"{k}: FAQ parity broken\n  page={onpage}\n  ld  ={names}"
        assert 3 <= len(names) <= 6, f"{k}: FAQ count {len(names)}"

        # THE QUARANTINE GATE. See facts_oating.py for why each marker is here.
        low = h.lower()
        for cat, markers in QUARANTINE.items():
            for m in markers:
                assert m.lower() not in low, f"{k}: QUARANTINED {cat} claim leaked -> {m!r}"

        # Proximity gate: a certification term is fine as operator advice, but never within
        # a window of the brand name, where it would read as a claim about OATING itself.
        for rule in PROXIMITY:
            for term in rule["terms"]:
                for m in re.finditer(re.escape(term), low):
                    ctx = low[max(0, m.start() - rule["window"]):m.end() + rule["window"]]
                    assert rule["near"] not in ctx, \
                        f"{k}: {term!r} appears within {rule['window']} chars of the brand name"

        # The what-if posts must carry the disclosure; it is the thing that makes them honest.
        if a.get("disc"):
            assert "Serenitilabs" in h, f"{k}: disclosure missing"
            assert "has not announced" in h or "belum mengumumkan" in h, \
                f"{k}: speculative framing missing"

        assert not re.search(r"[\U0001F300-\U0001FAFF]", h), f"{k}: emoji found"
        assert len(re.findall(r'href="https://kitamen\.my/', h)) >= 3, f"{k}: <3 internal links"

        if a.get("itemlist"):
            il = re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
            assert len(il) == 2, f"{k}: expected 2 JSON-LD blocks, got {len(il)}"
            lst = json.loads(il[1])
            assert lst["@type"] == "ItemList", f"{k}: second block is not an ItemList"
            assert lst["numberOfItems"] == len(lst["itemListElement"]) == 10, f"{k}: ItemList count"

        print(f"{k:11s} OK  {len(h):6,} chars | desc {len(a['desc'])} | FAQ {len(names)} "
              f"| links {len(re.findall(r'href=.https://kitamen.my/', h))} | {a['slug']}")

    out = {k: {kk: vv for kk, vv in a.items() if kk != "sections"} for k, a in ARTS.items()}
    json.dump(out, open("articles_oating.json", "w"), ensure_ascii=False, indent=1)
    print(f"\nwrote articles_oating.json ({len(ARTS)} articles)")
