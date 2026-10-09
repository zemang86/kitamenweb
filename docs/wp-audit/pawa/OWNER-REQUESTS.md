# Pawa articles: requests and findings for the owner

The Pawa repo (`/Users/hazman/edventure/simple`) is read-only for this work, so anything that needs a change
there is written down here instead. Started 2026-10-09. Ordered by how much each item matters. Every item
says how it was checked.

## P0. Can search and AI bots actually read kitamen.my?

1. **kitamen.my answers non-browser clients with a JavaScript challenge page.** Checked 2026-10-09 with `curl`:
   an existing July post, `/robots.txt`, `/sitemap_index.xml` and a made-up URL ALL return HTTP 200 with the
   title "One moment, please..." (a ~12-word page that reloads itself after 5 s), including with Googlebot and
   OAI-SearchBot user-agent strings. The real article is behind it. Through the Cloudflare worker the same post
   returns the real server-rendered HTML (about 1,050 words, FAQPage JSON-LD present), so the content is NOT
   JavaScript-built; the challenge sits in front of the origin (consistent with the Imunify360 bot protection
   already known on this host).
   - What I cannot tell from here: whether the REAL Googlebot, Bingbot and OAI-SearchBot / ChatGPT-User /
     PerplexityBot (verified by IP, not by user-agent) are let through. The brief's whole premise (ChatGPT
     finds and quotes these pages) depends on it.
   - How to check, cheaply: Search Console > URL Inspection > "Test live URL" > View crawled page on any
     kitamen.my post (does Googlebot see the article or the challenge?), the same in Bing Webmaster Tools,
     and ask the host whether OpenAI's published bot IP ranges are allow-listed in Imunify360.
   - Not my job to change; flagged because it is the single biggest risk to everything else in this plan.
   - Consequence for my checks: `verify_pawa.py` reads public HTML through the worker, and checks internal links
     against REST permalinks (a plain 200 from kitamen.my proves nothing).

## P1. Things on pawa.world that are wrong or stale (found while sourcing the articles)

2. **KSPK Semakan 2017 was replaced in January 2026.** The official `Kurikulum Prasekolah 2026` (BPK, Terbitan
   2025, ISBN 978-967-420-784-7) says in its Kata Pengantar: "Mulai Januari 2026, Kurikulum Prasekolah 2026 akan
   diperkenalkan sebagai kurikulum baharu bagi menggantikan Kurikulum Standard Prasekolah Kebangsaan (Semakan
   2017)." The new document has no 4+/5+ age columns. Pawa's public copy (`llms.txt`, `/tentang/`, landing,
   ads) says Prasekolah activities are "dipetakan ke kemahiran KSPK", and `pawa_curriculum_maps` holds 17
   mappings keyed to the 2017 codes. The brief mandates that wording, so the hub post keeps it, but ALSO states
   plainly that the mapping uses KSPK Semakan 2017 and that KPM introduced the 2026 curriculum to replace it.
   **Decide**: update the mapping and copy, or keep the sentence. If you strike it from the hub post, fix the
   copy on pawa.world too, or the two will disagree. Source text: `sources/kpm-kurikulum-prasekolah-2026.txt`.
3. **`/harga/` shows the free plan as "RM0 selamanya".** Found in the live `HargaPage` JS chunk:
   `{id:"free",name:"Percuma",price:"RM0",per:"selamanya"...}`. "Percuma selamanya" is on your own hard-no list
   (free is 2 sets, lifetime, then the wall). The articles avoid it.
4. **"Ceria ... tiada jawapan salah" (live `/tentang/`) is not provable from the code.** Checked read-only:
   `McqCards.tsx` is no-fail in Ceria (a wrong tap shakes and dims the card; only the right tap submits), but
   `transformer.ts toTrueFalse()` has no Prasekolah gate and `TrueFalse.tsx` has no no-fail branch (rose
   `XCircle`). Any Prasekolah row with a Betul/Salah or Yes/No option pair would render a red X. I cannot tell
   whether such rows exist (the prod DB is off limits). `gtm/02-voice-claims.md` raised the same worry on
   2026-09-19. The Ceria post (Wave 3) will say only what the MCQ code verifiably does.
5. **Tahun 1-3 exams.** `/latihan/uasa/` says most schools still hold internal year-end tests for Tahun 1-3.
   KPM's Surat Siaran Bil. 14 Tahun 2018 abolished mid-year and year-end exams for Tahap 1 (Tahun 1-3) from
   2019, and the 2025 PBS guide still lists it (`sources/kpm-panduan-pbs-2025.txt`). The UASA post follows the
   official source. Please reconcile the Pawa page. Also: `llms.txt`'s "Note on UASA" lacks the 2026 Matriks
   exemption (Lembaga Peperiksaan FAQ Q9); the `/latihan/uasa/` body has it.
6. **`/harga/`, `/panduan/` and `/mula/` give non-JS crawlers only a short `<noscript>` fallback.** CORRECTION of my first
   note, which said "0 words": my extractor stripped `<noscript>`. Measured again: `/harga/` ~163 words, `/panduan/` ~144,
   `/mula/` ~152, `/` ~430, all in the raw HTML (your `prerender-seo.mjs` does this on purpose, and robots.txt lets the
   retrieval bots in). The real gap is thinness: the `/harga/` fallback has no plan table, so a retrieval bot sees "dari
   RM9.90" but not the four plans, the free-tier rules or the payment methods. The hub post on kitamen.my carries the
   full table in plain HTML, which covers it for now. The fix belongs on `/harga/` (see PAWA-SITE-PATCHES.md).
7. **`llms.txt` and `/tentang/` do not mention weekly content.** You confirmed "kandungan baru setiap minggu"
   (Premium). One line in `pawaFacts.json` and `public/llms.txt` keeps pawa.world consistent with the articles.
8. **No `/latihan/sains-tahun-1/` page** (your Trends re-run: 31.0, second only to Matematik Tahun 3). The Sains
   post says plainly that the free practice pages cover Matematik, BM, suku kata and huruf. Tell me when a Sains
   page exists and I will deep-link it.
9. **`docs/TP_KBAT_GUIDE.md` contradicts the official KPM documents** (checked against the PBD guide, the KSSR
   DSKPs and the UASA guide). TP1-TP6 are a teacher-assigned attainment level for a pupil, not a per-question
   difficulty tag, and they are not derived from a mark; KBAT is four thinking levels (mengaplikasi, menganalisis,
   menilai, mencipta), not six; preschool uses TP1-TP3 only. Nothing from that doc should surface publicly. The
   TP/KBAT article (Wave 3) will use only the official sources.

10. **Pawa's own pages contradict the new posts in two more places.** `/latihan/jawi/` and `llms.txt` say jawi "is not in
    the range Pawa serves" without saying that the Kurikulum Prasekolah 2026 lists basic jawi under Pendidikan Islam (PI 1.5), so
    jawi IS taught at preschool, just not in Bahasa Melayu. The "Cara pilih aplikasi" post (answering its own checklist for
    Pawa) shows Pawa failing its own "which preschool curriculum?" question until item 2 is decided.
11. **KP2027 changes Tahun 1 from 2027.** The Kurikulum Prasekolah 2026 Kata Pengantar: KP2027 is introduced in stages, Prasekolah
    in 2026, Tahun 1 and Tingkatan 1 in 2027, fully by 2032. Every Tahun 1 DSKP statement (Sains, tatabahasa, BM aspects) is only
    true for the 2026 session, so each affected post now carries one dated "Nota kurikulum" paragraph. Pawa's Tahun 1 content
    and the year-end search peak both point at parents preparing for 2027, so this is worth a roadmap decision.

## P2. Not blocking

12. **IndexNow / Bing submission** for the new kitamen.my URLs (ChatGPT search leans on Bing). Not my job to set
    up. URLs go in `ledger.md` after each wave.
13. **The ~20 Edventure+ posts on kitamen.my (Oct 2025).** Different, older product; some use claims Pawa's rules
    ban ("Revolusi", savings figures). No Pawa post links to them and a gate fails any Pawa post that mentions
    Edventure. What happens to them is your call: leave, unpublish, or point them at Pawa.
14. **"TACHYS X x TEA".** Articles state the operator (TACHYS X SDN. BHD.) as a plain fact and nothing about who
    built it. Tell me how TEA should appear, if at all.
15. **Jawi: "Standard Kandungan 4.4".** I could not read the BM Tahun 4 DSKP, so the post no longer cites that
    number. What it does state is sourced: KPM's own Dewan Rakyat answer (Tahun 4 from 2020), the Kurikulum
    Prasekolah 2026 (jawi basics under Pendidikan Islam, PI 1.5) and "tiada standard jawi" in the BM DSKP Tahun 1-3
    that I could read.
16. **Sign-off wanted on the KPM-facing posts** (jawi, UASA/Matriks). Your voice rules say anything about
    KPM/schools goes to you. They are drafts until you approve them.
17. **The brief's page list omits** `/latihan/uasa/upsr/`, the six `/latihan/matematik-tahun-3/<topic>/` pages,
    `/privacy/` and `/terms/`. All return 200 and are in the sitemap, so the articles link them.
18. **Plan names disagree between what parents see and what crawlers read (found 2026-10-09 by the Wave 3 reviewer; I
    confirmed both halves).** `src/stripe-config.ts` (renamed 2026-08-16) names the plans **Pawa On / Pawa Up / Pawa Up
    Tahunan**, and the rendered `/harga/` follows it. The prerendered `/harga/` JSON-LD still says **Pawa Keluarga** and
    **Pawa Tahunan** (`curl https://pawa.world/harga/` returns both). A retrieval bot and a parent therefore read different
    plan names for the same prices. My posts no longer use any plan name: they say "monthly, 1 child", "monthly, up to 3
    children", "annual, up to 3 children". The already-live hub (#95068) had them in a table and is being corrected too.
    Fix on your side: regenerate the prerendered JSON-LD from `PLANS.<k>.name`.
19. **The pet stage ladder is deliberately unlisted, and `/panduan/` contradicts it.** `PetGuidePage.tsx` says "UNLINKED ON PURPOSE
    (owner, 2026-08-16)" (noindex, out of the sitemap) and the brief says never link `/pet-guide`. I did not know that when I first
    wrote the Pet post from that page, and I first suggested (here and in PAWA-SITE-PATCHES P8) putting it in the sitemap. **Withdrawn:**
    that is your decision, not mine. The Pet post was rewritten to public facts only (Bayi to Wira, "7 peringkat" from `/harga/`,
    the home-page cast, `/panduan/`, `/harga/`), no middle-stage names, no XP numbers. Separately, `PanduanPage.tsx` step
    `darjah-pet` still says "Pet naik pangkat Bayi, Kanak, Remaja, Wira" (four ranks) while the code has seven; that public copy is
    worth fixing either way. If you want the full ladder quotable, say so and I will add the stage table back. The non-JS HTML of
    `/panduan/` also lacks the Ceria walkthrough (JS-only), which is why the Mod Ceria post attributes its details to "panduan Pawa".
20. **"Ceria ... tiada markah, tiada 'salah'" also appears in the `/panduan/` Ceria step** (same unprovable claim as #4).
    The Mod Ceria post says only "menurut panduan Pawa, tiada markah" and "kalau tersilap, boleh cuba lagi terus", both
    attributed to Pawa's own guide.
21. **`/latihan/matematik-tahun-2/` answers "what is new vs Tahun 1" with "Tiga perkara".** The DSKP has more changes (time to
    the minute, standard-unit measuring, a wider fractions range, darab/bahagi by 10, sajak in BM Tahun 2 is a separate
    case). Two public pages giving different counts is a quotable inconsistency; drop the numeral there.
22. **Nuance for #2 and #11:** the Kurikulum Prasekolah 2026 Kata Pengantar says the new preschool curriculum is itself
    "berdasarkan Kerangka KP2027", i.e. the Prasekolah stage of KP2027, not a separate programme. Pawa's public "mapped to
    KSPK" wording is therefore a statement about the superseded 2017 document. My English hub says so plainly; your
    approved copy does not, so that disclosure is your decision.
