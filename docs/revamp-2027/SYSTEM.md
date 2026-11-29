# KITAMEN 2027: the system as built, and how to extend it

Written 2026-11-29 at the end of the landing-page work; updated 2026-11-30 (controller v2, mobile menu, audit 2). This is the reference for anyone (human or model) taking the 2027 redesign onto the inner pages. Read `HANDOFF.md` first for the current state and the next task; read this for **how things are built and the rules to follow**. `DIRECTION.md` is the original concept and is still right about intent, but where it and this file disagree, this file describes what exists.

---

## 1. The idea, in practice

KITAMEN is "the control room behind Malaysian esports". The site behaves like a broadcast desk: HUD labels, timecode, status dots, a NEXT / ON AIR bar, stingers between chapters. One move repeats at every scale: **deconstruct, then reassemble** (the logo, the controller, the event).

Three things the owner has been consistent about. Follow them without being asked:

1. **Real content, real facts.** Every number and client name comes from `docs/revamp-2026/service-facts.md`. If a fact is not there, it does not go on the page. No testimonials exist. No invented dimensions, counts or quotes.
2. **One site, two modes.** The server HTML is the complete site ("lite"). Motion and 3D are an added layer ("FX") for capable devices. Nothing a reader or a crawler needs may depend on FX.
3. **The owner reviews on `localhost:3000` and iterates by screenshot.** Build, verify, commit locally, describe what to look at. Never push.

---

## 2. Hard rules

| Rule | Detail |
|---|---|
| Branch | `redesign-2027`, **local only, never pushed**. Production (`main` → home.kitamen.my) is untouched. |
| Commits | One per item, only files you touched (`git add <paths>`, never `git add -A`: other sessions leave work in this tree). `tasks/todo.md` is left uncommitted by convention. End messages with the attribution line. |
| Facts | Only from `docs/revamp-2026/service-facts.md`. Sourcing notes live next to the data (`src/lib/clients.ts`, `src/lib/match-cards.ts`, `src/components/ops/ops-data.ts`). |
| Next.js | This is Next 16 with breaking changes. Read the relevant page in `node_modules/next/dist/docs/` before writing framework code (`AGENTS.md`). |
| Verify | Headless screenshots, desktop 1440×900 and mobile 390×844, FX and lite, no console errors; `npx tsc --noEmit`, `npx eslint src`, `npx next build`. See §9. |
| No browser automation via Chrome | Owner rule. Use the Playwright scripts in `scripts/qa/`. |
| WordPress | Never burst-hit `kitamen.my` (see `tasks/lessons.md`). Not needed for this work. |
| Plan first | Short plan in `tasks/todo.md` before a multi-step item; tick items off; note what changed from the plan. |

---

## 3. Visual system (all in `src/app/globals.css`)

### Colour

| Token | Value | Use |
|---|---|---|
| Ground (dark) | `#0a0a0b` | The site's black. **Never `#000`.** |
| Ground (light, "fog") | `#e6e8ea` | Light sections, for rhythm. |
| `accent` (magenta) | `#ff007f` | Brand, live state, things the audience looks at. |
| `accent-strong` | `#d60068` | Filled buttons (white text on it is 5.2:1). |
| `volt` (lime) | `#c6ff00` | Third colour, chosen by the owner. Data, signal, "done/ok", light and gradients. **Keep it under about 10% of a screen.** Never a second button colour. |
| `zinc-500` | overridden to `#85858f` | The quiet-label grey. Tailwind's default fails AA on our ground. |

**Ground-aware tokens.** A section sets `data-ground="light"` or `"dark"`; inside it use `text-ink`, `text-ink-soft`, `text-ink-mute`, `text-ink-faint`, `border-line`, `border-line-strong`, `bg-panel`, `text-accent-ink`, `text-volt-ink`. They resolve per ground. A dark card inside a light section sets `data-ground="dark"` on itself. On fog, accent text is `#c2005e` and volt text is `#556e00`; volt itself is only a fill behind black text there.

Gradients between magenta and volt use `in oklch` (`linear-gradient(90deg in oklch, var(--color-accent), var(--color-volt))`).

### Shape

One shape: **top-left and bottom-right rounded, the other two square.** Utilities `shape-sm` (8px), `shape` (14px), `shape-lg` (24px). Never `rounded-*` on containers. Status dots stay round (`rounded-full` on a 6px dot is fine). The pair is two CSS variables in `:root` (`--shape-a`, `--shape-b`).

### Type

| Class | What |
|---|---|
| `.display` + `text-[clamp(...)]` | Archivo, expanded (125%), 800, uppercase. All headings. Section H2s use `text-[clamp(26px,2.7vw,42px)] leading-[1.02]`. |
| `text-label` / `-sm` / `-xs` | JetBrains Mono, uppercase, tracked: 14 / 12 / 11px (11 becomes 12 on phones). HUD text, kickers, chips. |
| `text-data` / `-sm` | Mono, sentence case, 13 / 12px. Log rows, spec sheets. |
| `text-body` / `-lg` / `-sm` | Poppins. Running text. |
| `text-h1`…`text-h6`, `text-brand` | **Legacy Framer styles.** Still used by inner pages. Replace with `.display` + clamp as each page moves over. |

No ad-hoc `text-[11px]`-style sizes. No text under 12px on phones.

### Components (CSS classes)

- **Buttons:** `.btn` (ghost, follows the ground), `.btn-primary` (magenta fill), `.btn-sm`. `<Button label href />` wraps `.btn` with an arrow.
- **Chips:** `.chip`; `.chip-plate` on photos.
- **Segmented control:** `.seg` with `<button aria-pressed>` children.
- **Panels:** `.hud-panel` (shape-lg + overflow hidden).
- **Section kicker:** `<Eyebrow n="01">What we do</Eyebrow>`.

### Section anatomy (copy this)

```tsx
<section aria-labelledby="x" data-ground="light" data-stinger="03 Selected work" className="px-6 py-16 md:px-10 md:py-32">
  <StingerBand />                                   {/* only for stinger sections */}
  <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-12 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]">
    <div data-depth="1">                            {/* data-depth only for parallax sections */}
      <Eyebrow n="03">Selected work</Eyebrow>
      <h2 id="x" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-ink">…</h2>
      <p className="text-body mt-4 max-w-[440px] text-ink-soft">…</p>
    </div>
    <div data-depth="2">…the visual or the list…</div>
  </div>
</section>
```

Padding is `py-16` on phones and `md:py-32` up. Max width 1600. Text column 4fr, visual 8fr.

---

## 4. Lite and FX

- `src/lib/experience.ts` resolves the mode: `?lite=1|0` → saved choice → capability (no reduced motion, no Save-Data, not 2g/3g, `deviceMemory ≥ 4`, WebGL2).
- `ExperienceProvider` exposes `useExperience()` → `{ mode, ready, setMode }` and mirrors the mode on `<html data-mode>`.
- **Server render is always lite.** A client island returns `null` (or its static fallback) unless `mode === "full"`.
- CSS for FX-only behaviour is scoped `html[data-mode="full"] …`, so with no JS nothing is hidden or moving.
- Heavy code is a dynamic `import()` inside the island's effect, never a top-level import.
- **Start late.** Anything at the top of the page waits for `load` + idle (`HeroParticles`, `HeroBackdrop`). Anything lower is built when its section is about two screens away (`ControllerStage`). This is what took FX blocking time from 2.4s to under 0.4s; do not regress it.
- Pre-paint flags are `data-*` attributes on `<html>` (React owns `className` there).

---

## 5. Motion

- **Engine:** `animejs` 4.5 for timelines and SVG; plain CSS for anything that can be CSS (ticker, pulses, stingers, nav). `three` 0.187 for the particle logo and controller. Raw WebGL2 for single-quad shaders (`hero-backdrop.ts`, `controller-mist.ts`). `motion` (Framer) is legacy: only `/home2` and `FadeIn` use it; remove `FadeIn` from each page as it moves over.
- **Easing:** arrivals `cubic-bezier(.16,1,.3,1)` 0.5–0.9s; wipes `cubic-bezier(.76,0,.24,1)`. The logo's 15° slant is the angle for anything slanted.
- **Section entrances** (`components/stinger/`): a section opts in with `data-stinger="NN Label"`.
  - *Stinger* (default; add `<StingerBand />`): a wipe crosses the section and the content eases in behind it. For chapter breaks only. On the homepage: 00 Ops log, 03 Selected work, 05 Start a project. The wipe's look is **pixel** by default (the owner tried it on 2026-11-30 and prefers it to the bars; use it on inner pages too): square blocks with a ragged front, magenta then volt then black, drawn on a canvas for one second. `<StingerBand look="bars" />` gives the original three smooth slanted bars.
  - *Parallax* (`data-enter="parallax"`, children tagged `data-depth="1"` / `"2"`): nothing hidden; layers travel and fade, scrubbed by scroll. For everything else.
  - `<Stingers />` must be mounted once on the page (it is in `app/(site)/page.tsx`; move it to `app/(site)/layout.tsx` when inner pages use it).
  - `data-next-at="0.9"` on a section delays its NEXT bar until that section is nearly on screen. The bar is fixed over the bottom 80px of the viewport and by default appears while the section before is still being read. Set it on any section that follows (a) a pinned section, or (b) a section about one screen tall whose bottom edge holds something to read or tap (the anatomy's legend was covered until "03 Selected work" got it). Check this on every inner page that uses stingers.
- **No scroll-jacking.** Pinning with `position: sticky` is fine; intercepting the wheel is not.
- **Accessibility:** reduced motion resolves to lite. Any loop longer than 5s must stop in lite and have a control (the FX toggle counts). No more than 3 flashes a second.
- **In-view triggers:** use a rAF-throttled scroll check, not `IntersectionObserver`, for "play once when it scrolls in" (see `FooterLogo`, `AnatomyStage`). An observer created during a busy load reported its pre-scroll state late and then stayed silent in headless Chrome.

---

## 6. What is on the homepage (reuse these, do not reinvent)

| Section | Files | Pattern worth reusing |
|---|---|---|
| Hero | `components/hero/*` | Viewfinder corners; top/bottom rails; H1 always painted; poster → particles crossfade; faint photo backdrop. |
| Client ticker | `components/proof/BroadcastProof.tsx`, `lib/clients.ts` | Logo bar with a rule for who may appear; greyscale until hover; lite = swipeable row. |
| Ops log | `components/ops/*` | A dark terminal panel on a light section; rows with status dots; hover/tap spec callout; "replay" clearly labelled as past events. |
| Controller | `components/controller/*`, model in `controller/v2/` | Pinned stage scrubbed by scroll; list ↔ visual linked by `data-active`; on phones the list is stacked into one card. The model is a procedural hollow case (v2). Two controls sit on the stage: four finish swatches (white is the default) and a Wireframe toggle. Across the top of the stage runs the **Breakdown** meter (scroll progress through the deconstruct, one segment per part group, volt when fully apart); it replaced the phone-only pips. Review page: `/lab/controller` (local only: `src/app/lab/` is git-ignored). How it is built, and how to build another device: the `device-3d` project skill. |
| Anatomy | `components/anatomy/*` | Server-rendered isometric SVG; draggable callouts; phase control (`.seg`); phones get a tile grid + one description line. |
| Score bugs | `BroadcastProof.tsx` (`ScoreBugs`) | Stat tiles as a valid `<dl>`. |
| Selected work | `components/proof/MatchCards.tsx`, `lib/match-cards.ts` | "Match cards": event · client · year · service · format · result over a graded photo (B&W + magenta wash, colour on hover). Phones: thumbnail rows. |
| Knowledge Hub | `app/(site)/page.tsx` | Eyebrow + heading + link list. |
| Enquiry | `components/EnquiryCTA.tsx` | WhatsApp primary, email secondary, GA events. |
| Nav | `components/Navigation.tsx` | Desktop (≥1120px, the `nav:` breakpoint) collapses to logo · FX · Talk to us · menu button whenever the logo shows, which on inner pages is always. Below 1120px: the same menu button (`.nav-toggle`) opens a full-screen sheet (`.nav-sheet`) of numbered display links, with the current section in magenta. It is shared by every page: inner pages get it for free, do not build page-level menus. |
| Footer | `components/Footer.tsx`, `FooterLogo.tsx` | Status rail, directory, white outline wordmark, bottom rail. |

---

## 7. Phones: the rules the owner enforced

These came from direct corrections. Treat them as requirements for every inner page.

1. **A visual and the text that explains it must be on screen together.** Do not just stack the desktop columns. If a desktop section pins, the phone version pins too, or is redesigned so both fit one screen (the controller's stacked card; the anatomy's tile grid).
2. **Compact.** `py-16` section padding; lists become thumbnail rows or grids; long legends become tiles with one description line. Measure section heights in screens (`scripts/qa/mobile-audit.mjs`) and question anything over about 1.5.
3. **No floating tooltips on touch.** Use a fixed line or panel that never covers what was tapped.
4. **Targets and type.** Links and buttons 32px or taller (40px for primary actions); no text under 12px; no horizontal overflow at 360px.
5. **Test interactions at their extremes** (orbit all the way round, drag a callout to the edge, scroll fast, jump to the end of the page).
6. **Nothing fixed may sit on top of what the visitor is reading or tapping.** The NEXT bar did (see `data-next-at` in §5). After building a page, stop at each section's natural resting position on a phone and check the bottom 80px.
7. **Controls laid over a visual are real buttons with 44px targets** (the controller's swatches and toggle), and the menu button is 44px. Lighthouse's list check also fails if tappable tiles are `role="button"` inside an `<ol>`/`<ul>`: make the list a `role="group"` while its items are buttons (see `AnatomyStage.tsx`).

---

## 8. Inner pages: how to approach them (step 4)

**Progress (2026-11-30):** step 0 partly done (Stingers in the layout, `PageHeader`, `EnquiryCTA` chapter label); **all inner pages done** (`/projects`, the six case pages, `/services` + four service pages, `/about`, `/contact`, `/wiki` + six type pages + 132 entries). `HeadingTitle`, `CTASection`, `ImageStrip` and `ProjectCard` are deleted; `FadeIn` is left only in the `/home2` experiment. Next: step 5 QA.

**State before the inner-page work.** The inner pages already use the shape token, the renamed type classes, the new nav and footer, and the AA grey, because those were swept site-wide. Their *layouts* are still the pre-2027 ones: `HeadingTitle` (big Framer-style heading), `FadeIn` (Framer motion), `CTASection`, `ProjectCard`, rounded image blocks, everything on the dark ground.

| Route | File | Lines | Still uses |
|---|---|---|---|
| `/services` | `app/(site)/services/page.tsx` | 80 | **done 2026-11-30** |
| `/services/[slug]` (4 pages) | `…/services/[slug]/page.tsx` | 252 | **done 2026-11-30** |
| `/projects` | `…/projects/page.tsx` | 43 | **done 2026-11-30**: `PageHeader` + `WorksGrid` (`components/works/`) + `EnquiryCTA` |
| `/projects/[slug]` (6 pages) | `…/projects/[slug]/page.tsx` | 184 | **done 2026-11-30**: match sheet + story, developing gallery, `VideoPoster`, `EnquiryCTA` |
| `/about` | `…/about/page.tsx` | 109 | **done 2026-11-30**: roster + timeline from the fact sheet |
| `/contact` | `…/contact/page.tsx` | 163 | **done 2026-11-30**: contact desk panel, `CopyEmail` restyled |
| `/wiki`, `/wiki/[type]`, `/wiki/[type]/[slug]` | `…/wiki/**` | 102 / 108 / 158 | **done 2026-11-30** (skin only; all 139 pages' title/description/H1/JSON-LD verified unchanged) |

**Principles.**
- No new visual ideas per page. Every block should be one of the homepage patterns in §6.
- **Do not change copy, facts, metadata, canonical URLs or JSON-LD** while re-skinning. These pages were written against the fact sheet; a re-skin that edits claims is out of scope. If a claim looks wrong, flag it to the owner.
- Each page keeps a server-rendered `<h1>` and all its text in the HTML.
- Use light sections for rhythm (roughly alternate; keep photo-heavy blocks dark).
- One entrance kind per section: stinger for at most one or two chapter breaks per page, parallax for the rest. Inner pages should be calmer than the homepage.
- Inner pages do not need WebGL by default. If a page wants a visual, prefer SVG (like the anatomy) or graded photos.
- **3D devices on inner pages (owner, 2026-11-30):** the owner may ask for more procedural models like the controller (a sim racing wheel, a mouse, a keyboard, monitors were named). Build one only when asked, with the `device-3d` project skill (`.claude/skills/device-3d/`): on its own `/lab/<device>` page first, moved onto the real page after the owner approves the form, loaded lazily, absent in lite. One model per page at most. Pages about the real rental gear still use photos of KITAMEN's own kit; a model is brand illustration, not the product.

**Order and what each page becomes** (confirm with the owner before starting each; the plan in `tasks/todo.md` says to check in first):

0. **Shared pieces first.**
   - `PageHeader`: the hero's viewfinder corners at small scale, `<Eyebrow>`, `.display` H1 (`text-[clamp(30px,4.4vw,60px)]`), a lede in `text-body-lg`, optional rail with breadcrumb-style label. No particles. Server component.
   - ~~Move `<Stingers />` from the homepage into `app/(site)/layout.tsx`.~~ Done: it re-scans `[data-stinger]` on every navigation, and a page with a single chapter break shows no count.
   - `PageHeader` exists (`components/PageHeader.tsx`: `path`, `title`, `lede`, `meta`); used by `/projects`.
   - Replace `CTASection` with `EnquiryCTA` page by page (it takes `service`, `page`, `whatsappText`, `sticky`, and an optional `chapter`; inner pages leave `chapter` out). No page uses `CTASection` any more (deleted). Delete `CTASection.tsx` when the last one moves.
   - On phones the service pages' sticky WhatsApp bar lifts the NEXT bar above it (`.enquiry-sticky[data-shown]` in `globals.css`); any other sticky bottom bar needs the same treatment.
   - Delete `HeadingTitle` and `FadeIn` once nothing imports them.
1. **`/projects`** (done): all six works as match cards (`WorkCard` in `MatchCards.tsx`, data `allMatches`). Data is already in `src/lib/match-cards.ts` (`matchCards` has all six; the homepage shows four). Add filter chips by service (PlaySuite / PlayLab / PlayPod) using `.chip` as buttons with `aria-pressed`; filtering must work without hiding content from the HTML.
2. **`/projects/[slug]`** (done; reusable pieces: `Photo` + `.photo-develop` for graded photos that develop into colour on touch screens, `VideoPoster` for any YouTube embed, `.rich-text` now follows the ground): a match-card header (event, client, year, service, format, result) and the gallery graded like the cards (B&W + magenta wash, colour on hover or tap). Body copy unchanged.
3. **`/services`** and **`/services/[slug]`** (done; `serviceFrame` in `services.ts` gives each service its controller part and a short name): `PageHeader`; "How it works" as an ops-log-style run sheet (steps are in `src/lib/services.ts`, sourced from `service-facts.md` "How it works"); proof points as score bugs (`ServiceProof`); FAQ as it is (it carries FAQPage JSON-LD); `EnquiryCTA` with `sticky` stays.
4. **`/about`** (done; kept the existing crew photo rather than the UTOPIA one, which has ~45 identifiable faces and unifi branding): the 13 Game Official Standards roles as a crew-roster panel (ops-log styling); a timeline from 2015 using Global facts only; the UTOPIA crew photo (see `docs/revamp-2026/research-gallery.md` §4).
5. **`/contact`:** a "go live" panel: WhatsApp primary, email with `CopyEmail`, NAP from `src/lib/site.ts` (KITAMEN DOJO, Shah Alam; never the Sungai Buloh address), FAQ unchanged.
6. **`/wiki`** (done; `.display-fit` narrows a display label in a small box on phones): a skin only. Mono labels, `.display` headings, `Infobox` as a `hud-panel`, `EntityCard` as a quieter match card. No content changes; there are 130+ generated entity pages, so check a sample of each type.

Then **step 5, QA:** Lighthouse and a real phone on a deployed preview, JS-off crawl, reduced motion, then merge and deploy (owner's call).

---

## 9. Verifying (scripts in `scripts/qa/`)

Playwright is not installed in this repo. The scripts load it from `/Users/hazman/grim/grim-fc/node_modules` (override with `PLAYWRIGHT_DIR`).

```bash
scripts/qa/restart-dev.sh                 # needed after editing globals.css: Turbopack serves it stale
node scripts/qa/shot.mjs '[{"name":"services","url":"/services","lite":false,"css":"html{scroll-behavior:auto!important}",
  "shots":[{"y":0,"out":"/tmp/a.png"},{"sel":"h2","off":-120,"out":"/tmp/b.png"}]}]'
node scripts/qa/montage.mjs /tmp/sheet.png 2 900 /tmp/a.png /tmp/b.png     # contact sheet to look at
OUT=/tmp node scripts/qa/mobile-audit.mjs 3000 before                         # heights, overflow, small text, small targets
node scripts/qa/lighthouse-summary.mjs report.json                            # after: npx lighthouse … --output=json
```

For a 3D lab page, `.claude/skills/device-3d/scripts/stage-shots.sh <route> <out-dir> <tag> <cols> <query>…` shoots the stage alone in several URL states and stitches the sheet.

`shot.mjs` takes a JSON array of jobs: `url`, `lite` (true/false), `w`/`h`/`mobile`/`dpr`, `css` (injected), and `shots` (each: `y` or `sel` + `off`, `wait`, `out`, optional `clip`). It prints console errors per job.

Things that will waste your time if you do not know them:
- **Stale CSS in dev.** After any `globals.css` edit run `restart-dev.sh`, then confirm the served stylesheet contains your new rule.
- **`html { scroll-behavior: smooth }`**: a screenshot right after `scrollTo` lands mid-scroll. Inject `html{scroll-behavior:auto!important}`.
- **Capturing an animation mid-flight:** freeze it with a negative `animation-delay` and `animation-play-state: paused` rather than racing it; a WebGL screenshot takes about a second.
- **Headless WebGL** needs `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` (already in the scripts). It is slow and dim; do not judge brightness or frame rate from it.
- **A dev server may already be on :3000** from an earlier session; `npm run dev` then fails with EADDRINUSE while curl still returns 200.
- **Lighthouse on the dev machine is noisy** (simulated LCP flips between 1.1s and 3.8s under load). Measure on a production build (`next build && next start -p 3100`) and take several runs; trust accessibility/SEO and observed values more than the single performance score.
- **Full-page screenshots of very tall phone pages fail.** Tile the page by viewport instead (the mobile audit does).
- **anime.js 4.5** has no string eases; import `steps()`, `cubicBezier()`. **React 19 lint** forbids synchronous `setState` in effects; use `useSyncExternalStore` or set state from a callback. **`THREE.Clock`** is deprecated; use `THREE.Timer`.

---

## 10. Open items the next person should know about

- Owner decisions still outstanding: Ministry of Higher Education logo (its lockup is the national coat of arms, so it stays text); Red Bull's logo file is Wikipedia's vector; BSN, Western Digital and JUPEM need the owner's OK to be named at all.
- **Local-only, git-ignored (owner, 2026-11-30: "just gitignore it, dont ship"):** `src/app/lab/` (`/lab/colour`, `/lab/logo`, `/lab/controller`), `src/app/home2/` and `src/components/home2/`. They stay on this machine for `next dev` and are never committed or deployed. Nothing that ships imports them. A template of the 3D lab page is in `.claude/skills/device-3d/assets/lab-page/`.
- Page weight (audit 2, 2026-11-30): FX 977 KiB, lite 831 KiB. JS in FX is 576 KiB transferred (Google Analytics 179, the three.js chunk 139). DIRECTION §7's 120 KiB critical-JS budget has not been checked chunk by chunk. Fonts are 151 KiB.
- Footer text links are 34px tall on phones (above the 32px rule in §7, below 44px). Left as is in both audits.
- The OG image still uses `#000`.
- `/about` copy the fact sheet does not back (left as is, re-skin rule): "earning TERAJU's SUPERB grant" (research-drive-B marks it "verify") and KBS named as a partner (the fact sheet has KBS only as a grant funder).
- Data mismatch for the owner: `works.ts` (and so the PTPTN case page's JSON-LD) says PTPTN 2024 with the Ministry of Higher Education as client; the fact sheet and `match-cards.ts` say PTPTN, 2023–26. The visible page shows the match-card values; the JSON-LD was left alone (re-skin rule).
- `overflow: hidden` makes an element a scroll container, which breaks CSS scroll timelines (`view()`) inside it; frames around developing photos use `overflow: clip`.
- `docs/revamp-2026/service-facts.md` still dates Toyota Gazoo Racing as 2026; the photos and project folder say 2025 (`match-cards.ts` uses 2025).
- Nothing has been profiled on a real phone. The controller model in particular (about 99k triangles at phone detail) needs a frame-rate check on a mid-range device; `/lab/controller` shows ms/frame.
