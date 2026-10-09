# Proposed changes on pawa.world (copy-ready, NOT applied)

The Pawa repo (`/Users/hazman/edventure/simple`) is read-only for the kitamen.my work, so these are written as patches for whoever
owns that repo. Written 2026-10-09. Every "today" claim below was checked that day (curl, repo grep); line numbers are from that checkout.

## Why this matters more than more kitamen.my posts

When an AI cites a kitamen.my article, the reader lands on kitamen.my and has to click through. For traffic to **pawa.world itself**,
the answers must live on pawa.world, in the HTML that retrieval bots read, with the same facts everywhere. What is already right:
robots.txt lets the retrieval bots in (OAI-SearchBot, ChatGPT-User, PerplexityBot) and blocks training bots; `/tentang/` and `/` carry
FAQPage schema; `/latihan/*` is prerendered; the JS-only pages have a `<noscript>` fallback (~150 words). What is weak is below.

## P1. Remove the banned "selamanya" (client-rendered, so humans and Googlebot see it, retrieval bots mostly do not)

- `src/components/landing/HargaPage.tsx:29`: `per: 'selamanya'` -> `per: 'tiada kad kredit'`
- `src/components/auth/SignUpForm.tsx:346`: `'Percuma selamanya' : 'Free forever plan'` -> `'Percuma untuk mula' : 'Free to start'`
- `src/components/landing/MainLandingPageNew.tsx:1732`: `'/selamanya' : '/forever'`. Check whether this file is still routed (it looks like the old Edventure+ landing page); if so, same fix.
- (`PokokEvolusi.tsx`, `BranchRevealCeremony.tsx`, `SignupGateModal.tsx` use "selamanya" about pets/XP, not about price; leave.)

## P2. Give `/harga/` a real non-JS body (`scripts/prerender-seo.mjs`, the `/harga` entry near line 703)

Replace the `noscript.body` with plain text that names all four plans (a retrieval bot today sees "dari RM9.90" but not the plans):

> Mula percuma: tetas pet dan cuba 3 soalan tanpa daftar dan tanpa kad kredit. Akaun percuma membuka 2 set latihan penuh (4 untuk Prasekolah), sekali sahaja dan tidak diset semula setiap hari. Premium membuka set latihan tanpa had, Kad Pet AI pada setiap peringkat dan kandungan baru setiap minggu: RM9.90 sebulan untuk 1 anak, RM19.90 sebulan untuk sehingga 3 anak, atau RM149 setahun untuk sehingga 3 anak (bayar sekali). Pas 1 Bulan RM12.90 dibayar sekali untuk 30 hari, untuk 1 anak, tanpa auto-renew. Bayaran sekali boleh guna FPX, GrabPay atau kad; langganan bulanan guna kad dan boleh dibatalkan bila-bila masa.

Also emit a small `FAQPage` JSON-LD on `/harga/` with 4 questions (Berapa harga Pawa? Apa yang percuma? Boleh batal bila-bila masa? Bayar guna apa?), answers = the sentences above. Same idea, shorter, for `/mula/` and `/panduan/`.

## P3. `public/llms.txt` (what AI is told about Pawa)

1. After the "Free access" paragraph (line 11) add: `Premium also includes new content every week (owner-confirmed 2026-10-09). The free allowance does not include weekly content.`
2. Curriculum alignment (line 60+): add `Prasekolah activities are mapped to KSPK Semakan 2017. KPM replaced it with Kurikulum Prasekolah 2026 from January 2026.` (and, only if true, `Pawa's mapping has not yet been moved to the new document`; owner decision, see OWNER-REQUESTS #2).
3. Add: `KPM is introducing Kurikulum Persekolahan 2027 (KP2027) in stages: Prasekolah 2026, Tahun 1 and Tingkatan 1 in 2027, fully by 2032 (source: Kurikulum Prasekolah 2026, Kata Pengantar). Tahun 1-3 content here follows the DSKP used in the 2026 session.`
4. UASA note (line 47): append `In 2026 Tahun 4 pupils in KPM schools sit Matriks Pembelajaran (6-8 October) and are exempt from UASA for the subjects it assesses (Lembaga Peperiksaan FAQ, Q9). KPM abolished mid-year and year-end exams for Tahun 1-3 from 2019 (Surat Siaran KPM Bil. 14 Tahun 2018).`
5. Jawi note (line 52): the last sentence says jawi "is not in the range Pawa serves". Replace with: `Pawa has no jawi practice because Pawa covers Bahasa Melayu, Mathematics, English and Science, not Pendidikan Islam. Basic jawi at preschool is listed under Pendidikan Islam in Kurikulum Prasekolah 2026 (PI 1.5).` Also verify or soften the claims "Standard Kandungan 4.4", "perumpamaan in Tahun 5", "only Tahun 6 asks the pupil to WRITE": I could not confirm them from a primary source (the only primary source I found for BM jawi is KPM's 2019 Dewan Rakyat answer: Tahap II, Tahun 4 from 2020).
6. New section at the end: `## Explainers for parents (kitamen.my)` with one line each for the ten posts (URLs in `ledger.md`). An independent site describing the same facts is what lets a model cross-check a small product.

## P4. `src/content/pawaFacts.json` (feeds `/tentang/` and `/`): four more Q&As, each naming its subject

- **Ada kandungan baru dalam Pawa?** Pawa memberi kandungan baru setiap minggu kepada pelanggan Premium. Akaun percuma mendapat 2 set latihan penuh (4 untuk Prasekolah), sekali sahaja, dan tidak termasuk kandungan baru mingguan.
- **Adakah Pawa ada latihan jawi?** Tidak. Pawa meliputi Bahasa Melayu, Matematik, English dan Sains untuk Prasekolah hingga Tahun 3, dan tidak meliputi Pendidikan Islam atau KAFA. Dalam Bahasa Melayu, jawi bermula di Tahun 4.
- **Apa beza Pawa dengan lembaran kerja PDF?** Pawa ialah latihan interaktif dalam browser: soalan ditanda oleh aplikasi, dengan penerangan. Pawa bukan lembaran kerja yang boleh dicetak dan tidak menggantikan latihan menulis dengan pensil.
- **Pawa ikut kurikulum Prasekolah yang mana?** (wording depends on OWNER-REQUESTS #2.) Option A: `Aktiviti Prasekolah Pawa dipetakan ke KSPK Semakan 2017. KPM memperkenalkan Kurikulum Prasekolah 2026 mulai Januari 2026 untuk menggantikannya.` Option B (after remapping): `...dipetakan ke Kurikulum Prasekolah 2026.`

## P5. Two statements on `/latihan/*` that contradict official KPM text (`src/content/latihanPages.json`)

- `uasa` page: "...dan kebanyakan sekolah masih mengadakan ujian dalaman pada hujung tahun yang disediakan sendiri oleh guru." KPM abolished mid-year and year-end exams for Tahap 1 (Tahun 1-3) from 2019 (Surat Siaran Bil. 14 Tahun 2018, listed in the Panduan PBS 2025). Suggested: "Bagi Tahun 1 hingga Tahun 3, KPM telah memansuhkan peperiksaan pertengahan dan akhir tahun mulai 2019; guru menilai anak melalui Pentaksiran Bilik Darjah sepanjang tahun."
- `jawi` page answer: "...jawi tidak berada dalam DSKP Bahasa Melayu bagi tahap itu. Menambah latihan jawi untuk Tahun 1 bermakna melatih anak untuk sesuatu yang bukan standard dia, jadi Pawa tidak melakukannya." Lifted alone it reads as "jawi is not taught in Tahun 1". Suggested: "Tidak. Pawa meliputi Bahasa Melayu, Matematik, English dan Sains, dan tidak meliputi Pendidikan Islam atau KAFA, tempat jawi diajar pada tahap ini. Dalam Bahasa Melayu pula, jawi bermula di Tahun 4."

## P6. New pages on pawa.world itself (this is where "traffic to pawa.world" is actually won)

1. `/latihan/sains-tahun-1/`: no page exists; your Trends data ranks `sains tahun 1` second after Matematik Tahun 3, and the AI answers I probed are all vendor copy. The kitamen.my Sains post (`sains-tahun-1-apa-diajar-dskp`) has the verified DSKP table to adapt (rewrite, do not copy: the duplicate-content gate on my side caps copied sentences).
2. Host the hub ("Apa itu Pawa?"), Matematik Tahun 3 and Sains Tahun 1 explainers on pawa.world as `kind: explainer` pages under `/latihan/` (the prerenderer already supports it). Keep the kitamen.my posts as supporting versions with a "versi lengkap di pawa.world" link. Do not set cross-site canonicals until both exist.
3. Optional: a "Untuk ibu bapa" strip in the footer linking the ten kitamen.my explainers (discovery for crawlers that start at pawa.world).

## P7. Measure it (Pawa's own database is the only honest source; LLM citations cannot be measured directly)

`app_events` signups with `referrer_host IN ('kitamen.my','www.kitamen.my')` and the `landing_path`, weekly, from 2026-10-09; compare
with `utm_source=chatgpt.com` (ChatGPT appends it itself; pawa.world's robots.txt disallows utm links, so never add your own).
GSC: queries for the ten posts' focus keywords on kitamen.my, and impressions on the `/latihan/*` pages above.

## P8. Parent guide readable without JavaScript (found 2026-10-09)

The non-JS HTML of `/panduan/` has none of the Ceria/Darjah walkthrough. Give it a `<noscript>` body (or prerender) with those sentences
(kids' no-fail wording per OWNER-REQUESTS #4/#20). Fix `PanduanPage.tsx` step `darjah-pet` ("Bayi, Kanak, Remaja, Wira" -> the real ladder).
NOT proposed: putting `/pet-guide` in the sitemap. It is unlisted on purpose (owner, 2026-08-16); see OWNER-REQUESTS #19.

## P9. Regenerate the prerendered plan names (OWNER-REQUESTS #18)

`/harga/` JSON-LD says "Pawa Keluarga" and "Pawa Tahunan"; `stripe-config.ts` (renamed 2026-08-16) says Pawa On / Pawa Up / Pawa Up
Tahunan. Build the JSON-LD from `PLANS.<k>.name` so crawlers and parents read the same names.

## P10. A Tahap Penguasaan / KBAT explainer on pawa.world itself

The kitamen.my post `tahap-penguasaan-tp1-tp6-dan-kbat-ibu-bapa` is built only from KPM documents. `docs/TP_KBAT_GUIDE.md` in the Pawa repo
contradicts them (OWNER-REQUESTS #9), so do not adapt it; adapt the kitamen.my post (rewrite, do not copy) as a `kind: explainer`
page under `/latihan/`. "tahap penguasaan tp1 tp6" is a high-intent parent query that no Pawa page answers.
