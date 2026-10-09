#!/bin/bash
# Regenerate the Pawa featured images. Run from docs/wp-audit/pawa/.
# Filenames must be <slug>-og.png: verify_pawa.py checks the JSON-LD image ends with that.
# Headlines stay short; the text column is ~520px wide beside the art.
set -e
O=banners
mkdir -p "$O"

python3 og_pawa.py $O/apa-itu-pawa-og.png \
  "Panduan ibu bapa" "Apa Itu Pawa?" "Latihan Prasekolah hingga Tahun 3"

python3 og_pawa.py $O/matematik-tahun-3-apa-diajar-kuiz-og.png \
  "Kurikulum KSSR" "Matematik Tahun 3" "Apa yang diajar, tajuk demi tajuk"

python3 og_pawa.py $O/sains-tahun-1-apa-diajar-dskp-og.png \
  "Kurikulum KSSR" "Sains Tahun 1" "Sepuluh bahagian DSKP, untuk ibu bapa"

python3 og_pawa.py $O/jawi-tahun-berapa-dskp-bahasa-melayu-og.png \
  "Bahasa Melayu" "Jawi Tahun Berapa?" "Apa kata DSKP sebenarnya"

python3 og_pawa.py $O/uasa-bukan-pengganti-upsr-og.png \
  "Pentaksiran" "UASA Bukan Pengganti UPSR" "Dan apa itu Matriks Pembelajaran"

# ---- Wave 2
python3 og_pawa.py $O/suku-kata-terbuka-dan-tertutup-og.png \
  "Prasekolah" "Suku Kata Terbuka dan Tertutup" "Beza, contoh dan pola KV dan KVK"

python3 og_pawa.py $O/tatabahasa-bahasa-melayu-tahun-1-og.png \
  "Bahasa Melayu" "Tatabahasa Tahun 1" "Kata nama, kata kerja, adjektif dan hubung"

python3 og_pawa.py $O/cara-pilih-aplikasi-latihan-anak-prasekolah-tahun-3-og.png \
  "Panduan ibu bapa" "Cara Pilih Aplikasi Latihan" "Lapan soalan untuk ditanya"

python3 og_pawa.py $O/lembaran-kerja-pdf-atau-latihan-interaktif-og.png \
  "Perbandingan" "PDF atau Interaktif?" "Bila mana lebih sesuai untuk anak kecil"

python3 og_pawa.py $O/tahun-1-atau-darjah-1-og.png \
  "Istilah sekolah" "Tahun 1 atau Darjah 1?" "Beza istilah dan mana yang KPM guna"

# ---- Wave 3
python3 og_pawa.py $O/matematik-tahun-1-apa-diajar-dskp-og.png \
  "Kurikulum KSSR" "Matematik Tahun 1" "Apa yang diajar, tajuk demi tajuk"

python3 og_pawa.py $O/matematik-tahun-2-apa-diajar-dskp-og.png \
  "Kurikulum KSSR" "Matematik Tahun 2" "Apa yang diajar, tajuk demi tajuk"

python3 og_pawa.py $O/bahasa-melayu-tahun-2-apa-diajar-dskp-og.png \
  "Kurikulum KSSR" "Bahasa Melayu Tahun 2" "Lima aspek DSKP, untuk ibu bapa"

python3 og_pawa.py $O/what-is-pawa-learning-app-malaysia-og.png \
  "Parent guide" "What Is Pawa?" "A learning app for children aged 4 to 9"

# ---- Wave 4
python3 og_pawa.py $O/tahap-penguasaan-tp1-tp6-dan-kbat-ibu-bapa-og.png \
  "Panduan ibu bapa" "TP1 hingga TP6 dan KBAT" "Mengikut dokumen rasmi KPM"

python3 og_pawa.py $O/mod-ceria-pawa-prasekolah-og.png \
  "Panduan ibu bapa" "Mod Ceria Pawa" "Untuk anak Prasekolah, 5 soalan satu set"

python3 og_pawa.py $O/pet-pawa-tujuh-peringkat-kad-pet-ai-og.png \
  "Dunia Pawa" "Pet Pawa" "Tujuh peringkat dari Bayi hingga Wira"

echo "done -> $O"
