# KITAMEN 2027 redesign — handoff for the next session

Written 2026-11-29, updated end of session 2 (same day). Read this first, then `DIRECTION.md` (approved concept) and `tasks/todo.md` (the "2027 redesign" section).

## Where things stand

- **Branch:** `redesign-2027`. LOCAL ONLY, never pushed, so production (home.kitamen.my = `main`) is untouched. It sits 7 commits ahead of `main`; the base is the also-unpushed `homepage-redesign` work.
- **Run:**
  - `npm run dev -- -p 3000`, then open http://localhost:3000
  - `?lite=1` forces lite mode, `?lite=0` forces FX
  - The boot sequence plays once per browser session; use a new private window to replay it.
- **Built so far (all verified headless: desktop, mobile, lite, no console errors; content present in raw HTML):**
  1. Vector logo from the official `Kitamen Logo_2019.ai`:
     - `public/brand/*.svg`
     - `src/components/brand/logo-paths.ts` (12 parts)
     - lab page at `/lab/logo`, using `InteractiveLogo.tsx`
  2. Step 1:
     - Archivo (`wdth` 125) display face
     - lite/full mode system: `src/lib/experience.ts`, `components/experience/*`, plus the FX/LITE toggle
     - control-room hero: `components/hero/*`, a three.js particle logo
     - boot sequence (~2.4 s): `components/boot/BootOverlay.tsx`, plus a head script in `app/layout.tsx`
  3. Step 2: "One controller, four services". `components/controller/*` is a procedural three.js gamepad that deconstructs on scroll.
  4. Step 3:
     - ops log: `components/ops/*`
     - anatomy of an event: `components/anatomy/*`, an isometric SVG
     - broadcast-style proof: `components/proof/BroadcastProof.tsx` (ticker and score bugs)
- **Homepage order now:** hero → client ticker → ops log → controller → anatomy → score bugs → selected work → Knowledge Hub → enquiry CTA.

## Owner feedback backlog: items 1–5 BUILT (2026-11-29, second session), awaiting owner review

All local commits on `redesign-2027`. Each was verified headless (desktop 1440×900, 1280×720, mobile 390×844 and 375×667, FX and lite), with no console errors. `tsc`, `eslint` and `next build` pass.

| # | Commit | What changed | What to look at on localhost |
|---|---|---|---|
| 1 Hero | `11e9e98` | Viewfinder frame; H1 left, proof and 2 CTAs right; HUD quiet on the rails; stat panel and duplicate eyebrow removed (score bugs carry the stats); nav hides its wordmark at the top of `/`; particle logo matches the lite poster's size | First screen, then scroll: the nav logo appears as the particles scatter |
| 2 Ops log | `ecbe4aa` | Pinned facts (220+, 4 PTPTN editions, 13 GOS roles) + a labelled **replay** of real report lines: arrive yellow/red, settle green with a flash, oldest scrolls off. Hover/focus/tap a row for its spec callout. Pause button; pauses on hover. Mobile: 6 lines. | Let it run ~30 s; hover rows |
| 3 Anatomy | `eebc6ee` | Tear down / Construct / Action controls (FX only). Action = crew walking, casters' level meters, LED wall cycling 3 frames, stream rings, crowd wave | Press all three; Action toggles off |
| 4 Selected work | `bfd87f1` | Featured match card + 3 compact: event · client · year · service · Format · Result, gallery hero photo graded B&W + magenta, colour on hover | Hover a card |
| 5 Controller | `f5a15e9` | Look only: dark studio env, gloss-black/gunmetal shells, magenta seam light, magenta triggers and stick rings, backdrop glow | Scroll through all four phases |

**Facts rules applied** (all from `docs/revamp-2026/service-facts.md`):
- Data and sourcing notes live in `src/components/ops/ops-data.ts` and `src/lib/match-cards.ts`.
- The single red line is a Game Official Standards *protocol* step, labelled "not a specific incident".
- TGR is dated **2025**: the photos, file dates and project folder all say so. `service-facts.md` still says 2026 and needs fixing.

**Owner questions:**
- The callouts and match cards now name clients next to report numbers (reach, views, prize pools). `service-facts.md` marks these PERM. OK to keep?
- The PTPTN 2026 e-cert report is marked Sulit. Only the aggregate 352/360 is used.

**Dev server note:** this session restarted the dev server (stale `globals.css` again, see Gotchas). It runs from the Claude session. If it's gone, use `npm run dev -- -p 3000`.

## Next

1. Owner review of 1–5, then iterate.
2. **Step 4: inner pages.** The plan is in `tasks/todo.md` ("Step 4 plan"); check in with the owner before building.
3. **Step 5: QA**, then merge and deploy.

## Gotchas (cost time this session)

- **Turbopack dev serves stale `globals.css`** after edits (hit twice more in session 2; `touch` doesn't help). Fix: stop the server, `rm -rf .next/dev`, restart. Verify by fetching the CSS chunk and grepping for the new rule. For a one-off property on one element, an inline `style` avoids the restart.
- **React owns `<html className>`** and resets it on hydration. Pre-paint flags must be `data-*` attributes (`data-boot`, `data-mode`).
- **anime.js 4.5 removed string eases** (`"steps(5)"`, `"cubicBezier(...)"`). Import `steps()` and `cubicBezier()` instead. For function values, type with `FunctionValue`.
- **React 19 lint** forbids synchronous `setState` in effects. Use `useSyncExternalStore` (see `ExperienceProvider`).
- **`THREE.Clock` is deprecated** in 0.187; use `THREE.Timer`.
- **Headless WebGL screenshots** need `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`. WebGL screenshots take about 1 s, so capture boot frames without the GPU flags. Playwright lives at `/Users/hazman/grim/grim-fc/node_modules/playwright` (nothing is installed in this repo).
- **No Claude-in-Chrome** (owner rule). Don't burst-hit `kitamen.my`: WordPress goes through the worker only (see `tasks/lessons.md`).

## Still open outside the redesign

- **Owner actions:** `docs/revamp-2026/OWNER-ACTIONS.md`. Most urgent is the WordPress security cleanup of the fake `wp-kernel-module` plugin, after unblocking the owner's IP in Imunify360. Then the bot allowlist, Cloudflare redirects, GSC/Bing/IndexNow, Yoast and GBP.
- **Next WP sweep (needs owner "go"):** fix the "Kitamen Malaysia" / "Kitamen Holdings" / "KITAMEN Esports Solutions" schema name variants across ~340 posts.
