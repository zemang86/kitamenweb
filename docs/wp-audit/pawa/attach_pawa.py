#!/usr/bin/env python3
"""Attach each post's banner (featured image + JSON-LD image) using the shared attach_og.py.

    python3 attach_pawa.py --wave 1

Run AFTER create (and after any --update, which wipes the stored JSON-LD image), BEFORE enhance_post.py.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
arts = json.load(open(os.path.join(HERE, "articles_pawa.json")))
ids = json.load(open(os.path.join(HERE, "ids_pawa.json")))
wave = int(sys.argv[sys.argv.index("--wave") + 1]) if "--wave" in sys.argv else None
only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
ALT = {
    "apa_itu": "Pawa: aplikasi latihan untuk anak Prasekolah hingga Tahun 3, ilustrasi kampung tepi laut",
    "mat3": "Matematik Tahun 3: apa yang diajar, ilustrasi kampung tepi laut",
    "sains1": "Sains Tahun 1: apa yang diajar, ilustrasi kampung tepi laut",
    "jawi": "Jawi tahun berapa dalam DSKP Bahasa Melayu, ilustrasi kampung tepi laut",
    "uasa": "UASA bukan pengganti UPSR, ilustrasi kampung tepi laut",
    "suku": "Suku kata terbuka dan tertutup, ilustrasi kampung tepi laut",
    "tatabahasa": "Tatabahasa Bahasa Melayu Tahun 1, ilustrasi kampung tepi laut",
    "cari": "Cara pilih aplikasi latihan untuk anak Prasekolah hingga Tahun 3, ilustrasi kampung tepi laut",
    "pdf": "Lembaran kerja PDF atau latihan interaktif, ilustrasi kampung tepi laut",
    "darjah": "Tahun 1 atau Darjah 1, ilustrasi kampung tepi laut",
    "mat1": "Matematik Tahun 1: apa yang diajar, ilustrasi kampung tepi laut",
    "mat2": "Matematik Tahun 2: apa yang diajar, ilustrasi kampung tepi laut",
    "bm2": "Bahasa Melayu Tahun 2: apa yang diajar, ilustrasi kampung tepi laut",
    "en_hub": "What is Pawa: a learning app for Malaysian children, illustration of a seaside kampung",
    "tp": "Tahap Penguasaan TP1 hingga TP6 dan KBAT untuk ibu bapa, ilustrasi kampung tepi laut",
    "ceria": "Mod Ceria Pawa untuk anak Prasekolah, ilustrasi kampung tepi laut",
    "pet": "Pet Pawa dari Bayi hingga Wira dan Kad Pet AI, ilustrasi kampung tepi laut",
}
for k, a in arts.items():
    if wave is not None and a["wave"] != wave:
        continue
    if only and k not in only:
        continue
    if k not in ids:
        print(f"{k}: no draft yet, skipping")
        continue
    png = os.path.join(HERE, "banners", f"{a['slug']}-og.png")
    r = subprocess.run([sys.executable, os.path.join(HERE, "..", "attach_og.py"), str(ids[k]), png,
                        f"{a['slug']}-og.png", ALT[k]], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode:
        sys.exit(r.returncode)
