# Pawa articles on kitamen.my (plan + status; started 2026-10-09)

(Own file on purpose: `tasks/todo.md` is shared with another session working on results/recap posts.)

Brief: `docs/pawa.md`. Goal: Google, Bing and ChatGPT find, quote and recommend Pawa (pawa.world).
The Pawa repo `/Users/hazman/edventure/simple` is READ-ONLY. Publish path = WordPress REST via the Cloudflare worker, drafts first,
never published without the owner's explicit OK. Tooling + findings: `docs/wp-audit/pawa/` (start at `OWNER-REQUESTS.md`).

## Owner decisions (2026-10-09)
- Bahasa Malaysia body + short English summary; JSON-LD author "KITAMEN"; category 551.
- NO affiliation/disclosure line. The operator ("dikendalikan oleh TACHYS X SDN. BHD.") is stated as a plain fact only. No
  "independent review" / "we tested" framing. "TACHYS X x TEA" builder credit is NOT used (TEA undefined).
- "Kandungan baru setiap minggu" is true, as a Premium perk, no counts. Deepavali: out.

## The slate (14 posts, 3 waves)
[P] = PUBLISHED 2026-10-09 (owner said "publish je la"), verified on stored state + public HTML via the worker.

Wave 1 (published 2026-10-09)
- [P] 1. Apa Itu Pawa? (hub) #95068
- [P] 2. Matematik Tahun 3 #95069
- [P] 3. Sains Tahun 1 #95070
- [P] 4. Jawi tahun berapa? #95071   (touches KPM: owner sign-off wanted)
- [P] 5. UASA bukan pengganti UPSR + Matriks #95072   (touches KPM: owner sign-off wanted)
Wave 2 (published 2026-10-09, same day as wave 1 at the owner's go)
- [P] 6. Suku kata terbuka dan tertutup #95073
- [P] 7. Tatabahasa BM Tahun 1 #95074
- [P] 8. Cara pilih aplikasi latihan (10 soalan) #95075
- [P] 9. Lembaran kerja PDF atau latihan interaktif #95076
- [P] 10. Tahun 1 atau Darjah 1 #95077
Wave 3 + 4 (owner: "lets add more, i want all AI to quote or cite pawa and give more traffic to pawa.world").
PUBLISHED 2026-10-09 (owner: "publish je la"), `publish_pawa.py --wave 3/4 --yes`, relate + ledger + `verify_pawa.py --net` ALL GATES PASS:
- [P] 11. Matematik Tahun 1: apa diajar (8 tajuk DSKP) #95280   (slug matematik-tahun-1-apa-diajar-dskp)
- [P] 12. Matematik Tahun 2 #95281   (matematik-tahun-2-apa-diajar-dskp)
- [P] 13. Bahasa Melayu Tahun 2 #95282   (bahasa-melayu-tahun-2-apa-diajar-dskp)
- [P] 14. English hub "What is Pawa?" #95283   (what-is-pawa-learning-app-malaysia; lang=en, BM summary)
- [P] 15. TP1-TP6 + KBAT for parents #95296   (tahap-penguasaan-tp1-tp6-dan-kbat-ibu-bapa; official KPM docs ONLY)
- [P] 16. Mod Ceria (Prasekolah) #95307   (mod-ceria-pawa-prasekolah)
- [P] 17. Pet Pawa: growth Bayi to Wira, rumah pet, cast, Kad Pet AI #95308   (pet-pawa-tujuh-peringkat-kad-pet-ai; merges the old Dunia Pawa + Kad Pet AI briefs; public facts only, see /pet-guide note)
Reviewer round on Wave 3 found 2 blockers + ~12 should-fix (all applied; I verified the DSKP/plan-name claims myself):
bm2 intro said "lebih banyak golongan kata dan jenis ayat" (false: Y2 drops ayat seruan); en_hub said "no in-app purchases"
(approved wording is "in-game": Pawa has an in-app Stripe paywall); plan names differ between rendered /harga/ (Pawa On/Up)
and its stale JSON-LD (Keluarga/Tahunan) so NO post names a plan any more (live hub #95068 was patched too).
Wave 4 reviewer (tp, ceria, pet) found 1 blocker + ~15 should-fix, all applied after I checked them against source:
Ceria claimed the Jom Main activities were "open from day one" (the default is GATED by the free allowance, only QuickPlay tiles are
free); TP post mis-scoped KBAT 50% (it is for Tahun 4-6 / Tingkatan 1-3 only), said "guru kelas", framed UASA as separate from PBD and
omitted Matriks Pembelajaran 2026; the Pet post used `/pet-guide`, which the owner keeps UNLINKED/noindex ON PURPOSE (brief: never link),
so it was rewritten to public facts only (Bayi to Wira, "7 peringkat" from /harga/, cast, Panduan), no middle-stage names, no XP numbers.

## Next steps
- [x] Reviewer rounds 1-3 applied (round 3 fixes verified by me against sources, not re-reviewed)
- [x] Wave 1 + 2 published, `relate_pawa.py --apply` run (hub links all 9; others 5 each), `ledger.md` written, `verify_pawa.py --net` ALL GATES PASS
- [ ] Owner works through OWNER-REQUESTS P0/P1 (bot challenge on kitamen.my, /harga/ "RM0 selamanya", KSPK note, KP2027): the posts went live BEFORE these were resolved, at the owner's instruction
- [ ] IndexNow / Bing submission of the 10 URLs in `docs/wp-audit/pawa/ledger.md` (no key known, owner to confirm)
- [ ] ~1-2 weeks: read GSC/Pawa signups (`referrer_host`) against `ledger.md`
- [x] Waves 3+4 published, related links re-applied (hub links all 16), ledger.md has all 17 URLs

## Gates (script-enforced; see `facts_pawa.py` + `build_pawa.py`)
Intro 134-167 words; hard-no list; prices/free tier re-read from live pawa.world each build; FAQ parity; RM figures whitelisted; pawa.world
links trailing-slash and whitelisted; <=3 copied 8-word sentences from Pawa's own pages (official-source quotes and approved wording exempt);
Indonesian-vocabulary lint. Plus fresh-eyes reviewer rounds (found 1 blocker + ~15 should-fix across 2 rounds that the gates missed).

## Commit hygiene
Stage only this session's files (`docs/wp-audit/pawa/`, this file, `docs/pawa.md` is the owner's). Docs/tasks-only commits get the host skip token;
never under `src/`, `netlify/`, `public/`.

## Review
(fill at the end: published URLs, dates, gate results, what was skipped)
