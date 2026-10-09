#!/usr/bin/env python3
"""Canonical Pawa wording + the hard-no list, as CODE.

Source of truth for facts: docs/pawa.md (the brief), the live https://pawa.world/llms.txt and
/tentang/, and the owner's decisions of 2026-10-09 (see tasks/pawa-articles.md). Where this file and a
live Pawa page disagree, the live page wins: re-read it and fix this file, never the reverse.

Pawa repo is READ-ONLY for us. Nothing here touches it.

Owner decisions recorded 2026-10-09:
  * Bahasa Malaysia body + short English summary.
  * JSON-LD author = "KITAMEN".
  * NO affiliation/disclosure line. The operator is still stated as a plain product fact.
    We do not use independence framing ("review", "we tested") anywhere.
  * "Kandungan baru setiap minggu" is TRUE (owner-confirmed). Scoped to Premium, no counts.
  * Deepavali: leave out.
"""
import re

# ---------------------------------------------------------------------------
# Canonical sentences. Reuse these verbatim so the entity reads the same everywhere.
# ---------------------------------------------------------------------------
ENTITY = ("Pawa ialah aplikasi latihan interaktif untuk anak Prasekolah hingga Tahun 3 "
          "di Malaysia.")
ENTITY_SHORT = ("Pawa, aplikasi latihan interaktif untuk anak Prasekolah hingga Tahun 3 "
                "di Malaysia")
MECHANIC = "Setiap anak menetaskan pet sendiri, dan pet itu membesar setiap kali anak berlatih."
NO_APP = "Pawa berjalan terus dalam browser, jadi tiada app untuk di-download."
OPERATOR = "Pawa dikendalikan oleh TACHYS X SDN. BHD., sebuah syarikat di Malaysia."
CURRICULUM = ("Soalan Tahun 1 hingga Tahun 3 mengikut silibus KSSR dan standard DSKP daripada KPM. "
              "Aktiviti Prasekolah dipetakan ke kemahiran KSPK.")
NOT_ENDORSED = ("Penyelarasan silibus bukan kelulusan, dan Pawa tidak mempunyai pengesahan "
                "daripada Kementerian Pendidikan Malaysia.")
FREE = ("Anak boleh tetas pet dan cuba 3 soalan tanpa daftar dan tanpa kad kredit. Akaun percuma "
        "kemudian membuka 2 set latihan penuh, atau 4 set untuk Prasekolah.")
FREE_Y = ("Anak boleh tetas pet dan cuba 3 soalan tanpa daftar dan tanpa kad kredit. Akaun percuma "
          "kemudian membuka 2 set latihan penuh.")
SAFETY = "Tiada iklan, tiada pembelian dalam permainan, tiada perbualan dengan orang asing."
# More approved wording (gtm/00-truth.md s9, brief s3, live /tentang/). Reused verbatim ON PURPOSE so the
# facts read the same on every site; the duplicate-content gate allows exactly these sentences.
AGES = ("Pawa meliputi Prasekolah, kira-kira 4 hingga 6 tahun, dan Tahun 1 hingga Tahun 3, kira-kira 7 hingga "
        "9 tahun.")
TAHUN_DARJAH = ("Sekolah di Malaysia menggunakan Tahun 1 hingga Tahun 6 di bawah KSSR. Darjah ialah istilah lama "
                "untuk tahun sekolah yang sama dan masih menjadi nama mod dalam Pawa. Tahun 1 dan Darjah 1 "
                "bermaksud perkara yang sama.")
PRICE_LINE = ("RM9.90 sebulan untuk 1 anak, RM19.90 sebulan untuk sehingga 3 anak, atau RM149 setahun untuk "
              "sehingga 3 anak dengan bayaran sekali. Tanpa langganan, Pas 1 Bulan RM12.90 dibayar sekali untuk "
              "30 hari, untuk 1 anak. Bayaran sekali boleh guna FPX, GrabPay atau kad. Langganan bulanan boleh "
              "batal bila-bila masa.")
PLATFORM = ("Pawa berfungsi terus di pelayar telefon, tablet atau komputer. Boleh juga ditambah ke skrin utama "
            "seperti aplikasi biasa.")
NOT_LINE = ("Pawa bukan pasaran tuisyen, kerana tiada guru manusia di dalamnya. Pawa juga bukan pembantu kerja "
            "sekolah dan bukan app kanak-kanak yang disokong iklan.")
KAD_LINE = ("Kad pertama percuma. Kad setiap peringkat seterusnya untuk pelanggan Pawa. Kad Pet AI dibuat "
            "daripada pet anak, bukan daripada gambar anak.")
CANON = [ENTITY, MECHANIC, NO_APP, OPERATOR, CURRICULUM, NOT_ENDORSED, FREE, FREE_Y, SAFETY, AGES, TAHUN_DARJAH,
         PRICE_LINE, PLATFORM, NOT_LINE, KAD_LINE]

# Live money. Re-read https://pawa.world/llms.txt and /tentang/ on build day.
PRICES = {
    "Pawa": ("RM9.90", "sebulan", "1 anak"),
    "Pawa Keluarga": ("RM19.90", "sebulan", "sehingga 3 anak"),
    "Pawa Tahunan": ("RM149", "setahun, bayar sekali", "sehingga 3 anak"),
    "Pas 1 Bulan": ("RM12.90", "bayar sekali, 30 hari, tanpa auto-renew", "1 anak"),
}
RM_ALLOWED = {"RM0", "RM9.90", "RM19.90", "RM149", "RM12.90"}
PRICES_READ_ON = "9 Oktober 2026"

# ---------------------------------------------------------------------------
# Links (brief section 5).
# ---------------------------------------------------------------------------
PAWA = "https://pawa.world"
# Slash-form is canonical. /auth takes no slash. Anything not here is refused.
PAWA_PAGES = {
    "/", "/tentang/", "/latihan/", "/harga/", "/panduan/", "/mula/",
    "/latihan/matematik-tahun-1/", "/latihan/matematik-tahun-2/", "/latihan/matematik-tahun-3/",
    "/latihan/matematik-tahun-3/darab/", "/latihan/matematik-tahun-3/bahagi/",
    "/latihan/matematik-tahun-3/tambah/", "/latihan/matematik-tahun-3/tolak/",
    "/latihan/matematik-tahun-3/wang/", "/latihan/matematik-tahun-3/pecahan/",
    "/latihan/bahasa-melayu-tahun-1/", "/latihan/bahasa-melayu-tahun-2/",
    "/latihan/bahasa-melayu-tahun-1/kata-nama/", "/latihan/bahasa-melayu-tahun-1/kata-kerja/",
    "/latihan/bahasa-melayu-tahun-1/kata-adjektif/", "/latihan/bahasa-melayu-tahun-1/kata-hubung/",
    "/latihan/suku-kata/", "/latihan/suku-kata/tertutup/", "/latihan/huruf/",
    "/latihan/uasa/", "/latihan/uasa/upsr/", "/latihan/jawi/",
    "/latihan/matriks-pembelajaran-tahun-4/", "/privacy/", "/terms/",
    "/latihan/matematik-tahun-1/tambah/", "/latihan/matematik-tahun-1/tolak/",
    "/latihan/matematik-tahun-1/nombor-1-hingga-100/", "/latihan/matematik-tahun-1/wang/",
    "/latihan/matematik-tahun-1/masa-dan-waktu/",
    "/latihan/matematik-tahun-2/darab/", "/latihan/matematik-tahun-2/bahagi/",
    "/latihan/matematik-tahun-2/tambah/", "/latihan/matematik-tahun-2/tolak/",
    "/latihan/matematik-tahun-2/wang/", "/latihan/matematik-tahun-2/pecahan/",
    "/latihan/bahasa-melayu-tahun-1/kata-ganda/", "/latihan/bahasa-melayu-tahun-1/kata-majmuk/",
    "/latihan/bahasa-melayu-tahun-1/imbuhan/", "/latihan/bahasa-melayu-tahun-1/ejaan/",
    "/latihan/bahasa-melayu-tahun-1/ayat/", "/latihan/bahasa-melayu-tahun-1/kosa-kata/",
}
NEVER_LINK = ("/go", "/p/", "/pet-guide", "/skorlah", "/admin", "/app", "pawapets.netlify.app")

# ---------------------------------------------------------------------------
# The hard-no list. Each entry: (label, compiled regex). Run on the visible article text.
# ---------------------------------------------------------------------------
_I = re.IGNORECASE
FORBIDDEN = [
    # claims about the product that are false or unverifiable
    ("free forever", re.compile(r"percuma selamanya|free forever|unlimited free", _I)),
    ("daily free sets", re.compile(r"(set|latihan) percuma setiap hari|percuma setiap hari", _I)),
    ("2 sets without signup (FALSE: sets need a free account)",
     re.compile(r"set latihan penuh[^.<]{0,40}tiada (pendaftaran|daftar)", _I)),
    ("ministry approval", re.compile(r"diluluskan|kpm-approved|diiktiraf kpm|rakan rasmi|"
                                     r"endorsed by the ministry", _I)),
    ("KSPK per-question claim", re.compile(r"soalan ikut kspk|soalan kspk", _I)),
    ("outcome promise", re.compile(r"akan dapat a\b|naik markah|lulus peperiksaan|"
                                   r"tingkatkan markah|improves? grades", _I)),
    ("research claim", re.compile(r"kajian kami|terbukti secara klinikal|research-proven|"
                                  r"pakar pendidikan kata", _I)),
    ("percent / rate", re.compile(r"%|\bperatus\b\s+(pengguna|ibu bapa|keluarga)", _I)),
    ("user / download / school counts", re.compile(
        r"\b\d[\d,\.]*\s*(ribu|juta|pengguna|muat turun|ibu bapa telah|keluarga telah|sekolah telah)"
        r"|\bribuan\b|\bpuluhan ribu\b", _I)),
    ("question bank above 'lebih 11,000'", re.compile(r"\b1[2-9],\d{3}\b|\b[2-9]\d,\d{3}\b.{0,20}soalan", _I)),
    ("nonexistent features", re.compile(
        r"(?<!tiada )(?<!tiada\s)\b(app store|google play|play store)\b|mod luar talian|offline mode|"
        r"ajar pawa|adaptif|laporan mingguan|had masa ibu bapa|multiplayer|papan markah|leaderboard|"
        r"bersembang dengan kawan|rakan sepermainan", _I)),
    ("streak / red-X claims (FALSE)", re.compile(
        r"tiada streak yang hilang|jawapan salah tak dapat x merah|tiada x merah", _I)),
    ("pet suffers / dies / leaves", re.compile(
        r"pet (akan )?(mati|menderita|lari|pergi meninggalkan)|pet merajuk|pet sedih kerana anak", _I)),
    ("guilt / FOMO / scarcity", re.compile(
        r"ketinggalan(?! zaman)|anak anda ketinggalan|falling behind|stok terhad|tawaran terhad|"
        r"hari terakhir|jangan terlepas|sebelum terlambat", _I)),
    ("competitor knock / tuition comparison", re.compile(
        r"lebih baik daripada (tuisyen|tuition)|ganti(kan)? tuisyen|better than tuition", _I)),
    ("AI-sounding phrases", re.compile(
        r"bayangkan\b|game-?changer|revolusi|unlock(ing)? potential|empower|memperkasa(kan)? anak|"
        r"seamless|di hujung jari|di ujung jari|era digital yang serba pantas", _I)),
    ("Indonesian leakage (brief s4)", re.compile(r"\bharus\b|\bbisa\b|\bmobil\b|\buang\b", _I)),
    ("independence framing (owner: no disclosure, so no 'independent' angle)", re.compile(
        r"ulasan bebas|semakan bebas|ulasan jujur|kami (telah )?(uji|menguji|mencuba)|"
        r"pengalaman kami menggunakan|independent review", _I)),
    ("owner-excluded: Deepavali drop", re.compile(r"deepavali|depavali|diwali", _I)),
    ("owner-excluded: TEA builder credit (undefined, not for articles)", re.compile(r"\btea\b", _I)),
    ("unconfirmed 'dan musim' seasonal content", re.compile(r"kandungan baru[^.<]{0,30}dan musim", _I)),
    ("other brands' products promoted as ours", re.compile(r"edventure", _I)),
]

# English posts: the same hard-no list, in English. Applied on top of FORBIDDEN for lang == "en".
FORBIDDEN_EN = [
    ("free forever", re.compile(r"free forever|forever free|unlimited free|free for life", _I)),
    ("ministry approval", re.compile(r"(kpm|ministry|moe)[- ]approved|approved by (the )?(kpm|ministry)|"
                                     r"endorsed by (the )?(kpm|ministry)|official (kpm|ministry) partner", _I)),
    ("outcome promise", re.compile(r"improves? (your child'?s )?(grades|marks|scores)|get(s)? (an? )?a\b|"
                                   r"guarantee[sd]?|pass(es)? (their )?exams", _I)),
    ("counts / ratings", re.compile(r"\b\d[\d,\.]*\s*(thousand|million|users|parents|families|downloads|schools)\b|"
                                    r"thousands of|millions of|\d(\.\d)? ?(stars?|/5)", _I)),
    ("percent", re.compile(r"%", _I)),
    ("superlatives / hype", re.compile(r"best (app|learning app)|#1\b|number one|game-?changer|revolution|unlock(ing)? "
                                       r"(your child'?s )?potential|empower|seamless|cutting-edge", _I)),
    ("nonexistent features", re.compile(r"(?<!no )(?<!not on )\b(app ?store|google play|play store)\b|offline mode|"
                                        r"adaptive|weekly report|parental (time )?limit|leaderboard|multiplayer", _I)),
    ("guilt / FOMO", re.compile(r"falling behind|fall behind|limited[- ]time|hurry|don'?t miss|last chance", _I)),
    ("independence framing", re.compile(r"independent review|our review|we tested|we reviewed|honest review", _I)),
    ("owner-excluded", re.compile(r"deepavali|diwali|edventure", _I)),
]

# 'pembelajaran' is on the brief's avoid list ("latihan / berlatih", never "pembelajaran") but is
# part of official proper nouns we must quote. These exact phrases are exempt.
PEMBELAJARAN_OK = ("Matriks Pembelajaran", "Standard Pembelajaran", "Pentaksiran untuk Pembelajaran",
                   "Tahap Penguasaan Pembelajaran")

EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿\U0001F000-\U0001F2FF]")


def strip_pembelajaran_ok(text):
    for ok in PEMBELAJARAN_OK:
        text = text.replace(ok, " ").replace(ok.lower(), " ")
    return text


def forbidden_hits(text, lang="ms"):
    """Return [(label, snippet)] for every hard-no hit in plain text. English posts use the English list only."""
    hits = []
    if lang == "en":
        for label, rx in FORBIDDEN_EN:
            for m in rx.finditer(text):
                s0 = max(0, m.start() - 40)
                hits.append((label, text[s0:m.end() + 40].replace("\n", " ")))
        for m in re.finditer(r"every week|weekly", text, _I):
            ctx = text[max(0, m.start() - 260):m.end() + 260].lower()
            if "premium" not in ctx and "subscri" not in ctx:
                hits.append(("weekly content not scoped to Premium (EN)", ctx[:140]))
        return hits
    t = strip_pembelajaran_ok(text)
    if re.search(r"pembelajaran", t, _I):
        m = re.search(r".{0,40}pembelajaran.{0,40}", t, _I)
        hits.append(("'pembelajaran' (say latihan / berlatih)", m.group(0)))
    for label, rx in FORBIDDEN:
        for m in rx.finditer(text):
            s0 = max(0, m.start() - 40)
            hits.append((label, text[s0:m.end() + 40].replace("\n", " ")))
    # Weekly content is true but is a PREMIUM perk; never imply the free tier gets it.
    for m in re.finditer(r"setiap minggu", text, _I):
        ctx = text[max(0, m.start() - 260):m.end() + 260].lower()
        if "premium" not in ctx and "langganan" not in ctx:
            hits.append(("weekly content not scoped to Premium", ctx[:140]))
    return hits
