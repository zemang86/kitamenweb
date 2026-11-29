# KITAMEN 2027 redesign — handoff for the next session

Written 2026-11-29. Read this first, then `DIRECTION.md` (approved concept) and `tasks/todo.md` (the "2027 redesign" section).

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

## Owner feedback to act on (2026-11-29), in priority order

1. **Hero still looks unfinished and too busy.** Simplify and finish it: fewer competing elements around the particle logo, with a clearer hierarchy between the logo, H1, CTAs and HUD. The particle logo and boot were liked; the boot is now the right speed.
2. **Ops log should feel alive**:
   - Some rows stay fixed (the pinned facts); others change.
   - Status changes with coloured dots: green = done/live, yellow = in progress, red = issue/alert.
   - New log lines arrive over time.
   - A completed job flashes when its status flips to done.
   - Each row is hoverable, opening a callout with spec details (format, title, venue, numbers, report source).
   - Keep every fact real (`docs/revamp-2026/service-facts.md`). Simulated "in progress" states must not invent events. Use a clearly labelled replay of real past events, or KITAMEN's process steps; don't fake live client data.
   - Mobile: trim to the best 5–6 lines.
3. **Anatomy of an event is good.** Add three controls:
   - **Tear down**: layers lift away in reverse.
   - **Construct**: build up, as now.
   - **Action**: the event running, with moving parts: crew dots walking, casters talking, the LED wall cycling, a stream signal pulsing, the crowd reacting.
4. **Selected works needs a redesign.** It's still the old two-column card grid. The plan was "match cards": event · year · format · result, plus a hero photo from the gallery.
5. **Controller model looks weak** (owner: "looks suck"). Redesign or enhance the 3D look later; the scroll mechanics and service mapping are fine.
6. Then **step 4**: inner pages (services, projects as match cards, about, contact, wiki skin). Then **step 5** QA (Lighthouse/LCP/INP, crawl test with JS off and AI-bot UAs, reduced motion, lite mode), then merge and deploy.

## Gotchas (cost time this session)

- **Turbopack dev serves stale `globals.css`** after edits. Fix: stop the server, `rm -rf .next/dev`, restart. Verify by fetching the CSS chunk and grepping for the new rule.
- **React owns `<html className>`** and resets it on hydration. Pre-paint flags must be `data-*` attributes (`data-boot`, `data-mode`).
- **anime.js 4.5 removed string eases** (`"steps(5)"`, `"cubicBezier(...)"`). Import `steps()` and `cubicBezier()` instead. For function values, type with `FunctionValue`.
- **React 19 lint** forbids synchronous `setState` in effects. Use `useSyncExternalStore` (see `ExperienceProvider`).
- **`THREE.Clock` is deprecated** in 0.187; use `THREE.Timer`.
- **Headless WebGL screenshots** need `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`. WebGL screenshots take about 1 s, so capture boot frames without the GPU flags. Playwright lives at `/Users/hazman/grim/grim-fc/node_modules/playwright` (nothing is installed in this repo).
- **No Claude-in-Chrome** (owner rule). Don't burst-hit `kitamen.my`: WordPress goes through the worker only (see `tasks/lessons.md`).

## Still open outside the redesign

- **Owner actions:** `docs/revamp-2026/OWNER-ACTIONS.md`. Most urgent is the WordPress security cleanup of the fake `wp-kernel-module` plugin, after unblocking the owner's IP in Imunify360. Then the bot allowlist, Cloudflare redirects, GSC/Bing/IndexNow, Yoast and GBP.
- **Next WP sweep (needs owner "go"):** fix the "Kitamen Malaysia" / "Kitamen Holdings" / "KITAMEN Esports Solutions" schema name variants across ~340 posts.
