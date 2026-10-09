#!/usr/bin/env python3
"""Build the Pawa articles for kitamen.my -> articles_pawa.json (+ prints every gate result).

Brief: docs/pawa.md. Plan + decisions: tasks/pawa-articles.md. Run from docs/wp-audit/pawa/:

    python3 build_pawa.py                  # build all waves, run offline gates
    python3 build_pawa.py --links          # also curl every outbound link (network)
    PAWA_DATE=2026-10-13 python3 build_pawa.py   # bake a different publish date into the permalinks

Template = POST-STRUCTURE.md adapted for an education explainer: self-contained 134-167 word
intro, question-form H2s with the answer in the first sentence, facts table only where true, FAQ,
CTA to the matching pawa.world page, Related (cluster siblings), English summary.

Everything in facts_pawa.py is enforced as an assertion below, because the hard-no list is the
whole risk on this content (a false claim about a children's product, on a site AI will quote).
"""
import datetime
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import bm_lint  # noqa: E402
import facts_pawa as F  # noqa: E402

MONTHS_BM = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai", "Ogos", "September",
             "Oktober", "November", "Disember"]


def wave_date(w):
    """Publish date baked into a wave's permalinks. PAWA_DATE_W<n>, else PAWA_DATE, else today.
    publish_pawa.py reconciles it against the real publish date, so a wrong guess is recoverable."""
    return (os.environ.get(f"PAWA_DATE_W{w}") or os.environ.get("PAWA_DATE")
            or datetime.date.today().isoformat())


def date_parts(date):
    y, m, d = date.split("-")
    return y, m, d, f"{MONTHS_BM[int(m) - 1]} {y}", f"https://kitamen.my/{y}/{m}/{d}/"
LOGO = "https://kitamen.my/wp-content/uploads/2019/02/Kitamen-Logo_2018_01_Black-Final.png"
OG = "https://kitamen.my/wp-content/uploads/{Y}/{M}/{slug}-og.png"
CAT = 551  # Education & Youth


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def pw(path, text):
    return f'<a href="{F.PAWA}{path}">{text}</a>'


def ext(url, text):
    return f'<a href="{html.escape(url, quote=True)}">{text}</a>'


def plain(h):
    """Visible text of an HTML fragment (no scripts), entity-decoded."""
    t = re.sub(r"<script[\s\S]*?</script>", " ", h, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def words(h):
    return len(plain(h).split())


def jsonld(a):
    head = html.unescape(a["title"])
    faq = [{"@type": "Question", "name": html.unescape(q),
            "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in a["faq"]]
    return json.dumps({
        "@context": "https://schema.org",
        "@type": ["BlogPosting", "FAQPage"],
        "headline": head,
        "description": a["desc"],
        "image": a["og"],
        "inLanguage": a.get("lang", "ms"),
        "author": {"@type": "Organization", "name": "KITAMEN", "url": "https://kitamen.my"},
        "publisher": {"@type": "Organization", "name": "Kitamen Malaysia",
                      "logo": {"@type": "ImageObject", "url": LOGO}},
        "mainEntityOfPage": a["perma"],
        "datePublished": a["date"],
        "dateModified": a["date"],
        "mentions": {"@type": "WebApplication", "name": "Pawa", "url": F.PAWA + "/",
                     "applicationCategory": "EducationalApplication"},
        "mainEntity": faq,
    }, ensure_ascii=False, indent=2)


def table_html(cap, head, rows):
    h = [f"    <h3>{cap}</h3>", "    <table>",
         "      <thead><tr>" + "".join(f"<th>{c}</th>" for c in head) + "</tr></thead>",
         "      <tbody>"]
    for r in rows:
        h.append("        <tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    h += ["      </tbody>", "    </table>"]
    return "\n".join(h)


LABELS = {
    "ms": {"by": "Oleh", "faq": "Soalan Lazim", "rel": "Artikel Berkaitan", "flip": "English Summary",
           "lead": "Cuba terus:"},
    "en": {"by": "By", "faq": "Frequently Asked Questions", "rel": "Related Articles", "flip": "Versi Bahasa Melayu",
           "lead": "Try it now:"},
}
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
             "November", "December"]


def render(a):
    lb = LABELS[a.get("lang", "ms")]
    month = a["month_en"] if a.get("lang") == "en" else a["month"]
    h = [
        '<article class="kitamen-article km-enhanced" itemscope itemtype="https://schema.org/Article">',
        '  <meta itemprop="author" content="KITAMEN">',
        '  <meta itemprop="publisher" content="KITAMEN">',
        f'  <meta itemprop="datePublished" content="{a["date"]}">',
        f'  <meta itemprop="headline" content="{html.escape(html.unescape(a["title"]), quote=True)}">',
        f'  <meta itemprop="description" content="{html.escape(a["desc"], quote=True)}">',
        f'  <h1>{a["title"]}</h1>',
        f'  <p class="subtitle">{lb["by"]} KITAMEN &#8226; {month}</p>',
        "  <section>",
    ]
    h += [f"    <p>{p}</p>" for p in a["intro"]]
    h.append("    <ul>")
    h += [f"      <li>{x}</li>" for x in a["bullets"]]
    h.append("    </ul>")
    if a.get("lead_cta"):
        h.append(f'    <p class="km-lead-cta"><strong>{lb["lead"]}</strong> {a["lead_cta"]}</p>')
    h.append("  </section>")
    for head, paras, tbl in a["sections"]:
        h += ["  <section>", f"    <h2>{head}</h2>"]
        h += [f"    <p>{p}</p>" for p in paras]
        if tbl:
            h.append(table_html(*tbl))
        h.append("  </section>")
    h += ["  <section>", f"    <h2>{lb['faq']}</h2>"]
    for q, ans in a["faq"]:
        h += [f"    <h3>{q}</h3>", f"    <p>{ans}</p>"]
    h.append("  </section>")
    h += ["  <section>", f'    <h2>{a["cta_h2"]}</h2>', f'    <p>{a["cta"]}</p>', "  </section>"]
    h += ["  <section>", f"    <h3>{lb['rel']}</h3>", "    <ul>"]
    h += [f'      <li><a href="{u}">{t}</a></li>' for u, t in a["related"]]
    h += ["    </ul>", "  </section>"]
    h += ["  <section>", f"    <h2>{lb['flip']}</h2>", f'    <p>{a["flip"]}</p>', "  </section>",
          "</article>", "", "<!-- JSON-LD: BlogPosting + FAQPage -->",
          '<script type="application/ld+json">', jsonld(a), "</script>"]
    return "\n".join(h)


ARTS = {}


def sib(key):
    a = ARTS[key]
    return (a["perma"], a["rel_title"])


# ===========================================================================
# 1. HUB: Apa itu Pawa?
# ===========================================================================
ARTS["apa_itu"] = {
    "wave": 1,
    "title": "Apa Itu Pawa? Aplikasi Latihan untuk Anak Prasekolah hingga Tahun 3",
    "rel_title": "Apa Itu Pawa? Aplikasi Latihan untuk Anak Prasekolah hingga Tahun 3",
    "slug": "apa-itu-pawa",
    "kw": "apa itu pawa",
    "desc": "Apa itu Pawa? Aplikasi latihan untuk anak Prasekolah hingga Tahun 3: sesuai untuk umur berapa, apa yang percuma, berapa harga dan apa yang Pawa bukan.",
    "operator": True,
    "intro": [
        f"{F.ENTITY} {F.MECHANIC} {F.NO_APP} {F.OPERATOR}",
        f"{F.CURRICULUM} {F.NOT_ENDORSED} Empat mata pelajaran tersedia: Matematik, Bahasa Melayu, English dan Sains. "
        f"{F.FREE} Latihan tanpa had bermula dari RM9.90 sebulan. Artikel ini menjawab soalan yang paling kerap "
        "ibu bapa tanya tentang Pawa, satu demi satu, dan harga serta apa yang percuma dibaca daripada halaman "
        "rasmi Pawa pada 9 Oktober 2026.",
    ],
    "bullets": [
        "Untuk siapa: anak Prasekolah hingga Tahun 3 (Darjah 3), kira-kira umur 4 hingga 9.",
        "Percuma: tetas pet dan cuba 3 soalan tanpa daftar; akaun percuma membuka 2 set latihan penuh (4 untuk Prasekolah).",
        "Berbayar: Premium dari RM9.90 sebulan (1 anak) atau RM19.90 sebulan (sehingga 3 anak), atau RM149 setahun untuk sehingga 3 anak.",
    ],
    "sections": [
        ("Bagaimana Pawa berfungsi?", [
            "Anak menjawab soalan latihan pendek, dan pet yang dia tetaskan sendiri membesar setiap kali dia "
            "berlatih. Itulah mekanik utamanya: anak berlatih sebab nak besarkan pet dia.",
            "Setiap pet dijana secara unik, jadi tiada dua pet yang serupa. Pet itu sendiri tidak menghukum anak: "
            "pet yang &#8220;penat&#8221; tidak memotong kemajuan anak, dan pet tidak menyalahkan anak atau "
            "mengancam untuk pergi.",
            f"{F.PLATFORM} Tiada app untuk dimuat turun.",
        ], None),
        ("Pawa sesuai untuk anak umur berapa?", [
            f"{F.AGES}",
            "Ada dua mod. Mod Ceria untuk Prasekolah, dengan aktiviti yang dipetakan ke kemahiran KSPK. Mod "
            "Darjah untuk Tahun 1 hingga Tahun 3, dengan soalan dalam empat mata pelajaran: Matematik, Bahasa "
            "Melayu, English dan Sains.",
            f"{F.TAHUN_DARJAH}",
        ], None),
        ("Apa yang percuma dalam Pawa, dan apa yang berbayar?", [
            "Anak boleh tetas pet dan cuba 3 soalan tanpa daftar dan tanpa kad kredit. Selepas itu, daftar "
            "akaun percuma untuk membuka 2 set latihan penuh, atau 4 set untuk Prasekolah kerana set "
            "Prasekolah ada 5 soalan, bukan 10. Jumlah itu diberi sekali sahaja dan tidak diset semula setiap hari.",
            "Latihan tanpa had memerlukan Premium, yang juga memberi kandungan baru setiap minggu. "
            "Setiap kali pet naik peringkat, anak boleh mendapat Kad Pet AI, iaitu potret pet itu sendiri yang "
            "dijana AI. Kad pertama percuma dengan akaun percuma. Kad setiap peringkat seterusnya untuk "
            "pelanggan Pawa.",
            f"Harga di bawah dibaca daripada {pw('/harga/', 'halaman Harga Pawa')} dan Tentang Pawa pada "
            f"{F.PRICES_READ_ON}. Semak halaman itu untuk harga terkini sebelum membayar. Langganan bulanan "
            "boleh dibatalkan bila-bila masa.",
        ], ("Pelan Pawa dan harganya", ["Pelan", "Harga", "Untuk", "Cara bayar"], [
            ["Percuma", "RM0", "Tetas pet, 3 soalan tanpa daftar; 2 set penuh dengan akaun percuma (4 untuk Prasekolah)", "Tiada kad kredit diperlukan"],
            ["Bulanan, 1 anak", "RM9.90 sebulan", "1 anak", "Kad"],
            ["Bulanan, sehingga 3 anak", "RM19.90 sebulan", "Sehingga 3 anak", "Kad"],
            ["Tahunan, sehingga 3 anak", "RM149 setahun, bayar sekali", "Sehingga 3 anak", "FPX, GrabPay atau kad"],
            ["Pas 1 Bulan", "RM12.90, bayar sekali", "1 anak, 30 hari, tanpa auto-renew", "FPX, GrabPay atau kad"],
        ])),
        ("Pawa ikut silibus mana?", [
            "Pawa mengikut KSSR dan standard DSKP daripada KPM bagi Tahun 1 hingga Tahun 3, dan mengaitkan "
            "aktiviti Prasekolah dengan kemahiran KSPK.",
            "Setiap soalan Tahun 1 hingga Tahun 3 ditanda kepada satu Standard Pembelajaran yang diuji, dan bank "
            "soalan latihan Pawa melebihi 11,000 soalan. Untuk Prasekolah, pemetaan dibuat pada peringkat "
            "aktiviti dan meliputi sebahagian KSPK sahaja, bukan keseluruhannya. KSPK ialah Kurikulum Standard "
            "Prasekolah Kebangsaan Semakan 2017, dan pemetaan Pawa menggunakan KSPK itu. KPM memperkenalkan "
            "Kurikulum Prasekolah 2026 mulai Januari 2026 untuk menggantikannya.",
            "Mengikut silibus ialah soal kandungan, bukan kelulusan. Pawa tidak mempunyai kelulusan atau "
            "pengiktirafan daripada Kementerian Pendidikan Malaysia.",
        ], None),
        ("Adakah Pawa selamat untuk anak?", [
            f"{F.SAFETY}",
            "Kad Pet AI dibuat daripada pet anak, bukan gambar anak, dan anak tidak menaip apa-apa ke dalamnya. "
            f"Dasar privasi dan terma Pawa ada di halaman {pw('/privacy/', 'Dasar Privasi')} dan "
            f"{pw('/terms/', 'Terma Penggunaan')}.",
        ], None),
        ("Apa yang Pawa bukan?", [
            f"{F.NOT_LINE}",
            "Latihan di Pawa pendek dan boleh dibuat anak sendiri.",
        ], None),
        ("Bagaimana nak cuba Pawa tanpa daftar?", [
            f"Buka {pw('/mula/', 'halaman Mula Pawa')}, tetas pet, dan cuba 3 soalan. Tiada pendaftaran dan "
            "tiada kad kredit pada peringkat ini.",
            "Kalau mahu lihat contoh soalan dengan jawapan dan penerangan dahulu, halaman latihan Pawa terbuka "
            f"tanpa daftar: {pw('/latihan/matematik-tahun-1/', 'Matematik Tahun 1')}, "
            f"{pw('/latihan/matematik-tahun-2/', 'Matematik Tahun 2')}, "
            f"{pw('/latihan/matematik-tahun-3/', 'Matematik Tahun 3')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/', 'Bahasa Melayu Tahun 1')}, "
            f"{pw('/latihan/suku-kata/', 'suku kata')} dan {pw('/latihan/huruf/', 'mengenal huruf')}.",
        ], None),
    ],
    "faq": [
        ("Apa itu Pawa?",
         "Pawa ialah aplikasi latihan interaktif untuk anak Malaysia kira-kira 4 hingga 9 tahun. Anak menjawab "
         "soalan pendek, dan pet mereka membesar apabila mereka berlatih."),
        ("Adakah Pawa percuma?",
         "Pawa percuma sebahagiannya. Anak boleh tetas pet dan cuba 3 soalan tanpa daftar, dan akaun percuma "
         "membuka 2 set latihan penuh (4 untuk Prasekolah). Latihan tanpa had memerlukan Premium, dari RM9.90 sebulan."),
        ("Pawa sesuai untuk anak umur berapa?",
         "Pawa sesuai untuk anak dari Prasekolah hingga Tahun 3, kira-kira umur 4 hingga 9. Prasekolah menggunakan "
         "mod Ceria, dan Tahun 1 hingga Tahun 3 menggunakan mod Darjah."),
        ("Perlu muat turun aplikasi untuk guna Pawa?",
         "Tidak perlu. Buka Pawa dalam browser telefon, tablet atau komputer; ia boleh ditambah ke skrin utama."),
        ("Adakah Pawa mendapat kelulusan KPM?",
         "Tidak. Soalan Tahun 1 hingga Tahun 3 mengikut silibus KPM, tetapi Pawa tidak mempunyai "
         "kelulusan atau pengiktirafan daripada Kementerian Pendidikan Malaysia."),
    ],
    "cta_h2": "Cuba Pawa",
    "cta": (f"Tetas pet dan cuba 3 soalan di {pw('/mula/', 'Pawa')}, baca jawapan penuh di "
            f"{pw('/tentang/', 'Tentang Pawa')}, atau semak pelan di {pw('/harga/', 'Harga Pawa')}."),
    "flip": ("Pawa is an interactive practice web app for Malaysian children from Prasekolah to Tahun 3 "
             "(Darjah 3), roughly ages 4 to 9. Each child hatches a unique pet that grows as they practise. "
             "Tahun 1 to 3 questions follow KSSR and DSKP standards; Prasekolah activities are mapped to KSPK "
             "skills. Curriculum alignment is not ministry endorsement. A child can try 3 questions with no "
             "signup; a free account unlocks 2 full practice sets (4 for Prasekolah); Premium starts at RM9.90 "
             "a month and includes new content every week. Pawa is operated by TACHYS X SDN. BHD."),
}

# ===========================================================================
# 2. Matematik Tahun 3
# ===========================================================================
ARTS["mat3"] = {
    "wave": 1,
    "title": "Matematik Tahun 3: Apa yang Diajar, 8 Tajuk DSKP dan Cara Berlatih",
    "rel_title": "Matematik Tahun 3: Apa yang Diajar, 8 Tajuk DSKP dan Cara Berlatih",
    "slug": "matematik-tahun-3-apa-diajar-kuiz",
    "kw": "matematik tahun 3",
    "desc": "Matematik Tahun 3 mengikut DSKP: lapan tajuk dari nombor hingga 10 000 sehingga peratus dan data, apa yang berubah dari Tahun 2, dan cara berlatih di rumah.",
    "rm_allowed": {"RM10 000"},
    "intro": [
        "Matematik Tahun 3 dalam DSKP KSSR mempunyai lapan tajuk bernombor: (1) Nombor Bulat Hingga 10 000, "
        "(2) Operasi Asas, (3) Pecahan, Perpuluhan dan Peratus, (4) Wang, (5) Masa dan Waktu, (6) Ukuran dan "
        "Sukatan, (7) Ruang, dan (8) Pengurusan Data. Berbanding Tahun 2, nombor naik daripada 1000 kepada "
        "10 000, darab dan bahagi melangkaui fakta asas, dan peratus muncul buat kali pertama.",
        f"Artikel ini menerangkan setiap tajuk dengan bahasa mudah, apa yang berubah daripada Tahun 2, dan "
        f"cara berlatih kira-kira 10 minit sehari di rumah. Jadual tajuk disusun mengikut DSKP KSSR. Contoh "
        f"soalan dengan jawapan dan penerangan boleh dicuba di halaman latihan Matematik Tahun 3 di "
        f"{F.ENTITY_SHORT}. Ia ditulis untuk ibu bapa yang mahu tahu apa yang anak sedang belajar di kelas, "
        "dan tidak menggantikan buku teks atau guru kelas.",
    ],
    "bullets": [
        "Lapan tajuk, dari Nombor Bulat Hingga 10 000 sehingga Pengurusan Data.",
        "Baharu berbanding Tahun 2: julat nombor 10 000, darab serta bahagi empat digit, peratus dan anu.",
        "Contoh soalan percuma: halaman latihan Matematik Tahun 3 di Pawa, tanpa daftar.",
    ],
    "sections": [
        ("Apa yang diajar dalam Matematik Tahun 3?", [
            "DSKP Matematik Tahun 3 mempunyai lapan tajuk. Jadual di bawah meringkaskan apa yang anak diminta "
            "lakukan dalam setiap satu, mengikut Standard Pembelajaran KPM.",
        ], ("Lapan tajuk Matematik Tahun 3 (DSKP KSSR)", ["Tajuk", "Apa yang anak buat"], [
            ["1. Nombor Bulat Hingga 10 000", "Menamakan nombor hingga 10 000 dan menentukan nilai nombor itu."],
            ["2. Operasi Asas", "Tambah dan tolak dalam lingkungan 10 000; darab nombor hingga empat digit dengan nombor satu digit, 10, 100 dan 1000; bahagi dalam lingkungan 10 000 dengan nombor yang sama; operasi bergabung; anu; penyelesaian masalah."],
            ["3. Pecahan, Perpuluhan dan Peratus", "Pecahan wajar dan pecahan setara (penyebut hingga 10); tambah dan tolak dua pecahan yang penyebutnya sama atau berkaitan; perpuluhan hingga dua tempat perpuluhan; peratus diperkenalkan; kaitan antara pecahan perseratus, perpuluhan dan peratus."],
            ["4. Wang", "Tambah, tolak, darab dan bahagi melibatkan wang hingga RM10 000; mata wang negara ASEAN; keperluan dan kehendak, serta menyimpan dan melabur."],
            ["5. Masa dan Waktu", "Membaca jadual waktu; perkaitan minggu dengan hari, tahun dengan bulan, minit dengan saat; tambah, tolak, darab dan bahagi nilai masa; membaca kalendar."],
            ["6. Ukuran dan Sukatan", "Menukar unit panjang (km, m, cm), jisim (kg, g) dan isipadu cecair (L, mL); menambah dan menolak unit panjang, jisim dan isipadu cecair."],
            ["7. Ruang", "Garisan simetri, sifat bentuk dua dimensi (sisi, bucu dan sudut), dan perimeter."],
            ["8. Pengurusan Data", "Mengumpul dan merekod data daripada situasi harian, serta membaca dan mentafsir carta palang."],
        ])),
        ("Apa yang baharu dalam Matematik Tahun 3 berbanding Tahun 2?", [
            "Ada empat perkara baharu. Pertama, julat nombor bulat: 1000 pada Tahun 2 dan 10 000 pada Tahun 3. Kedua, darab "
            "dan bahagi melangkaui fakta asas: Tahun 2 bermula dengan darab dan bahagi &#8220;dalam lingkungan fakta asas&#8221;, "
            "manakala Tahun 3 melibatkan nombor empat digit dengan nombor satu digit, 10, 100 dan 1000. Ketiga, "
            "peratus muncul buat kali pertama, dan perpuluhan naik kepada dua tempat perpuluhan. Keempat, anu "
            "diperkenalkan.",
            "DSKP Matematik Tahun 2 tidak mempunyai tajuk peratus atau anu, jadi kedua-duanya benar-benar baharu "
            "pada Tahun 3.",
            "Peratus pada tahap ini bermula daripada asas. Anak diminta menama dan menyebut peratus, mengenal "
            "simbol peratus, menulis satu peratus hingga seratus peratus, mewakilkannya dalam petak seratus, "
            "dan mengaitkannya dengan pecahan perseratus dan perpuluhan.",
        ], None),
        ("Apakah anu dalam Matematik Tahun 3?", [
            "Anu ialah nombor yang belum diketahui dalam ayat matematik. Dalam 350 + ? = 1 200, tanda soal ialah "
            "anu, dan tugas anak ialah mencari nombor yang melengkapkan ayat itu supaya ia betul.",
            "Anak boleh mengira ke hadapan dari 350 sehingga 1 200, atau menolak 350 daripada 1 200. Kedua-duanya "
            "memberi jawapan 850. DSKP meminta anak mengenal pasti anu dalam operasi asas dan mewakilkan situasi "
            "harian kepada ayat matematik yang mengandungi satu anu.",
        ], None),
        ("Bagaimana nak bantu anak berlatih Matematik Tahun 3 di rumah?", [
            "Mulakan dengan nilai tempat. Kalau anak boleh terangkan bahawa 5 dalam 5 204 bernilai 5000, dia "
            "sudah ada asas untuk tambah, tolak, darab dan bahagi nombor empat digit.",
            "Pastikan sifir Tahun 2 kukuh sebelum mencuba darab empat digit. Untuk 1 324 x 4 = 5 296, anak "
            "mendarab setiap lajur bermula dari digit satu, dan mengumpul semula apabila hasilnya melebihi 9. "
            "Langkah itu lebih mudah bila sifir sudah automatik.",
            "Guna wang dan masa sebenar. Minta anak tambah dua harga di kedai, kira baki, atau baca jadual waktu "
            "bas atau kelas. Sesi kira-kira 10 minit mudah dimuatkan dalam jadual harian, dan minta anak "
            "terangkan langkahnya dengan suara sendiri.",
            "Semua ini cadangan umum, bukan jaminan keputusan. Guru kelas anak ialah rujukan terbaik untuk "
            "kelemahan khusus anak anda.",
        ], None),
        ("Di mana nak cari kuiz dan contoh soalan Matematik Tahun 3?", [
            f"{pw('/latihan/matematik-tahun-3/', 'Halaman latihan Matematik Tahun 3 di Pawa')} memaparkan "
            "contoh soalan percuma dengan jawapan dan penerangan, ditanda kepada Standard Pembelajaran KPM, "
            "dan boleh dibuka tanpa daftar. Ia merangkumi enam topik di bawah, bukan setiap standard dalam DSKP.",
            f"Ada halaman berasingan untuk {pw('/latihan/matematik-tahun-3/darab/', 'darab')}, "
            f"{pw('/latihan/matematik-tahun-3/bahagi/', 'bahagi')}, "
            f"{pw('/latihan/matematik-tahun-3/tambah/', 'tambah')}, "
            f"{pw('/latihan/matematik-tahun-3/tolak/', 'tolak')}, "
            f"{pw('/latihan/matematik-tahun-3/wang/', 'wang')}, serta "
            f"{pw('/latihan/matematik-tahun-3/pecahan/', 'pecahan, perpuluhan dan peratus')}.",
            f"Untuk latihan interaktif penuh, di mana pet anak membesar setiap kali dia berlatih, tetas pet di "
            f"{pw('/mula/', 'Pawa')}. {F.FREE}",
        ], None),
    ],
    "faq": [
        ("Berapa tajuk dalam Matematik Tahun 3?",
         "Lapan tajuk: (1) Nombor Bulat Hingga 10 000, (2) Operasi Asas, (3) Pecahan, Perpuluhan dan Peratus, "
         "(4) Wang, (5) Masa dan Waktu, (6) Ukuran dan Sukatan, (7) Ruang, dan (8) Pengurusan Data."),
        ("Bilakah peratus mula diajar dalam Matematik?",
         "Peratus diperkenalkan dalam DSKP Matematik Tahun 3, bersama pecahan dan perpuluhan. DSKP Matematik "
         "Tahun 2 tidak mempunyai tajuk peratus."),
        ("Wang sehingga berapa dalam Matematik Tahun 3?",
         "Sehingga RM10 000. Anak menambah, menolak, mendarab dan membahagi nilai wang dalam lingkungan itu."),
        ("Apakah maksud anu dalam Matematik Tahun 3?",
         "Anu ialah nombor yang belum diketahui dalam ayat matematik, contohnya 350 + ? = 1 200. Anak mencari "
         "nombor yang melengkapkan ayat itu, iaitu 850 dalam contoh ini."),
        ("Ada kuiz Matematik Tahun 3 yang percuma?",
         "Ada contoh soalan percuma. Halaman latihan Matematik Tahun 3 di Pawa memaparkan soalan dengan jawapan "
         "dan penerangan, tanpa daftar. Latihan interaktif penuh memerlukan akaun percuma (2 set penuh) atau Premium."),
    ],
    "cta_h2": "Cuba Latihan Matematik Tahun 3",
    "cta": (f"Buka {pw('/latihan/matematik-tahun-3/', 'latihan Matematik Tahun 3 di Pawa')} untuk contoh "
            f"soalan percuma, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar. Maklumat "
            f"lengkap tentang apa yang percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Year 3 maths in Malaysia's KSSR curriculum has eight numbered topics: whole numbers to 10 000, basic "
             "operations, fractions/decimals/percentages (one topic), money to RM10 000, time, measurement, space and "
             "data handling. Compared with Year 2, numbers grow from 1000 to 10 000, multiplication and division go "
             "beyond basic facts, and percentages and the unknown (anu) appear for the first time. Free worked "
             "examples are on Pawa's Matematik Tahun 3 practice page, which covers six areas, not every standard."),
}

# ===========================================================================
# 3. Sains Tahun 1
# ===========================================================================
ARTS["sains1"] = {
    "wave": 1,
    "title": "Sains Tahun 1: Apa yang Diajar dalam DSKP dan Cara Berlatih di Rumah",
    "rel_title": "Sains Tahun 1: Apa yang Diajar dalam DSKP dan Cara Berlatih di Rumah",
    "slug": "sains-tahun-1-apa-diajar-dskp",
    "kw": "sains tahun 1",
    "desc": "Sains Tahun 1 mengikut DSKP: sepuluh bahagian dari deria, haiwan dan tumbuhan hingga magnet dan tanah, apa yang anak belajar dan cara berlatih di rumah.",
    "intro": [
        "Sains Tahun 1 dalam DSKP KSSR mempunyai sepuluh bahagian bernombor: kemahiran saintifik, peraturan "
        "bilik sains, benda hidup dan benda bukan hidup, manusia (deria), haiwan, tumbuhan, magnet, penyerapan "
        "air, Bumi dan tanah, serta asas binaan daripada bentuk. Bahagian awal bermula daripada pemerhatian "
        "mudah: memerhati dengan penglihatan, pendengaran, sentuhan, rasa atau bau.",
        f"Artikel ini menerangkan setiap bahagian dalam bahasa ringkas, apa yang anak diminta lakukan, dan "
        f"cara ibu bapa boleh membantu di rumah. Ia ditulis untuk ibu bapa yang mahu tahu apa yang anak sedang "
        f"belajar tanpa membaca dokumen DSKP penuh, dan beberapa aktiviti yang dicadangkan tidak memerlukan "
        f"peralatan makmal. Jadual di bawah meringkaskan kesemua sepuluh bahagian satu demi satu. "
        f"{F.ENTITY_SHORT[0].upper()}{F.ENTITY_SHORT[1:]}, "
        "mempunyai soalan Sains untuk Tahun 1 hingga Tahun 3 dalam mod Darjah, ditanda kepada Standard "
        "Pembelajaran DSKP.",
    ],
    "bullets": [
        "Sepuluh bahagian: dari kemahiran saintifik dan deria sehingga magnet, tanah dan bentuk.",
        "Lima deria: penglihatan, pendengaran, sentuhan, rasa dan bau.",
        "Aktiviti di rumah yang dicadangkan: permainan deria, ujian penyerapan air, melihat daun dan akar, dan magnet peti sejuk.",
    ],
    "sections": [
        ("Apa yang diajar dalam Sains Tahun 1?", [
            "DSKP Sains Tahun 1 disusun dalam sepuluh bahagian bernombor. Jadual di bawah meringkaskan apa yang "
            "anak diminta lakukan dalam setiap satu.",
        ], ("Sepuluh bahagian Sains Tahun 1 (DSKP KSSR)", ["Bahagian", "Apa yang anak belajar"], [
            ["1. Kemahiran Saintifik", "Memerhati dengan deria penglihatan, pendengaran, sentuhan, rasa atau bau; merekod maklumat atau idea; mengendalikan peralatan dan spesimen dengan betul."],
            ["2. Peraturan Bilik Sains", "Mematuhi peraturan bilik sains."],
            ["3. Benda Hidup dan Benda Bukan Hidup", "Membandingkan benda hidup dan bukan hidup; keperluan asas makanan, air dan udara; manusia dan haiwan juga memerlukan tempat perlindungan."],
            ["4. Manusia", "Deria manusia: bahagian tubuh yang berkaitan dengan setiap deria, mengelas objek mengikut ciri, dan menggunakan deria lain jika satu deria tidak berfungsi."],
            ["5. Haiwan", "Bahagian tubuh haiwan seperti paruh, sisik, sirip, tanduk, sesungut, cangkerang dan sayap, serta kepentingannya kepada haiwan."],
            ["6. Tumbuhan", "Bahagian tumbuhan: daun, bunga, batang dan akar, serta kepentingannya."],
            ["7. Magnet", "Kegunaan magnet, bentuk magnet, tindakan magnet ke atas objek, serta tarikan dan tolakan antara kutub."],
            ["8. Penyerapan", "Objek yang boleh dan tidak boleh menyerap air, mengelas objek, dan kepentingannya dalam kehidupan."],
            ["9. Bumi", "Bentuk muka Bumi seperti gunung, pantai, bukit, lembah, sungai, kolam, tasik dan laut; jenis tanah seperti tanah kebun, tanah liat dan pasir."],
            ["10. Asas Binaan", "Bentuk asas (segitiga, segi empat sama, segi empat tepat, bulatan) dan bongkah (kubus, kuboid, piramid, prisma, kon, silinder, sfera)."],
        ])),
        ("Apakah lima deria yang anak belajar dalam Sains Tahun 1?", [
            "Lima deria yang disebut dalam DSKP ialah penglihatan, pendengaran, sentuhan, rasa dan bau. Anak "
            "diminta mengenal pasti bahagian tubuh yang berkaitan dengan setiap deria: mata, telinga, kulit, "
            "lidah dan hidung.",
            "Anak juga menggunakan deria untuk mengenal pasti objek melalui penyiasatan, dan menjelaskan dengan "
            "contoh bagaimana deria lain boleh digunakan sebagai ganti jika satu deria tidak dapat berfungsi.",
        ], None),
        ("Apa beza benda hidup dan benda bukan hidup?", [
            "DSKP membandingkan kedua-duanya berdasarkan lima ciri: bernafas, memerlukan air dan makanan, "
            "bergerak, membesar, dan membiak. Benda hidup menunjukkan kesemua ciri itu; batu tidak. Kereta boleh "
            "bergerak, tetapi ia tidak bernafas, membesar atau membiak.",
            "Anak juga belajar bahawa benda hidup memerlukan makanan, air dan udara, dan bahawa manusia dan haiwan "
            "turut memerlukan tempat perlindungan. Manusia, haiwan dan tumbuhan memenuhi keperluan ini dengan "
            "cara yang berlainan.",
        ], None),
        ("Bagaimana nak bantu anak belajar Sains Tahun 1 di rumah?", [
            "Gunakan deria dalam permainan. Letakkan benda biasa dalam bekas bertutup dan minta anak meneka "
            "dengan menyentuh, mendengar atau menghidu. Ini melatih penggunaan deria dan kemahiran memerhati.",
            "Cuba ujian penyerapan: titiskan air pada span, kain, kertas dan plastik, dan minta anak mengelas "
            "mana yang menyerap. Untuk tumbuhan, bawa anak melihat daun, batang dan akar di taman atau pasu.",
            "Untuk magnet, magnet peti sejuk yang besar cukup untuk menguji objek yang ditarik dan tidak ditarik. "
            "Elakkan magnet kecil yang boleh tertelan. Semua ini cadangan umum, bukan jaminan keputusan.",
        ], None),
        ("Di mana nak cari kuiz Sains Tahun 1?", [
            "Soalan Sains Tahun 1 terdapat di dalam aplikasi Pawa, dalam mod Darjah, dan ditanda kepada Standard "
            f"Pembelajaran DSKP. Anda boleh {pw('/mula/', 'cuba Pawa dahulu')} tanpa daftar dan tanpa kad kredit.",
            f"Pada {F.PRICES_READ_ON}, halaman {pw('/latihan/', 'latihan percuma Pawa')} memaparkan contoh soalan "
            "dengan jawapan dan penerangan untuk Matematik, Bahasa Melayu, suku kata dan huruf, dan belum ada "
            "halaman contoh soalan Sains. Apa yang percuma dan apa yang berbayar diterangkan di "
            f"{pw('/tentang/', 'Tentang Pawa')}.",
        ], None),
    ],
    "faq": [
        ("Berapa bahagian dalam Sains Tahun 1?",
         "Sepuluh bahagian bernombor dalam DSKP KSSR, bermula dengan kemahiran saintifik dan berakhir dengan "
         "asas binaan daripada bentuk."),
        ("Apakah lima deria dalam Sains Tahun 1?",
         "Penglihatan, pendengaran, sentuhan, rasa dan bau. Anak mengaitkan setiap deria dengan bahagian tubuh "
         "yang berkenaan."),
        ("Apakah keperluan asas benda hidup?",
         "Makanan, air dan udara. Manusia dan haiwan juga memerlukan tempat perlindungan."),
        ("Apakah bahagian utama tumbuhan dalam Sains Tahun 1?",
         "Daun, bunga, batang dan akar. Anak membandingkan bahagian ini dan belajar kepentingannya kepada tumbuhan."),
        ("Adakah Pawa mempunyai soalan Sains Tahun 1?",
         "Ya. Pawa mempunyai soalan Sains untuk Tahun 1 hingga Tahun 3 dalam mod Darjah. Anak boleh tetas pet "
         "dan cuba 3 soalan tanpa daftar dan tanpa kad kredit."),
    ],
    "cta_h2": "Cuba Pawa untuk Sains Tahun 1",
    "cta": (f"{pw('/mula/', 'Tetas pet dan cuba 3 soalan di Pawa')}, atau lihat contoh soalan percuma "
            f"Matematik dan Bahasa Melayu di {pw('/latihan/', 'halaman latihan')}. Maklumat harga dan apa yang percuma ada di "
            f"{pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Year 1 science in Malaysia's KSSR curriculum has ten numbered units: scientific skills, science "
             "room rules, living and non-living things, humans (the five senses), animals, plants, magnets, "
             "absorption, Earth and soil, and basic structures from shapes. The article explains each unit, "
             "what children are asked to do, and simple home activities. Pawa has Science questions for Year 1 "
             "to 3 in its Darjah mode."),
}

# ===========================================================================
# 4. Jawi tahun berapa?
# ===========================================================================
PAR43 = ("https://pardocs.sinarproject.org/documents/2019-oct-dec-parliamentary-session/"
         "oral-questions-soalan-lisan/2019-10-09-parliamentary-replies/par14p2m3-soalan-lisan-43.pdf")
ARTS["jawi"] = {
    "wave": 1,
    "title": "Jawi Tahun Berapa? Apa Sebenarnya dalam DSKP Bahasa Melayu",
    "rel_title": "Jawi Tahun Berapa? Apa Sebenarnya dalam DSKP Bahasa Melayu",
    "slug": "jawi-tahun-berapa-dskp-bahasa-melayu",
    "kw": "jawi tahun berapa",
    "desc": "Jawi tahun berapa? Dalam Bahasa Melayu, jawi bermula di Tahun 4. Asas jawi lebih awal datang daripada Pendidikan Islam, bukan Bahasa Melayu. Penjelasan ringkas.",
    "intro": [
        "Dalam kurikulum Bahasa Melayu sekolah rendah, jawi mula diajar di Tahun 4, dalam aspek seni bahasa untuk "
        "murid Tahap II. Kami tidak menemui sebarang standard jawi dalam Bahasa Melayu bagi Prasekolah atau "
        "Tahun 1 hingga Tahun 3. Ibu bapa sering tertanya-tanya kerana anak yang lebih kecil kadangkala membawa "
        "pulang buku atau kerja jawi. Jadual di bawah meringkaskan jawi mengikut mata pelajaran.",
        "Buku itu kemungkinan besar daripada Pendidikan Islam. Kurikulum Prasekolah 2026 sendiri meletakkan asas "
        "tulisan jawi di bawah Pendidikan Islam, dan KPM menyatakan pengajaran jawi ada dalam kurikulum Pendidikan "
        "Islam sejak 1982. Kelas KAFA ialah program pengajian agama yang berasingan. Artikel ini memisahkan "
        f"perkara tersebut daripada Bahasa Melayu. {F.ENTITY_SHORT}, meliputi Bahasa Melayu, Matematik, English "
        "dan Sains, tetapi tidak meliputi Pendidikan Islam atau KAFA, jadi Pawa tidak mempunyai latihan jawi.",
    ],
    "bullets": [
        "Bahasa Melayu: jawi bermula di Tahun 4 (Tahap II), dalam aspek seni bahasa.",
        "Prasekolah hingga Tahun 3: tiada standard jawi dalam Bahasa Melayu yang kami semak.",
        "Asas jawi lebih awal datang daripada Pendidikan Islam (termasuk di Prasekolah), bukan Bahasa Melayu.",
    ],
    "sections": [
        ("Jawi diajar bermula di tahun berapa?", [
            "Dalam Bahasa Melayu, jawi bermula di Tahun 4. Dalam jawapan kementerian kepada pertanyaan lisan di "
            f"Dewan Rakyat pada 9 Oktober 2019 ({ext(PAR43, 'salinan jawapan KPM')}), KPM menyatakan bahawa tulisan "
            "Jawi dilaksanakan melalui semakan semula KSSR bagi murid Tahap II, bermula dengan Tahun 4 pada 2020, "
            "Tahun 5 pada 2021 dan Tahun 6 pada 2022.",
            "KPM menerangkan pengenalan itu sebagai pengisian tambahan dalam aspek seni penulisan atau bahasa, "
            "untuk memperkaya murid dengan pengetahuan tentang seni, warisan dan sejarah bahasa Melayu, melalui "
            "buku teks Bahasa Melayu Tahap II.",
            "Jawapan yang sama juga memetik keputusan Jemaah Menteri pada 14 Ogos 2019 bahawa di Sekolah Jenis "
            "Kebangsaan, pelaksanaannya bergantung pada persetujuan PIBG serta ibu bapa dan murid sekolah "
            "berkenaan. Itu kenyataan 2019, jadi semak dengan sekolah anak anda untuk keadaan semasa.",
            "Tahap II ialah Tahun 4 hingga Tahun 6. Bagi Tahun 1 hingga Tahun 3, kami tidak menemui sebarang "
            "standard jawi dalam DSKP Bahasa Melayu. Dalam Kurikulum Prasekolah 2026 pula, rujukan jawi hanya "
            "terdapat di bawah Pendidikan Islam, bukan Bahasa Melayu.",
        ], ("Jawi mengikut mata pelajaran", ["Mata pelajaran", "Jawi bermula", "Catatan"], [
            ["Bahasa Melayu (KSSR)", "Tahun 4", "Aspek seni bahasa, Tahap II (Tahun 4 hingga Tahun 6)"],
            ["Bahasa Melayu, Prasekolah dan Tahun 1 hingga Tahun 3", "Tiada standard jawi (dalam kurikulum yang kami semak)", "Fokus pada tulisan rumi, huruf, suku kata dan kosa kata"],
            ["Pendidikan Islam", "Asas jawi sudah ada di Prasekolah (untuk murid beragama Islam)", "Mata pelajaran berasingan; sekolah rendah mengikut kurikulum Pendidikan Islam"],
            ["Kelas KAFA", "Mengikut program masing-masing", "Program agama berasingan; tidak diliputi artikel ini"],
        ])),
        ("Kenapa anak kecil saya ada buku jawi?", [
            "Kemungkinan besar buku itu daripada Pendidikan Islam, bukan Bahasa Melayu. Kurikulum Prasekolah 2026 "
            "menyenaraikan Pendidikan Islam sebagai subbidang yang memberi murid peluang mempelajari asas tulisan "
            "jawi, dan standardnya (PI 1.5) ialah mengecam dan menyebut huruf jawi, membaca perkataan yang "
            "mengandungi dua suku kata terbuka, dan menyalin perkataan. Pendidikan Islam diajar kepada murid "
            "beragama Islam.",
            "Untuk sekolah rendah, jawapan KPM 2019 yang sama menyatakan pengajaran tulisan jawi dimasukkan dalam "
            "kurikulum Pendidikan Islam sejak KBSR pada 1982 dan diteruskan dalam KSSR semakan, dan KPM turut "
            "menganjurkan kursus jawi untuk guru KAFA.",
            "Sebab lain mungkin ibu bapa yang belajar jawi semasa kecil menjangka jadual yang sama untuk anak, "
            "atau lembaran kerja jawi yang dikongsi dalam talian membawa label tahun yang ditetapkan oleh "
            "penerbitnya, bukan oleh DSKP. Kalau tidak pasti buku itu daripada subjek mana, lihat kulitnya atau "
            "tanya guru kelas.",
        ], None),
        ("Apa fokus Bahasa Melayu bagi anak Prasekolah hingga Tahun 3?", [
            "Tulisan rumi. Bagi Prasekolah, Kurikulum Prasekolah 2026 menyenaraikan mengenal bentuk dan nama huruf "
            "(BM 3.2.1) serta mengenal dan membunyikan suku kata (BM 3.2.2). Bagi Tahun 1, DSKP Bahasa Melayu "
            "disusun dalam lima aspek: mendengar dan bertutur, membaca, menulis, seni bahasa, dan tatabahasa. Tahun 2 "
            "dan Tahun 3 mengekalkan lima aspek yang sama.",
            "Seni bahasa dalam Tahun 1 merangkumi simpulan bahasa, pantun dan lagu kanak-kanak, bukan jawi.",
        ], None),
        ("Adakah Pawa mempunyai latihan jawi?", [
            "Tidak. Pawa meliputi Bahasa Melayu, Matematik, English dan Sains untuk Prasekolah hingga Tahun 3, dan "
            "tidak meliputi Pendidikan Islam atau KAFA, jadi Pawa tidak mempunyai latihan jawi. Dalam Bahasa "
            "Melayu pula, kami tidak menemui standard jawi pada tahap ini.",
            f"Apa yang ada untuk Bahasa Melayu ialah {pw('/latihan/huruf/', 'mengenal huruf')}, "
            f"{pw('/latihan/suku-kata/', 'suku kata')} dan "
            f"{pw('/latihan/bahasa-melayu-tahun-1/', 'Bahasa Melayu Tahun 1')} (golongan kata, kosa kata dan "
            f"ayat). Halaman penjelasan yang berkaitan ada di {pw('/latihan/jawi/', 'Jawi Tahun Berapa di Pawa')}.",
        ], None),
    ],
    "faq": [
        ("Jawi diajar mulai tahun berapa dalam Bahasa Melayu?",
         "Mulai Tahun 4, dalam aspek seni bahasa untuk murid Tahap II. Menurut KPM pada 2019, pelaksanaan "
         "bermula dengan Tahun 4 pada 2020, Tahun 5 pada 2021 dan Tahun 6 pada 2022."),
        ("Ada jawi dalam Bahasa Melayu Tahun 1?",
         "Tidak. Dalam DSKP Bahasa Melayu Tahun 1 hingga Tahun 3 yang kami semak, tiada standard jawi."),
        ("Kenapa anak kecil saya belajar jawi?",
         "Kemungkinan besar daripada Pendidikan Islam. Kurikulum Prasekolah 2026 meletakkan asas tulisan jawi "
         "di bawah Pendidikan Islam, dan KPM menyatakan jawi ada dalam kurikulum Pendidikan Islam sekolah "
         "rendah sejak 1982. Kelas KAFA ialah program agama berasingan."),
        ("Apa fokus Bahasa Melayu bagi anak Prasekolah hingga Tahun 3?",
         "Tulisan rumi: mengenal huruf dan suku kata bagi Prasekolah, dan mendengar, bertutur, membaca, "
         "menulis, seni bahasa dan tatabahasa bagi Tahun 1 hingga Tahun 3."),
        ("Adakah Pawa mempunyai latihan jawi?",
         "Tidak. Pawa tidak meliputi Pendidikan Islam atau KAFA, dan kami tidak menemui standard jawi dalam "
         "Bahasa Melayu pada tahap Prasekolah hingga Tahun 3. Pawa menyediakan latihan huruf, suku kata dan Bahasa Melayu Tahun 1."),
    ],
    "cta_h2": "Mula dengan Huruf dan Suku Kata",
    "cta": (f"Anak di Prasekolah hingga Tahun 3? Lihat {pw('/latihan/huruf/', 'latihan mengenal huruf')} dan "
            f"{pw('/latihan/suku-kata/', 'latihan suku kata')}, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')} "
            "tanpa daftar dan tanpa kad kredit."),
    "flip": ("In the Bahasa Melayu curriculum (KSSR), jawi first appears in Tahun 4 as part of the language arts "
             "strand for Tahap II; in a 2019 answer to parliament, KPM said the rollout began with Tahun 4 in 2020. "
             "We found no jawi standard in Bahasa Melayu for Prasekolah or Tahun 1 to 3. Children often carry jawi "
             "books earlier because Pendidikan Islam teaches it: the Kurikulum Prasekolah 2026 lists basic jawi "
             "under Pendidikan Islam, and KPM says jawi has been in the primary Pendidikan Islam curriculum since "
             "1982. KAFA is a separate religious programme. Pawa covers Bahasa Melayu, Maths, English and Science, "
             "not Pendidikan Islam or KAFA, so it has no jawi practice."),
}

# ===========================================================================
# 5. UASA bukan pengganti UPSR (+ Matriks Pembelajaran Tahun 4)
# ===========================================================================
PBS_GUIDE = ("https://www.moe.gov.my/storage/files/shares/pekeliling_dan_garis_panduan/"
             "Panduan%20Pengurusan%20PBS%20Edisi%201%20Tahun%202025.pdf")
PRAS_BG = "https://www.moe.gov.my/latar-belakang-prasekolah"
PRAS_2026 = "https://bpk.moe.gov.my/menu-docman/483-dokumen-kurikulum-prasekolah-2026"
LP_JWP = ("https://lp.moe.gov.my/files/JWP/2026/"
          "Kemaskini%2018%20Jun%20Jadual%20Waktu%20Matriks%20Pembelajaran%20Tahun%204%202026.pdf")
KPM_UASA = ("https://www.moe.gov.my/storage/files/shares/pentaksiran-berasaskan-sekolah/"
            "5.%20Panduan%20Pengurusan%20dan%20Pentadbiran%20UASA%20&%20FAQ%20UASA.pdf")
LP_FAQ = "https://lp.moe.gov.my/files/mpt4/SOALAN%20LAZIM%20MATRIKS%20PEMBELAJARAN_V2%2004092026.pdf"
LP_MP = "https://lp.moe.gov.my/index.php/peperiksaan-pentaksiran/matriks-pembelajaran"
BERNAMA = "https://bernama.com/bm/news.php?id=2577115"
ARTS["uasa"] = {
    "wave": 1,
    "title": "UASA Bukan Pengganti UPSR, dan Apa Itu Matriks Pembelajaran",
    "rel_title": "UASA Bukan Pengganti UPSR, dan Apa Itu Matriks Pembelajaran",
    "slug": "uasa-bukan-pengganti-upsr",
    "kw": "uasa bukan pengganti upsr",
    "desc": "UASA bukan pengganti UPSR. Menurut KPM, siapa yang menduduki UASA, apa itu Matriks Pembelajaran Tahun 4 2026, dan mengapa Tahun 1 hingga 3 tidak terlibat.",
    "intro": [
        "UASA bukan pengganti UPSR. Panduan KPM menyatakan bahawa ujian akhir sesi akademik (UASA) bukan "
        "menggantikan UPSR mahupun PT3. UPSR telah dimansuhkan mulai 2021 dan pemansuhan PT3 dipersetujui pada "
        "2022. UASA melibatkan murid Tahun 4 hingga Tahun 6 dan Tingkatan 1 hingga Tingkatan 3, dan jadualnya "
        "mengikut takwim setiap sekolah.",
        "Pada 2026, murid Tahun 4 di sekolah KPM turut menduduki Matriks Pembelajaran, pentaksiran baharu yang "
        "instrumennya disediakan oleh Lembaga Peperiksaan dan yang juga dinyatakan rasmi sebagai bukan pengganti "
        "UPSR. Murid yang telah ditaksir melalui Matriks bagi sesuatu mata pelajaran dikecualikan daripada UASA "
        f"bagi mata pelajaran itu. Anak Prasekolah hingga Tahun 3 belum terlibat dengan kedua-duanya, sebab itu "
        f"{F.ENTITY_SHORT}, tidak menyediakan latihan UASA. Setiap perkara dirujuk kepada dokumen rasmi KPM dan "
        "Lembaga Peperiksaan yang boleh anda baca sendiri. Jadual di bawah meringkaskan perbezaannya.",
    ],
    "bullets": [
        "UASA bukan pengganti UPSR atau PT3. Itu kata panduan rasmi KPM, bukan tafsiran.",
        "UASA: Tahun 4 hingga Tahun 6 dan Tingkatan 1 hingga Tingkatan 3. Prasekolah hingga Tahun 3 belum terlibat.",
        "Matriks Pembelajaran Tahun 4 (dijadualkan 6 hingga 8 Oktober 2026) juga bukan pengganti UPSR. Murid dikecualikan daripada UASA bagi mata pelajaran yang telah ditaksir melaluinya.",
    ],
    "sections": [
        ("Adakah UASA pengganti UPSR?", [
            "Tidak. Panduan Pengurusan dan Pentadbiran UASA yang diterbitkan KPM, seksyen 4.2, menyatakan: "
            "&#8220;Ujian akhir sesi akademik bukan menggantikan Ujian Pencapaian Sekolah Rendah (UPSR) dan "
            "Pentaksiran Tingkatan Tiga (PT3).&#8221;",
            "Seksyen 2.2.3 panduan yang sama menyatakan UPSR telah dimansuhkan mulai tahun 2021 berdasarkan "
            "keputusan Mesyuarat Jemaah Menteri pada 28 April 2021, dan Mesyuarat Jemaah Menteri pada 2 Jun 2022 "
            "bersetuju dengan pemansuhan PT3. Susulan itu, ujian akhir sesi akademik dilaksanakan sebagai "
            f"komponen Pentaksiran Bilik Darjah (PBD). Dokumen penuh: {ext(KPM_UASA, 'Panduan UASA 2024/2025 (KPM)')}.",
        ], ("UPSR, PT3, UASA dan Matriks Pembelajaran", ["Pentaksiran", "Murid terlibat", "Status", "Pengganti UPSR?"], [
            ["UPSR", "Tahun 6", "Dimansuhkan mulai 2021", "Tidak berkenaan"],
            ["PT3", "Tingkatan 3", "Pemansuhan dipersetujui pada 2 Jun 2022", "Tidak berkenaan"],
            ["UASA", "Tahun 4 hingga Tahun 6; Tingkatan 1 hingga Tingkatan 3", "Diadakan di sekolah mengikut takwim sekolah", "Tidak"],
            ["Matriks Pembelajaran", "Tahun 4 mulai 2026; Tingkatan 3 mulai 2027", "Instrumen disediakan oleh Lembaga Peperiksaan; dilaksanakan dan diskor oleh sekolah", "Tidak"],
        ])),
        ("Siapa yang menduduki UASA?", [
            "Murid Tahun 4 hingga Tahun 6 di sekolah rendah dan murid Tingkatan 1 hingga Tingkatan 3 di sekolah "
            "menengah (seksyen 5). Murid kelas peralihan tidak menduduki UASA (soalan lazim 16).",
            "Anak Prasekolah dan Tahun 1 hingga Tahun 3 belum terlibat dengan UASA. KPM memansuhkan amalan "
            "peperiksaan pertengahan dan akhir tahun bagi murid Tahap 1 (Tahun 1, Tahun 2 dan Tahun 3) di sekolah "
            "rendah KPM mulai 2019, menurut Surat Siaran KPM Bilangan 14 Tahun 2018 yang disenaraikan dalam "
            f"{ext(PBS_GUIDE, 'Panduan Pengurusan PBS Edisi 1 Tahun 2025')}. Murid Tahun 1 hingga Tahun 3 dinilai "
            "oleh guru melalui Pentaksiran Bilik Darjah, dan murid Prasekolah dinilai secara berterusan oleh guru "
            "dalam suasana semula jadi (Kurikulum Prasekolah 2026).",
        ], None),
        ("Apa sebenarnya UASA?", [
            "UASA ialah salah satu bentuk pentaksiran sumatif dalam Pentaksiran Bilik Darjah, dilaksanakan di "
            "sekolah pada akhir sesi akademik (seksyen 4.1). Tujuannya menguji tahap kognitif murid dan bukan "
            "membandingkan prestasi antara murid, sekolah, daerah dan negeri (seksyen 4.3).",
            "Panduan KPM 2024/2025 menyatakan jadual ujian akhir sesi akademik disediakan mengikut takwim sekolah "
            "masing-masing (soalan lazim 18), dan sekolah diberi autonomi merancang serta melaksanakannya mulai "
            "sesi akademik 2024/2025. Maknanya tiada jadual kebangsaan atau negeri; tarikh bagi anak anda "
            "ditetapkan oleh sekolahnya. Tarikh perekodan dan pelaporan keputusan pula dirujuk kepada surat makluman "
            "KPM tahunan dalam sistem SPPB (soalan lazim 17). Semak dengan sekolah untuk arahan terkini.",
        ], None),
        ("Apa itu Matriks Pembelajaran Tahun 4, dan adakah ia pengganti UPSR?", [
            f"Matriks Pembelajaran bukan pengganti UPSR atau PT3. Itu jawapan Lembaga Peperiksaan dalam "
            f"{ext(LP_FAQ, 'Soalan Lazim Matriks Pembelajaran')} (soalan 4).",
            "Matriks Pembelajaran ialah pentaksiran yang mengukur penguasaan murid dalam literasi, numerasi dan "
            "kompetensi belajar, untuk mengesan penguasaan awal supaya intervensi bersasar boleh dilaksanakan. "
            "Ia melibatkan murid sekolah KPM: Tahun 4 mulai 2026 dan Tingkatan 3 mulai 2027. Bagi sekolah agensi "
            "kerajaan dan sekolah swasta berdaftar, pelaksanaannya pilihan institusi masing-masing (soalan 5 dan 6). "
            "Mata pelajaran yang terlibat bagi Tahun 4 ialah Bahasa Melayu, Bahasa Inggeris, Matematik dan Sains, "
            "serta Bahasa Cina di SJKC dan Bahasa Tamil di SJKT (soalan 8).",
            f"Pada 2026 ia dijadualkan berlangsung dari 6 hingga 8 Oktober, mengikut {ext(LP_JWP, 'jadual waktu rasmi Lembaga Peperiksaan')} "
            f"dan {ext(BERNAMA, 'laporan Bernama')}, dan tertakluk kepada arahan Lembaga Peperiksaan jika "
            "terjejas oleh keadaan luar jangka seperti jerebu (soalan 18). Instrumen disediakan oleh Lembaga "
            "Peperiksaan, manakala pentadbiran dan penskoran dilaksanakan oleh sekolah (soalan 10). Murid yang "
            "telah ditaksir melalui Matriks bagi sesuatu mata pelajaran dikecualikan daripada UASA bagi mata "
            "pelajaran itu (soalan 9). Keputusannya tidak digunakan untuk kemasukan ke sekolah khusus, yang kekal "
            "melalui Pentaksiran Kemasukan Sekolah Khusus (soalan 13).",
        ], None),
        ("Apa maksudnya untuk ibu bapa anak Prasekolah hingga Tahun 3?", [
            "Buat masa ini, UASA dan Matriks Pembelajaran tidak melibatkan anak di tahap ini, dan UPSR serta PT3 "
            "telah dimansuhkan. Pengarah Peperiksaan, Ab Aziz Mamat, dilaporkan menyatakan dalam laporan Bernama "
            "pada 6 Julai 2026 bahawa UPSR dan PT3 tidak akan dikembalikan.",
            "Anak anda dinilai oleh guru sepanjang tahun. "
            f"{F.ENTITY_SHORT}, menyediakan latihan untuk Prasekolah hingga "
            "Tahun 3, tetapi tidak untuk Tahun 4 hingga Tahun 6, jadi ia tidak boleh membantu murid Tahun 4 "
            "bersedia untuk Matriks.",
            f"Untuk penjelasan lanjut dalam gaya soal jawab, lihat {pw('/latihan/uasa/', 'UASA di Pawa')}, "
            f"{pw('/latihan/uasa/upsr/', 'UASA dan UPSR')} dan "
            f"{pw('/latihan/matriks-pembelajaran-tahun-4/', 'Matriks Pembelajaran Tahun 4')}.",
        ], None),
    ],
    "faq": [
        ("Adakah UASA sama dengan UPSR?",
         "Tidak. Panduan rasmi KPM menyatakan UASA bukan menggantikan UPSR dan PT3, dan UPSR telah dimansuhkan "
         "mulai 2021."),
        ("Murid tahun berapa yang menduduki UASA?",
         "Murid Tahun 4 hingga Tahun 6 dan Tingkatan 1 hingga Tingkatan 3. Prasekolah dan Tahun 1 hingga "
         "Tahun 3 belum terlibat."),
        ("Bilakah UASA diadakan?",
         "Pada akhir sesi akademik, mengikut takwim sekolah masing-masing. Tiada jadual kebangsaan atau "
         "negeri, menurut panduan KPM 2024/2025, dan tarikh perekodan dan pelaporan dirujuk kepada surat "
         "makluman KPM tahunan."),
        ("Adakah murid Tahun 4 masih menduduki UASA pada 2026?",
         "Bagi mata pelajaran yang telah ditaksir melalui Matriks Pembelajaran, murid dikecualikan daripada "
         "UASA, menurut Soalan Lazim Lembaga Peperiksaan. Mata pelajaran lain mengikut keputusan dan takwim sekolah."),
        ("Adakah UPSR akan dikembalikan?",
         "Pengarah Peperiksaan, Ab Aziz Mamat, dilaporkan menyatakan pada 6 Julai 2026 bahawa UPSR dan PT3 "
         "tidak akan dikembalikan. Matriks Pembelajaran pula dinyatakan rasmi sebagai bukan pengganti UPSR atau PT3."),
    ],
    "cta_h2": "Baca Lanjut",
    "cta": (f"Penjelasan soal jawab ada di {pw('/latihan/uasa/', 'UASA di Pawa')}. Anak di Prasekolah hingga "
            f"Tahun 3? {pw('/mula/', 'Tetas pet dan cuba 3 soalan')} tanpa daftar dan tanpa kad kredit, atau lihat "
            f"{pw('/latihan/', 'latihan percuma')} mengikut mata pelajaran."),
    "flip": ("UASA (the end-of-session academic test) is not a replacement for UPSR, according to KPM's official "
             "guide (2024/2025). UPSR was abolished from 2021 and the abolition of PT3 was agreed in 2022. UASA is "
             "sat by Tahun 4 to 6 and Tingkatan 1 to 3 only, on each school's own calendar. In 2026 Tahun 4 pupils "
             "in KPM schools also sit Matriks Pembelajaran (scheduled 6 to 8 October), a national standard "
             "assessment whose instrument is set by Lembaga Peperiksaan and run by schools. It is also officially "
             "not a UPSR replacement, and pupils are exempt from UASA for subjects assessed in it. Prasekolah to "
             "Tahun 3 children are not part of either."),
}

# ===========================================================================
# WAVE 2
# ===========================================================================
# ---- 6. Suku kata terbuka dan tertutup -------------------------------------
ARTS["suku"] = {
    "wave": 2,
    "title": "Suku Kata Terbuka dan Tertutup: Beza, Contoh dan Bila Anak Mula Belajar",
    "rel_title": "Suku Kata Terbuka dan Tertutup: Beza, Contoh dan Bila Anak Mula Belajar",
    "slug": "suku-kata-terbuka-dan-tertutup",
    "kw": "suku kata terbuka dan tertutup",
    "desc": "Suku kata terbuka tamat dengan vokal, suku kata tertutup dengan konsonan. Beza, contoh KV dan KVK, dan apa yang diminta Kurikulum Prasekolah 2026 daripada anak.",
    "intro": [
        "Kalau suku kata tamat dengan vokal, ia terbuka, seperti ba dan ju dalam baju. Kalau tamat dengan "
        "konsonan, ia tertutup, seperti sut dalam kasut. Itulah beza utamanya, dan ia penting kerana pola "
        "suku kata mempengaruhi sama ada sesuatu perkataan terasa mudah atau susah bagi anak yang baru belajar "
        "membaca. Kurikulum Prasekolah 2026, yang menggantikan KSPK Semakan 2017 mulai Januari 2026, meminta "
        "anak mengenal dan membunyikan suku kata (KV dan KVK), kemudian mengenal dan membaca perkataan yang "
        "mempunyai suku kata terbuka dan tertutup.",
        f"Artikel ini menerangkan pola KV dan KVK dengan contoh, bila anak biasanya bersedia, dan cara berlatih "
        f"di rumah. Perkataan seperti baju, kasut, lampu dan bantal digunakan sepanjang artikel. Ia ditulis untuk "
        f"ibu bapa anak Prasekolah dan tidak menggantikan guru atau buku latihan. {F.ENTITY_SHORT}, mempunyai "
        "latihan suku kata percuma untuk anak Prasekolah.",
    ],
    "bullets": [
        "Terbuka: tamat dengan vokal (ba, ju, me). Tertutup: tamat dengan konsonan (sut, tang).",
        "Kurikulum Prasekolah 2026 (BM 3.2.2 dan 3.2.3): mengenal dan membunyikan suku kata, kemudian membaca perkataan bersuku kata terbuka dan tertutup.",
        "Perangkap biasa: ng dan ny ialah digraf, iaitu dua huruf yang mewakili satu bunyi.",
    ],
    "sections": [
        ("Bagaimana nak bezakan suku kata terbuka daripada suku kata tertutup?", [
            "Lihat huruf terakhir suku kata itu. Vokal (a, e, i, o, u) menjadikannya terbuka; konsonan "
            "menjadikannya tertutup. Perkataan baju dipecahkan kepada ba dan ju, dan kedua-duanya terbuka. "
            "Kasut dipecahkan kepada ka (terbuka) dan sut (tertutup).",
            "Satu perkataan boleh mengandungi kedua-duanya, dan di situlah anak mula rasa sesuatu perkataan lebih "
            "susah. Perkataan yang semua suku katanya terbuka lazimnya lebih mudah dibunyikan dan dicantum.",
            "Kurikulum Prasekolah 2026 menyenaraikan enam pola untuk membaca perkataan: KV+KV, KV+KV+KV, KVK, "
            "V+KV, V+KVK dan KV+KVK. Pola KVK+KV dan KVK+KVK, seperti lampu dan bantal, tidak disenaraikan dalam "
            "kurikulum itu tetapi ialah pola biasa dalam bahasa Melayu.",
        ], ("Contoh suku kata dan pola dalam perkataan biasa", ["Perkataan", "Suku kata", "Pola", "Jenis"], [
            ["baju", "ba-ju", "KV+KV", "kedua-duanya terbuka"],
            ["kereta", "ke-re-ta", "KV+KV+KV", "ketiga-tiganya terbuka"],
            ["ibu", "i-bu", "V+KV", "kedua-duanya terbuka"],
            ["bas", "bas", "KVK", "tertutup"],
            ["ubat", "u-bat", "V+KVK", "satu terbuka, satu tertutup"],
            ["kasut", "ka-sut", "KV+KVK", "satu terbuka, satu tertutup"],
            ["lampu", "lam-pu", "KVK+KV", "satu tertutup, satu terbuka"],
            ["bantal", "ban-tal", "KVK+KVK", "kedua-duanya tertutup"],
        ])),
        ("Apakah maksud KV dan KVK?", [
            "Dalam pola ini, huruf K mewakili konsonan dan huruf V mewakili vokal. KV ialah satu konsonan diikuti "
            "satu vokal, seperti ba. KVK ialah konsonan, vokal dan konsonan, seperti sut atau bas. Guru dan buku "
            "latihan menulis pola ini untuk menunjukkan susunan huruf dalam sesuatu suku kata.",
            "Glosari Kurikulum Prasekolah 2026 sendiri memakai istilah suku kata terbuka (KV), iaitu suku kata yang "
            "diakhiri dengan vokal, dan suku kata tertutup (KVK), iaitu suku kata yang diakhiri dengan konsonan. "
            "Anda akan nampak tulisan seperti KV+KVK pada lembaran kerja sekolah. Ibu bapa elok mengenalinya, "
            "tetapi anak tidak perlu menghafalnya.",
        ], None),
        ("Bila anak mula belajar suku kata terbuka dan tertutup?", [
            "Di Prasekolah, iaitu bagi kanak-kanak yang berumur empat hingga enam tahun menurut "
            f"{ext(PRAS_BG, 'KPM')}. Kurikulum Prasekolah 2026 meminta "
            "anak mengenal dan membunyikan suku kata (BM 3.2.2), kemudian mengenal dan membaca perkataan yang "
            "mempunyai suku kata terbuka dan tertutup (BM 3.2.3).",
            "Kurikulum itu tidak lagi mengasingkan standard mengikut lajur umur 4+ dan 5+ seperti KSPK Semakan "
            "2017, yang meletakkan membunyikan suku kata pada kumpulan umur 4+ dan membaca perkataan campuran pada "
            "kumpulan umur 5+. "
            "Pentaksiran Prasekolah juga tidak bertujuan membandingkan murid atau melabelkan murid berdasarkan "
            "prestasi mereka. Kurikulum itu juga tidak menetapkan umur bagi setiap standard, jadi tiada umur yang "
            "tepat bila anak patut bersedia, dan setiap anak berkembang pada kadar sendiri.",
            "Satu cara menyemak kesediaan: minta anak membaca tiga perkataan dua suku kata terbuka, misalnya "
            "meja, gigi dan kuda. Kalau lancar, cuba satu perkataan bersuku kata tertutup seperti bulan. Kalau "
            "anak masih ragu pada suku kata terbuka, tidak perlu tergesa-gesa; teruskan di situ dahulu.",
        ], None),
        ("Kenapa ng dan ny mengelirukan dalam suku kata?", [
            "Kerana ng dan ny ialah digraf: dua huruf yang mewakili satu bunyi konsonan, bukan dua bunyi yang "
            "disebut berasingan. Perhatikan perkataan tangan: ia dipecahkan kepada ta dan ngan, bukan tan dan "
            "gan, sebab ng ialah satu konsonan. Begitu juga nyanyi, yang dipecahkan kepada nya dan nyi.",
            "Sebut perkataan itu perlahan-lahan dan dengar di mana suara berhenti. Kucing ialah ku-cing dan "
            "binatang ialah bi-na-tang; kedua-duanya berakhir dengan suku kata tertutup yang diakhiri oleh digraf ng.",
        ], None),
        ("Bagaimana nak ajar anak cantum dan pecah suku kata di rumah?", [
            "Mulakan dengan perkataan dua suku kata terbuka sahaja, seperti baju dan kuda. Sebut satu suku kata "
            "pada satu masa dengan anak memerhati mulut anda, kemudian rapatkan bunyinya sehingga menjadi "
            "perkataan penuh.",
            "Pilih perkataan yang anak sudah faham maknanya, seperti susu dan roti. Apabila anak lancar "
            "mencantum, songsangkan latihan itu: sebut satu perkataan penuh dan minta anak memecahkannya kepada "
            "suku kata. Tambah suku kata tertutup hanya selepas itu. Semua ini cadangan umum, bukan jaminan keputusan.",
        ], None),
        ("Di mana nak cari latihan suku kata percuma?", [
            f"Halaman {pw('/latihan/suku-kata/', 'latihan suku kata di Pawa')} menerangkan suku kata terbuka dan "
            f"tertutup dengan latihan percuma untuk anak Prasekolah, dan ada halaman berasingan untuk "
            f"{pw('/latihan/suku-kata/tertutup/', 'suku kata tertutup')}. Untuk peringkat sebelumnya, lihat "
            f"{pw('/latihan/huruf/', 'latihan mengenal huruf')}.",
            f"{F.FREE}",
        ], None),
    ],
    "faq": [
        ("Apa itu suku kata terbuka?",
         "Suku kata yang tamat dengan huruf vokal, contohnya ba, ju, me dan na dalam perkataan baju dan menara."),
        ("Apa itu suku kata tertutup?",
         "Suku kata yang tamat dengan huruf konsonan, contohnya sut dalam kasut dan tang dalam binatang."),
        ("Perkataan kasut ada berapa suku kata dan jenis apa?",
         "Dua suku kata: ka (terbuka) dan sut (tertutup). Polanya KV+KVK."),
        ("Bila anak mula belajar suku kata tertutup?",
         "Di Prasekolah. Kurikulum Prasekolah 2026 meminta anak mengenal dan membunyikan suku kata, kemudian "
         "membaca perkataan bersuku kata terbuka dan tertutup. KSPK Semakan 2017, yang digantikannya, meletakkan "
         "membunyikan suku kata pada kumpulan umur 4+ dan membaca perkataan campuran pada kumpulan umur 5+."),
        ("Adakah ng dan ny satu suku kata?",
         "Tidak. Ng dan ny ialah digraf, iaitu dua huruf yang mewakili satu bunyi konsonan, bukan satu suku kata. "
         "Dalam tangan, suku katanya ta dan ngan, dan ngan ialah satu suku kata tertutup."),
    ],
    "cta_h2": "Cuba Latihan Suku Kata",
    "cta": (f"Lihat {pw('/latihan/suku-kata/', 'latihan suku kata percuma')}, atau "
            f"{pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar dan tanpa kad kredit."),
    "flip": ("An open syllable ends in a vowel (ba, ju) and a closed syllable ends in a consonant (sut in kasut). "
             "Teachers write the patterns as KV and KVK. Malaysia's Kurikulum Prasekolah 2026, which replaced KSPK "
             "Semakan 2017 from January 2026, asks children to recognise and sound out syllables, then read words "
             "with open and closed syllables. The old 4+ and 5+ age columns no longer appear. The digraphs ng and "
             "ny are two letters that make one sound. Pawa has free syllable practice for Prasekolah children."),
}

# ---- 7. Tatabahasa BM Tahun 1 ---------------------------------------------
ARTS["tatabahasa"] = {
    "wave": 2,
    "title": "Tatabahasa Bahasa Melayu Tahun 1: Kata Nama, Kerja, Adjektif, Hubung",
    "rel_title": "Tatabahasa Bahasa Melayu Tahun 1: Kata Nama, Kerja, Adjektif, Hubung",
    "slug": "tatabahasa-bahasa-melayu-tahun-1",
    "kw": "tatabahasa bahasa melayu tahun 1",
    "desc": "Tatabahasa Bahasa Melayu Tahun 1 mengikut DSKP: kata nama, kata kerja, kata adjektif dan kata hubung dengan contoh mudah dan cara membantu anak di rumah.",
    "intro": [
        "Tatabahasa ialah aspek kelima dalam DSKP Bahasa Melayu Tahun 1, selepas mendengar dan bertutur, membaca, "
        "menulis dan seni bahasa. Di sinilah anak mula belajar membezakan perkataan mengikut tugasnya: yang "
        "menamakan sesuatu (kata nama), yang menyatakan perbuatan (kata kerja), yang memerihalkan ciri (kata "
        "adjektif), dan yang menyambung idea (kata hubung). "
        "Artikel ini menerangkan setiap satu dengan contoh ringkas, apa yang DSKP minta anak lakukan, dan satu "
        "soalan mudah yang membantu anak membezakannya. Ia mengikut Standard 5.1.1 hingga 5.1.4 dalam DSKP, dan "
        "ayat contoh sengaja dipendekkan supaya boleh dibaca kuat-kuat bersama anak.",
        f"Contoh soalan dengan jawapan dan penerangan boleh dicuba di halaman latihan Bahasa Melayu Tahun 1 di "
        f"{F.ENTITY_SHORT}. Artikel ini ditulis untuk ibu bapa yang mahu membantu di rumah tanpa membaca seluruh "
        "dokumen DSKP, dan tidak menggantikan buku teks atau guru kelas.",
    ],
    "bullets": [
        "Ujian cepat: tanya apa atau siapa untuk kata nama, buat apa untuk kata kerja, dan bagaimana untuk kata adjektif.",
        "Kata hubung gabungan seperti dan, atau dan tetapi menyambung perkataan, frasa atau ayat.",
        "DSKP juga merangkumi kata terbitan, kata majmuk, kata ganda dan jenis ayat.",
    ],
    "sections": [
        ("Apa itu kata nama, dan apa beza kata nama am dengan kata nama khas?", [
            "Kata nama ialah perkataan yang menamakan orang, benda, tempat atau perkara. Kata nama am ialah nama "
            "umum, seperti budak, kucing dan sekolah. Kata nama khas ialah nama tertentu yang bermula dengan huruf "
            "besar, seperti Ali, Kuala Lumpur dan Sungai Perak.",
            "Standard 5.1.1 dalam DSKP Bahasa Melayu Tahun 1 meminta anak memahami dan mengenal pasti penggunaan "
            "golongan kata mengikut konteks, dengan empat jenis disenaraikan: kata nama am, kata nama khas, kata "
            "ganti nama dan penjodoh bilangan.",
        ], ("Empat perkara dalam Standard 5.1.1", ["Jenis", "Maksud", "Contoh"], [
            ["Kata nama am", "Nama umum bagi orang, benda atau tempat", "budak, kucing, buku, sekolah"],
            ["Kata nama khas", "Nama tertentu, bermula dengan huruf besar", "Ali, Kuala Lumpur, Sungai Perak"],
            ["Kata ganti nama", "Perkataan yang menggantikan kata nama", "saya, dia, kami, mereka"],
            ["Penjodoh bilangan", "Perkataan yang menjodohkan bilangan dengan benda", "sebuah rumah, seekor kucing, sebatang pensel"],
        ])),
        ("Apa itu kata kerja?", [
            "Kata kerja ialah perkataan yang menyatakan perbuatan, seperti makan, baca dan lari. Standard 5.1.2 "
            "meminta anak memahami, mengenal pasti dan menggunakan kata kerja transitif dan kata kerja pasif.",
            "Kata kerja transitif memerlukan objek. Dalam ayat Adik makan nasi, makan ialah kata kerja transitif "
            "dan nasi ialah objeknya. Dalam bentuk pasif, ayat itu menjadi Nasi dimakan oleh adik.",
            "Satu perangkap biasa: perkataan yang sama boleh bertukar golongan. Makan ialah kata kerja, tetapi "
            "makanan ialah kata nama. Anak yang menghafal senarai perkataan akan tersasar apabila bentuknya berubah, "
            "jadi ajar anak bertanya soalan kepada ayat itu.",
        ], None),
        ("Apa itu kata adjektif?", [
            "Kata adjektif memerihalkan ciri atau keadaan orang, benda atau perkara, seperti besar, kecil, cantik "
            "dan panas. Dalam ayat Rumah itu besar, besar menerangkan rumah.",
            "Soalan mudah untuk anak ialah bagaimana. Rumah itu bagaimana? Besar. Standard 5.1.3 meminta anak "
            "memahami, mengenal pasti dan menggunakan kata adjektif mengikut konteks.",
        ], None),
        ("Apa itu kata hubung?", [
            "Kata hubung ialah perkataan yang menyambung dua perkataan, frasa atau ayat. Dalam DSKP, kata hubung "
            "gabungan ialah sebahagian daripada kata tugas di bawah Standard 5.1.4. Contohnya dan, atau dan tetapi.",
            "Ali dan Siti pergi ke sekolah. Adik mahu teh atau kopi. Dia kecil tetapi kuat. Kata tugas dalam "
            "standard yang sama juga merangkumi kata perintah, kata seru, kata sendi nama, kata arah dan kata tanya.",
        ], None),
        ("Bagaimana nak bantu anak Tahun 1 membezakan golongan kata di rumah?", [
            "Guna tiga soalan. Apa atau siapa? Itu kata nama. Buat apa? Itu kata kerja. Bagaimana? Itu kata "
            "adjektif. Soalan-soalan ini boleh digunakan pada sesuatu perkataan apabila anak melihatnya dalam ayat.",
            "Bacakan satu ayat pendek setiap hari dan minta anak menunjuk satu kata nama dan satu kata kerja. "
            "Beberapa minit sehari mudah dimuatkan dalam jadual harian. Semua ini cadangan umum, bukan jaminan "
            "keputusan, dan guru kelas anak ialah rujukan terbaik untuk kelemahan khusus anak anda.",
        ], None),
        ("Di mana nak cari latihan tatabahasa Bahasa Melayu Tahun 1?", [
            f"Halaman {pw('/latihan/bahasa-melayu-tahun-1/', 'Bahasa Melayu Tahun 1 di Pawa')} memaparkan contoh "
            f"soalan percuma dengan jawapan dan penerangan, ditanda kepada Standard Pembelajaran KPM. Ada halaman "
            f"berasingan untuk {pw('/latihan/bahasa-melayu-tahun-1/kata-nama/', 'kata nama')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/kata-kerja/', 'kata kerja')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/kata-adjektif/', 'kata adjektif')} dan "
            f"{pw('/latihan/bahasa-melayu-tahun-1/kata-hubung/', 'kata hubung')}.",
            f"{F.FREE}",
        ], None),
    ],
    "faq": [
        ("Apa itu golongan kata?",
         "Golongan kata ialah jenis perkataan mengikut tugasnya dalam ayat, seperti kata nama, kata kerja, "
         "kata adjektif dan kata tugas."),
        ("Apa beza kata nama am dengan kata nama khas?",
         "Kata nama am ialah nama umum seperti budak dan sekolah. Kata nama khas ialah nama tertentu yang "
         "bermula dengan huruf besar, seperti Ali dan Kuala Lumpur."),
        ("Bagaimana nak tahu sesuatu perkataan ialah kata kerja?",
         "Tanya buat apa. Kalau perkataan itu menjawab soalan itu, seperti makan, baca atau lari, ia kata kerja."),
        ("Apakah contoh kata hubung?",
         "Dan, atau dan tetapi. Contohnya Ali dan Siti, teh atau kopi, dia kecil tetapi kuat."),
        ("Adakah latihan tatabahasa di Pawa mengikut DSKP?",
         "Ya. Soalan Bahasa Melayu Tahun 1 di Pawa ditanda kepada Standard Pembelajaran dalam DSKP KSSR."),
    ],
    "cta_h2": "Cuba Latihan Tatabahasa",
    "cta": (f"Buka {pw('/latihan/bahasa-melayu-tahun-1/', 'latihan Bahasa Melayu Tahun 1 di Pawa')} untuk contoh "
            f"soalan percuma, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar."),
    "flip": ("Grammar is the fifth strand of the Year 1 Bahasa Melayu curriculum (DSKP). Children learn noun types "
             "(common nouns, proper nouns, pronouns and classifiers), verbs (transitive and passive), adjectives, "
             "and conjunctions such as dan, atau and tetapi. A simple test: nouns answer apa or siapa, verbs answer "
             "buat apa, adjectives answer bagaimana. Free worked examples are on Pawa's Bahasa Melayu Tahun 1 page."),
}

# ---- 8. Cara pilih aplikasi latihan ---------------------------------------
ARTS["cari"] = {
    "wave": 2,
    "title": "Cara Pilih Aplikasi Latihan Anak Prasekolah hingga Tahun 3: 10 Soalan",
    "rel_title": "Cara Pilih Aplikasi Latihan Anak Prasekolah hingga Tahun 3: 10 Soalan",
    "slug": "cara-pilih-aplikasi-latihan-anak-prasekolah-tahun-3",
    "kw": "aplikasi latihan anak prasekolah",
    "desc": "Cara pilih aplikasi latihan untuk anak Prasekolah hingga Tahun 3: sepuluh soalan tentang silibus, iklan, data, harga dan had, dijawab untuk Pawa sebagai contoh.",
    "intro": [
        "Memilih aplikasi latihan untuk anak Prasekolah hingga Tahun 3 jadi lebih mudah bila anda tahu apa yang "
        "perlu ditanya. Artikel ini memberi sepuluh soalan yang boleh digunakan untuk menilai mana-mana aplikasi: "
        "ikut silibus mana, sesuai untuk umur berapa, ada iklan atau pembelian dalam permainan, siapa yang boleh "
        "berhubung dengan anak, bagaimana data anak dikendalikan, apa yang percuma sebenarnya, berapa harganya, "
        "bagaimana anak digalakkan berlatih, di mana ia berjalan, dan apa yang tidak boleh dilakukannya.",
        f"Setiap soalan dijawab untuk {F.ENTITY_SHORT}, sebagai contoh, berdasarkan halaman rasmi Pawa dan "
        "butiran produknya pada 9 Oktober 2026. Tiada aplikasi lain dinamakan atau dibandingkan, dan soalan yang "
        "sama boleh ditanya kepada mana-mana aplikasi. Senarai ini bukan ranking dan tidak mengatakan mana-mana "
        "aplikasi terbaik. Mulakan dengan soalan yang paling penting bagi keluarga anda.",
    ],
    "bullets": [
        "Tanya silibus, umur, iklan, orang asing, data, apa yang percuma, harga, cara anak digalakkan, platform dan had.",
        "Perkataan seperti 'ikut silibus KPM' bukan kelulusan KPM. Minta aplikasi menyatakan dengan jelas.",
        "Setiap soalan ada jawapan untuk Pawa, termasuk satu soalan tentang apa yang Pawa tidak boleh lakukan.",
    ],
    "sections": [
        ("Aplikasi ini ikut silibus mana?", [
            "Untuk Pawa: soalan Tahun 1 hingga Tahun 3 mengikut KSSR dan standard DSKP, dan aktiviti Prasekolah "
            "dipetakan ke kemahiran KSPK (Semakan 2017), meliputi sebahagian sahaja. Pawa tidak mempunyai "
            "kelulusan atau pengiktirafan daripada Kementerian Pendidikan Malaysia.",
            "Soalan untuk mana-mana aplikasi: apakah KSSR dan DSKP bagi Tahun 1 hingga Tahun 6, dan kurikulum "
            "Prasekolah yang betul bagi Prasekolah (Kurikulum Prasekolah 2026 menggantikan KSPK Semakan 2017 mulai "
            "Januari 2026)? Tanya juga apa yang dimaksudkan dengan ikut silibus, kerana mengikut silibus bukan "
            "bermakna mendapat kelulusan.",
        ], None),
        ("Aplikasi ini sesuai untuk umur berapa?", [
            "Untuk Pawa: anak Prasekolah hingga Tahun 3, kira-kira umur 4 hingga 9. Mod Ceria untuk Prasekolah dan "
            "mod Darjah untuk Tahun 1 hingga Tahun 3, dengan empat mata pelajaran: Matematik, Bahasa Melayu, "
            "English dan Sains.",
            "Soalan untuk mana-mana aplikasi: apakah julat umur atau tahun yang dinyatakan, dan sama ada aplikasi "
            "menjelaskan mod untuk setiap peringkat? Aplikasi untuk anak 4 tahun dan anak 9 tahun tidak "
            "sepatutnya kelihatan sama.",
        ], None),
        ("Ada iklan atau pembelian dalam permainan?", [
            f"Untuk Pawa: {F.SAFETY[0].lower()}{F.SAFETY[1:]}",
            "Soalan untuk mana-mana aplikasi: adakah anak akan melihat iklan atau ditawarkan pembelian semasa "
            "bermain? Dua perkara ini paling mudah disemak dan paling penting.",
        ], None),
        ("Siapa yang boleh berhubung dengan anak dalam aplikasi ini?", [
            "Untuk Pawa: tiada perbualan dengan orang asing, dan Pawa tidak mempunyai ciri sembang atau rakan "
            "antara kanak-kanak. Kad Pet AI dibuat daripada pet anak, bukan daripada gambar anak.",
            "Soalan untuk mana-mana aplikasi: adakah aplikasi mempunyai ciri sembang atau ciri sosial antara "
            "kanak-kanak, dan boleh orang asing menghubungi anak anda?",
        ], None),
        ("Bagaimana data anak dikendalikan?", [
            f"Untuk Pawa: dasar privasi dan terma ada di halaman {pw('/privacy/', 'Dasar Privasi')} dan "
            f"{pw('/terms/', 'Terma Penggunaan')}, dan soalan khusus tentang data anak boleh dihantar kepada "
            "hello@tachysx.com. Artikel ini tidak menerangkan apa yang dilakukan Pawa dengan data; baca dasar "
            "itu sendiri.",
            "Soalan untuk mana-mana aplikasi: apakah maklumat tentang anak yang dikumpulkan, siapa yang "
            "menerimanya, dan adakah dasar privasi aplikasi itu ditulis dalam bahasa yang anda faham?",
        ], None),
        ("Apa yang percuma sebenarnya?", [
            f"Untuk Pawa: {F.FREE} Jumlah itu diberi sekali sahaja dan tidak diset semula setiap hari. Latihan "
            "tanpa had memerlukan Premium.",
            "Soalan untuk mana-mana aplikasi: berapa soalan percuma, perlukah daftar, percuma itu sekali sahaja "
            "atau setiap hari, dan apa yang berlaku selepas itu? Minta butiran, bukan hanya perkataan percuma.",
        ], None),
        ("Berapa harganya, dan boleh batal bila-bila masa?", [
            f"Untuk Pawa, mengikut {pw('/harga/', 'halaman Harga Pawa')} dan Tentang Pawa pada "
            f"{F.PRICES_READ_ON}: RM9.90 sebulan untuk 1 anak, RM19.90 sebulan untuk sehingga 3 anak, RM149 "
            "setahun untuk sehingga 3 anak (bayar sekali), atau Pas 1 Bulan RM12.90 (bayar sekali, 30 hari, 1 anak, "
            "tanpa auto-renew). Langganan bulanan boleh dibatalkan bila-bila masa.",
            "Soalan untuk mana-mana aplikasi: berapa harga setiap pelan, berapa anak dilindungi, bagaimana "
            "bayaran dibuat, dan adakah langganan diperbaharui sendiri? Semak halaman harga aplikasi itu, bukan "
            "hanya iklan.",
        ], None),
        ("Bagaimana anak digalakkan untuk berlatih?", [
            "Untuk Pawa: anak berlatih sebab nak besarkan pet dia. Pet yang penat tidak memotong kemajuan anak, "
            "dan pet tidak menyalahkan anak atau mengancam untuk pergi. Itu menerangkan pet, bukan keseluruhan "
            "aplikasi: Tahun 1 hingga Tahun 3 mempunyai streak latihan, dan jawapan yang salah ditandakan.",
            "Soalan untuk mana-mana aplikasi: apa yang menarik anak kembali, dan adakah aplikasi menggunakan "
            "mesej yang menyalahkan anak apabila dia berhenti bermain?",
        ], None),
        ("Di mana aplikasi ini berjalan, dan perlu muat turun?", [
            "Untuk Pawa: ia berjalan terus dalam browser telefon, tablet atau komputer, dan boleh ditambah ke "
            f"skrin utama. Tiada app untuk di-download. Cuba dahulu di {pw('/mula/', 'halaman Mula Pawa')}.",
            "Soalan untuk mana-mana aplikasi: adakah ia berjalan dalam browser atau perlu dipasang, dan peranti "
            "apa yang disokong?",
        ], None),
        ("Apa yang aplikasi ini tidak boleh lakukan?", [
            "Untuk Pawa: ia bukan pasaran tuisyen kerana tiada guru manusia di dalamnya, bukan pembantu kerja "
            "sekolah, dan bukan lembaran kerja yang boleh dicetak. Ia tidak menggantikan latihan menulis dengan "
            "pensil atau guru kelas, tidak meliputi Pendidikan Islam, dan tidak menyediakan latihan untuk Tahun 4 "
            "hingga Tahun 6.",
            "Soalan untuk mana-mana aplikasi: apa yang aplikasi itu sendiri akui tidak dapat dilakukannya? "
            "Aplikasi yang tidak menyenaraikan had apa-apa patut ditanya lagi.",
        ], None),
    ],
    "faq": [
        ("Bagaimana nak pilih aplikasi latihan untuk anak Prasekolah hingga Tahun 3?",
         "Tanya sepuluh perkara: silibus, umur, iklan dan pembelian dalam permainan, orang asing, data anak, apa "
         "yang percuma, harga, cara anak digalakkan berlatih, di mana aplikasi berjalan, dan apa yang tidak "
         "boleh dilakukannya."),
        ("Apa maksud ikut silibus KPM pada sesebuah aplikasi?",
         "Ia bermaksud kandungan disusun mengikut standard dalam DSKP atau dokumen kurikulum Prasekolah. Ia bukan "
         "kelulusan atau pengiktirafan daripada KPM kecuali aplikasi itu menyatakan sebaliknya dengan bukti."),
        ("Adakah Pawa percuma?",
         "Pawa percuma sebahagiannya. Anak boleh tetas pet dan cuba 3 soalan tanpa daftar, dan akaun percuma "
         "membuka 2 set latihan penuh (4 untuk Prasekolah). Latihan tanpa had memerlukan Premium."),
        ("Adakah Pawa mempunyai iklan?",
         f"Tidak. {F.SAFETY}"),
    ],
    "cta_h2": "Semak Sendiri",
    "cta": (f"Semak jawapan di {pw('/tentang/', 'Tentang Pawa')} dan {pw('/harga/', 'Harga Pawa')}, atau "
            f"{pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar dan tanpa kad kredit."),
    "flip": ("Ten questions parents can ask about any practice app for Prasekolah to Tahun 3 children: which "
             "curriculum it follows (KSSR/DSKP, and the current preschool curriculum), the age range, ads and "
             "in-app purchases, who can contact the child, how child data is handled, what is actually free, the "
             "price and cancellation terms, how the child is encouraged without guilt, where it runs, and what it "
             "cannot do. Each question is answered for Pawa as a worked example, including its limits; no other "
             "app is named."),
}

# ---- 9. Lembaran kerja PDF atau latihan interaktif -------------------------
ARTS["pdf"] = {
    "wave": 2,
    "title": "Lembaran Kerja PDF atau Latihan Interaktif untuk Anak Kecil",
    "rel_title": "Lembaran Kerja PDF atau Latihan Interaktif untuk Anak Kecil",
    "slug": "lembaran-kerja-pdf-atau-latihan-interaktif",
    "kw": "lembaran kerja pdf atau latihan interaktif",
    "desc": "Lembaran kerja PDF atau latihan interaktif untuk anak kecil? Perbandingan ringkas: kos, menulis dengan pensil, penanda jawapan dan bila mana lebih sesuai.",
    "intro": [
        "Lembaran kerja PDF dan latihan interaktif sesuai untuk tujuan yang berbeza, dan ada keluarga yang "
        "menggunakan kedua-duanya. PDF yang boleh dicetak sesuai untuk melatih menulis dengan pensil; biasanya "
        "anda menyemak jawapan sendiri, kecuali ada kertas jawapan. Latihan interaktif boleh menanda jawapan "
        "dengan serta-merta dan memberi penerangan, tetapi ia tidak menggantikan latihan memegang pensil di "
        "atas kertas. DSKP Bahasa Melayu Tahun 1 sendiri meminta anak menulis huruf, suku kata, perkataan, frasa "
        "dan ayat secara mekanis, sesuatu yang memerlukan kertas.",
        f"Artikel ini untuk ibu bapa anak Prasekolah hingga Tahun 3. Ia membandingkan kedua-duanya tanpa "
        f"menamakan mana-mana pihak, menyatakan apa yang tidak dapat dilakukan oleh setiap kaedah dan bukan "
        f"sekadar kelebihannya, dan menerangkan di mana {F.ENTITY_SHORT}, sesuai dan di mana ia tidak sesuai. "
        "Jadual perbandingan ada di bawah, dan anda boleh terus melompat ke sana jika mahu jawapan pantas.",
    ],
    "bullets": [
        "PDF: banyak yang percuma dan boleh dicetak; sesuai untuk menulis dengan pensil. Biasanya anda menyemak jawapan sendiri.",
        "Interaktif: jawapan boleh ditanda serta-merta dengan penerangan. Ia tidak menggantikan menulis dengan pensil.",
        "Ada keluarga yang menggunakan kedua-duanya: menulis di kertas, soalan pemahaman dalam aplikasi.",
    ],
    "sections": [
        ("Apa beza lembaran kerja PDF dan latihan interaktif?", [
            "Lembaran kerja PDF ialah dokumen yang dicetak dan dijawab dengan pensil, manakala latihan interaktif "
            "dijawab pada skrin dan boleh ditanda oleh aplikasi. Perbezaan lain mengikut cara ia digunakan, bukan "
            "mengikut mana satu lebih baik.",
        ], ("Perbandingan ringkas", ["Perkara", "Lembaran kerja PDF", "Latihan interaktif"], [
            ["Kos", "Banyak yang percuma; kos cetakan sendiri", "Mengikut aplikasi; ada bahagian percuma dan ada yang berbayar"],
            ["Menulis dengan pensil", "Ya, ini kelebihan utamanya", "Tidak menggantikan menulis dengan pensil"],
            ["Menanda jawapan", "Biasanya anda tanda sendiri, kecuali ada kertas jawapan", "Boleh serta-merta, oleh aplikasi"],
            ["Penerangan jawapan", "Biasanya tiada", "Boleh disertakan untuk setiap soalan, mengikut aplikasi"],
            ["Masa skrin", "Tiada", "Ada"],
            ["Persediaan", "Cetak dan sediakan alat tulis", "Buka dan mula"],
        ])),
        ("Bila lembaran kerja PDF lebih sesuai?", [
            "Apabila anak perlu melatih memegang pensil dan membentuk huruf. DSKP Bahasa Melayu Tahun 1 meminta "
            "anak menulis secara mekanis: huruf, suku kata, perkataan, frasa dan ayat. Itu memerlukan tangan dan "
            "kertas, bukan skrin.",
            "PDF juga sesuai bila anda mahu sesi tanpa skrin, atau bila anda mahu anak menunjukkan langkah kerja "
            "di atas kertas.",
        ], None),
        ("Bila latihan interaktif lebih sesuai?", [
            "Apabila anda mahu jawapan boleh ditanda serta-merta dengan penerangan, tanpa perlu menyemak sendiri "
            "atau mencari kertas jawapan. Soalan pilihan jawapan, padanan dan susun semula sesuai dengan cara "
            "ini, dan sesi boleh dibuat pendek.",
            "Interaktif juga memudahkan bila anda tidak sempat mencetak dan menyediakan bahan.",
        ], None),
        ("Bolehkah kedua-duanya digunakan bersama?", [
            "Boleh, dan ada keluarga yang melakukannya. Contohnya, tulisan tangan dan latihan huruf di atas "
            "kertas, dan soalan pemahaman, tatabahasa atau Matematik dalam aplikasi.",
            "Kami tidak mendakwa mana-mana kaedah lebih berkesan daripada yang lain. Guru kelas anak ialah rujukan "
            "terbaik untuk apa yang anak anda perlukan.",
        ], None),
        ("Di mana Pawa sesuai, dan di mana tidak?", [
            f"{F.ENTITY_SHORT[0].upper()}{F.ENTITY_SHORT[1:]}, ialah latihan interaktif: soalan dijawab pada skrin "
            "dan ditanda oleh aplikasi. Pawa sesuai untuk soalan Matematik, Bahasa Melayu, English dan Sains yang "
            "dijawab dengan memilih, memadankan atau menyusun.",
            "Pawa tidak menggantikan latihan menulis dengan pensil, dan ia bukan lembaran kerja yang boleh "
            "dicetak. Ia juga bukan pasaran tuisyen dan tiada guru manusia di dalamnya. Anda boleh "
            f"{pw('/mula/', 'cuba dahulu')} tanpa daftar dan tanpa kad kredit, dan melihat contoh soalan di "
            f"{pw('/latihan/', 'halaman latihan')}.",
        ], None),
    ],
    "faq": [
        ("Adakah latihan interaktif lebih baik daripada lembaran kerja PDF?",
         "Tidak secara keseluruhan. Ia berbeza: interaktif boleh menanda jawapan serta-merta, manakala PDF sesuai "
         "untuk melatih menulis dengan pensil. Ada keluarga yang menggunakan kedua-duanya."),
        ("Bolehkah menggunakan lembaran kerja dan aplikasi bersama?",
         "Boleh. Tulisan tangan di atas kertas, dan soalan pemahaman, tatabahasa atau Matematik dalam aplikasi."),
        ("Adakah Pawa lembaran kerja yang boleh dicetak?",
         "Tidak. Pawa ialah latihan interaktif dalam browser, bukan lembaran kerja yang dicetak."),
        ("Adakah Pawa percuma?",
         "Pawa percuma sebahagiannya. Anak boleh tetas pet dan cuba 3 soalan tanpa daftar, dan akaun percuma "
         "membuka 2 set latihan penuh (4 untuk Prasekolah). Latihan tanpa had memerlukan Premium."),
    ],
    "cta_h2": "Cuba Latihan Interaktif",
    "cta": (f"Lihat contoh soalan di {pw('/latihan/', 'halaman latihan Pawa')}, atau "
            f"{pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar dan tanpa kad kredit."),
    "flip": ("Printable PDF worksheets are good for handwriting practice, and you usually mark them yourself unless "
             "there is an answer key. Interactive practice can mark answers instantly with explanations but does not "
             "replace holding a pencil; the Year 1 Bahasa Melayu curriculum asks children to write letters, "
             "syllables, words, phrases and sentences by hand. Some families use both. Pawa is interactive "
             "practice in the browser: it is not a printable worksheet and does not replace writing with a pencil."),
}

# ---- 10. Tahun 1 atau Darjah 1 --------------------------------------------
ARTS["darjah"] = {
    "wave": 2,
    "title": "Tahun 1 atau Darjah 1? Beza Istilah dan Mana yang Digunakan KPM",
    "rel_title": "Tahun 1 atau Darjah 1? Beza Istilah dan Mana yang Digunakan KPM",
    "slug": "tahun-1-atau-darjah-1",
    "kw": "tahun 1 atau darjah 1",
    "desc": "Tahun 1 dan Darjah 1 bermaksud perkara yang sama. Dokumen KPM guna Tahun; Darjah istilah lama. Jadual Prasekolah, Tahap 1 dan Tahap 2 untuk ibu bapa.",
    "intro": [
        "Tahun 1 dan Darjah 1 bermaksud perkara yang sama: tahun pertama sekolah rendah. Dokumen KPM yang "
        "dirujuk di sini menggunakan Tahun, contohnya Tahun 4 hingga Tahun 6 dalam panduan UASA dan Tahun 4 dalam "
        "soalan lazim Matriks Pembelajaran. Darjah ialah istilah lama yang masih digunakan dalam perbualan harian "
        "dan masih menjadi nama mod dalam aplikasi seperti Pawa. Prasekolah bukan Tahun 1: ia peringkat "
        "sebelumnya untuk anak kira-kira 4 hingga 6 tahun.",
        f"Artikel ini menjawab soalan istilah yang paling biasa, daripada Tahun 1 hingga Tahun 6 dan daripada "
        f"Tahap 1 hingga Tahap 2, supaya anda boleh membaca dokumen sekolah atau mencari bahan latihan tanpa "
        f"keliru. Rujukan rasmi dipautkan di bawah, dan jadual meringkaskan padanan istilah dan anggaran umur. "
        f"{F.ENTITY_SHORT}, menggunakan Tahun pada halaman awamnya, dengan Darjah dalam kurungan sebagai "
        "penjelasan, dan Darjah juga ialah nama mod dalam aplikasinya.",
    ],
    "bullets": [
        "Tahun 1 = Darjah 1. Tahun 6 = Darjah 6. Dokumen KPM yang dirujuk di sini menggunakan Tahun.",
        "Prasekolah ialah peringkat sebelum Tahun 1, kira-kira 4 hingga 6 tahun.",
        "Tahap 1 ialah Tahun 1 hingga Tahun 3. Tahap 2 ialah Tahun 4 hingga Tahun 6. Ini bukan Tahap Penguasaan (TP1 hingga TP6).",
    ],
    "sections": [
        ("Adakah Tahun 1 sama dengan Darjah 1?", [
            "Ya. Tahun 1 dan Darjah 1 ialah tahun yang sama di sekolah rendah. Sekolah di Malaysia menggunakan "
            "Tahun 1 hingga Tahun 6 di bawah Kurikulum Standard Sekolah Rendah (KSSR), dan Darjah ialah istilah "
            "lama untuk tahun sekolah yang sama. Prasekolah pula untuk kanak-kanak yang berumur empat hingga enam "
            f"tahun menurut {ext(PRAS_BG, 'KPM')}.",
        ], ("Padanan istilah", ["Peringkat", "Istilah rasmi", "Istilah lama", "Anggaran umur"], [
            ["Prasekolah", "Prasekolah (Kurikulum Prasekolah 2026)", "Tidak berkenaan", "kira-kira 4 hingga 6 tahun"],
            ["Tahap 1", "Tahun 1, Tahun 2, Tahun 3", "Darjah 1, 2, 3", "kira-kira 7 hingga 9 tahun"],
            ["Tahap 2", "Tahun 4, Tahun 5, Tahun 6", "Darjah 4, 5, 6", "kira-kira 10 hingga 12 tahun"],
            ["Menengah rendah", "Tingkatan 1, 2, 3", "Tidak berkenaan", "kira-kira 13 hingga 15 tahun"],
        ])),
        ("Istilah mana yang digunakan dalam dokumen KPM?", [
            f"Tahun. {ext(KPM_UASA, 'Panduan UASA KPM')} merujuk kepada murid Tahun 4 hingga Tahun 6 dan Tingkatan 1 "
            f"hingga Tingkatan 3. {ext(LP_FAQ, 'Soalan Lazim Matriks Pembelajaran')} daripada Lembaga Peperiksaan "
            "merujuk kepada murid Tahun 4.",
            "Jadi apabila anda mencari jadual, soalan latihan atau maklumat kurikulum, gunakan Tahun. Anda mungkin "
            "masih terjumpa Darjah dalam bahan lama dan dalam perbualan.",
        ], None),
        ("Apa itu Tahap 1 dan Tahap 2?", [
            "Tahap 1 ialah Tahun 1 hingga Tahun 3, dan Tahap 2 ialah Tahun 4 hingga Tahun 6. KPM menulisnya Tahap I "
            f"dan Tahap II: surat siaran yang disenaraikan dalam {ext(PBS_GUIDE, 'Panduan Pengurusan PBS 2025')} "
            "menyebut murid Tahap 1 (Tahun 1, Tahun 2 dan Tahun 3), dan "
            f"{ext(PAR43, 'jawapan KPM di Dewan Rakyat')} menggunakan Tahap II untuk Tahun 4 hingga Tahun 6.",
            "Tahap 1 dan Tahap 2 di sini ialah pembahagian tahun sekolah. Ia berbeza daripada Tahap Penguasaan (TP1 "
            "hingga TP6), iaitu skala yang guru gunakan untuk melaporkan sejauh mana murid menguasai sesuatu perkara.",
        ], None),
        ("Kenapa Pawa menggunakan kedua-dua Tahun dan Darjah?", [
            "Pawa menggunakan Tahun pada halaman awamnya, selaras dengan dokumen KPM yang dirujuk di "
            "sini, dan menulis Darjah dalam kurungan sebagai penjelasan untuk ibu bapa yang masih menggunakannya. "
            "Darjah juga muncul sebagai nama mod dalam aplikasi untuk Tahun 1 hingga Tahun 3.",
            "Mod Ceria pula untuk Prasekolah. Anda boleh membaca penerangan penuh di "
            f"{pw('/tentang/', 'Tentang Pawa')}.",
        ], None),
    ],
    "faq": [
        ("Adakah Tahun 1 sama dengan Darjah 1?",
         "Ya. Kedua-duanya ialah tahun pertama sekolah rendah. Tahun ialah istilah yang digunakan dalam dokumen "
         "KPM yang dirujuk di sini."),
        ("Adakah Prasekolah sama dengan Tahun 1?",
         "Tidak. Prasekolah ialah peringkat sebelum Tahun 1, untuk anak kira-kira 4 hingga 6 tahun."),
        ("Apakah Tahap 1 dan Tahap 2 di sekolah rendah?",
         "Tahap 1 ialah Tahun 1 hingga Tahun 3, dan Tahap 2 ialah Tahun 4 hingga Tahun 6."),
        ("Adakah Tahap 1 sama dengan TP1?",
         "Tidak. Tahap 1 ialah Tahun 1 hingga Tahun 3. TP1 ialah satu tahap dalam skala Tahap Penguasaan yang "
         "guru gunakan untuk melaporkan penguasaan murid."),
        ("Istilah mana patut digunakan semasa mencari bahan latihan?",
         "Gunakan Tahun, kerana itulah istilah dalam dokumen KPM yang dirujuk di sini. Darjah ialah istilah "
         "lama yang masih digunakan dalam perbualan."),
    ],
    "cta_h2": "Cari Latihan Mengikut Tahun",
    "cta": (f"Lihat {pw('/latihan/', 'latihan percuma Pawa')} mengikut mata pelajaran dan tahun, atau baca "
            f"{pw('/tentang/', 'Tentang Pawa')} untuk jawapan ringkas tentang umur dan silibus."),
    "flip": ("Tahun 1 and Darjah 1 mean the same thing: the first year of primary school. The KPM documents cited "
             "here use Tahun; Darjah is the older word. Prasekolah (roughly ages 4 to 6) comes before Tahun 1. Tahap 1 is "
             "Tahun 1 to 3 and Tahap 2 is Tahun 4 to 6; this is not the TP1 to TP6 mastery scale teachers use. Pawa "
             "uses Tahun on its public pages, with Darjah in brackets as a clarifier, and Darjah is also the name of "
             "its mode for Tahun 1 to 3."),
}

# ===========================================================================
# WAVE 3 (published after the owner's "add more": DSKP explainers + English hub)
# ===========================================================================
# ---- 11. Matematik Tahun 1 -------------------------------------------------
ARTS["mat1"] = {
    "wave": 3,
    "title": "Matematik Tahun 1: Apa yang Diajar, 8 Tajuk DSKP dan Cara Berlatih",
    "rel_title": "Matematik Tahun 1: Apa yang Diajar, 8 Tajuk DSKP dan Cara Berlatih",
    "slug": "matematik-tahun-1-apa-diajar-dskp",
    "kw": "matematik tahun 1",
    "desc": "Matematik Tahun 1 mengikut DSKP: lapan tajuk dari nombor hingga 100 sehingga piktograf, apa yang anak buat dalam setiap tajuk, dan cara berlatih di rumah.",
    "rm_allowed": {"RM1", "RM10"},
    "intro": [
        "Matematik Tahun 1 dalam DSKP KSSR mempunyai lapan tajuk bernombor: (1) Nombor Bulat Hingga 100, "
        "(2) Operasi Asas, (3) Pecahan, (4) Wang, (5) Masa dan Waktu, (6) Ukuran dan Sukatan, (7) Ruang, dan "
        "(8) Pengurusan Data. Pada tahun ini anak belajar nombor hingga 100, menambah dan menolak dalam "
        "lingkungan 100, mengenal satu perdua dan satu perempat, wang hingga RM10, waktu pada jam analog, dan "
        "membaca piktograf.",
        f"Artikel ini menerangkan setiap tajuk dengan bahasa mudah, dan cara berlatih kira-kira 10 minit sehari "
        f"di rumah. Jadual mengikut DSKP KSSR yang digunakan pada sesi 2026. KPM memperkenalkan Kurikulum "
        f"Persekolahan 2027 untuk Tahun 1 pada 2027, jadi semak dengan sekolah anak anda. Contoh soalan "
        f"dengan jawapan dan penerangan boleh dicuba di halaman latihan Matematik Tahun 1 di {F.ENTITY_SHORT}. "
        "Artikel ini tidak menggantikan buku teks atau guru kelas.",
    ],
    "bullets": [
        "Lapan tajuk, dari Nombor Bulat Hingga 100 sehingga Pengurusan Data.",
        "Tahun 1: tambah dan tolak dalam lingkungan 100. Darab dan bahagi muncul sebagai tajuk bermula Tahun 2.",
        "Contoh soalan percuma: halaman latihan Matematik Tahun 1 di Pawa, tanpa daftar.",
    ],
    "sections": [
        ("Apa yang diajar dalam Matematik Tahun 1?", [
            "Matematik Tahun 1 mengajar nombor hingga 100, tambah dan tolak dalam lingkungan 100, pecahan, wang, "
            "waktu, ukuran, ruang dan data, dalam lapan tajuk DSKP. Jadual di bawah meringkaskan apa yang anak "
            "diminta lakukan dalam setiap satu, mengikut Standard Pembelajaran KPM.",
        ], ("Lapan tajuk Matematik Tahun 1 (DSKP KSSR)", ["Tajuk", "Apa yang anak buat"], [
            ["1. Nombor Bulat Hingga 100", "Menyatakan kuantiti melalui perbandingan; menamakan nombor hingga 100 dan menentukan nilainya; menulis nombor dalam angka dan perkataan; kombinasi nombor satu digit; membilang dan melengkapkan rangkaian nombor; nilai tempat; menganggar; membundarkan kepada puluh terdekat; pola nombor."],
            ["2. Operasi Asas", "Konsep tambah dan tolak, termasuk simbol tambah, tolak dan sama dengan; menambah dan menolak dalam lingkungan fakta asas dan dua nombor dalam lingkungan 100; tambah berulang dan tolak berturut-turut (dua-dua, lima-lima, sepuluh-sepuluh, empat-empat); masalah cerita dan situasi harian."],
            ["3. Pecahan", "Mengenal pasti satu perdua, satu perempat, dua perempat dan tiga perempat; masalah situasi harian."],
            ["4. Wang", "Mengenal syiling dan wang kertas Malaysia; nilai sen hingga RM1 dan ringgit hingga RM10; menukar wang; sumber kewangan dan simpanan; merekod simpanan dan perbelanjaan; masalah tambah dan tolak wang."],
            ["5. Masa dan Waktu", "Waktu dalam sehari dan urutan peristiwa; hari dalam seminggu; bulan dalam setahun; jarum jam; waktu dalam jam, setengah dan satu perempat jam pada jam analog."],
            ["6. Ukuran dan Sukatan", "Perbendaharaan kata ukuran panjang, jisim dan isi padu cecair; mengukur dan membanding menggunakan unit bukan piawai; masalah situasi harian."],
            ["7. Ruang", "Menamakan kuboid, kubus, kon, piramid, silinder dan sfera; memerihalkan permukaan, sisi dan bucu; segi empat sama, segi empat tepat, segi tiga dan bulatan; menyusun bentuk mengikut pola dan menghasilkan corak."],
            ["8. Pengurusan Data", "Mengumpul data daripada situasi harian, serta membaca dan mendapatkan maklumat daripada piktograf."],
        ])),
        ("Nombor sampai berapa dalam Matematik Tahun 1?", [
            "Nombor dalam Matematik Tahun 1 sehingga 100. Anak menamakan nombor hingga 100, menentukan nilainya, "
            "dan menulisnya dalam angka dan perkataan. Mereka juga belajar kombinasi nombor satu digit, nilai tempat dan nilai digit, memberi "
            "anggaran bilangan objek yang munasabah, dan membundarkan nombor kepada puluh terdekat.",
            "Pola nombor ialah satu lagi bahagian tajuk ini. Anak mengenal pasti pola bagi siri nombor yang diberi "
            "dan melengkapkan pelbagai pola nombor yang mudah.",
        ], None),
        ("Bagaimana tambah dan tolak diajar dalam Matematik Tahun 1?", [
            "Tambah dan tolak dalam Matematik Tahun 1 dibuat dalam lingkungan 100. DSKP menyenaraikan standardnya "
            "dalam urutan ini: perbendaharaan kata tambah dan tolak, simbol tambah, tolak dan sama dengan "
            "untuk menulis ayat matematik berdasarkan situasi.",
            "Standard seterusnya ialah menambah dan menolak dalam lingkungan fakta asas, kemudian dua nombor dalam "
            "lingkungan 100, dan mencipta cerita masalah tambah dan tolak. DSKP Tahun 1 juga menyenaraikan tambah "
            "berulang dan tolak berturut-turut (dua-dua, lima-lima, sepuluh-sepuluh dan empat-empat).",
            "Darab dan bahagi belum menjadi tajuk dalam DSKP Matematik Tahun 1. Kedua-duanya muncul dalam tajuk "
            "Operasi Asas bermula Tahun 2.",
        ], None),
        ("Apa wang dan masa yang anak perlu tahu pada Tahun 1?", [
            "Untuk wang, anak mengenal syiling dan wang kertas Malaysia, mewakilkan nilai dari sen hingga RM1 dan "
            "dari ringgit hingga RM10, dan menukar wang pada nilai itu. Mereka juga belajar tentang sumber "
            "kewangan, simpanan, dan merekod simpanan serta perbelanjaan.",
            "Untuk masa, anak menyatakan waktu dalam sehari, hari dalam seminggu dan bulan dalam setahun, "
            "mengenal jarum jam, dan menyebut serta menulis waktu dalam jam, setengah dan satu perempat jam "
            "pada jam analog.",
        ], None),
        ("Bagaimana nak bantu anak berlatih Matematik Tahun 1 di rumah?", [
            "Guna benda sebenar. Minta anak membilang biji, sudu atau syiling hingga 100, mengumpulkannya "
            "dalam sepuluh-sepuluh, dan menyebut berapa puluh dan berapa sa. Itu terus melatih nilai tempat.",
            "Tulis ayat matematik daripada situasi harian: tiga biskut ditambah dua biskut sama dengan lima biskut. "
            "Gunakan syiling sebenar untuk wang, dan jam analog di dinding untuk waktu. Sesi kira-kira 10 minit "
            "mudah dimuatkan dalam jadual harian.",
            "Semua ini cadangan umum, bukan jaminan keputusan. Guru kelas anak ialah rujukan terbaik untuk "
            "kelemahan khusus anak anda.",
        ], None),
        ("Di mana nak cari kuiz dan contoh soalan Matematik Tahun 1?", [
            f"{pw('/latihan/matematik-tahun-1/', 'Halaman latihan Matematik Tahun 1 di Pawa')} memaparkan contoh "
            "soalan percuma dengan jawapan dan penerangan, ditanda kepada Standard Pembelajaran KPM, dan boleh "
            f"dibuka tanpa daftar. Ia merangkumi lima topik di bawah, bukan setiap standard dalam DSKP. {F.NOT_ENDORSED}",
            f"Ada halaman berasingan untuk {pw('/latihan/matematik-tahun-1/nombor-1-hingga-100/', 'nombor 1 hingga 100')}, "
            f"{pw('/latihan/matematik-tahun-1/tambah/', 'tambah dalam lingkungan 100')}, "
            f"{pw('/latihan/matematik-tahun-1/tolak/', 'tolak dalam lingkungan 100')}, "
            f"{pw('/latihan/matematik-tahun-1/wang/', 'wang')} dan "
            f"{pw('/latihan/matematik-tahun-1/masa-dan-waktu/', 'masa dan waktu')}.",
            f"Untuk latihan interaktif penuh, yang membuat pet anak membesar setiap kali dia berlatih, tetas pet di "
            f"{pw('/mula/', 'Pawa')}. {F.FREE_Y}",
        ], None),
    ],
    "faq": [
        ("Berapa tajuk dalam Matematik Tahun 1?",
         "Lapan tajuk: (1) Nombor Bulat Hingga 100, (2) Operasi Asas, (3) Pecahan, (4) Wang, (5) Masa dan "
         "Waktu, (6) Ukuran dan Sukatan, (7) Ruang, dan (8) Pengurusan Data."),
        ("Nombor sehingga berapa dalam Matematik Tahun 1?",
         "Sehingga 100. Anak menamakan, menulis dan menentukan nilai nombor hingga 100, dan menambah serta "
         "menolak dalam lingkungan 100."),
        ("Bilakah darab dan bahagi mula diajar?",
         "Dalam DSKP, darab dan bahagi muncul dalam tajuk Operasi Asas bermula Tahun 2, bukan Tahun 1. Tahun 1 "
         "menyenaraikan tambah berulang dan tolak berturut-turut."),
        ("Wang sehingga berapa dalam Matematik Tahun 1?",
         "Nilai sen hingga RM1 dan ringgit hingga RM10. Anak mengenal syiling dan wang kertas, dan menukar wang "
         "pada nilai itu."),
        ("Ada kuiz Matematik Tahun 1 yang percuma?",
         "Ada contoh soalan percuma. Halaman latihan Matematik Tahun 1 di Pawa memaparkan soalan dengan jawapan "
         "dan penerangan, tanpa daftar. Latihan interaktif penuh memerlukan akaun percuma (2 set penuh) atau Premium."),
    ],
    "cta_h2": "Cuba Latihan Matematik Tahun 1",
    "cta": (f"Buka {pw('/latihan/matematik-tahun-1/', 'latihan Matematik Tahun 1 di Pawa')} untuk contoh soalan "
            f"percuma, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar. Maklumat lengkap tentang "
            f"apa yang percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Year 1 maths in Malaysia's KSSR curriculum has eight numbered topics: whole numbers to 100, basic "
             "operations, fractions, money, time, measurement, space and data handling. Children add and subtract "
             "within 100, meet halves and quarters, work with money up to RM10, read analogue clocks to the "
             "quarter hour and read pictographs. Multiplication and division appear as topics from Year 2. Free "
             "worked examples are on Pawa's Matematik Tahun 1 practice page, which covers five areas, not every standard."),
}

# ---- 12. Matematik Tahun 2 -------------------------------------------------
ARTS["mat2"] = {
    "wave": 3,
    "title": "Matematik Tahun 2: Apa yang Diajar, 8 Tajuk DSKP dan Cara Berlatih",
    "rel_title": "Matematik Tahun 2: Apa yang Diajar, 8 Tajuk DSKP dan Cara Berlatih",
    "slug": "matematik-tahun-2-apa-diajar-dskp",
    "kw": "matematik tahun 2",
    "desc": "Matematik Tahun 2 mengikut DSKP: lapan tajuk dari nombor hingga 1000 sehingga carta palang, apa yang baharu daripada Tahun 1, dan cara berlatih di rumah.",
    "rm_allowed": {"RM10", "RM100"},
    "intro": [
        "Matematik Tahun 2 dalam DSKP KSSR mempunyai lapan tajuk bernombor: (1) Nombor Bulat Hingga 1000, "
        "(2) Operasi Asas, (3) Pecahan dan Perpuluhan, (4) Wang, (5) Masa dan Waktu, (6) Ukuran dan Sukatan, "
        "(7) Ruang, dan (8) Pengurusan Data. Berbanding Tahun 1, nombor naik daripada 100 kepada 1000, darab "
        "dan bahagi muncul sebagai tajuk dalam Operasi Asas, perpuluhan diperkenalkan, dan wang naik hingga "
        "RM100.",
        f"Artikel ini menerangkan setiap tajuk dengan bahasa mudah, apa yang baharu daripada Tahun 1, dan cara "
        f"berlatih kira-kira 10 minit sehari di rumah. Jadual mengikut DSKP KSSR yang digunakan pada sesi 2026, "
        f"dan KPM memperkenalkan Kurikulum Persekolahan 2027 secara berperingkat. Contoh soalan dengan jawapan "
        f"dan penerangan boleh dicuba di halaman latihan Matematik Tahun 2 di {F.ENTITY_SHORT}. "
        "Artikel ini tidak menggantikan buku teks atau guru kelas.",
    ],
    "bullets": [
        "Lapan tajuk, dari Nombor Bulat Hingga 1000 sehingga Pengurusan Data.",
        "Baharu berbanding Tahun 1: nombor hingga 1000, darab dan bahagi, perpuluhan, wang hingga RM100 dan carta palang.",
        "Contoh soalan percuma: halaman latihan Matematik Tahun 2 di Pawa, tanpa daftar.",
    ],
    "sections": [
        ("Apa yang diajar dalam Matematik Tahun 2?", [
            "DSKP Matematik Tahun 2 mempunyai lapan tajuk. Jadual di bawah meringkaskan apa yang anak diminta "
            "lakukan dalam setiap satu, mengikut Standard Pembelajaran KPM.",
        ], ("Lapan tajuk Matematik Tahun 2 (DSKP KSSR)", ["Tajuk", "Apa yang anak buat"], [
            ["1. Nombor Bulat Hingga 1000", "Menamakan nombor hingga 1000; menulis nombor dalam angka dan perkataan; membilang nombor; nilai tempat dan nilai digit; memberi anggaran; membundarkan kepada ratus terdekat; pola nombor; penyelesaian masalah."],
            ["2. Operasi Asas", "Menambah dan menolak dalam lingkungan 1000; mendarab dan membahagi dalam lingkungan fakta asas; mendarab nombor satu digit dengan 10 dan membahagi nombor dua digit dengan 10; penyelesaian masalah."],
            ["3. Pecahan dan Perpuluhan", "Mengenal pasti dan menyebut pecahan wajar (pengangka 1 dan penyebut hingga 10, kemudian pengangka hingga 9); menukar pecahan persepuluh kepada perpuluhan; menyebut, menunjuk, menulis dan membanding perpuluhan 0.1 hingga 0.9; penyelesaian masalah."],
            ["4. Wang", "Mengenal mata wang Malaysia hingga RM100; menambah, menolak, mendarab dan membahagi nilai wang dalam lingkungan RM100; simpanan dan pelaburan; penyelesaian masalah."],
            ["5. Masa dan Waktu", "Mengenal tanda senggatan minit pada muka jam; menyatakan, menunjukkan, menukar dan merekod waktu dalam jam dan minit; perkaitan hari dengan jam dan jam dengan minit; penyelesaian masalah."],
            ["6. Ukuran dan Sukatan", "Mengenal unit panjang, jisim dan isi padu cecair; mengukur panjang, menimbang objek dan menyukat isi padu cecair, serta menganggar ketiga-tiganya; penyelesaian masalah yang melibatkan situasi harian."],
            ["7. Ruang", "Mengenal pasti bentuk tiga dimensi dan bentuk dua dimensi berdasarkan huraian ciri-cirinya; penyelesaian masalah."],
            ["8. Pengurusan Data", "Mengumpul data daripada situasi harian; membaca dan mendapatkan maklumat daripada carta palang."],
        ])),
        ("Apa yang baharu dalam Matematik Tahun 2 berbanding Tahun 1?", [
            "Dalam Matematik Tahun 2, nombor naik daripada 100 kepada 1000, darab dan bahagi muncul, perpuluhan "
            "diperkenalkan, wang naik hingga RM100, dan carta palang menyusul piktograf. Senarai ini ialah "
            "perubahan yang paling ketara, bukan senarai lengkap.",
            "Darab dan bahagi muncul dalam tajuk Operasi Asas. Perpuluhan diperkenalkan apabila anak menukar "
            "pecahan persepuluh kepada perpuluhan. Wang naik daripada RM10 kepada RM100 dan merangkumi darab dan "
            "bahagi. Pada masa, anak menyatakan dan merekod waktu dalam jam dan minit, dan pada ukuran, anak "
            "mengukur, menimbang dan menyukat. DSKP Matematik Tahun 1 tidak mempunyai tajuk perpuluhan.",
        ], None),
        ("Bagaimana darab dan bahagi bermula di Tahun 2?", [
            "Darab dan bahagi dalam Matematik Tahun 2 terhad kepada fakta asas, serta darab dengan 10 dan bahagi "
            "dengan 10. DSKP menulis standard utamanya sebagai mendarab dan membahagi &#8220;dalam lingkungan fakta "
            "asas&#8221;, dan standard kedua sebagai mendarab nombor satu digit dengan 10 dan membahagi nombor dua "
            "digit dengan 10, jadi anak belum mendarab nombor besar. Itu datang pada Tahun 3, apabila darab dan "
            "bahagi melibatkan nombor hingga empat digit.",
            "Cara mudah membantu ialah menghubungkan darab dengan tambah berulang yang anak sudah kenal daripada "
            "Tahun 1, dan menggunakan benda sebenar seperti kumpulan biskut atau kad.",
        ], None),
        ("Bagaimana nak bantu anak berlatih Matematik Tahun 2 di rumah?", [
            "Mulakan dengan nilai tempat dalam nombor hingga 1000. Minta anak terangkan nilai setiap digit dalam "
            "nombor seperti 345, dan bundarkan nombor itu kepada ratus terdekat.",
            "Guna wang dan masa sebenar. Minta anak kira jumlah harga barang hingga RM100, kira baki, atau baca "
            "jam analog dan nyatakan minit. Sesi kira-kira 10 minit mudah dimuatkan dalam jadual harian.",
            "Semua ini cadangan umum, bukan jaminan keputusan. Guru kelas anak ialah rujukan terbaik untuk "
            "kelemahan khusus anak anda.",
        ], None),
        ("Di mana nak cari kuiz dan contoh soalan Matematik Tahun 2?", [
            f"{pw('/latihan/matematik-tahun-2/', 'Halaman latihan Matematik Tahun 2 di Pawa')} memaparkan contoh "
            "soalan percuma dengan jawapan dan penerangan, ditanda kepada Standard Pembelajaran KPM, dan boleh "
            f"dibuka tanpa daftar. Ia merangkumi enam topik di bawah, bukan setiap standard dalam DSKP. {F.NOT_ENDORSED}",
            f"Ada halaman berasingan untuk {pw('/latihan/matematik-tahun-2/darab/', 'darab')}, "
            f"{pw('/latihan/matematik-tahun-2/bahagi/', 'bahagi')}, "
            f"{pw('/latihan/matematik-tahun-2/tambah/', 'tambah dalam lingkungan 1000')}, "
            f"{pw('/latihan/matematik-tahun-2/tolak/', 'tolak dalam lingkungan 1000')}, "
            f"{pw('/latihan/matematik-tahun-2/wang/', 'wang hingga RM100')} dan "
            f"{pw('/latihan/matematik-tahun-2/pecahan/', 'pecahan')}.",
            f"Untuk latihan interaktif penuh, yang membuat pet anak membesar setiap kali dia berlatih, tetas pet di "
            f"{pw('/mula/', 'Pawa')}. {F.FREE_Y}",
        ], None),
    ],
    "faq": [
        ("Berapa tajuk dalam Matematik Tahun 2?",
         "Lapan tajuk: (1) Nombor Bulat Hingga 1000, (2) Operasi Asas, (3) Pecahan dan Perpuluhan, (4) Wang, "
         "(5) Masa dan Waktu, (6) Ukuran dan Sukatan, (7) Ruang, dan (8) Pengurusan Data."),
        ("Bilakah perpuluhan mula diajar?",
         "Perpuluhan mula diajar dalam DSKP Matematik Tahun 2, apabila anak menukar pecahan persepuluh kepada "
         "perpuluhan dan menyebut, menunjuk, menulis serta membanding perpuluhan 0.1 hingga 0.9. DSKP Matematik "
         "Tahun 1 tidak mempunyai tajuk perpuluhan."),
        ("Bilakah darab dan bahagi mula diajar?",
         "Darab dan bahagi mula diajar pada Tahun 2, dalam tajuk Operasi Asas, terhad kepada fakta asas serta "
         "darab dan bahagi dengan 10. Darab dan bahagi nombor hingga empat digit datang pada Tahun 3."),
        ("Wang sehingga berapa dalam Matematik Tahun 2?",
         "Sehingga RM100. Anak menambah, menolak, mendarab dan membahagi nilai wang dalam lingkungan itu."),
        ("Ada kuiz Matematik Tahun 2 yang percuma?",
         "Ada contoh soalan percuma. Halaman latihan Matematik Tahun 2 di Pawa memaparkan soalan dengan jawapan "
         "dan penerangan, tanpa daftar. Latihan interaktif penuh memerlukan akaun percuma (2 set penuh) atau Premium."),
    ],
    "cta_h2": "Cuba Latihan Matematik Tahun 2",
    "cta": (f"Buka {pw('/latihan/matematik-tahun-2/', 'latihan Matematik Tahun 2 di Pawa')} untuk contoh soalan "
            f"percuma, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar. Maklumat lengkap tentang "
            f"apa yang percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Year 2 maths in Malaysia's KSSR curriculum has eight numbered topics: whole numbers to 1000, basic "
             "operations, fractions and decimals, money to RM100, time, measurement, space and data handling. "
             "Compared with Year 1, numbers grow from 100 to 1000, multiplication and division appear within basic "
             "facts, decimals are introduced, money goes up to RM100 and bar charts follow pictographs. Free worked "
             "examples are on Pawa's Matematik Tahun 2 practice page, which covers six areas, not every standard."),
}

# ---- 13. Bahasa Melayu Tahun 2 ---------------------------------------------
ARTS["bm2"] = {
    "wave": 3,
    "title": "Bahasa Melayu Tahun 2: Apa yang Diajar, Lima Aspek DSKP dan Cara Berlatih",
    "rel_title": "Bahasa Melayu Tahun 2: Apa yang Diajar, Lima Aspek DSKP dan Cara Berlatih",
    "slug": "bahasa-melayu-tahun-2-apa-diajar-dskp",
    "kw": "bahasa melayu tahun 2",
    "desc": "Bahasa Melayu Tahun 2 mengikut DSKP: lima aspek, apa yang baharu daripada Tahun 1 dalam membaca, menulis, seni bahasa dan tatabahasa, serta cara berlatih.",
    "intro": [
        "Bahasa Melayu Tahun 2 dalam DSKP KSSR disusun dalam lima aspek bernombor yang sama seperti Tahun 1, dari "
        "(1) mendengar dan bertutur hingga (5) tatabahasa. Yang berubah ialah kedalamannya. Anak membaca "
        "perkataan, ayat, perenggan dan petikan, membina dan menulis perenggan, mempelajari simpulan bahasa, "
        "bandingan semacam dan perumpamaan, mengenal pasti ciri pantun dan sajak, dan mempelajari jenis kata "
        "adjektif serta pola ayat.",
        f"Artikel ini menerangkan setiap aspek dengan bahasa mudah, apa yang baharu daripada Tahun 1, dan cara "
        f"berlatih di rumah. Jadual mengikut DSKP KSSR yang digunakan pada sesi 2026. Contoh soalan dengan jawapan "
        f"dan penerangan boleh dicuba di halaman latihan Bahasa Melayu Tahun 2 di {F.ENTITY_SHORT}. Ia ditulis "
        "untuk ibu bapa yang mahu tahu apa yang anak sedang belajar di kelas, dan tidak menggantikan buku teks "
        "atau guru kelas.",
    ],
    "bullets": [
        "Lima aspek bernombor, sama seperti Tahun 1, dari (1) mendengar dan bertutur hingga (5) tatabahasa.",
        "Baharu berbanding Tahun 1 (antara lain): membaca perenggan dan petikan, menulis perenggan, bandingan semacam dan perumpamaan, ciri pantun dan sajak, pola ayat.",
        "Contoh soalan percuma: halaman latihan Bahasa Melayu Tahun 2 di Pawa, tanpa daftar.",
    ],
    "sections": [
        ("Apa yang diajar dalam Bahasa Melayu Tahun 2?", [
            "DSKP Bahasa Melayu Tahun 2 mempunyai lima aspek bernombor. Jadual di bawah meringkaskan apa yang "
            "anak diminta lakukan dalam setiap satu, mengikut Standard Pembelajaran KPM.",
        ], ("Lima aspek Bahasa Melayu Tahun 2 (DSKP KSSR)", ["Aspek", "Apa yang anak buat"], [
            ["1. Kemahiran Mendengar dan Bertutur", "Mendengar dan memberikan respons; bertutur untuk menyampaikan maklumat dan idea bagi pelbagai tujuan."],
            ["2. Kemahiran Membaca", "Membaca dengan sebutan yang betul dan intonasi yang sesuai (perkataan, ayat, perenggan dan petikan); membaca dan memahami; membaca, memahami dan menaakul bahan grafik dan bukan grafik; membaca dan mengapresiasi karya sastera dan bukan sastera."],
            ["3. Kemahiran Menulis", "Menulis secara mekanis (perkataan, ayat, perenggan, petikan); membina dan menulis perkataan, frasa, ayat dan perenggan; menghasilkan penulisan."],
            ["4. Aspek Seni Bahasa", "Bercerita dan menuturkan dialog yang mengandungi gaya bahasa yang indah (simpulan bahasa, bandingan semacam, perumpamaan); melafazkan dan mengenal pasti ciri pantun (pembayang dan maksud, rima akhir dan jeda, format penulisan); mendeklamasikan dan mengenal pasti ciri sajak (bentuk bebas dan rangkap); menghasilkan bahan sastera."],
            ["5. Aspek Tatabahasa", "Golongan kata (kata nama am, kata nama khas, kata ganti nama, penjodoh bilangan; kata kerja aktif transitif dan pasif; kata adjektif untuk sifat, warna, ukuran, bentuk dan waktu; kata tugas); pembentukan kata (kata dasar, kata tunggal, kata berimbuhan awalan dan akhiran, kata majmuk, kata ganda); ayat (pola ayat, ayat penyata, tanya dan perintah; ayat dasar, ayat tunggal dan ayat majmuk)."],
        ])),
        ("Apa yang baharu dalam Bahasa Melayu Tahun 2 berbanding Tahun 1?", [
            "Dalam Bahasa Melayu Tahun 2, bacaan naik ke perenggan dan petikan, penulisan merangkumi perenggan, "
            "seni bahasa menambah ungkapan dan sajak, dan tatabahasa menambah jenis kata adjektif dan pola ayat. "
            "Senarai ini ialah perubahan yang paling ketara, bukan senarai lengkap.",
            "Dalam membaca, Tahun 1 bermula dengan bunyi, suku kata, frasa, perkataan dan ayat, manakala Tahun 2 "
            "meminta anak membaca perkataan, ayat, perenggan dan petikan. Dalam menulis, perenggan masuk ke dalam "
            "senarai.",
            "Dalam seni bahasa, Tahun 1 menyenaraikan simpulan bahasa dan pantun, dan Tahun 2 menambah bandingan "
            "semacam dan perumpamaan, serta meminta anak mengenal pasti ciri pantun (pembayang dan maksud, rima "
            "akhir dan jeda, dan format penulisan) dan mendeklamasikan serta mengenal pasti ciri sajak.",
            "Dalam tatabahasa, kata adjektif dibahagikan mengikut sifat, warna, ukuran, bentuk dan waktu, kata "
            "dasar dan kata tunggal dimasukkan, dan pola ayat serta ayat dasar disenaraikan. Kata nama, kata "
            "kerja, kata tugas, kata majmuk dan kata ganda sudah ada pada Tahun 1 dan muncul lagi.",
        ], None),
        ("Apa itu simpulan bahasa?", [
            "Simpulan bahasa ialah ungkapan yang maknanya berbeza daripada makna perkataan satu demi satu. Ringan "
            "tulang bermaksud rajin, kepala batu bermaksud degil, dan buah hati bermaksud orang yang disayangi.",
            "Bandingan semacam dan perumpamaan pula ialah ungkapan perbandingan. DSKP meminta anak bercerita dan "
            "menuturkan dialog yang menggunakan ketiga-tiganya.",
        ], None),
        ("Bagaimana nak bantu anak berlatih Bahasa Melayu Tahun 2 di rumah?", [
            "Baca satu perenggan pendek dengan kuat, kemudian minta anak menceritakannya semula dengan ayat sendiri. "
            "Minta anak menulis tiga atau empat ayat tentang sesuatu yang dia buat hari itu, dan semak ejaan "
            "bersama-sama.",
            "Untuk tatabahasa, tunjuk satu kata nama, satu kata kerja dan satu kata adjektif dalam ayat yang "
            "anak baca. Untuk pantun, tepuk jeda dan cari perkataan yang berima pada hujung baris. Semua ini "
            "cadangan umum, bukan jaminan keputusan, dan guru kelas anak ialah rujukan terbaik.",
        ], None),
        ("Di mana nak cari kuiz dan contoh soalan Bahasa Melayu Tahun 2?", [
            f"{pw('/latihan/bahasa-melayu-tahun-2/', 'Halaman latihan Bahasa Melayu Tahun 2 di Pawa')} memaparkan "
            "contoh soalan percuma dengan jawapan dan penerangan, ditanda kepada Standard Pembelajaran KPM, dan "
            f"boleh dibuka tanpa daftar. Ia bukan semua standard dalam DSKP. {F.NOT_ENDORSED}",
            "Halaman latihan Pawa yang ada bagi tatabahasa dan ejaan yang muncul lagi dalam Tahun 2 ialah halaman "
            "Tahun 1: "
            f"{pw('/latihan/bahasa-melayu-tahun-1/kata-ganda/', 'kata ganda (Tahun 1)')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/kata-majmuk/', 'kata majmuk (Tahun 1)')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/imbuhan/', 'imbuhan (Tahun 1)')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/ejaan/', 'ejaan (Tahun 1)')} dan "
            f"{pw('/latihan/bahasa-melayu-tahun-1/ayat/', 'ayat (Tahun 1)')}.",
            f"Untuk latihan interaktif penuh, tetas pet di {pw('/mula/', 'Pawa')}. {F.FREE_Y}",
        ], None),
    ],
    "faq": [
        ("Berapa aspek dalam Bahasa Melayu Tahun 2?",
         "Lima aspek bernombor: (1) Kemahiran Mendengar dan Bertutur, (2) Kemahiran Membaca, (3) Kemahiran Menulis, "
         "(4) Aspek Seni Bahasa dan (5) Aspek Tatabahasa. Aspek yang sama ada pada Tahun 1."),
        ("Apa yang baharu dalam Bahasa Melayu Tahun 2?",
         "Antara lain: membaca perenggan dan petikan, menulis perenggan, bandingan semacam dan perumpamaan, ciri "
         "pantun dan sajak, jenis kata adjektif dan pola ayat."),
        ("Apakah ciri pantun yang diajar dalam Tahun 2?",
         "Pembayang dan maksud, rima akhir dan jeda, serta format penulisan."),
        ("Ada jawi dalam Bahasa Melayu Tahun 2?",
         "Dalam DSKP Bahasa Melayu Tahun 2 yang kami semak, kami tidak menemui standard jawi. Dalam mata "
         "pelajaran Bahasa Melayu, jawi bermula di Tahun 4. Pendidikan Islam dan program KAFA berasingan "
         "daripada Bahasa Melayu, dan kedua-duanya mengajar jawi."),
        ("Ada kuiz Bahasa Melayu Tahun 2 yang percuma?",
         "Ada contoh soalan percuma. Halaman latihan Bahasa Melayu Tahun 2 di Pawa memaparkan soalan dengan "
         "jawapan dan penerangan, tanpa daftar. Latihan interaktif penuh memerlukan akaun percuma (2 set penuh) atau Premium."),
    ],
    "cta_h2": "Cuba Latihan Bahasa Melayu Tahun 2",
    "cta": (f"Buka {pw('/latihan/bahasa-melayu-tahun-2/', 'latihan Bahasa Melayu Tahun 2 di Pawa')} untuk contoh "
            f"soalan percuma, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar. Maklumat lengkap "
            f"tentang apa yang percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Year 2 Bahasa Melayu in Malaysia's KSSR curriculum has the same five strands as Year 1: listening and "
             "speaking, reading, writing, language arts and grammar. What changes is depth: reading moves to "
             "paragraphs and passages, writing includes paragraphs, language arts adds bandingan semacam and "
             "perumpamaan (two kinds of Malay figurative saying) and the features of pantun and sajak, and grammar "
             "adds adjective types and sentence patterns. Free worked examples are on Pawa's Bahasa Melayu Tahun 2 page."),
}

# ---- 14. English hub: What is Pawa? ---------------------------------------
ARTS["en_hub"] = {
    "wave": 3,
    "lang": "en",
    "operator": True,
    "title": "What Is Pawa? A Learning App for Malaysian Children Aged 4 to 9",
    "rel_title": "What Is Pawa? A Learning App for Malaysian Children Aged 4 to 9",
    "slug": "what-is-pawa-learning-app-malaysia",
    "kw": "what is pawa",
    "desc": "What is Pawa? A practice app for Malaysian children from Prasekolah to Tahun 3: ages, what is free, prices, the curriculum it follows and what it is not.",
    "intro": [
        "Pawa is an interactive practice web app for Malaysian children from Prasekolah (preschool, about age 4) "
        "to Tahun 3 (about age 9, also written Darjah 3). Each child hatches a unique pet, and the pet grows every time the "
        "child practises. Pawa runs in the browser, so there is no app to download, and it is operated by "
        "TACHYS X SDN. BHD., a company in Malaysia.",
        "Tahun 1 to 3 questions follow the KSSR curriculum and its DSKP standards across Mathematics, Bahasa "
        "Melayu, English and Science, and Prasekolah activities are mapped to part of the KSPK skills. Curriculum "
        "alignment is not ministry approval: Pawa holds no endorsement from the Ministry of Education Malaysia. A "
        "child can hatch a pet and try 3 questions with no signup and no credit card. A free account then unlocks "
        "2 full practice sets (4 for Prasekolah, whose sets are shorter), and Premium starts at RM9.90 a month. "
        "This page answers common questions about Pawa, one by one.",
    ],
    "bullets": [
        "Who it is for: Malaysian children from Prasekolah to Tahun 3 (Darjah 3), roughly ages 4 to 9.",
        "Free: hatch a pet and try 3 questions with no signup; a free account unlocks 2 full practice sets (4 for Prasekolah).",
        "Paid: Premium from RM9.90 a month (1 child) or RM19.90 a month (up to 3 children), or RM149 a year for up to 3 children.",
    ],
    "sections": [
        ("How does Pawa work?", [
            "A child answers short practice questions, and the pet they hatched grows each time they practise. The "
            "idea is simple: practising is how the child grows the pet.",
            "Every pet is generated to be unique, so no two are alike. The pet itself does not punish the child: "
            "a tired pet costs no progress, and the pet never blames the child or threatens to leave.",
            "Pawa is a web app. It works in the browser on a phone, tablet or computer and can be added to the "
            "home screen like an ordinary app, so there is nothing to install.",
        ], None),
        ("What ages and subjects does Pawa cover?", [
            "Pawa covers Prasekolah (about ages 4 to 6) and Tahun 1 to Tahun 3 (about ages 7 to 9). There are two "
            "modes: Ceria for Prasekolah, and Darjah for Tahun 1 to 3, with questions in Mathematics, Bahasa Melayu, "
            "English and Science.",
            "Malaysian schools call the primary years Tahun 1 to Tahun 6 under KSSR. Darjah is the older word for "
            "the same years and still appears as a mode name inside Pawa. Tahun 1 and Darjah 1 mean the same thing.",
        ], None),
        ("What is free in Pawa, and what costs money?", [
            "A child can hatch a pet and try 3 questions with no signup and no credit card. After that, a free "
            "account unlocks 2 full practice sets, or 4 for Prasekolah, whose sets have 5 questions instead of "
            "10. That allowance is given once and does not reset daily.",
            "Unlimited practice sets need Premium, which also includes new content every week. A free account "
            "gets one free baby Kad Pet AI card, a portrait of the child's own pet; cards at later stages are for "
            "Pawa customers.",
            f"Prices below were read from the {pw('/harga/', 'Pawa pricing page')} and the {pw('/tentang/', 'About Pawa page')} "
            "on 9 October 2026. Check the pricing page for current prices before you pay.",
        ], ("Pawa plans and prices", ["Plan", "Price", "For", "Payment"], [
            ["Free", "RM0", "Hatch a pet, 3 questions with no signup; 2 full sets with a free account (4 for Prasekolah)", "No credit card needed"],
            ["Monthly, 1 child", "RM9.90 a month", "1 child", "Card"],
            ["Monthly, up to 3 children", "RM19.90 a month", "Up to 3 children", "Card"],
            ["Annual, up to 3 children", "RM149 a year, one-off", "Up to 3 children", "FPX, GrabPay or card"],
            ["One-month pass", "RM12.90, one-off", "1 child, 30 days, no auto-renew", "FPX, GrabPay or card"],
        ])),
        ("Which curriculum does Pawa follow?", [
            "Pawa follows KSSR and its DSKP standards for Tahun 1 to Tahun 3, and maps Prasekolah activities to "
            "KSPK skills, covering part of KSPK rather than all of it. Each Tahun 1 to 3 question is tagged to the learning standard it tests, and Pawa has "
            "more than 11,000 practice questions across the four subjects.",
            "Two details matter. First, KSPK here means the 2017 edition: KPM introduced Kurikulum Prasekolah 2026 "
            "from January 2026 to replace it, and Pawa's mapping uses the 2017 one. Second, alignment is not "
            "approval: Pawa has no endorsement from the Ministry of Education Malaysia. Kurikulum Prasekolah 2026 is "
            "the preschool stage of KP2027, the new curriculum KPM is phasing in, and Tahun 1 follows in 2027.",
        ], None),
        ("Is Pawa safe for children?", [
            "In Pawa there are no ads, no in-game purchases and no chatting with strangers.",
            "The Kad Pet AI card is made from the pet, never from a photo of the child, and the child types nothing "
            f"into it. The {pw('/privacy/', 'privacy policy')} and {pw('/terms/', 'terms of use')} are on the Pawa site.",
        ], None),
        ("What is Pawa not?", [
            "Pawa is not a tutoring marketplace, because there are no human tutors in it. It is not a homework "
            "helper, and it is not an ad-supported kids app.",
            "It is also not a printable worksheet and does not replace practising handwriting with a pencil. It "
            "covers Mathematics, Bahasa Melayu, English and Science, and does not cover Pendidikan Islam.",
        ], None),
        ("How can I try Pawa without signing up?", [
            f"Open the {pw('/mula/', 'Pawa start page')}, hatch a pet and try 3 questions. No signup and no credit "
            "card is needed at that stage.",
            "To read worked examples with answers and explanations first, the free practice pages are open: "
            f"{pw('/latihan/matematik-tahun-1/', 'Matematik Tahun 1')}, "
            f"{pw('/latihan/matematik-tahun-3/', 'Matematik Tahun 3')}, "
            f"{pw('/latihan/bahasa-melayu-tahun-1/', 'Bahasa Melayu Tahun 1')} and "
            f"{pw('/latihan/suku-kata/', 'syllables')}.",
        ], None),
    ],
    "faq": [
        ("What is Pawa?",
         "Pawa is an interactive practice web app for Malaysian children from Prasekolah to Tahun 3, roughly "
         "ages 4 to 9. Each child hatches a unique pet that grows as they practise."),
        ("Is Pawa free?",
         "Partly. A child can hatch a pet and try 3 questions with no signup, and a free account unlocks 2 full "
         "practice sets (4 for Prasekolah). Unlimited practice needs Premium, from RM9.90 a month."),
        ("What age is Pawa for?",
         "Roughly 4 to 9: Prasekolah to Tahun 3. Prasekolah uses the Ceria mode and Tahun 1 to 3 use the Darjah mode."),
        ("Do I need to download Pawa?",
         "No. Pawa works in the browser on a phone, tablet or computer and can be added to the home screen."),
        ("Does Pawa have approval from the Ministry of Education?",
         "No. Pawa follows the KPM curriculum for Tahun 1 to 3, but it has no approval or endorsement from the "
         "Ministry of Education Malaysia."),
    ],
    "cta_h2": "Try Pawa",
    "cta": (f"Hatch a pet and try 3 questions at {pw('/mula/', 'Pawa')}, read the full answers on "
            f"{pw('/tentang/', 'About Pawa')}, or check the plans on the {pw('/harga/', 'pricing page')}."),
    "flip": ("Pawa ialah aplikasi latihan interaktif untuk anak Malaysia dari Prasekolah hingga Tahun 3, kira-kira "
             "umur 4 hingga 9. Setiap anak menetaskan pet sendiri dan pet itu membesar apabila anak berlatih. Anak "
             "boleh tetas pet dan cuba 3 soalan tanpa daftar, dan akaun percuma membuka 2 set latihan penuh "
             "(4 untuk Prasekolah, yang setnya lebih pendek). Premium bermula dari RM9.90 sebulan. Soalan Tahun 1 hingga 3 "
             "mengikut KSSR dan DSKP, tetapi Pawa tidak mempunyai kelulusan KPM. Pawa dikendalikan oleh TACHYS X SDN. BHD."),
}

# ===========================================================================
# WAVE 4 (official-sources-only TP/KBAT explainer + product explainers)
# ===========================================================================
PBD_GUIDE = ("https://www.moe.gov.my/storage/files/shares/pentaksiran-berasaskan-sekolah/"
             "Panduan%20Pelaksanaan%20Pentaksiran%20Bilik%20Darjah%20Edisi%202%20-%202019.pdf")

# ---- 15. TP1-TP6 + KBAT -----------------------------------------------------
ARTS["tp"] = {
    "wave": 4,
    "title": "Tahap Penguasaan (TP1 hingga TP6) dan KBAT: Panduan Mudah untuk Ibu Bapa",
    "rel_title": "Tahap Penguasaan (TP1 hingga TP6) dan KBAT: Panduan Mudah untuk Ibu Bapa",
    "slug": "tahap-penguasaan-tp1-tp6-dan-kbat-ibu-bapa",
    "kw": "tahap penguasaan tp1 tp6",
    "desc": "Apa maksud TP1 hingga TP6 dalam laporan anak, siapa yang menentukannya, apa itu TP3 minimum, dan apa itu KBAT dalam ujian akhir sesi, ikut dokumen rasmi KPM.",
    "intro": [
        "Tahap Penguasaan (TP) ialah skala enam peringkat yang digunakan guru di sekolah Malaysia untuk "
        "melaporkan sejauh mana murid menguasai sesuatu mata pelajaran, daripada TP1 (perkara asas) hingga TP6 "
        "(menggunakan pengetahuan pada situasi baharu secara kreatif dan inovatif). Tahap minimum bagi semua "
        "mata pelajaran ialah TP3, manakala prasekolah menggunakan tiga tahap sendiri. TP ditentukan oleh guru "
        "melalui Pentaksiran Bilik Darjah (PBD) dengan merujuk Standard Prestasi dalam DSKP.",
        "KBAT, atau Kemahiran Berfikir Aras Tinggi, merujuk item yang meminta murid mengaplikasi, "
        "menganalisis, menilai dan mencipta. Panduan rasmi KPM bagi ujian akhir sesi akademik Tahun 4 hingga "
        "Tahun 6 dan Tingkatan 1 hingga 3 menetapkan 50 peratus item ujian itu mestilah KBAT. Artikel ini menerangkan TP dan KBAT dengan bahasa mudah, "
        "berdasarkan dokumen rasmi KPM sahaja, dan cara ibu bapa membaca laporan anak. Latihan tambahan boleh "
        f"dicuba di {F.ENTITY_SHORT}, tetapi TP rasmi hanya ditentukan guru, dan artikel ini tidak menggantikan "
        "penerangan guru kelas atau pihak sekolah.",
    ],
    "bullets": [
        "Enam tahap: TP1 (asas) hingga TP6 (situasi baharu, kreatif dan inovatif). Minimum bagi semua mata pelajaran: TP3.",
        "Guru menentukan TP melalui PBD dengan merujuk Standard Prestasi dalam DSKP.",
        "KBAT: 50 peratus item ujian akhir sesi akademik (Tahun 4 hingga 6 dan Tingkatan 1 hingga 3) mesti menguji mengaplikasi, menganalisis, menilai dan mencipta.",
    ],
    "sections": [
        ("Apakah maksud TP1 hingga TP6?", [
            "Tahap Penguasaan ialah enam tahap yang disusun daripada asas hingga mahir, dan tafsiran umumnya sama "
            "bagi semua mata pelajaran, manakala DSKP setiap mata pelajaran menerangkannya melalui Standard Prestasi "
            f"sendiri. Jadual di bawah meringkaskan tafsiran umum dalam {ext(PBD_GUIDE, 'Panduan Pelaksanaan Pentaksiran Bilik Darjah Edisi ke-2 (KPM, 2019)')}.",
        ], ("Enam Tahap Penguasaan (ringkasan tafsiran rasmi KPM)", ["Tahap", "Apa yang murid boleh buat"], [
            ["TP1", "Tahu perkara asas, atau boleh melakukan kemahiran asas atau memberi respons terhadap perkara yang asas."],
            ["TP2", "Menunjukkan kefahaman dengan menjelaskan perkara yang dipelajari dalam bentuk komunikasi."],
            ["TP3", "Menggunakan pengetahuan untuk melaksanakan sesuatu kemahiran atau tugasan pada suatu situasi."],
            ["TP4", "Menggunakan pengetahuan dan melaksanakan kemahiran atau tugasan mengikut prosedur, atau secara analitik dan sistematik."],
            ["TP5", "Seperti TP4, tetapi pada situasi baharu, serta tekal dan bersikap positif."],
            ["TP6", "Berupaya menggunakan pengetahuan dan kemahiran sedia ada pada situasi baharu secara analitik, sistematik, positif, kreatif dan inovatif untuk menghasilkan idea baharu, dan boleh dicontohi."],
        ])),
        ("Apakah TP minimum dalam panduan PBD?", [
            "TP3 ialah tahap penguasaan minimum bagi semua mata pelajaran. Panduan PBD menyatakan setiap murid "
            "dibimbing dan diberi peluang mencapai sekurang-kurangnya TP3, dan guru juga perlu merancang untuk "
            "mengembangkan potensi murid ke TP4 hingga TP6.",
            "Panduan itu mengakui tidak semua murid mencapai TP3 pada kadar yang sama kerana potensi individu "
            "berbeza, dan menyatakan guru perlu mengambil tindakan susulan. Cadangan kami: bacalah TP1 atau TP2 "
            "dalam satu laporan sebagai sebab untuk bertanya kepada guru, bukan keputusan akhir tentang anak.",
        ], None),
        ("Siapa yang menentukan TP anak, dan bagaimana?", [
            "Guru menentukan TP dengan merujuk Standard Prestasi dalam DSKP, selepas guru selesai mengajar "
            "satu kelompok bidang, tema atau kemahiran. Standard Prestasi ialah indikator tahap penguasaan murid, "
            "dan setiap DSKP mata pelajaran mempunyai lajur Standard Prestasi sendiri.",
            "Untuk Tahap Penguasaan Keseluruhan pada akhir sesi, panduan itu meminta guru mentaksir murid secara "
            "menyeluruh melalui pelbagai kaedah: ujian topikal, pemerhatian, latihan, pembentangan, respons lisan, "
            "kerja projek dan produk. Ujian topikal hanyalah satu daripada sumber itu.",
            f"Hasilnya dimaklumkan kepada murid dan ibu bapa sebagai maklum balas untuk tindakan seterusnya. "
            f"{ext(PBS_GUIDE, 'Panduan Pengurusan PBS 2025')} menyatakan pelaporan PBD dibuat dua kali setahun, "
            "pada pertengahan dan akhir sesi akademik.",
        ], None),
        ("Adakah TP sama dengan gred A hingga F?", [
            "Tidak, kedua-duanya ukuran yang berbeza. TP ialah tahap penguasaan yang ditentukan guru melalui PBD "
            "berterusan berdasarkan Standard Prestasi, manakala gred A hingga F ialah tafsiran peratus markah ujian "
            "akhir sesi akademik, yang dirujuk panduan KPM sebagai satu bentuk pentaksiran sumatif dalam PBD.",
            f"Dalam {ext(KPM_UASA, 'panduan ujian akhir sesi akademik KPM')}, julat gred ialah 82 hingga 100 peratus "
            "(A, Cemerlang), 66 hingga 81 (B, Kepujian), 50 hingga 65 (C, Baik), 35 hingga 49 (D, Memuaskan), "
            "20 hingga 34 (E, Mencapai Tahap Minimum) dan 0 hingga 19 (F, Belum Mencapai Tahap Minimum).",
            "Panduan PBS 2025 menyatakan perekodan dan pelaporan ujian akhir sesi akademik melibatkan murid Tahun 4 "
            "hingga Tahun 6 dan Tingkatan 1 hingga 3, dan pelaporan TP serta pencapaian ujian itu dijana dalam satu "
            "pelaporan. Untuk Tahun 1 hingga Tahun 3, ujian akhir sesi akademik tidak termasuk dalam perekodan itu.",
            f"Pada 2026, murid Tahun 4 dinilai melalui Matriks Pembelajaran bagi Bahasa Melayu, Bahasa Inggeris, "
            f"Matematik dan Sains, dan dikecualikan daripada ujian akhir sesi akademik bagi subjek itu. Matriks "
            f"melaporkan markah, gred dan tafsiran ({ext(LP_FAQ, 'Soalan Lazim Matriks Pembelajaran, Lembaga Peperiksaan')}).",
        ], None),
        ("Apa itu KBAT dan berapa peratus soalan ujian yang KBAT?", [
            "KBAT ialah Kemahiran Berfikir Aras Tinggi, dan panduan KPM menetapkan 50 peratus item instrumen ujian "
            "akhir sesi akademik mestilah KBAT. Item KBAT ditentukan berdasarkan aras pemikiran yang merujuk kepada "
            "konstruk mengaplikasi, menganalisis, menilai dan mencipta.",
            "Jadual spesifikasi ujian untuk Tahap Dua sekolah rendah (Tahun 4 hingga 6) dan peringkat menengah "
            "rendah membahagikan item kepada dua kumpulan yang sama besar. Murid Tahun 1 hingga Tahun 3 tidak "
            "termasuk dalam perekodan ujian itu, jadi angka 50 peratus ini tidak menerangkan ujian anak pada tahun-tahun itu.",
        ], ("Konstruk item ujian akhir sesi akademik (Tahun 4 hingga 6 dan menengah rendah)", ["Konstruk", "Peratus"], [
            ["Mengingat dan Memahami", "50 peratus"],
            ["Mengaplikasi, Menganalisis, Menilai dan Mencipta (KBAT)", "50 peratus"],
        ])),
        ("Apa beza soalan biasa dan soalan KBAT?", [
            "Soalan biasa menguji sama ada anak ingat dan faham, manakala soalan KBAT meminta anak menggunakan, "
            "menganalisis, menilai atau menghasilkan sesuatu. Dua contoh Matematik di bawah dicipta untuk "
            "menunjukkan beza itu, dan bukan soalan rasmi KPM.",
            "Mengingat: &#8220;Berapakah 6 &#215; 4?&#8221; Mengaplikasi: &#8220;Setiap kotak ada 6 biskut. Ibu "
            "beli 4 kotak untuk 20 orang. Cukupkah jika setiap orang mendapat satu biskut?&#8221; Soalan kedua "
            "meminta anak memilih operasi, mengira, kemudian membuat keputusan.",
            "Untuk menyediakan anak, minta dia menerangkan cara dia mendapat jawapan, dan bertanya &#8220;kalau "
            "nombornya berubah, apa jadi?&#8221;. Itu cadangan umum, bukan jaminan keputusan.",
        ], None),
        ("Adakah prasekolah juga menggunakan TP?", [
            f"Ya, tetapi dengan tiga tahap sahaja. {ext(PRAS_2026, 'Dokumen Kurikulum Prasekolah 2026')} menyenaraikan "
            "TP1 (murid boleh menyatakan sesuatu perkara dengan beradab berdasarkan pengetahuan dan kemahiran), "
            "TP2 (menerangkan) dan TP3 (membuat).",
            "Dokumen itu juga menyatakan pentaksiran prasekolah tidak bertujuan membandingkan murid dan tidak "
            "melabelkan murid berdasarkan prestasi mereka, dan hasilnya dilaporkan kepada ibu bapa dalam bentuk "
            "laporan perkembangan murid.",
        ], None),
        ("Bagaimana ibu bapa boleh membaca laporan dan membantu di rumah?", [
            "Tanya guru tiga perkara: standard mana yang anak sudah capai, standard mana yang belum, dan apa "
            "langkah seterusnya. Itu selari dengan tujuan TP, iaitu maklum balas untuk tindakan susulan.",
            f"Latihan tambahan di rumah boleh dibuat secara ringkas, misalnya dengan {pw('/latihan/', 'latihan percuma Pawa')} "
            "mengikut mata pelajaran dan tahun. Pawa bukan laporan sekolah dan tidak memberi TP rasmi; TP "
            "ditentukan guru anak anda sahaja.",
            "Nota: panduan yang dirujuk ialah Panduan PBD Edisi ke-2 (2019), Panduan PBS 2025 dan panduan ujian akhir "
            "sesi akademik. KPM memperkenalkan Kurikulum Persekolahan 2027 secara berperingkat, jadi semak dengan "
            "sekolah anak anda untuk kaedah pelaporan sesi akan datang.",
        ], None),
    ],
    "faq": [
        ("Apakah maksud TP1 hingga TP6?",
         "Enam Tahap Penguasaan yang digunakan guru untuk melaporkan penguasaan murid, daripada TP1 (perkara asas) "
         "hingga TP6 (menggunakan pengetahuan pada situasi baharu secara kreatif dan inovatif)."),
        ("Apakah TP minimum dalam panduan PBD?",
         "TP3 ialah tahap minimum bagi semua mata pelajaran. Panduan itu menyatakan setiap murid dibimbing untuk "
         "mencapainya, tidak semua murid mencapainya pada kadar yang sama, dan guru perlu mengambil tindakan susulan."),
        ("Siapa yang menentukan TP anak?",
         "Guru, melalui Pentaksiran Bilik Darjah, dengan merujuk Standard Prestasi dalam DSKP. Untuk Tahap "
         "Penguasaan Keseluruhan, guru menggunakan pelbagai bukti seperti ujian topikal, pemerhatian, latihan dan "
         "kerja projek."),
        ("Adakah TP sama dengan gred A hingga F?",
         "Tidak. TP ialah penguasaan yang ditentukan guru melalui PBD berterusan, manakala gred A hingga F ialah "
         "tafsiran peratus markah ujian akhir sesi akademik, yang direkod untuk Tahun 4 hingga Tahun 6 dan "
         "Tingkatan 1 hingga 3."),
        ("Berapa peratus soalan ujian akhir sesi akademik yang KBAT?",
         "50 peratus bagi ujian akhir sesi akademik Tahun 4 hingga Tahun 6 dan Tingkatan 1 hingga 3. Panduan KPM "
         "menetapkan instrumen itu mesti mengandungi 50 peratus item KBAT, berdasarkan konstruk mengaplikasi, "
         "menganalisis, menilai dan mencipta."),
    ],
    "cta_h2": "Latihan Tambahan untuk Anak",
    "cta": (f"Cari {pw('/latihan/', 'latihan percuma Pawa')} mengikut mata pelajaran dan tahun, atau "
            f"{pw('/mula/', 'tetas pet dan cuba 3 soalan')} tanpa daftar. Maklumat lengkap tentang apa yang "
            f"percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Tahap Penguasaan (TP) is the six-level scale Malaysian teachers use to report how well a pupil has "
             "mastered a subject, from TP1 (basic knowledge) to TP6 (applying knowledge to new situations "
             "creatively and innovatively). The minimum level for all subjects is TP3. Teachers decide TP through "
             "classroom-based assessment against the Standard Prestasi in each DSKP, using many kinds of evidence, "
             "not one test. KBAT (higher-order thinking) items must make up 50 percent of the school year-end "
             "test instrument for Tahun 4 to 6 and Tingkatan 1 to 3, covering applying, analysing, evaluating and "
             "creating. TP and the A to F grade from that test are different measures."),
}

# ---- 16. Mod Ceria ---------------------------------------------------------
ARTS["ceria"] = {
    "wave": 4,
    "title": "Mod Ceria Pawa untuk Prasekolah: Apa yang Anak Buat dalam Satu Sesi",
    "rel_title": "Mod Ceria Pawa untuk Prasekolah: Apa yang Anak Buat dalam Satu Sesi",
    "slug": "mod-ceria-pawa-prasekolah",
    "kw": "mod ceria pawa",
    "desc": "Mod Ceria ialah mod Prasekolah dalam Pawa: set lima soalan, arahan dibacakan kuat, jawab dengan sentuhan, dan beza daripada mod Darjah. Apa yang percuma?",
    "intro": [
        "Mod Ceria ialah mod untuk anak Prasekolah, kira-kira 4 hingga 6 tahun, dalam "
        f"{F.ENTITY_SHORT}. Anak masuk satu skrin utama dengan kad besar untuk setiap subjek, mendengar arahan "
        "yang dibacakan kuat, menjawab dengan sentuhan, dan melihat pet mereka belajar sesuatu "
        "yang baru. Satu set Ceria hanya lima soalan, berbanding sepuluh dalam mod Darjah untuk Tahun 1 hingga "
        "Tahun 3 di sekolah rendah.",
        "Aktiviti Prasekolah dipetakan ke kemahiran KSPK dan meliputi sebahagian sahaja, bukan keseluruhannya. "
        f"{F.NOT_ENDORSED} Artikel ini menerangkan apa yang anak lihat dan buat dalam Mod Ceria, apa bezanya "
        "daripada mod Darjah, dan apa yang percuma, berdasarkan panduan awam Pawa. Ia ditulis untuk ibu bapa "
        "yang mahu tahu apa yang menanti sebelum anak mula.",
    ],
    "bullets": [
        "Untuk Prasekolah (kira-kira 4 hingga 6 tahun). Mod Darjah ialah untuk Tahun 1 hingga Tahun 3.",
        "Satu set Ceria ialah 5 soalan. Anak menjawab dengan sentuhan, dan arahan dibacakan kuat.",
        "Percuma: tetas pet dan cuba 3 soalan tanpa daftar; akaun percuma membuka 4 set Prasekolah.",
    ],
    "sections": [
        ("Apa itu Mod Ceria dalam Pawa?", [
            "Mod Ceria ialah mod Pawa untuk anak Prasekolah, dan mod Darjah ialah untuk Tahun 1 hingga Tahun 3. "
            "Ibu bapa memilih tahap semasa menambah anak, iaitu Prasekolah atau Darjah 1, 2 atau 3, dan pilihan itu "
            "menentukan dunia yang anak masuk.",
            "Panduan awam Pawa menggambarkan Ceria sebagai mod yang lembut dan Darjah sebagai mod latihan penuh. "
            "Jadual di bawah meringkaskan beza yang disebut dalam panduan itu.",
        ], ("Mod Ceria dan mod Darjah dalam Pawa", ["", "Mod Ceria", "Mod Darjah"], [
            ["Untuk", "Prasekolah, kira-kira 4 hingga 6 tahun", "Tahun 1 hingga Tahun 3, kira-kira 7 hingga 9 tahun"],
            ["Panjang satu set", "5 soalan", "10 soalan"],
            ["Cara menjawab", "Sentuh gambar dan dengar suara", "Soalan pelbagai bentuk, termasuk ruang kira bertulis untuk tambah dan tolak"],
            ["Markah", "Menurut panduan Pawa, tiada markah", "Skor dan bintang dipaparkan"],
            ["Kurikulum", "Dipetakan ke kemahiran KSPK, sebahagian sahaja", "Mengikut KSSR dan standard DSKP"],
            ["Set percuma dengan akaun", "4 set", "2 set"],
        ])),
        ("Bagaimana satu sesi Ceria berjalan?", [
            "Dalam Mod Ceria, anak terus mendarat di skrin utama tanpa menu atau carian, dengan kad besar untuk "
            "setiap subjek, dan setiap kad terus membuka aktiviti. Sasaran sentuhan dibuat besar untuk jari kecil, dan setiap zon "
            "mempunyai warna berbeza.",
            "Apabila anak masuk satu aktiviti, seorang watak seperti Mak Cik Timah memberi tugas, dan arahan "
            "dibacakan kuat. Anak menyentuh jawapan pada soalan bergambar. Panduan Pawa menyatakan kalau anak "
            "tersilap, dia boleh cuba lagi terus.",
            "Menurut panduan Pawa, apabila anak cukup mahir satu kemahiran, pet belajar sesuatu yang baru. Panduan "
            "itu memberi contoh mesej seperti &#8220;Momo dah kenal bentuk!&#8221; dan menyebutnya sebagai laporan "
            "yang anak faham, bukan nombor markah.",
        ], None),
        ("Adakah anak perlu pandai membaca untuk guna Mod Ceria?", [
            "Mod Ceria tidak semestinya memerlukan anak pandai membaca, kerana arahan dibacakan kuat dan jawapan "
            "dipilih dengan menyentuh gambar. Panduan Pawa menyebut ini sebagai cara supaya anak yang belum pandai "
            "membaca pun boleh mengikut aktiviti.",
            "Namun anak kecil lebih selesa dengan seorang dewasa di sebelah pada beberapa sesi pertama. Itu "
            "cadangan umum, bukan syarat daripada Pawa.",
        ], None),
        ("Apa yang anak buat dalam Mod Ceria?", [
            "Selain soalan subjek, bahagian &#8220;Jom Main&#8221; dalam panduan Pawa menyenaraikan aktiviti seperti "
            "masak, potong, tanam, susun saiz, cari huruf dan kutip kerang, dan anak memilih sendiri apa yang dia "
            "mahu buat. Itu tidak bermakna semuanya percuma tanpa had: akaun percuma Prasekolah membuka 4 set "
            "sahaja, dan set selanjutnya memerlukan Premium.",
            "Di tab Rumah, anak memberi makan dan menidurkan pet, menghias bilik tidur, dan memilih satu barang "
            "sebagai Tabung Impian, kemudian mengumpul Syiling untuk mendapatkannya. Tab Dunia membuka pulau anak, "
            "seperti Taman, Dapur, Pantai dan Padang.",
            f"Dua topik Prasekolah juga ada halaman latihan terbuka: {pw('/latihan/huruf/', 'mengenal huruf')} dan "
            f"{pw('/latihan/suku-kata/', 'suku kata')}. Ciri seperti Pengembaraan Pawa dengan peta boss dan "
            "mini-permainan berskor disenaraikan panduan Pawa dalam mod Darjah.",
        ], None),
        ("Apakah kurikulum yang diikuti Mod Ceria?", [
            "Aktiviti Prasekolah dipetakan ke kemahiran KSPK, dan meliputi sebahagian sahaja, bukan keseluruhannya. "
            "KSPK di sini ialah Kurikulum Standard Prasekolah Kebangsaan Semakan 2017.",
            f"KPM memperkenalkan {ext(PRAS_2026, 'Kurikulum Prasekolah 2026')} mulai Januari 2026 untuk menggantikan "
            "KSPK Semakan 2017, dan pemetaan Pawa yang dinyatakan secara terbuka masih menggunakan KSPK itu. "
            "Penyelarasan silibus bukan kelulusan, jadi tanya guru atau tadika anak untuk kurikulum sebenar yang "
            "digunakan.",
        ], None),
        ("Berapa banyak yang percuma untuk Prasekolah?", [
            f"Mod Ceria boleh dicuba percuma dalam had tertentu. {F.FREE} Set Prasekolah pendek, iaitu 5 soalan, "
            "dan had itu diberi sekali sahaja, bukan ditetapkan semula setiap hari.",
            f"Set tanpa had memerlukan Premium. {F.PRICE_LINE} Semak {pw('/harga/', 'halaman harga Pawa')} untuk "
            "harga semasa sebelum membayar.",
        ], None),
        ("Adakah Mod Ceria selamat untuk anak kecil?", [
            f"Dalam Pawa, {F.SAFETY[0].lower()}{F.SAFETY[1:]} Log masuk dan daftar di Pawa ialah untuk ibu bapa.",
            f"Dasar lengkap ada pada {pw('/privacy/', 'dasar privasi')} dan {pw('/terms/', 'terma penggunaan')} Pawa. "
            "Baca keduanya jika anda mahu tahu bagaimana data anak dikendalikan.",
        ], None),
    ],
    "faq": [
        ("Apa itu Mod Ceria dalam Pawa?",
         "Mod Pawa untuk anak Prasekolah, kira-kira 4 hingga 6 tahun, dengan soalan bergambar, arahan yang "
         "dibacakan kuat, dan jawapan dengan sentuhan. Mod Darjah pula untuk Tahun 1 hingga Tahun 3."),
        ("Berapa soalan dalam satu set Ceria?",
         "Lima soalan, berbanding sepuluh soalan dalam satu set mod Darjah."),
        ("Adakah anak perlu pandai membaca untuk guna Mod Ceria?",
         "Mod Ceria tidak semestinya memerlukannya. Panduan Pawa menyatakan arahan dibacakan kuat dan jawapan "
         "dipilih dengan menyentuh gambar."),
        ("Berapa set Prasekolah yang percuma?",
         "Anak boleh tetas pet dan cuba 3 soalan tanpa daftar. Akaun percuma kemudian membuka 4 set Prasekolah, "
         "diberi sekali sahaja dan tidak ditetapkan semula setiap hari."),
        ("Adakah Mod Ceria mempunyai pengesahan KPM?",
         "Tidak. Aktiviti Prasekolah dipetakan ke kemahiran KSPK, sebahagian sahaja, tetapi Pawa tidak mempunyai "
         "pengesahan daripada Kementerian Pendidikan Malaysia."),
    ],
    "cta_h2": "Cuba Mod Ceria",
    "cta": (f"{pw('/mula/', 'Tetas pet dan cuba 3 soalan')} tanpa daftar untuk melihat bagaimana Mod Ceria "
            f"berjalan. Jawapan lengkap tentang apa yang percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("Mod Ceria is Pawa's mode for Prasekolah children, roughly ages 4 to 6. A Ceria set has five questions "
             "against ten in the Darjah mode for Tahun 1 to 3. Children answer by touching pictures, and "
             "instructions are read aloud, according to Pawa's public guide. Activities are mapped to KSPK skills, "
             "in part only, and Pawa holds no ministry endorsement. Hatching a pet and trying 3 questions needs no "
             "signup, and a free account unlocks 4 Prasekolah sets."),
}

# ---- 17. Pet Pawa: growth, home, world + Kad Pet AI (public facts only) ---------
# /pet-guide (stage names, per-stage XP) is UNLINKED/noindex ON PURPOSE (owner, 2026-08-16; brief section 5 "never link"),
# so this post uses only what Pawa shows on its public pages: Bayi to Wira, "7 peringkat" (/harga/), the home page cast,
# /panduan/ and /harga/. It names no middle stage and gives no XP number.
ARTS["pet"] = {
    "wave": 4,
    "title": "Pet Pawa: Tujuh Peringkat dari Bayi hingga Wira, Rumah Pet dan Kad Pet AI",
    "rel_title": "Pet Pawa: Tujuh Peringkat dari Bayi hingga Wira, Rumah Pet dan Kad Pet AI",
    "slug": "pet-pawa-tujuh-peringkat-kad-pet-ai",
    "kw": "pet pawa",
    "desc": "Bagaimana pet dalam Pawa membesar dari Bayi hingga Wira, apa yang ada di rumah pet dan dunia Pawa, dan apa itu Kad Pet AI, termasuk kad pertama yang percuma.",
    "intro": [
        f"Dalam Pawa, setiap anak menetaskan pet sendiri, dan pet itu membesar setiap kali anak berlatih. Pet "
        "bermula sebagai Bayi dan membesar hingga Wira, dan halaman perbandingan pelan Pawa menyebut tujuh "
        f"peringkat. Dalam {F.ENTITY_SHORT}, jawapan betul menjadikan pet membesar, dan Syiling yang dikumpul "
        "dibelanjakan di Butik Pet. Syiling ialah mata dalam permainan, bukan wang sebenar.",
        "Artikel ini menerangkan bagaimana pet membesar, apa yang ada di rumah pet dan dunia Pawa, dan apa itu "
        "Kad Pet AI, iaitu kad potret yang dijana daripada pet anak. Kad pertama percuma. Semuanya berdasarkan "
        "halaman awam Pawa dan boleh berubah apabila Pawa menyemak sistemnya. Artikel ini tidak memberi angka XP "
        "atau jangka masa untuk setiap peringkat. Ia ditulis untuk ibu bapa yang mahu tahu apa yang anak akan "
        "lihat sebelum mendaftar.",
    ],
    "bullets": [
        "Pet Pawa membesar dari Bayi hingga Wira, tujuh peringkat menurut perbandingan pelan Pawa.",
        "Jawapan betul membesarkan pet. Syiling ialah mata dalam permainan, bukan wang sebenar.",
        "Kad Pet AI dibuat daripada pet anak, bukan gambar anak. Kad pertama percuma.",
    ],
    "sections": [
        ("Bagaimana pet Pawa membesar dari Bayi hingga Wira?", [
            "Pet Pawa membesar apabila anak berlatih, bermula sebagai Bayi dan berakhir sebagai Wira. Laman utama "
            "Pawa menyatakan setiap jawapan betul membawa pet membesar, dan halaman perbandingan pelan Pawa "
            "menyebut tujuh peringkat.",
            "Panduan Pawa menerangkan bahawa XP membesarkan pet dan Syiling dibelanjakan di Butik Pet, dan menyebut "
            "ini sebagai gelung utama: anak berlatih, pet membesar. Pet yang &#8220;penat&#8221; tidak memotong "
            "XP anak, dan pet tidak menyalahkan anak atau mengancam untuk pergi.",
        ], None),
        ("Apa yang ada di rumah pet Pawa?", [
            "Di tab Rumah, anak memberi makan pet, menidurkannya dan menghias bilik tidurnya. Anak juga memilih "
            "satu barang sebagai Tabung Impian, kemudian mengumpul Syiling untuk mendapatkannya.",
            "Syiling dibelanjakan di Butik Pet untuk topi, cermin mata, mahkota dan hiasan pet. Syiling bukan wang "
            "sebenar, dan halaman harga Pawa menyenaraikan misi harian serta kedai pet sebagai sebahagian daripada "
            "pelan percuma.",
        ], None),
        ("Siapa watak dalam dunia Pawa?", [
            "Laman utama Pawa memperkenalkan enam watak: Pak Samad (tukang kedai), Kak Ros (tukang kebun), Tok Wan "
            "(tok cerita), Mak Cik Timah (tukang masak), Pak Long (tukang kayu) dan Si Ketam (kawan pantai).",
            "Dalam mod Darjah, panduan Pawa menerangkan Pengembaraan Pawa: setiap subjek ada peta melalui biom "
            "Malaysia seperti sawah padi, hutan dan pantai, dengan boss comel seperti Si Keliru dan Si Malas. Anak "
            "mengumpul bintang, mengalahkan boss dan membuka topik seterusnya.",
        ], None),
        ("Apa itu Kad Pet AI?", [
            "Kad Pet AI ialah kad potret pet anak yang dijana oleh AI, dibuat daripada pet anak dan bukan daripada "
            "gambar anak. Anak tidak menaip apa-apa untuk menghasilkannya, dan kad itu disimpan dalam Galeri Kad "
            "pada tab Pet.",
            f"{F.KAD_LINE} Halaman harga Pawa menyenaraikan Kad Pet AI sebagai kad bayi sahaja bagi akaun percuma "
            "dan 7 kad bagi kedua-dua pelan Premium bulanan.",
        ], None),
        ("Adakah pet dan Kad Pet AI Pawa selamat untuk kanak-kanak?", [
            f"Dalam Pawa, {F.SAFETY[0].lower()}{F.SAFETY[1:]} Kad Pet AI dibuat daripada pet anak, bukan daripada "
            "gambar anak.",
            f"Rujuk {pw('/privacy/', 'dasar privasi')} dan {pw('/terms/', 'terma penggunaan')} Pawa untuk "
            "butiran data.",
        ], None),
    ],
    "faq": [
        ("Berapa peringkat pet dalam Pawa?",
         "Halaman perbandingan pelan Pawa menyebut tujuh peringkat, dari Bayi hingga Wira."),
        ("Bagaimana pet Pawa membesar?",
         "Apabila anak berlatih. Laman utama Pawa menyatakan setiap jawapan betul membawa pet membesar, dan "
         "panduan Pawa menyebut XP membesarkan pet."),
        ("Adakah Syiling dalam Pawa wang sebenar?",
         "Tidak. Syiling ialah mata dalam permainan yang dibelanjakan di Butik Pet. Pawa tiada pembelian dalam permainan."),
        ("Apa itu Kad Pet AI?",
         "Kad potret pet anak yang dijana oleh AI, dibuat daripada pet anak dan bukan daripada gambar anak. Kad "
         "pertama percuma, dan kad setiap peringkat seterusnya untuk pelanggan Pawa."),
        ("Adakah pet Pawa menghukum anak?",
         "Menurut Pawa, pet tidak bersifat menghukum: pet yang penat tidak memotong XP anak, dan pet tidak "
         "menyalahkan anak atau mengancam untuk pergi."),
    ],
    "cta_h2": "Tetas Pet Pertama",
    "cta": (f"{pw('/mula/', 'Tetas pet')} dan cuba 3 soalan tanpa daftar dan tanpa kad kredit. Jawapan lengkap "
            f"tentang apa yang percuma ada di {pw('/tentang/', 'Tentang Pawa')}."),
    "flip": ("In Pawa, each child hatches a unique pet that grows from Bayi to Wira as they practise; Pawa's plan "
             "comparison counts seven stages. Correct answers grow the pet and Coins (Syiling) are in-game points, not "
             "money, spent in the pet shop. Kad Pet AI is a portrait card generated from the pet, never from a photo "
             "of the child; the first card is free and later cards are for Pawa customers. This article gives no XP "
             "numbers or timings."),
}

# ---------------------------------------------------------------------------
# Sibling links (Related) and perma/og, then render.
# ---------------------------------------------------------------------------
KP2027_NOTE = (
    "Nota kurikulum: kandungan ini mengikut DSKP KSSR yang digunakan pada sesi 2026. KPM memperkenalkan "
    "Kurikulum Persekolahan 2027 (KP2027) secara berperingkat, bermula dengan Prasekolah pada 2026 serta "
    "Tahun 1 dan Tingkatan 1 pada 2027, dan sepenuhnya pada 2032 (Kata Pengantar "
    f"{ext(PRAS_2026, 'Dokumen Kurikulum Prasekolah 2026')}). Semak dengan sekolah anak anda untuk kurikulum "
    "sesi akan datang."
)
for _k, _i in {"apa_itu": 3, "mat3": 0, "sains1": 0, "jawi": 2, "tatabahasa": 0, "cari": 0, "pdf": 1,
               "darjah": 2, "mat1": 0, "mat2": 0, "bm2": 0}.items():
    ARTS[_k]["sections"][_i][1].append(KP2027_NOTE)

# Early link to the matching pawa.world page (traffic). Same wording is patched into the live posts by
# patch_lead_cta.py, so a rebuild reproduces what is published.
LEAD_CTA = {
    "apa_itu": f"{pw('/mula/', 'Tetas pet dan cuba 3 soalan di Pawa')}, tanpa daftar dan tanpa kad kredit.",
    "mat3": f"{pw('/latihan/matematik-tahun-3/', 'Contoh soalan Matematik Tahun 3 di Pawa')}, dengan jawapan dan penerangan, tanpa daftar.",
    "sains1": f"{pw('/mula/', 'Tetas pet dan cuba 3 soalan di Pawa')} untuk lihat cara latihan interaktifnya, tanpa daftar dan tanpa kad kredit.",
    "jawi": f"Untuk Bahasa Melayu tahap awal, lihat {pw('/latihan/huruf/', 'latihan mengenal huruf')} dan {pw('/latihan/suku-kata/', 'suku kata')} di Pawa.",
    "uasa": f"Anak di Prasekolah hingga Tahun 3? {pw('/mula/', 'Tetas pet dan cuba 3 soalan di Pawa')}, tanpa daftar.",
    "suku": f"{pw('/latihan/suku-kata/', 'Latihan suku kata percuma di Pawa')}, untuk anak Prasekolah.",
    "tatabahasa": f"{pw('/latihan/bahasa-melayu-tahun-1/', 'Contoh soalan Bahasa Melayu Tahun 1 di Pawa')}, dengan jawapan dan penerangan.",
    "cari": f"Semak {pw('/tentang/', 'jawapan Pawa untuk soalan-soalan ini')}, atau {pw('/mula/', 'cuba dahulu tanpa daftar')}.",
    "pdf": f"Lihat {pw('/latihan/', 'contoh soalan interaktif di Pawa')}, atau {pw('/mula/', 'tetas pet dan cuba 3 soalan')}.",
    "darjah": f"Cari {pw('/latihan/', 'latihan percuma Pawa')} mengikut mata pelajaran dan tahun.",
    "mat1": f"{pw('/latihan/matematik-tahun-1/', 'Contoh soalan Matematik Tahun 1 di Pawa')}, dengan jawapan dan penerangan, tanpa daftar.",
    "mat2": f"{pw('/latihan/matematik-tahun-2/', 'Contoh soalan Matematik Tahun 2 di Pawa')}, dengan jawapan dan penerangan, tanpa daftar.",
    "bm2": f"{pw('/latihan/bahasa-melayu-tahun-2/', 'Contoh soalan Bahasa Melayu Tahun 2 di Pawa')}, dengan jawapan dan penerangan, tanpa daftar.",
    "en_hub": f"{pw('/mula/', 'Hatch a pet and try 3 questions at Pawa')}, with no signup and no credit card.",
    "tp": f"Cari {pw('/latihan/', 'latihan percuma Pawa')} mengikut mata pelajaran dan tahun, tanpa daftar.",
    "ceria": f"{pw('/mula/', 'Tetas pet dan cuba 3 soalan')} tanpa daftar dan tanpa kad kredit.",
    "pet": f"{pw('/mula/', 'Tetas pet')} dan cuba 3 soalan tanpa daftar dan tanpa kad kredit.",
}
for _k, _v in LEAD_CTA.items():
    ARTS[_k]["lead_cta"] = _v

ORDER = ["apa_itu", "mat3", "sains1", "jawi", "uasa"]
# Wave 2 posts link to the hub, their nearest Wave 1 neighbours and each other. Wave 1 keeps its
# Wave 1 siblings until Wave 2 is live; relate_pawa.py then back-links Wave 1 -> Wave 2.
REL = {
    "suku": ["apa_itu", "jawi", "tatabahasa", "pdf", "darjah"],
    "tatabahasa": ["apa_itu", "suku", "jawi", "pdf", "darjah"],
    "cari": ["apa_itu", "pdf", "darjah", "mat3", "sains1"],
    "pdf": ["apa_itu", "cari", "tatabahasa", "mat3", "suku"],
    "darjah": ["apa_itu", "cari", "uasa", "mat3", "suku"],
    "mat1": ["apa_itu", "mat2", "mat3", "darjah", "pdf"],
    "mat2": ["apa_itu", "mat1", "mat3", "darjah", "pdf"],
    "bm2": ["apa_itu", "tatabahasa", "suku", "jawi", "darjah"],
    "en_hub": ["apa_itu", "cari", "pdf", "darjah", "mat3"],
    "tp": ["apa_itu", "uasa", "darjah", "cari", "mat3"],
    "ceria": ["apa_itu", "suku", "cari", "darjah", "pet"],
    "pet": ["apa_itu", "ceria", "darjah", "cari", "mat3"],
}
# Once ALL waves are live, relate_pawa.py rewrites every post's Related block to this (<= 5 each,
# the hub links to every other post). Slugs are resolved to REAL permalinks at that point.
REL_FINAL = {
    "apa_itu": ["mat1", "mat2", "mat3", "sains1", "bm2", "jawi", "uasa", "suku", "tatabahasa", "cari", "pdf", "darjah", "en_hub", "tp", "ceria", "pet"],
    "mat3": ["apa_itu", "mat2", "sains1", "pdf", "cari"],
    "sains1": ["apa_itu", "mat1", "mat3", "pdf", "cari"],
    "jawi": ["apa_itu", "suku", "tatabahasa", "darjah", "uasa"],
    "uasa": ["apa_itu", "tp", "darjah", "jawi", "cari"],
    "suku": ["apa_itu", "ceria", "jawi", "tatabahasa", "pdf"],
    "tatabahasa": ["apa_itu", "suku", "jawi", "pdf", "darjah"],
    "cari": ["apa_itu", "pdf", "darjah", "ceria", "mat3"],
    "pdf": ["apa_itu", "cari", "tatabahasa", "mat3", "suku"],
    "darjah": ["apa_itu", "cari", "uasa", "tp", "mat1"],
    "mat1": ["apa_itu", "mat2", "mat3", "darjah", "pdf"],
    "mat2": ["apa_itu", "mat1", "mat3", "darjah", "pdf"],
    "bm2": ["apa_itu", "tatabahasa", "suku", "jawi", "darjah"],
    "en_hub": ["apa_itu", "cari", "pdf", "darjah", "mat3"],
    "tp": ["apa_itu", "uasa", "darjah", "cari", "mat3"],
    "ceria": ["apa_itu", "suku", "cari", "darjah", "pet"],
    "pet": ["apa_itu", "ceria", "darjah", "cari", "mat3"],
}
for k, a in ARTS.items():
    a["date"] = wave_date(a["wave"])
    _y, _m, _d, a["month"], _base = date_parts(a["date"])
    a["month_en"] = f"{MONTHS_EN[int(_m) - 1]} {_y}"
    a["perma"] = _base + a["slug"] + "/"
    a["og"] = OG.format(Y=_y, M=_m, slug=a["slug"])
for k, a in ARTS.items():
    a["related"] = [sib(o) for o in REL.get(k, [x for x in ORDER if x != k]) if o in ARTS and o != k][:5]
    a["html"] = render(a)

ALL_KEYS = list(ARTS)
LIVE_WAVE1_ONLY = True


# ---------------------------------------------------------------------------
# Gates
# ---------------------------------------------------------------------------
RM_RX = r"RM\s?\d{1,3}(?:[ \u00a0]\d{3})+(?:[.,]\d+)?|RM\s?\d+(?:[.,]\d+)?"


DUP_MAX = 3


def check_links(h):
    """Offline link rules. Returns list of problems."""
    bad = []
    for u in re.findall(r'href="([^"]+)"', h):
        u = html.unescape(u)
        if u.startswith("https://pawa.world"):
            path = u[len("https://pawa.world"):] or "/"
            if "?" in u or "utm_" in u:
                bad.append(f"utm/query on pawa link: {u}")
            if any(n in path for n in F.NEVER_LINK):
                bad.append(f"never-link target: {u}")
            if path not in F.PAWA_PAGES:
                bad.append(f"pawa link not on the allowed list (slash form?): {u}")
        elif u.startswith("http://"):
            bad.append(f"http link: {u}")
    return bad


def curl_status(u):
    r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-m", "25", "-L", "-A", "Mozilla/5.0",
                        "-w", "%{http_code}", u], capture_output=True, text=True)
    return r.stdout.strip()


_PAWA_SHINGLES = None
_OFFICIAL = None


def _norm_words(t):
    return re.findall(r"[a-z0-9]+", html.unescape(t).lower())


def _sentences(t):
    """Split on sentence ends, bullets and line breaks, so a shingle never spans two sentences."""
    return [x for x in re.split(r"(?<=[.!?:;])\s+|\n|\|", html.unescape(t)) if x.strip()]


def _shingles(t, n=8):
    out = set()
    for sent in _sentences(t):
        w = _norm_words(sent)
        out |= {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}
    return out


def pawa_shingles(n=8):
    """8-word, within-sentence shingles of every Pawa page body we draw facts from (read-only). A shared
    shingle is a copied sentence fragment: kitamen.my must not mirror pawa.world (cross-domain duplicate)."""
    global _PAWA_SHINGLES
    if _PAWA_SHINGLES is None:
        base = "/Users/hazman/edventure/simple/src/content/"
        txt = json.dumps(json.load(open(base + "latihanPages.json")), ensure_ascii=False)
        txt += json.dumps(json.load(open(base + "pawaFacts.json")), ensure_ascii=False)
        txt = txt.replace('\\n', '\n').replace('","', '.\n').replace('\\"', '"')
        _PAWA_SHINGLES = _shingles(txt, n)
    return _PAWA_SHINGLES


def official_texts():
    """Verbatim official wording is quotable by anyone: KPM / LP / Dewan Rakyat texts and the DSKP and
    KSPK standard wording. Shingles that occur there are not 'copied from pawa.world'."""
    global _OFFICIAL
    if _OFFICIAL is None:
        here = os.path.dirname(os.path.abspath(__file__))
        files = [os.path.join(here, "sources", f) for f in sorted(os.listdir(os.path.join(here, "sources")))
                 if f.endswith(".txt")]
        files += ["/Users/hazman/edventure/simple/docs/DSKP_REFERENCE.md",
                  "/Users/hazman/edventure/simple/docs/KSPK_REFERENCE.md"]
        _OFFICIAL = [re.sub(r"\s*\n\s*", " ", open(f, encoding="utf-8", errors="ignore").read()) if f.endswith(".txt")
                     else open(f, encoding="utf-8", errors="ignore").read() for f in files]
    return _OFFICIAL


_ALLOW = None


def dup_hits(text, n=8):
    """Within-sentence shingles shared with Pawa's own pages, excluding the canonical wording we REUSE on
    purpose and anything that also appears verbatim in the official sources."""
    global _ALLOW
    if _ALLOW is None:
        _ALLOW = set()
        for t in list(F.CANON) + official_texts():
            _ALLOW |= _shingles(t, n)
    return sorted((_shingles(text, n) & pawa_shingles(n)) - _ALLOW)


def gate(k, a, net=False):
    h = a["html"]
    bad, note = [], []
    txt = plain(re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', "", h))

    if not 140 <= len(a["desc"]) <= 160:
        bad.append(f"metadesc {len(a['desc'])} chars (need 140-160)")
    if h.count("<h1>") != 1:
        bad.append("h1 count != 1")
    if "km-enhanced" not in h:
        bad.append("km-enhanced class missing")

    iw = sum(words(f"<p>{p}</p>") for p in a["intro"])
    if not 134 <= iw <= 167:
        bad.append(f"intro {iw} words (need 134-167)")
    if "Pawa" not in plain(" ".join(a["intro"])):
        bad.append("Pawa not named in the intro")

    blk = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', h, re.S)
    ld = json.loads(blk.group(1)) if blk else None
    if not ld:
        bad.append("no JSON-LD")
    else:
        if ld["mainEntityOfPage"] != a["perma"]:
            bad.append("permalink mismatch")
        onpage = [html.unescape(q) for q in re.findall(r"<h3>([^<]*\?)</h3>", h)]
        names = [html.unescape(q["name"]) for q in ld["mainEntity"]]
        if onpage != names:
            bad.append(f"FAQ parity broken: page={onpage} ld={names}")
        if not 3 <= len(names) <= 6:
            bad.append(f"FAQ count {len(names)}")
        for q in ld["mainEntity"]:
            ans = q["acceptedAnswer"]["text"]
            if len(ans.split()) > 60:
                note.append(f"long FAQ answer ({len(ans.split())} words)")
        if ld["author"]["name"] != "KITAMEN":
            bad.append("author is not KITAMEN")

    # H2s phrased as questions (the Pawa brief); first sentence answers them: reviewed by hand.
    h2s = re.findall(r"<h2>([^<]*)</h2>", h)
    qh2 = [x for x in h2s if x.endswith("?")]
    if len(qh2) < 3:
        bad.append(f"only {len(qh2)} question-form H2s")

    lang = a.get("lang", "ms")
    for label, snip in F.forbidden_hits(txt, lang):
        bad.append(f"FORBIDDEN [{label}]: ...{snip}...")
    if F.EMOJI.search(h):
        bad.append("emoji")

    rm = {m.replace("\u00a0", "").replace(" ", "").rstrip(".,") for m in re.findall(RM_RX, txt)}
    allowed = {x.replace(" ", "") for x in (F.RM_ALLOWED | a.get("rm_allowed", set()))}
    if rm - allowed:
        bad.append(f"unrecognised RM figures: {sorted(rm - allowed)}")

    if a.get("operator") and "TACHYS X SDN. BHD." not in txt:
        bad.append("hub must state the operator")

    if lang == "ms":
        strong = bm_lint.scan(txt, bm_lint.STRONG)
        if strong:
            bad.append(f"Indonesian markers: {list(strong)}")
        soft = bm_lint.scan(txt, bm_lint.SOFT)
        if soft:
            note.append(f"soft BM flags: {list(soft)}")

    dups = dup_hits(txt)
    if len(dups) > DUP_MAX:
        bad.append(f"{len(dups)} 8-word shingles copied from pawa.world pages (max {DUP_MAX}), e.g. {dups[:3]}")
    elif dups:
        note.append(f"{len(dups)} shared 8-word shingles with pawa.world (ok): {dups[:2]}")

    bad += check_links(h)
    if len(re.findall(r'href="https://kitamen\.my/', h)) < 3:
        bad.append("<3 internal kitamen.my links")
    if not re.search(r'href="https://pawa\.world/[^"]*"', h):
        bad.append("no pawa.world link")

    if net:
        seen = set()
        for u in re.findall(r'href="(https?://[^"]+)"', h):
            u = html.unescape(u)
            if u in seen or u.startswith("https://kitamen.my/"):
                continue
            seen.add(u)
            st = curl_status(u)
            if st != "200":
                bad.append(f"link {st}: {u}")
        note.append(f"{len(seen)} outbound links checked")
    return bad, note, iw


def check_live_facts():
    """Prices and the free tier are live money. Re-read the live Pawa pages and fail if they moved."""
    import urllib.request

    def get(u):
        return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}),
                                      timeout=30).read().decode("utf-8", "ignore")

    llms = get(F.PAWA + "/llms.txt")
    tent = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", get(F.PAWA + "/tentang/"), flags=re.I)
    tent = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", tent)))
    must = [
        (llms, "RM9.90/month"), (llms, "RM19.90/month"), (llms, "RM149/year"), (llms, "RM12.90"),
        (llms, "3 questions with no signup and no credit card"), (llms, "2 full practice sets"),
        (llms, "4 for Prasekolah"), (llms, "TACHYS X SDN. BHD."),
        (tent, "RM9.90 sebulan"), (tent, "RM19.90 sebulan"), (tent, "RM149 setahun"), (tent, "RM12.90"),
        (tent, "cuba 3 soalan"), (tent, "2 set latihan penuh (4 untuk Prasekolah)"),
        (tent, "lebih 11,000 soalan"), (tent, "TACHYS X SDN. BHD"),
        (tent, "tiada iklan, tiada pembelian dalam permainan, dan tiada perbualan dengan orang asing"),
    ]
    bad = [f"live page no longer says: {m!r}" for src, m in must if m.lower() not in src.lower()]
    seen = {x.replace(" ", "").replace("\u00a0", "").rstrip(".,") for x in re.findall(RM_RX, llms + " " + tent)}
    extra = seen - {x.replace(" ", "") for x in F.RM_ALLOWED} - {"RM10000"}  # RM10 000 = Matematik Tahun 3 wang range
    if extra:
        bad.append(f"live pages show RM figures we do not know: {sorted(extra)}")
    return bad


if __name__ == "__main__":
    net = "--links" in sys.argv
    allbad = 0
    if net or "--live" in sys.argv:
        lf = check_live_facts()
        print("LIVE FACTS " + ("OK  (prices, free tier, safety line, operator match pawa.world)" if not lf else "FAIL"))
        for b in lf:
            print("        -", b)
        allbad += len(lf)
    for k, a in ARTS.items():
        bad, note, iw = gate(k, a, net)
        flag = "OK  " if not bad else "FAIL"
        print(f"{flag} {k:8s} wave{a['wave']} intro={iw}w desc={len(a['desc'])} "
              f"{len(a['html']):6,} chars  {a['slug']}")
        for n in note:
            print(f"        note: {n}")
        for b in bad:
            print(f"        - {b}")
        allbad += len(bad)
    out = {k: {kk: (sorted(vv) if isinstance(vv, set) else vv) for kk, vv in a.items() if kk != "sections"}
           for k, a in ARTS.items()}
    json.dump(out, open("articles_pawa.json", "w"), ensure_ascii=False, indent=1)
    print(f"\n{'ALL GATES PASS' if not allbad else str(allbad) + ' GATE FAILURES'}  | dates "
          f"{sorted({a['date'] for a in ARTS.values()})} | "
          f"wrote articles_pawa.json ({len(ARTS)} articles)")
    sys.exit(1 if allbad else 0)
