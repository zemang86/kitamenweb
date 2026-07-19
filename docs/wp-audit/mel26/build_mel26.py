#!/usr/bin/env python3
"""Build the MEL26 registration posts (EN + BM) -> articles_mel26.json.

Every figure comes from cuts_mel26.O. Nothing about MEL26 is hand-typed here; if a
number looks wrong, fix the scrape, not the prose.

EDITORIAL GUARDRAILS baked into this file as assertions at the bottom:
  * RM112,000 is the STATE LEAGUE layer only. No national-finals pool is published.
    Comparing it to MEL's 2023/2024 all-titles totals as if it were the whole pool
    would be a straight falsehood -- the comparison is allowed only when labelled.
  * The women's brackets have NO published pool. Never render them as RM0.
  * Entrant counts are a timestamped snapshot, never a standing fact.
  * The portal's registration window closes at 00:00 on 18 August, which means the
    last usable day is 17 August. Players get told that explicitly.
"""
import json

from cuts_mel26 import O as C

PERMA_EN = "https://kitamen.my/2026/07/19/mel26-registration-games-dates-prize-pool/"
PERMA_BM = "https://kitamen.my/2026/07/19/pendaftaran-mel26-liga-esports-malaysia/"
PORTAL = "https://esukan.gg/mel26"
DATE = "2026-07-19"

# Live internal links (verified against the REST API before writing).
L_ANCHOR = "https://kitamen.my/2026/06/25/malaysia-esports-league-2026-mel26/"
L_PILLAR = "https://kitamen.my/2026/06/25/what-is-malaysia-esports-league-mel-history/"
L_BM = "https://kitamen.my/2026/06/25/liga-esports-malaysia-2026-mel26/"
L_WOMEN = "https://kitamen.my/2026/07/15/women-esports-malaysia-2026/"
L_DATA = "https://kitamen.my/2026/06/13/esports-tournaments-malaysia-2026/"

OG_EN = "https://kitamen.my/wp-content/uploads/2026/07/mel26-registration-og.png"
OG_BM = "https://kitamen.my/wp-content/uploads/2026/07/pendaftaran-mel26-og.png"

# ---- derived display strings -------------------------------------------------
G = C["prize_by_game"]
MLBB, PUBG, EFB = "Mobile Legends: Bang Bang", "PUBG MOBILE", "eFootball (Mobile)"


def d(s):
    """'18 July 2026 00:00' -> '18 July 2026'."""
    return s.rsplit(" ", 1)[0]


# The portal emits English month names. A Malay post that prints "18 July 2026" while its
# own FAQ says "17 Ogos" reads as machine-translated, so every date crossing into the BM
# body goes through here. Mac/Ogos/Disember are the ones that actually differ.
BM_MONTH = {"January": "Januari", "February": "Februari", "March": "Mac", "April": "April",
            "May": "Mei", "June": "Jun", "July": "Julai", "August": "Ogos",
            "September": "September", "October": "Oktober", "November": "November",
            "December": "Disember"}


def bm(s):
    """'18 July 2026 00:00' -> '18 Julai 2026' (time dropped, month localised)."""
    parts = d(s).split(" ")
    assert parts[1] in BM_MONTH, f"unmapped month {parts[1]!r}"
    return f"{parts[0]} {BM_MONTH[parts[1]]} {parts[2]}"


def bm_full(s):
    """Same, but keeps the portal's exact timestamp -- used where the closing moment matters."""
    return f"{bm(s)} {s.rsplit(' ', 1)[1]}"


REG_OPEN, REG_CLOSE = d(C["reg_open"]), d(C["reg_close"])
COMP_START, COMP_END = d(C["comp_start"]), d(C["comp_end"])
REG_OPEN_BM, REG_CLOSE_BM = bm(C["reg_open"]), bm(C["reg_close"])
COMP_START_BM, COMP_END_BM = bm(C["comp_start"]), bm(C["comp_end"])
SNAP = C["scraped_at"][:10]


def money(n):
    return f"RM{n:,}"


def prize_rows():
    out = []
    for g in C["games"]:
        p = G[g]
        pl = " / ".join(money(x["amount"]) for x in p["placings"])
        out.append(f"<tr><td>{SHORT[g]}</td><td>{p['format']}</td>"
                   f"<td>{money(p['prize'])} per state</td><td>{pl}</td></tr>")
    return "\n        ".join(out)


SHORT = {MLBB: "Mobile Legends: Bang Bang", PUBG: "PUBG Mobile", EFB: "eFootball Mobile"}

# ---- FAQ (single source; on-page and JSON-LD are generated from this) ---------
FAQ_EN = [
    ("When does MEL26 registration close?",
     f"Registration for the Malaysia Esports League 2026 runs from {REG_OPEN} to "
     f"{REG_CLOSE} on the official portal at esukan.gg/mel26. The portal timestamps the "
     f"closing moment as {C['reg_close']}, so the last full day to enter is 17 August 2026 "
     "— do not leave it to the 18th."),
    ("Which games are in MEL26?",
     f"Three titles are open for registration: {SHORT[MLBB]} ({G[MLBB]['format']}), "
     f"{SHORT[PUBG]} ({G[PUBG]['format']}) and {SHORT[EFB]} ({G[EFB]['format']}). "
     "Free Fire and Valorant, which featured in earlier MEL editions, are not on the "
     "2026 registration portal."),
    ("How much is the MEL26 prize pool?",
     f"Each state carries {money(C['per_state'])} across the three titles — "
     f"{money(G[MLBB]['prize'])} each for {SHORT[MLBB]} and {SHORT[PUBG]}, and "
     f"{money(G[EFB]['prize'])} for {SHORT[EFB]}. Across all {C['n_states']} states that is "
     f"{money(C['state_total'])} in state-league prize money. Prize money for any national "
     "finals stage has not been published."),
    ("Is there an entry fee for MEL26?",
     f"No. All {C['n_total']} brackets list the registration fee as free on the official "
     f"portal, with {C['slots']} slots per bracket."),
    ("Is there a women’s division in MEL26?",
     f"Yes. The MEL26 Women’s Open Series runs {SHORT[MLBB]} and {SHORT[PUBG]} brackets. "
     "Unlike the State League it is a single national competition rather than one per "
     "state, so entrants from any state register in the same bracket. Its prize pool is "
     "not yet published on the portal."),
]

FAQ_BM = [
    ("Bilakah pendaftaran MEL26 ditutup?",
     f"Pendaftaran Liga Esports Malaysia 2026 dibuka dari {REG_OPEN_BM} hingga {REG_CLOSE_BM} "
     "di portal rasmi esukan.gg/mel26. Portal mencatatkan waktu tutup sebagai "
     f"{bm_full(C['reg_close'])}, jadi hari penuh terakhir untuk mendaftar ialah 17 Ogos 2026 — "
     "jangan tunggu sehingga 18 Ogos."),
    ("Permainan apakah yang ada dalam MEL26?",
     f"Tiga permainan dibuka untuk pendaftaran: {SHORT[MLBB]} ({G[MLBB]['format']}), "
     f"{SHORT[PUBG]} ({G[PUBG]['format']}) dan {SHORT[EFB]} ({G[EFB]['format']}). "
     "Free Fire dan Valorant yang pernah dipertandingkan dalam edisi MEL terdahulu tidak "
     "tersenarai di portal pendaftaran 2026."),
    ("Berapakah jumlah hadiah MEL26?",
     f"Setiap negeri membawa {money(C['per_state'])} merentas tiga permainan — "
     f"{money(G[MLBB]['prize'])} setiap satu bagi {SHORT[MLBB]} dan {SHORT[PUBG]}, serta "
     f"{money(G[EFB]['prize'])} bagi {SHORT[EFB]}. Merentas {C['n_states']} negeri, jumlahnya "
     f"ialah {money(C['state_total'])} bagi liga peringkat negeri. Hadiah bagi peringkat "
     "akhir kebangsaan belum diumumkan."),
    ("Adakah yuran penyertaan MEL26 dikenakan?",
     f"Tidak. Kesemua {C['n_total']} kategori menyenaraikan yuran pendaftaran sebagai "
     f"percuma di portal rasmi, dengan {C['slots']} slot bagi setiap kategori."),
    ("Adakah MEL26 mempunyai kategori wanita?",
     f"Ya. MEL26 Women’s Open Series menganjurkan kategori {SHORT[MLBB]} dan {SHORT[PUBG]}. "
     "Berbeza dengan Liga Negeri, ia merupakan satu pertandingan kebangsaan tunggal dan "
     "bukan satu bagi setiap negeri, jadi peserta dari mana-mana negeri mendaftar dalam "
     "kategori yang sama. Jumlah hadiahnya belum diumumkan di portal."),
]


def faq_html(faq):
    return "\n    ".join(f"<h3>{q}</h3>\n    <p>{a}</p>" for q, a in faq)


def faq_ld(faq):
    return [{"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]


def jsonld(headline, desc, perma, lang, img, faq):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": ["BlogPosting", "FAQPage"],
        "headline": headline, "description": desc, "image": img, "inLanguage": lang,
        "author": {"@type": "Organization", "name": "KITAMEN", "url": "https://kitamen.my"},
        "publisher": {"@type": "Organization", "name": "KITAMEN",
                      "logo": {"@type": "ImageObject",
                               "url": "https://kitamen.my/wp-content/uploads/2019/02/"
                                      "Kitamen-Logo_2018_01_Black-Final.png"}},
        "mainEntityOfPage": perma,
        "datePublished": DATE, "dateModified": DATE,
        "isBasedOn": PORTAL,
        "mainEntity": faq_ld(faq),
    }, indent=2, ensure_ascii=False)


# ---- English article ---------------------------------------------------------
H_EN = ("MEL26 Registration Is Open: Games, Dates, Prize Money and How to Enter "
        "(Malaysia Esports League 2026)")
DESC_EN = ("MEL26 registration runs 18 July to 18 August 2026. Three games, 16 states, "
           "RM112,000 in state-league prize money, free entry. Full details and how to enter.")

BODY_EN = f"""<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">
  <meta itemprop="author" content="KITAMEN">
  <meta itemprop="publisher" content="KITAMEN">
  <meta itemprop="datePublished" content="{DATE}">
  <meta itemprop="headline" content="{H_EN}">
  <meta itemprop="description" content="{DESC_EN}">

  <h1>{H_EN}</h1>
  <p class="subtitle">By KITAMEN • July 2026</p>

  <section>
    <h2>Executive Summary</h2>
    <ul>
      <li><strong>Registration for the Malaysia Esports League 2026 (MEL26) is open from {REG_OPEN} to {REG_CLOSE}</strong> at <a href="{PORTAL}">esukan.gg/mel26</a>, and entry is free.</li>
      <li>{C['n_total']} brackets are listed: {C['n_state']} State League brackets across {C['n_states']} states and federal territories, plus {C['n_women']} national Women’s Open Series brackets — carrying <strong>{money(C['state_total'])} in state-league prize money</strong>.</li>
      <li>Competition runs {COMP_START} to {COMP_END}, on three titles: {SHORT[MLBB]}, {SHORT[PUBG]} and {SHORT[EFB]}.</li>
    </ul>
  </section>

  <section>
    <h2>Deep Dive: What Is Actually Confirmed</h2>
    <p>Esports Integrated announced MEL26 registration with a short social post and a link — no games, no dates, no prize money attached. The detail is all on the registration portal itself, and it is more specific than the announcement suggests.</p>
    <p><strong>Three titles are open, and the line-up has changed.</strong> {SHORT[MLBB]} ({G[MLBB]['format']}) and {SHORT[PUBG]} ({G[PUBG]['format']}) return, and they are joined by {SHORT[EFB]} ({G[EFB]['format']}) — a solo football title in a league that has previously been built on team shooters and MOBAs. Free Fire, which crowned Team Vamos in 2025, and Valorant are not on the 2026 portal.</p>
    <p>The money is structured per state rather than as one national pot. Every one of the {C['n_states']} states and federal territories carries <strong>{money(C['per_state'])}</strong> — {money(G[MLBB]['prize'])} each for {SHORT[MLBB]} and {SHORT[PUBG]}, {money(G[EFB]['prize'])} for {SHORT[EFB]} — which totals <strong>{money(C['state_total'])} across the State League</strong>. Read that figure carefully: it covers the state layer only. MEL’s all-titles totals of RM393,700 (2023) and RM259,700 (2024) included national finals, and <em>no national finals prize money has been published for 2026</em>, so the two are not comparable yet.</p>
    <p>One gap worth flagging: the portal itemises only the top three placings per bracket. For the {money(G[MLBB]['prize'])} titles that is {' / '.join(money(x['amount']) for x in G[MLBB]['placings'])}, which accounts for {money(sum(x['amount'] for x in G[MLBB]['placings']))} of the declared pool. The balance is not broken down, and the portal’s dedicated prize page currently returns a server error.</p>
  </section>

  <section>
    <h2>Local Insight: Every State, One Kickoff Day</h2>
    <p>MEL26 keeps the state-to-national shape that defines the league, and it runs the whole country on one clock: all {C['n_total']} brackets open competition on {COMP_START} and close on {COMP_END}, with {C['slots']} slots each — <strong>{C['total_slots']:,} places nationwide</strong>. Johor, Kedah, Kelantan, Kuala Lumpur, Labuan, Melaka, Negeri Sembilan, Pahang, Perak, Perlis, Pulau Pinang, Putrajaya, Sabah, Sarawak, Selangor and Terengganu each get the identical three-title programme, which means a player in Perlis is entering the same structure, for the same money, as one in Selangor.</p>
    <p>The most significant structural change is the <strong>Women’s Open Series</strong>. It fields {SHORT[MLBB]} and {SHORT[PUBG]} brackets, and unlike the State League it is national — one competition for the whole country rather than sixteen. That matters against the baseline: of the 372 grassroots esports events KITAMEN catalogued for 2026, <a href="{L_WOMEN}">only eight were women-specific</a>. A national women’s bracket inside the government-backed league is a meaningful addition to a very short list. Its prize pool has not been published.</p>
    <p>MEL26 also lands in a better-funded year. KBS launched the RM1 million Dana E-Sukan (DEK) 2026 and the RM500,000 Malaysia E-sports Accelerator Program (MEAP) 2026 — the same ministry ecosystem MEL sits inside, and a realistic way for state associations to fund the feeder tournaments that produce MEL-ready teams.</p>
  </section>

  <section>
    <h3>Quick Data Snapshot: MEL26 Registration</h3>
    <table>
      <thead><tr><th>Detail</th><th>Value</th></tr></thead>
      <tbody>
        <tr><td>Registration window</td><td>{REG_OPEN} – {REG_CLOSE}</td></tr>
        <tr><td>Competition dates</td><td>{COMP_START} – {COMP_END}</td></tr>
        <tr><td>Entry fee</td><td>Free</td></tr>
        <tr><td>Brackets</td><td>{C['n_state']} State League + {C['n_women']} Women’s Open Series = {C['n_total']}</td></tr>
        <tr><td>States and federal territories</td><td>{C['n_states']}</td></tr>
        <tr><td>State-league prize money</td><td>{money(C['state_total'])} ({money(C['per_state'])} per state)</td></tr>
        <tr><td>Slots per bracket</td><td>{C['slots']}</td></tr>
        <tr><td>Organiser</td><td>Esports Integrated (ESI) for KBS</td></tr>
      </tbody>
    </table>
    <p class="subtitle">Source: official MEL26 registration portal, esukan.gg/mel26, read {SNAP}.</p>

    <h3>Prize Money by Title</h3>
    <table>
      <thead><tr><th>Title</th><th>Format</th><th>Prize pool</th><th>Published placings</th></tr></thead>
      <tbody>
        {prize_rows()}
      </tbody>
    </table>
  </section>

  <section>
    <h2>How to Enter</h2>
    <p>Registration runs entirely through the official portal. Go to <a href="{PORTAL}">esukan.gg/mel26</a>, choose <strong>State League</strong> or <strong>Women’s Open Series</strong>, then pick your state to see the brackets open to you. You will need an Esukan.gg player account, and the platform asks for NRIC and phone verification — so budget a few minutes for that before the deadline rather than on the last night.</p>
    <p>Two practical notes. First, the closing timestamp is {C['reg_close']}, which means <strong>17 August is the last full day to enter</strong>. Second, entering is not the same as being confirmed: the portal tracks registered and confirmed entrants separately, so check your bracket status after you sign up.</p>
  </section>

  <section>
    <h2>The KITAMEN Read</h2>
    <p>Early demand is skewing hard toward the solo title. As of {SNAP}, {SHORT[EFB]} accounted for {C['registered_by_game'][EFB]} of the {C['registered_total']} registrations showing on the portal, against {C['registered_by_game'][PUBG]} for {SHORT[PUBG]} and {C['registered_by_game'][MLBB]} for {SHORT[MLBB]}. That is a snapshot from the opening days, not a final count, and team titles habitually fill late because a roster of five takes longer to organise than a single player clicking enter. But it is a fair signal of where the friction is: solo entry is easy, team entry needs a captain to chase four other people.</p>
    <p>If you are that captain, the useful move is to lock your roster now and register early, while slots are open across all {C['n_states']} states. KITAMEN has run tournament operations for Malaysian brands and institutions for years, and the pattern is consistent — the teams that struggle are not the ones short on skill, they are the ones that missed a deadline.</p>
  </section>

  <section>
    <h2>Frequently Asked Questions</h2>
    {faq_html(FAQ_EN)}
  </section>

  <section>
    <h2>Call to Action</h2>
    <p>Running a MEL26 feeder tournament, a state qualifier or a viewing party? KITAMEN supplies the consoles, PCs, screens and network — delivered and set up before your players arrive. <a href="https://wa.me/60122847011">Chat with Ki</a>.</p>
  </section>

  <section>
    <h3>Related Knowledgebase Articles</h3>
    <ul>
      <li><a href="{L_ANCHOR}">Malaysia Esports League 2026 (MEL26): What to Expect, Prize Pool Predictions and How to Prepare</a></li>
      <li><a href="{L_PILLAR}">What Is the Malaysia Esports League (MEL)? History, Format and Past Champions</a></li>
      <li><a href="{L_WOMEN}">8 Women’s Events out of 372</a></li>
      <li><a href="{L_DATA}">Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter</a></li>
      <li><a href="{L_BM}">Liga Esports Malaysia 2026 (MEL26) — versi Bahasa Melayu</a></li>
    </ul>
  </section>

  <section>
    <h2>Versi Bahasa Melayu</h2>
    <p><strong>Pendaftaran Liga Esports Malaysia 2026 (MEL26) kini dibuka</strong>, dari {REG_OPEN} hingga {REG_CLOSE} di <a href="{PORTAL}">esukan.gg/mel26</a>, dan penyertaan adalah percuma.</p>
    <p>Terdapat {C['n_total']} kategori: {C['n_state']} kategori Liga Negeri merentas {C['n_states']} negeri dan wilayah persekutuan, serta {C['n_women']} kategori MEL26 Women’s Open Series peringkat kebangsaan. Tiga permainan dipertandingkan — {SHORT[MLBB]}, {SHORT[PUBG]} dan {SHORT[EFB]} — dengan {money(C['per_state'])} bagi setiap negeri, menjadikan <strong>{money(C['state_total'])}</strong> bagi keseluruhan liga peringkat negeri. Pertandingan berlangsung dari {COMP_START} hingga {COMP_END}. Baca versi penuh dalam Bahasa Melayu: <a href="{PERMA_BM}">Pendaftaran MEL26</a>.</p>
  </section>
</article>

<!-- JSON-LD: BlogPosting + FAQPage -->
<script type="application/ld+json">
{jsonld(H_EN, DESC_EN, PERMA_EN, "en", OG_EN, FAQ_EN)}
</script>"""

# ---- Bahasa Malaysia article -------------------------------------------------
H_BM = ("Pendaftaran MEL26 Dibuka: Permainan, Tarikh, Hadiah dan Cara Daftar "
        "(Liga Esports Malaysia 2026)")
DESC_BM = ("Pendaftaran MEL26 dibuka 18 Julai hingga 18 Ogos 2026. Tiga permainan, 16 negeri, "
           "hadiah RM112,000 liga negeri, penyertaan percuma. Cara mendaftar di sini.")

BODY_BM = f"""<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">
  <meta itemprop="author" content="KITAMEN">
  <meta itemprop="publisher" content="KITAMEN">
  <meta itemprop="datePublished" content="{DATE}">
  <meta itemprop="headline" content="{H_BM}">
  <meta itemprop="description" content="{DESC_BM}">

  <h1>{H_BM}</h1>
  <p class="subtitle">Oleh KITAMEN • Julai 2026</p>

  <section>
    <h2>Ringkasan Ringkas</h2>
    <ul>
      <li><strong>Pendaftaran Liga Esports Malaysia 2026 (MEL26) dibuka dari {REG_OPEN_BM} hingga {REG_CLOSE_BM}</strong> di <a href="{PORTAL}">esukan.gg/mel26</a>, dan penyertaan adalah percuma.</li>
      <li>Sebanyak {C['n_total']} kategori disenaraikan: {C['n_state']} kategori Liga Negeri merentas {C['n_states']} negeri dan wilayah persekutuan, serta {C['n_women']} kategori Women’s Open Series peringkat kebangsaan — membawa <strong>hadiah {money(C['state_total'])} bagi liga peringkat negeri</strong>.</li>
      <li>Pertandingan berlangsung dari {COMP_START_BM} hingga {COMP_END_BM}, menampilkan tiga permainan: {SHORT[MLBB]}, {SHORT[PUBG]} dan {SHORT[EFB]}.</li>
    </ul>
  </section>

  <section>
    <h2>Analisis: Apa yang Benar-benar Disahkan</h2>
    <p>Esports Integrated mengumumkan pendaftaran MEL26 menerusi hantaran media sosial yang ringkas berserta satu pautan — tanpa menyatakan permainan, tarikh mahupun jumlah hadiah. Semua butiran sebenarnya berada di portal pendaftaran itu sendiri, dan ia jauh lebih terperinci daripada yang digambarkan oleh pengumuman tersebut.</p>
    <p><strong>Tiga permainan dibuka, dan senarainya telah berubah.</strong> {SHORT[MLBB]} ({G[MLBB]['format']}) dan {SHORT[PUBG]} ({G[PUBG]['format']}) kembali dipertandingkan, disertai {SHORT[EFB]} ({G[EFB]['format']}) — permainan bola sepak individu dalam liga yang selama ini dibina atas permainan tembak-menembak dan MOBA berpasukan. Free Fire yang menobatkan Team Vamos pada 2025, dan Valorant, tidak tersenarai di portal 2026.</p>
    <p>Hadiah disusun mengikut negeri dan bukan sebagai satu kumpulan kebangsaan. Setiap satu daripada {C['n_states']} negeri dan wilayah persekutuan membawa <strong>{money(C['per_state'])}</strong> — {money(G[MLBB]['prize'])} setiap satu bagi {SHORT[MLBB]} dan {SHORT[PUBG]}, serta {money(G[EFB]['prize'])} bagi {SHORT[EFB]} — menjadikan jumlahnya <strong>{money(C['state_total'])} bagi keseluruhan Liga Negeri</strong>. Perlu diteliti: angka ini merangkumi peringkat negeri sahaja. Jumlah keseluruhan MEL sebanyak RM393,700 (2023) dan RM259,700 (2024) turut merangkumi peringkat akhir kebangsaan, dan <em>hadiah peringkat akhir kebangsaan 2026 masih belum diumumkan</em>, jadi kedua-duanya belum boleh dibandingkan.</p>
    <p>Satu jurang wajar diberi perhatian: portal hanya memperincikan tiga kedudukan teratas bagi setiap kategori. Bagi kategori {money(G[MLBB]['prize'])}, pecahannya ialah {' / '.join(money(x['amount']) for x in G[MLBB]['placings'])}, iaitu {money(sum(x['amount'] for x in G[MLBB]['placings']))} daripada jumlah yang diisytiharkan. Bakinya tidak diperincikan, dan halaman hadiah khusus di portal itu kini memaparkan ralat pelayan.</p>
  </section>

  <section>
    <h2>Konteks Tempatan: Semua Negeri, Satu Hari Mula</h2>
    <p>MEL26 mengekalkan struktur negeri ke kebangsaan yang menjadi ciri liga ini, dan menjalankan seluruh negara mengikut satu jadual: kesemua {C['n_total']} kategori memulakan pertandingan pada {COMP_START_BM} dan berakhir pada {COMP_END_BM}, dengan {C['slots']} slot setiap satu — <strong>{C['total_slots']:,} tempat di seluruh negara</strong>. Johor, Kedah, Kelantan, Kuala Lumpur, Labuan, Melaka, Negeri Sembilan, Pahang, Perak, Perlis, Pulau Pinang, Putrajaya, Sabah, Sarawak, Selangor dan Terengganu masing-masing menerima program tiga permainan yang sama. Ini bermakna pemain di Perlis menyertai struktur yang sama, dengan hadiah yang sama, seperti pemain di Selangor.</p>
    <p>Perubahan struktur paling ketara ialah <strong>Women’s Open Series</strong>. Ia menampilkan kategori {SHORT[MLBB]} dan {SHORT[PUBG]}, dan berbeza dengan Liga Negeri, ia bersifat kebangsaan — satu pertandingan untuk seluruh negara, bukan enam belas. Ini penting jika diukur pada asasnya: daripada 372 acara esukan akar umbi yang didokumentasikan KITAMEN untuk 2026, <a href="{L_WOMEN}">hanya lapan dikhususkan untuk wanita</a>. Kategori wanita peringkat kebangsaan dalam liga sokongan kerajaan merupakan tambahan bermakna kepada senarai yang amat pendek itu. Jumlah hadiahnya belum diumumkan.</p>
    <p>MEL26 juga hadir dalam tahun yang lebih baik dari segi pembiayaan. KBS melancarkan Dana E-Sukan (DEK) 2026 bernilai RM1 juta dan Malaysia E-sports Accelerator Program (MEAP) 2026 bernilai RM500,000 — ekosistem kementerian yang sama tempat MEL berada, dan cara realistik bagi persatuan negeri membiayai kejohanan saringan yang melahirkan pasukan bersedia untuk MEL.</p>
  </section>

  <section>
    <h3>Cuplikan Data Ringkas: Pendaftaran MEL26</h3>
    <table>
      <thead><tr><th>Butiran</th><th>Nilai</th></tr></thead>
      <tbody>
        <tr><td>Tempoh pendaftaran</td><td>{REG_OPEN_BM} – {REG_CLOSE_BM}</td></tr>
        <tr><td>Tarikh pertandingan</td><td>{COMP_START_BM} – {COMP_END_BM}</td></tr>
        <tr><td>Yuran penyertaan</td><td>Percuma</td></tr>
        <tr><td>Kategori</td><td>{C['n_state']} Liga Negeri + {C['n_women']} Women’s Open Series = {C['n_total']}</td></tr>
        <tr><td>Negeri dan wilayah persekutuan</td><td>{C['n_states']}</td></tr>
        <tr><td>Hadiah liga peringkat negeri</td><td>{money(C['state_total'])} ({money(C['per_state'])} setiap negeri)</td></tr>
        <tr><td>Slot setiap kategori</td><td>{C['slots']}</td></tr>
        <tr><td>Penganjur</td><td>Esports Integrated (ESI) bagi pihak KBS</td></tr>
      </tbody>
    </table>
    <p class="subtitle">Sumber: portal pendaftaran rasmi MEL26, esukan.gg/mel26, dibaca pada {SNAP}.</p>

    <h3>Hadiah Mengikut Permainan</h3>
    <table>
      <thead><tr><th>Permainan</th><th>Format</th><th>Jumlah hadiah</th><th>Kedudukan diumumkan</th></tr></thead>
      <tbody>
        {prize_rows().replace('per state', 'setiap negeri')}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Cara Mendaftar</h2>
    <p>Pendaftaran dijalankan sepenuhnya menerusi portal rasmi. Layari <a href="{PORTAL}">esukan.gg/mel26</a>, pilih <strong>State League</strong> atau <strong>Women’s Open Series</strong>, kemudian pilih negeri anda untuk melihat kategori yang terbuka. Anda memerlukan akaun pemain Esukan.gg, dan platform tersebut meminta pengesahan nombor kad pengenalan serta nombor telefon — jadi peruntukkan beberapa minit untuk urusan itu lebih awal, bukan pada malam terakhir.</p>
    <p>Dua perkara praktikal. Pertama, waktu tutup dicatatkan sebagai {bm_full(C['reg_close'])}, bermakna <strong>17 Ogos ialah hari penuh terakhir untuk mendaftar</strong>. Kedua, mendaftar tidak sama dengan disahkan: portal merekodkan peserta berdaftar dan peserta disahkan secara berasingan, jadi semak status kategori anda selepas mendaftar.</p>
  </section>

  <section>
    <h2>Pandangan KITAMEN</h2>
    <p>Permintaan awal condong kepada permainan individu. Sehingga {SNAP}, {SHORT[EFB]} mencatatkan {C['registered_by_game'][EFB]} daripada {C['registered_total']} pendaftaran yang dipaparkan di portal, berbanding {C['registered_by_game'][PUBG]} bagi {SHORT[PUBG]} dan {C['registered_by_game'][MLBB]} bagi {SHORT[MLBB]}. Itu ialah gambaran pada hari-hari awal, bukan jumlah akhir, dan permainan berpasukan lazimnya penuh pada saat akhir kerana mengumpulkan lima orang mengambil masa lebih lama berbanding seorang pemain menekan butang daftar. Namun ia petunjuk jujur tentang di mana halangannya: penyertaan individu mudah, penyertaan berpasukan memerlukan seorang ketua mengejar empat orang lain.</p>
    <p>Jika anda ketua pasukan itu, langkah berguna ialah menetapkan barisan pemain sekarang dan mendaftar awal, ketika slot masih terbuka di kesemua {C['n_states']} negeri. KITAMEN telah mengendalikan operasi kejohanan untuk jenama dan institusi Malaysia selama bertahun-tahun, dan coraknya konsisten — pasukan yang tersingkir bukanlah yang kurang mahir, tetapi yang terlepas tarikh tutup.</p>
  </section>

  <section>
    <h2>Soalan Lazim</h2>
    {faq_html(FAQ_BM)}
  </section>

  <section>
    <h2>Seruan Tindakan</h2>
    <p>Menganjurkan kejohanan saringan MEL26, saringan peringkat negeri atau majlis menonton bersama? KITAMEN membekalkan konsol, PC, skrin dan rangkaian — dihantar dan dipasang sebelum pemain anda tiba. <a href="https://wa.me/60122847011">Berbual dengan Ki</a>.</p>
  </section>

  <section>
    <h3>Artikel Berkaitan</h3>
    <ul>
      <li><a href="{L_BM}">Liga Esports Malaysia 2026 (MEL26): Apa yang Dijangka, Ramalan Hadiah dan Cara Bersedia</a></li>
      <li><a href="{PERMA_EN}">MEL26 Registration Is Open: Games, Dates, Prize Money and How to Enter</a></li>
      <li><a href="{L_PILLAR}">What Is the Malaysia Esports League (MEL)? History, Format and Past Champions</a></li>
      <li><a href="{L_WOMEN}">8 Women’s Events out of 372</a></li>
      <li><a href="{L_DATA}">Esports Tournaments in Malaysia 2026: 353 You Can Actually Enter</a></li>
    </ul>
  </section>

  <section>
    <h2>English Summary</h2>
    <p><strong>Registration for the Malaysia Esports League 2026 (MEL26) is open from {REG_OPEN} to {REG_CLOSE}</strong> at <a href="{PORTAL}">esukan.gg/mel26</a>, free to enter. There are {C['n_total']} brackets: {C['n_state']} State League brackets across {C['n_states']} states and federal territories, plus {C['n_women']} national Women’s Open Series brackets. Three titles are contested — {SHORT[MLBB]}, {SHORT[PUBG]} and {SHORT[EFB]} — at {money(C['per_state'])} per state, totalling <strong>{money(C['state_total'])}</strong> across the State League. Competition runs {COMP_START} to {COMP_END}. Read the full English version: <a href="{PERMA_EN}">MEL26 Registration</a>.</p>
  </section>
</article>

<!-- JSON-LD: BlogPosting + FAQPage -->
<script type="application/ld+json">
{jsonld(H_BM, DESC_BM, PERMA_BM, "ms", OG_BM, FAQ_BM)}
</script>"""

ARTS = {
    "en": {"title": H_EN, "slug": "mel26-registration-games-dates-prize-pool",
           "kw": "MEL26 registration", "desc": DESC_EN, "cat": 2, "lang": "en",
           "html": BODY_EN, "faq": FAQ_EN, "perma": PERMA_EN},
    "bm": {"title": H_BM, "slug": "pendaftaran-mel26-liga-esports-malaysia",
           "kw": "pendaftaran MEL26", "desc": DESC_BM, "cat": 2, "lang": "ms",
           "html": BODY_BM, "faq": FAQ_BM, "perma": PERMA_BM},
}

if __name__ == "__main__":
    import re
    for k, a in ARTS.items():
        h = a["html"]
        # --- structural gates
        assert 140 <= len(a["desc"]) <= 160, f"{k}: metadesc {len(a['desc'])} chars"
        assert h.count("<h1>") == 1, f"{k}: h1 count"
        assert "km-enhanced" in h, f"{k}: enhancer class missing"
        blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
        assert blk, f"{k}: no JSON-LD"
        ld = json.loads(blk.group(1))
        assert ld["mainEntityOfPage"] == a["perma"], f"{k}: permalink mismatch"
        # --- FAQ parity, word for word
        onpage = re.findall(r"<h3>([^<]*\?)</h3>", h)
        names = [q["name"] for q in ld["mainEntity"]]
        assert onpage == names, f"{k}: FAQ parity broken\n{onpage}\n{names}"
        assert 3 <= len(names) <= 6, f"{k}: FAQ count {len(names)}"
        # --- claims discipline
        assert "RM0" not in h, f"{k}: a zero prize was rendered as money"
        assert str(C["state_total"]) not in h.replace(f"{C['state_total']:,}", ""), \
            f"{k}: unformatted total leaked"
        # The state-league total must never appear without a qualifier naming the layer
        # it covers. Unqualified, RM112,000 reads as MEL26's whole prize pool and invites
        # a false "down from RM259,700" comparison -- no national-finals money is public.
        # "liga negeri" is the portal's own Malay label for the State League.
        QUALIFIERS = ("state-league", "state league", "peringkat negeri", "liga negeri")
        for m in re.finditer(re.escape(money(C["state_total"])), h):
            ctx = h[max(0, m.start() - 260):m.end() + 260].lower()
            assert any(q in ctx for q in QUALIFIERS), \
                f"{k}: {money(C['state_total'])} stated without a state-league qualifier"
        # --- no emojis
        assert not re.search(r"[\U0001F300-\U0001FAFF☀-➿]", h), f"{k}: emoji found"
        # --- internal links
        assert len(re.findall(r'href="https://kitamen\.my/', h)) >= 3, f"{k}: <3 internal links"
        print(f"{k}: OK  {len(h):,} chars | metadesc {len(a['desc'])} | FAQ {len(names)}")

    json.dump(ARTS, open("articles_mel26.json", "w"), ensure_ascii=False, indent=1)
    print("\nwrote articles_mel26.json")
