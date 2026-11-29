# KITAMEN 2027 redesign: handoff

Updated 2026-11-30, end of session 4. **The landing page is done and approved by the owner**, including the rebuilt controller and the mobile menu, and has been audited twice. One track is open:

- **Track A, inner pages** (done 2026-11-30 in session 4, with Opus 5.5): re-skin `/services`, `/projects`, `/about`, `/contact`, `/wiki` in the system the homepage established. **Started 2026-11-30:** shared pieces partly done; `/projects`, the six case pages, `/services` and the four service pages, `/about`, `/contact` and `/wiki` done: **all inner pages are re-skinned** (`SYSTEM.md` §8 has the state). Owner decisions made 2026-11-30 (see `SYSTEM.md` §10); experiments git-ignored; `next dev` reachable from a phone on the LAN. Next: the owner checks on a real phone, then merge and deploy (owner's call).
- Track B, the controller's 3D model: **done and live on the homepage** (session 4). Details under "Track B" below; nothing there is required reading for the inner pages.

**Read, in this order:**
1. This file's "Start here" (below).
2. `docs/revamp-2027/SYSTEM.md`: the system as built, the rules, the phone rules, the inner-page plan, and how to verify. **This is the main reference.**
3. `tasks/lessons.md`: mistakes not to repeat.
4. `docs/revamp-2027/DIRECTION.md`: the original concept (intent only; SYSTEM.md wins where they differ).
5. `docs/revamp-2026/service-facts.md`: the only source of facts.
6. Only if the owner asks for a 3D model on a page: the `device-3d` project skill (`.claude/skills/device-3d/`).

Everything below "History" is the round-by-round record of how the homepage got here. It is reference, not instructions.

## Start here

- **Branch:** `redesign-2027`, local only, **never push**. About 60 commits ahead of `main`. Production is untouched.
- **Run:** `npm run dev -- -p 3000` (or `scripts/qa/restart-dev.sh`, which also clears the stale-CSS cache). `?lite=1` forces lite, `?lite=0` forces FX. The boot sequence plays once per browser session.
- **Owner reviews on `localhost:3000`**, section by section, and replies with screenshots. Build, verify headless, commit locally, say what to look at.
- **Homepage order:** hero → client ticker → 00 ops log → 01 controller → 02 anatomy → score bugs → 03 selected work → 04 Knowledge Hub → 05 enquiry → footer. Grounds: hero dark · ticker + ops light · controller + anatomy dark · score bugs + work light · Knowledge Hub + enquiry + footer dark.
- **Decisions the owner has made** (do not reopen): control-room concept; Archivo display face; magenta `#ff007f` + **volt lime `#c6ff00`** as the third colour (turquoise rejected as "too common"); one shape (top-left + bottom-right rounded); off-black `#0a0a0b` everywhere; light sections for rhythm; stingers only on chapter breaks, parallax elsewhere; client logos greyscale until hover; footer wordmark as a white outline; TGV Cinemas is a delivered client.
- **Decisions from session 4** (do not reopen): the controller is the v2 hollow-case model, **white by default**, with finish swatches and a Wireframe toggle on the stage; wireframe is a whole-object transition, not a split view; the logo on the controller is a glowing outline; the mobile menu is full screen and uses the desktop menu button; the stinger is the **pixel-block wipe** (the owner prefers it to the smooth bars); the controller section has a "Breakdown" progress meter across the top of its stage.
- **Audit numbers (production build, Lighthouse mobile, audit 2 on 2026-11-30):** accessibility 100, SEO 100, best practices 100, CLS 0, LCP 1.1s. Performance score is noisy on the dev machine (FX 90–97, lite 90–100); re-measure on a deployed preview and a real phone.

### Track A: inner pages

Follow `SYSTEM.md` §8 (state of each page, principles, order, what each page becomes) and §7 (the phone rules). In short:

1. Build the shared pieces first: `PageHeader`, move `<Stingers />` into the site layout, replace `CTASection` with `EnquiryCTA`, retire `HeadingTitle` and `FadeIn`.
2. Then one page at a time: `/projects` → `/projects/[slug]` → `/services` + `/services/[slug]` → `/about` → `/contact` → `/wiki`.
3. Re-skin only. **Do not change copy, facts, metadata or JSON-LD.**
4. Each page: plan in `tasks/todo.md`, build, verify (desktop + phone, FX + lite, no console errors, `tsc`, `eslint`, `next build`), one local commit, tell the owner what to look at. Confirm with the owner before starting each page.
5. Inner pages should be calmer than the homepage: at most one or two stingers per page, and no WebGL unless the owner asks for a device model on that page (then `SYSTEM.md` §8 and the `device-3d` skill apply).
6. The nav, the full-screen mobile menu and the footer are shared and finished: inner pages inherit them. Do not restyle them per page.
7. Two traps the homepage already hit, both in `SYSTEM.md` (§5 `data-next-at`, §7 rules 6–7): the fixed NEXT bar covering the bottom of a one-screen section, and tappable tiles inside a list failing the accessibility check.

### Track B: the controller's 3D model

The owner's words over the session: the first version "looks suck" (it was then re-lit and re-materialled), "we deal with the controller design afterwards", and now "work with you to enhance the controller 3D model". The section around it is finished: mist and steam, volt lighting, drag to orbit, pinned on every screen size, services linked to the deconstruct. **What is open is the object itself.**

How v1 was built (`src/components/controller/controller-scene.ts`, deleted 2026-11-30; kept here as history):
- **Shape:** one 2D outline (`controllerShape()`, bezier curves, about 6 units wide) extruded twice with bevels: a gloss-black top shell and a gunmetal bottom shell. A magenta seam tube runs between them along an offset of the same outline.
- **Parts and phases:** every part is added with `add(obj, phase, offset, lift)`. `PHASES = [0.12, 0.32, 0.52, 0.72, 0.92]` are scroll-progress thresholds. Phase 1 triggers + bumpers (broadcast) · 2 grips (activations) · 3 sticks, d-pad, face buttons (tournament ops) · 4 shells part to show the core (PlayPod setups): a PCB plate, nine random-length traces, a chip with the logo. `lift` is extra z-travel during phase 4 so the controls end above the lifted shell.
- **Materials:** `MeshPhysicalMaterial` with clearcoat for the shells and keys, rubber for grips and stick caps, `MeshBasicMaterial` for the seam and stick rings, emissive magenta for triggers and one face button.
- **Lighting:** a small procedural studio environment (three softbox strips, plus a volt one when `second` is set) through `PMREMGenerator`; a key and a back directional light; a magenta rim point light and a volt one opposite; an additive glow plane behind. ACES tone mapping. No post-processing, no shadows.
- **Options:** `createControllerScene(canvas, { second, zoom })`. The homepage passes `second: "#c6ff00"`; `/lab/colour` also passes `zoom`.
- **Interaction:** hover tilts; drag orbits (yaw free, pitch ±0.9 rad) and eases back 1.6s after release; `setProgress(p)` drives the deconstruct. The loop renders only while something is changing.
- **Framing:** the canvas overscans its column; `resize()` frames from the stage (the canvas's parent) with `camera.setViewOffset`, so changing the canvas size never moves or scales the controller.
- **Around it:** `ControllerStage.tsx` (lazy build when the section is two screens away, scroll → progress, `data-active`, steam triggers), `controller-mist.ts` (the mist/steam shader), `ControllerSection.tsx` (server-rendered list, the content), CSS under "Controller deconstruct" in `globals.css`.

Constraints for any redesign:
- **Our own design. No DualSense, Xbox, Switch or Quest likeness** (`DIRECTION.md` §6). No third-party model files without checking the licence.
- Keep the four part groups and their mapping to the four services, the `PHASES` contract, `setProgress`, the orbit, and the `second` / `zoom` options, or update `ControllerStage.tsx` and `/lab/colour` with them.
- Budget: the 3D island is at most about 320 KB gzipped, built lazily, and must not add main-thread work at page load. It has to run on a mid-range phone (the section is pinned there too).
- Lite mode shows no controller at all, so nothing readers need may live only in the 3D.
- Where volt lives on the object is undecided. Today it is light only (rim, softbox, glow, traces). Magenta is the seam, triggers, stick rings and one button.

#### Track B: controller v2 is LIVE on the homepage (2026-11-30, owner: "consider done")

Owner's brief: ergonomic form; a hollow body "like an actual case in a mould"; holes where the buttons go; finishes (white, silver, black, pink) with a matte body and shiny buttons; a wireframe view; more polygons. Then: grips travel further at full deconstruct; the logo as a glowing outline (touchpad and core chip); triggers and bumpers with the grip's dot texture; the wireframe as a whole-object transition, **not** a split comparison; and the finish selector + wireframe toggle on the landing page. v1 (`controller-scene.ts`) is deleted; "how it is built today" below describes v1 and is history.

- `src/components/controller/v2/sheet.ts`: the shell mesher. A part's plan view is a 2D distance field; marching squares meshes it; each vertex is lifted by an outer and an inner height field and every boundary edge gets a wall. Result: a hollow moulding with real wall thickness and exact cut-outs. Also returns a quad-style wireframe and the edge loops.
- `v2/form.ts`: the controller's form in one place: outline (blended distance shapes), thickness (handles swell at the back), `bend` (handles sweep backwards), and every cut-out. Layout constants are shared by the holes and the parts that sit in them.
- `v2/parts.ts`: lathe-turned sticks and buttons, sculpted triggers and bumpers, screw posts, `quadWire()`, the dot bump texture.
- `v2/controller-scene-v2.ts`: `createControllerV2(canvas, { second, zoom, zoomOpen, finish, detail, freeOrbit })` → `{ ready, setProgress, setFinish, setWire, setOrbit, stats, dispose }`. `PHASES` is exported from here.
  - **Build is stepped:** the parts are built one step per task (`ready` resolves at the end), so the main thread is never held long. Measured: 150 ms total / longest step 38 ms on desktop; 329 ms / 85 ms with 4x CPU throttling at phone detail. `performance.getEntriesByName("controller-build")` reports it.
  - **Wireframe (`setWire(0..1)`, eased):** the solid is drawn, a full-screen quad fades that picture to a 14% ghost, then every part's wireframe is drawn with the depth buffer cleared, so the inside shows through. At 0 it is a single ordinary pass.
  - **Layers:** 0 solids, 1 wireframe lines, 2 blueprint edges, 3 backdrop glow.
  - A press that starts on a `button` / `a` / `input` / `[data-no-orbit]` inside the stage does not start an orbit (the stage captures the pointer, which would swallow the click).
- **Homepage (`ControllerStage.tsx`):** v2 with `zoom: 1.08, zoomOpen: 0.8` (it pulls back as it opens: fully open it spans about twice the closed controller). On the stage: four finish swatches (default white, the owner's choice: more contrast on the dark ground) and a Wireframe toggle, 44px targets, shown once the model is built. "Drag to orbit" moved to the top-right.
- **Lab (`/lab/controller`, local only: `src/app/lab/` is git-ignored since 2026-11-30):** free orbit, scroll to zoom, every control, state in the URL: `?finish=white&p=1&wire=1&yaw=0.6&pitch=0.95&zoom=2`. `/lab/colour` now uses v2 as well.
- Size: 216,400 triangles at desktop detail, 98,812 at phone detail. Frame time on real hardware not measured (headless is software rendering): the lab shows ms/frame live.
- **Open:** real-phone check of frame rate; the core/board is only lightly designed.
- **More devices** (owner wants a sim wheel, mouse, keyboard, monitors for inner pages): use the project skill `.claude/skills/device-3d/` (method, technique reference, per-device starting plans, a contact-sheet script). Its first instruction for a second device is to extract the generic scene runtime out of `controller-scene-v2.ts` before building.

Weak points of v1 (what v2 set out to fix): the silhouette is a flat extrusion (no sculpted grips or shoulder curvature); the sticks, d-pad and buttons are primitives; the core is a plate with random lines rather than a designed board; there is no surface detail (panel lines, texture, screws, ports, LEDs); the bottom shell is the same outline as the top.

### Landing-page audit 2 (2026-11-30, after controller v2 and the mobile menu)

Production build, Lighthouse mobile: accessibility 100, best practices 100, SEO 100, CLS 0, LCP 1.1 s; performance FX 90-97, lite 90-100 (noisy on the dev machine); FX blocking time 70-330 ms; FX page 977 KiB, lite 831 KiB. Three things were found and fixed: the anatomy legend's phone tiles were buttons inside an `<ol>` (now a `role="group"` while they are buttons); the NEXT bar for "03 Selected work" covered the anatomy legend (`data-next-at="0.9"` on that band); the nav logo link's tap height at 360px. Mobile menu: same `.nav-toggle` button as desktop, full-screen `.nav-sheet` (see `Navigation.tsx`). Still open: GA is the largest script (179 KiB), footer text links are 34px tall, nothing profiled on a real phone.

## History

## Where things stand

- **Branch:** `redesign-2027`. LOCAL ONLY, never pushed, so production (home.kitamen.my = `main`) is untouched. It sits well ahead of `main` (`git rev-list --count main..HEAD`); the base is the also-unpushed `homepage-redesign` work.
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
- **Grounds (round 2):** hero dark · ticker + ops log **light** · controller + anatomy dark · score bugs + selected work **light** · Knowledge Hub + enquiry dark.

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

## Landing-page audit DONE (2026-11-29, session 3 cont.): START HERE

Owner asked for a full audit of the homepage plus a mobile pass ("see where some parts can be compacted"). Commits `f14708d` (performance, accessibility, one black) and `bd85e26` (mobile compaction). Also since round 6: the footer wordmark is a white outline, no fill, no magenta (`75f21fb`, `becaa22`).

**Measured on a production build (`next build` + `next start`), Lighthouse mobile emulation:**

| | Before | After |
|---|---|---|
| Accessibility (FX and lite) | 89 | **100** |
| SEO / Best practices | 100 / 100 | 100 / 100 |
| Performance, lite | 96 (one run) | 82–99 over four runs |
| Performance, FX | 66 (one run) | 76–97 over four runs |
| Total blocking time, FX | 2,380 ms | 100–400 ms |
| CLS | 0 | 0 |
| LCP element / observed | H1 / ~0.2 s | H1 / 0.13–0.38 s |
| Page weight, FX / lite | 1,077 / 909 KiB | 935 / 784 KiB |

The performance score swings between runs because the test machine was busy (load average 6) and Lighthouse's *simulated* LCP flips between 1.1 s and 3.8 s while the *observed* LCP stays under 0.4 s. **Re-measure on a deployed preview and a real mid-range Android before quoting a score.**

**What changed:**
- Controller scene + mist are built when the section is about two screens away (`ControllerStage.tsx`), not at load. The hero particle logo starts after `load` + idle (`HeroParticles.tsx`).
- Nav wordmark is the inline vector logo (was a 5443 px PNG fetched at 3840w). Client marks request their painted size.
- `--color-zinc-500` is overridden to `#85858f` in `@theme` (5.4:1 on the ground). Tailwind's default was 4.1:1 and was every lite contrast failure. `--ink-faint` (dark) matches it.
- Score bugs are a valid `<dl>`; parallax layers start at opacity 0; inactive service rows dim to 50%.
- Footer, mobile menu and the sticky WhatsApp bar use `#0a0a0b`, not `#000`. (The OG image is still `#000`; `CTASection.tsx` is unused.)
- Phones: 10.1 screens at 390 wide (was 11.9), 11.9 at 360 (was 14.0). Section padding 64 px; selected-work compact cards are thumbnail rows; anatomy order is heading → diagram → legend with a larger diagram; lite ticker is one swipeable row; no text under 12 px; footer links are 32 px+ targets.

**After the audit (`e23857a`): the controller section is pinned below 1024px too.** FULL mode: sticky for 380svh, heading → controller → one card; the intro and the four services are stacked in the card's spot and swap with `data-active` (CSS in `globals.css`, "Controller deconstruct"; `.deconstruct-copy` is `display: contents` there). The anatomy section carries `data-next-at="0.9"` so its NEXT bar waits for the deconstruct to finish. Lite and desktop unchanged. In FX the phone page is longer again by design (that section is 3.8 screens of pinned scroll).

**Anatomy legend on phones (`64616bf`):** under 640px the legend is a 3×2 grid of tiles with one description line above it; tapping a tile or a diagram pin picks the layer (`AnatomyStage.tsx` sets `data-tabs` / `data-on`; CSS at the end of `globals.css`). The owner asked whether to use tooltips; a fixed line was chosen because touch tooltips cover what was tapped. Full list without JS and from 640px up.

**Still open after the audit (not done, owner to decide):**
- JS: ~580 KiB transferred in FX, of which Google Analytics is 179 KiB and three.js 145 KiB; DIRECTION §7's 120 KiB critical-JS budget has not been checked chunk by chunk.
- Fonts 151 KiB (Archivo variable is 88 KiB).
- Tallest phone sections are still selected work (2.1 screens), ops log (1.4), anatomy (1.4), footer (1.2).
- `/lab/colour`, `/home2`, `CTASection.tsx` are leftovers; nothing has been profiled on a real phone; inner pages are on hold.
- Measurement scripts (Lighthouse summary, mobile pass) were in the session scratchpad and are gone with it; the method is: prod build on a spare port, `npx lighthouse` with `CHROME_PATH` set to Chrome, and a Playwright script measuring section heights, text under 12 px and tap targets under 40 px at 390 and 360 wide.

## Round 6 (2026-11-29, session 3 cont.)

**Section entrances are now two kinds (`08a6f71`)**, on the owner's note that not every section needs a stinger:
- **Stinger** (default, needs `<StingerBand />`): 00 Ops log, 03 Selected work, 05 Start a project.
- **Parallax** (`data-enter="parallax"`, layers tagged `data-depth="1"` / `"2"`): 01 What we do, 02 Anatomy, 04 Knowledge Hub. `Stingers.tsx` sets `--enter` 0 → 1 on the section; the CSS at the end of `globals.css` turns that into travel and fade. Timing constants are at the top of `Stingers.tsx` (`ENTER_FROM`, `ENTER_TO`, `SMOOTH`).

**Owner said this was "the final piece before we do full audit to the landing homepage".** The audit has not been started; wait for the owner's go. Things already known for it:
- Pure `#000` is still used in the footer, the mobile menu sheet, the sticky WhatsApp bar, the unused `CTASection`, and the OG image; the site's black is `#0A0A0B`. The owner asked whether our black is off-black and has not yet said to change these.
- Small `text-zinc-500` labels on the dark ground are 4.1:1 (below AA).
- `/lab/colour` still shows all three colour candidates; volt was chosen.
- `HeadingTitle`, `CTASection`, `home2/*` and Framer `motion` are no longer used by the homepage.
- Performance has only been checked for LCP element, not measured (Lighthouse, INP, JS weight against DIRECTION §7 budgets). Three WebGL contexts can be live on the homepage (hero particles + backdrop, controller + mist).
- All motion was verified headless with software GL; nothing has been profiled on a real phone.

## Round 5 (2026-11-29, session 3 cont.)

**Anatomy section rebuilt (`4062994`)** on the owner's brief: lighter floor with more grid, a faint isometric circuit board behind it with "beams powering up the event board", the third colour, and callouts that are tidy and draggable.

- `components/anatomy/EventAnatomy.tsx` (server): the board, the circuit (`FEEDS`, `SIGNALS`, `CHIPS`, seeded `backgroundTraces()`), the layers, and `CALLOUTS` (anchor in world units, plate position in SVG units).
- `components/anatomy/anatomy-geometry.ts`: projection, plate sizes and `route()`, the right-angle leader router shared by server and client.
- `components/anatomy/AnatomyStage.tsx` (client): Tear down / Construct / Action as before, plus callout dragging (works in lite too) and the power-up at the start of Construct.
- Pulses are CSS (`.anatomy-pulse` in `globals.css`): FULL mode only, faster in Action, off when torn down.
- Colour rule here: magenta = what the audience looks at (LED wall, referee light, brand booth); volt = signal, data, power.
- Under 640px the plates are replaced by numbered pins (the plates would be about 5px tall).

- **Tear down blueprint (`158d166`):** `MARKS` in `EventAnatomy.tsx` are the footprints shown as floor markings while torn down (marching dashes, corner brackets, flat labels via `flat()`, a sweeping scan line). CSS only: `.anatomy-blueprint`, `.anatomy-mark`, `.anatomy-scan` keyed off `data-phase="torn"`. Owner approved the pulses ("pulse is ok").

Things the owner may still want here: more/less visible circuit (stroke colours in the masked group), different default callout spots (`CALLOUTS` x/y), more feeds.

## Round 4 (2026-11-29, session 3 cont.)

**Owner's decision: the third colour is volt lime `#C6FF00`** ("a bit out of norm; turquoise is too common"). Inner pages are still on hold; the owner keeps fine-tuning the landing page.

| Commit | What | Look at |
|---|---|---|
| `827db99` | **Volt tokens + first uses:** `bg-volt` / `text-volt`, and ground-aware `text-volt-ink` (`#556e00` on fog). "Done" statuses, the Delivered dot and the footer status dot are volt (were emerald); a volt stripe in the stinger; the NEXT bar fills magenta → volt. | Ops log, a section handover, the NEXT bar |
| `dafb133` | **Controller section:** mist behind the controller, steam vents while scrolling the deconstruct (a burst as each part group lets go), volt rim light + circuit traces, and the sticks / d-pad / buttons now finish above the lifted top shell. | Scroll slowly through the controller section; drag to orbit at full deconstruct |

**Volt rules (also in `globals.css` next to the token):** magenta = brand, live, every CTA. Volt = data, done/ok, and light (gradients, glows, the controller). Keep it under about 10% of a screen. On fog it is a fill behind black text, or `text-volt-ink` for text. Gradients between the two use `in oklch`.

**Next, in the owner's words:** "we deal with the controller design afterwards", so the controller's own redesign (shape, materials, where volt lives on the object) is the next likely ask. `/lab/colour` still shows all three candidates; it can be deleted or turned into a volt-only style sheet once the owner is done comparing.

**Controller canvas overscan (`7507f07`):** the canvas is wider and taller than its column so an orbited, fully deconstructed controller is not cut at the column edge (owner saw it "clipped by the 4 pillars"). The scene's `resize()` (now in `v2/controller-scene-v2.ts`) frames from the stage (the canvas's parent) and uses `camera.setViewOffset`, so resizing the canvas in `ControllerStage.tsx` never changes the controller's size or position.

**Mist notes:** `components/controller/controller-mist.ts`; strength is the `ma` line in the shader, steam decay is `STEAM_HALF_LIFE_S`, and `ControllerStage.tsx` decides when to vent (`mist.vent`).

## Round 3 (2026-11-29, session 3 cont.)

**Owner's answers to round 2:** corner pair OK as built (top-left + bottom-right) · TGV was delivered, back in the ticker · logo use OK · ticker greyscale until hover, and find more logos. **Inner pages are on hold** ("don't do inner pages yet"); the owner wants to keep fine-tuning the landing page until satisfied.

Built this round (local commits, each checked headless on desktop + mobile, FX + lite; `tsc`, `eslint`, `next build` pass):

| Commit | What | Look at |
|---|---|---|
| `b10a887` | **Desktop nav collapses** once the logo shows: logo · FX · Talk to us · menu button; the button slides the links back out. Top of `/` unchanged. Desktop nav starts at 1120 px (`nav:` breakpoint); below that it's the burger. | Scroll past the hero, click the button, press Escape |
| `01f0946` | **Footer redesign:** status rail, contact + Services / Company / Social, full-width vector wordmark in viewfinder corners (draws on and deconstructs in FX), bottom rail with the KL clock | Bottom of any page |
| `2547597` | **Controller: drag to orbit** (mouse, pen, sideways touch drag); eases back 1.6 s after release | Controller section |
| `9254345` | **Ticker:** 7 more marks (MDEC, UoC, Rhinoshield, ADFIM, Datum Jelatek, Red Bull, TGV) + TGV back. Sources are in `src/lib/clients.ts`. | Under the hero; hover a mark for colour |
| `2a6ab7c` | **Third-colour design sheets** at `/lab/colour`: volt lime, turquoise, cyan blue. Nothing applied to the site. | http://localhost:3000/lab/colour |

**Waiting on the owner:**
1. **Pick the third colour** from `/lab/colour` (my recommendation: turquoise; lime is the bolder alternative). Then: add it as tokens (`--color-third`, an ink variant for fog), use it for data/"done" states and gradients, and redesign the controller with it (the owner said the controller's design comes after the colour).
2. **Ministry of Higher Education is still text.** Its official lockup is the Jata Negara, which can't be used commercially without permission. The file is in the scratchpad if the owner has that permission.
3. **Red Bull's file is Wikipedia's vector**, not an official asset; swap it if Red Bull supplies one.
4. **Nav rule on inner pages:** they always show the logo, so their links are always collapsed behind the button on desktop. Say so if inner pages should show the links at the top instead.

**Notes for whoever edits next:**
- Nav animation is CSS (`.nav-links`, `.nav-toggle` in `globals.css`); state is in `Navigation.tsx` (`expanded` stores the path it was opened on, so navigating closes it without an effect).
- `FooterLogo` triggers from a scroll check, not an IntersectionObserver (an observer created during a busy page load reported its pre-scroll state late and then stayed silent in headless Chrome).
- `createControllerScene(canvas, { second, zoom })`: both optional and unused on the homepage.
- `docs/revamp-2026/service-facts.md` now lists TGV Cinemas on the delivered-clients line (that folder is untracked).

## Round 2 BUILT (2026-11-29, session 3), awaiting owner review

Five local commits on `redesign-2027`, one per item, in the order the owner asked for. Each was checked headless (desktop 1440×900, mobile 390×844, FX and lite) with no console errors. `tsc`, `eslint` and `next build` pass.

| # | Commit | What changed | What to look at on localhost |
|---|---|---|---|
| 5 Shape + tokens | `9a7c950` | One shape: two opposite corners rounded (top-left + bottom-right). Buttons, chips, FX toggle, callout, segmented control, panels, cards and photos across the whole site use it. Type and colour tokens named. | Any button or card. Inner pages too (`/services`, `/contact`, `/wiki`). |
| 3 Light sections | `b734836` | Fog ground on ticker + ops log and on score bugs + selected work. The ops terminal and the match cards stay dark. | Scroll the page top to bottom for the rhythm. |
| 4 Logo ticker | `841474e` | Real marks for PTPTN, Media Prima, unifi, Toyota; the other seven clients as text. Scrolls in FX, wraps in lite. | Under the hero. Hover pauses it. |
| 1 Hero backdrop | `37996e9` | Faint event photos behind the logo: they pixelate in and out (4 photos, about 9 s each) under slow clouds. Lite: one still. | First screen; wait about 10 s for a handover. |
| 2 Stingers | `3721691` | Each section arrives behind a slanted magenta/black sweep and eases in. A NEXT bar fills as you approach, flips to ON AIR on the cut. FX only. | Scroll slowly past the ticker. Scroll back up and down to replay one. |

**How the pieces work (for whoever edits next):**
- **Shape:** `--shape-a` / `--shape-b` in `globals.css` `:root`. Swap the `1` and `0` to round the other pair; nothing else changes. Sizes `shape-sm` (8 px), `shape` (14), `shape-lg` (24). Classes: `.btn` (`.btn-primary`, `.btn-sm`), `.chip` (`.chip-plate` on photos), `.seg`, `.hud-panel`. Status dots stay round. `/home2` is untouched.
- **Type:** `text-h6sm` is now `text-label` (14 px); also `text-label-sm` (12), `text-label-xs` (11), `text-data` (mono 13), `text-data-sm` (12). No `text-[11px]`-style sizes are left outside `/home2`.
- **Grounds:** a section sets `data-ground="light"`; a dark panel inside a light section sets `data-ground="dark"`. Use `text-ink`, `text-ink-soft`, `text-ink-mute`, `text-ink-faint`, `border-line`, `bg-panel`, `text-accent-ink` inside either. Accent text on fog is `#c2005e` (4.95:1). `#d60068` is only 4.2:1 on fog, so it stays for filled buttons.
- **Section kicker:** `<Eyebrow n="01">What we do</Eyebrow>`.
- **Ticker roster:** `src/lib/clients.ts` (the rule is at the top of the file). Logo files are in `public/clients/`.
- **Hero backdrop:** `components/hero/HeroBackdrop.tsx` (mode switch + lite still), `hero-backdrop.ts` (WebGL2 shader, no three.js), `hero-photos.ts` (photo list). Strength is `PHOTO_ALPHA` in `hero-backdrop.ts`. To change photos: edit `scripts/make-hero-bg.mjs`, run it, update `hero-photos.ts`.
- **Stingers:** a section opts in with `data-stinger="NN Label"` plus `<StingerBand />`; `<Stingers />` (mounted in `app/(site)/page.tsx`) runs them. Timings are constants at the top of `components/stinger/Stingers.tsx`; the look is the `.stinger*` block in `globals.css`.

**Owner questions from this session:**
1. **Corner pair.** Built as top-left + bottom-right. Say "flip it" for top-right + bottom-left (a one-line change).
2. **TGV Cinemas is no longer in the ticker.** It is not on the "Delivered clients" line of `service-facts.md` (the gallery has the event photos; the agreement in Drive is a draft). Confirm it was delivered and it goes back, with the fact sheet updated.
3. **Logo permission.** The fact sheet says "logo wall, with permission". Showing the four marks is the owner's call; any that should go back to text is one line in `clients.ts`.
4. **More logos.** MDEC, Ministry of Higher Education, University of Cyberjaya, Rhinoshield, ADFIM, Datum Jelatek and Red Bull are text until real files arrive (SVG preferred). BSN, Western Digital and JUPEM still need the owner's OK to be named at all.
5. **Ticker logos are in full colour**, like the TachysX bar. Greyscale-until-hover is a small change if the colours fight the magenta.

**Known, left for step 5 (QA):** small `text-zinc-500` labels on the dark ground are 4.1:1 (AA needs 4.5:1). The light ground was built to pass; the dark ground was left as it was.

## Owner feedback round 2 (2026-11-29, after reviewing 1–5): the brief the section above was built from

Owner verdict on 1–5: "looks cool". **Mission for the next session: make the UI/UX ready for 2027.** Do these five, then step 4 (inner pages) and step 5 (QA). Owner's words are quoted; the notes under each are suggestions, not decisions.

1. **Hero background.** "Having some faint images, like pixelating in the background with some clouds is nice."
   - Faint real event photos from the gallery (`public/images/works/*`, graded like the match cards) behind the particle logo, dissolving in and out through pixelation (a mosaic/dither shader), with a slow cloud or fog layer (noise).
   - Must stay *faint*: the hierarchy from feedback #1 (logo → H1 → CTAs → HUD) still holds.
   - Lite: one static, faint, dithered photo. Load after LCP; the H1 stays painted.
2. **Scroll transitions between sections.** "Have some scroll effects to next section, treat it as a nice ease in stinger style to next section, have some cool progress bar while it transition."
   - A broadcast *stinger*: a slanted magenta/black wipe as one section hands over to the next, with an eased entry for the incoming section.
   - A progress bar shown during the transition (a broadcast timeline or segment bar).
   - No scroll-jacking. Respect reduced motion and lite. Glitch/flash ≤3 per second (DIRECTION §7).
3. **Light sections.** "We can have light background on some section to make the uiux more dynamic."
   - Use the second ground from DIRECTION §2 (fog `#E6E8EA`) on some sections for rhythm. Candidates: score bugs, selected work, Knowledge Hub.
   - Check contrast. Accent text on light uses `#D60068` (accent-strong), not `#FF007F`.
4. **Client ticker with real logos.** "The client ticker: check the TachysX repo, should have some actual logos."
   - Pattern to copy: `~/TachysX/src/components/ClientTicker.tsx`, `src/lib/clients.ts` and `public/clients/`. Its README explains adding a logo: SVG preferred; `-white` variants for dark grounds; fixed-height marks with `w-auto`.
   - Files there that overlap KITAMEN's clients: `ptptn`, `mediaprima`, `kkmm`, `toyota`, `unifi`, `kbs`. Copy files only; TachysX's client list is not KITAMEN's.
   - **Guardrail:** only show KITAMEN's delivered clients with a document behind them (`service-facts.md` → Global facts → "Delivered clients"). Confirm BSN, Western Digital and JUPEM with the owner first. Logos the repo lacks (MDEC, University of Cyberjaya, Rhinoshield, Red Bull, PlayStation, Celcom XPAX…) stay as text until real files exist.
   - Needs light and dark variants if the ticker sits on a light section.
5. **Standardise UI tokens.** "Let's standardize the uiux token usage, use the 2 corners rounded edge style for buttons, chips etc, where applicable."
   - Today it's mixed: `rounded-full` pills (CTAs, nav, toggle), square chips, and the clip-path cut corners on `.hud-panel`.
   - Make one shape token: two opposite corners rounded, two square. Top-left + bottom-right would echo `.hud-panel`'s cut corners; confirm the pair with the owner if unsure.
   - Apply it to buttons, chips, the toggle, callouts and the segmented controls. Put the radius, borders, label type and accent usage in one place: `@theme` tokens plus a few component classes.
   - Then sweep `rounded-full`, `text-h6sm` variants and ad-hoc `text-[11px]`/`text-[12px]` sizes into named tokens.

## Next

1. Owner reviews the audit results (top section). Then the open items there, or The controller's own redesign is still open ("we deal with the controller design afterwards").
2. **Step 4: inner pages. ON HOLD until the owner says go.** The plan is in `tasks/todo.md` ("Step 4 plan"); check in with the owner before building.
3. **Step 5: QA**, then merge and deploy.

## Gotchas (cost time this session)

- **Turbopack dev serves stale `globals.css`** after edits (hit twice more in session 2; `touch` doesn't help). Fix: stop the server, `rm -rf .next/dev`, restart. Verify by fetching the CSS chunk and grepping for the new rule. For a one-off property on one element, an inline `style` avoids the restart.
- **React owns `<html className>`** and resets it on hydration. Pre-paint flags must be `data-*` attributes (`data-boot`, `data-mode`).
- **anime.js 4.5 removed string eases** (`"steps(5)"`, `"cubicBezier(...)"`). Import `steps()` and `cubicBezier()` instead. For function values, type with `FunctionValue`.
- **React 19 lint** forbids synchronous `setState` in effects. Use `useSyncExternalStore` (see `ExperienceProvider`).
- **`THREE.Clock` is deprecated** in 0.187; use `THREE.Timer`.
- **Headless WebGL screenshots** need `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`. WebGL screenshots take about 1 s, so capture boot frames without the GPU flags. Playwright lives at `/Users/hazman/grim/grim-fc/node_modules/playwright` (nothing is installed in this repo).
- **Screenshots while scrolling:** `html { scroll-behavior: smooth }` means `window.scrollTo` animates, so a headless shot taken right after lands mid-scroll. Inject `html{scroll-behavior:auto!important}` first. To capture a CSS animation mid-flight, pause it with a negative `animation-delay` instead of racing it (a WebGL screenshot takes about 1 s).
- **A dev server may already be running** on 3000 from an earlier session; `npm run dev` then fails with EADDRINUSE while curl still returns 200. Check `lsof -nP -iTCP:3000 -sTCP:LISTEN` before starting one.
- **No Claude-in-Chrome** (owner rule). Don't burst-hit `kitamen.my`: WordPress goes through the worker only (see `tasks/lessons.md`).

## Still open outside the redesign

- **Owner actions:** `docs/revamp-2026/OWNER-ACTIONS.md`. Most urgent is the WordPress security cleanup of the fake `wp-kernel-module` plugin, after unblocking the owner's IP in Imunify360. Then the bot allowlist, Cloudflare redirects, GSC/Bing/IndexNow, Yoast and GBP.
- **Next WP sweep (needs owner "go"):** fix the "Kitamen Malaysia" / "Kitamen Holdings" / "KITAMEN Esports Solutions" schema name variants across ~340 posts.
