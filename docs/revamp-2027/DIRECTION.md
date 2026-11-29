# KITAMEN 2027 — design direction (for owner approval)

Drafted 2026-11-29 from three research reports in this folder:
- `research-ref-repos.md`: your 11 repos, house style and port list
- `research-motion-tech.md`: stack, versions, techniques and guardrails
- `research-3d-assets.md`: free assets, IP and the procedural plan

Craft bar: `promt2027-gitnore.md` (the MONS hero brief). Content and IA are already built (services, proof, enquiry). This doc is about the experience layer.

---

## 1. The idea in one line

**KITAMEN is the control room behind Malaysian esports.** The site behaves like a live broadcast desk:
- on-air bugs, timecode, telemetry and an ops log, all as real HTML text;
- one signature move repeated at every scale: **deconstruct → reassemble**.

The logo, a controller and a whole event come apart to show how KITAMEN builds them, then snap back together.

Why this fits:
- It's literally what KITAMEN does: tournament ops, broadcast and setups.
- No awarded esports-agency site exists from 2025–26, so the space is open.
- HUD text is crawlable HTML, so the "cool" layer is also the SEO layer.

## 2. Visual system

| Token | Value | Job |
|---|---|---|
| Ground | `#0A0A0B` near-black; fog `#E6E8EA` for light sections | Two grounds only, no gradients |
| Accent | `#FF007F` magenta (from the logo) | Live state, data, the one thing that matters on screen |
| Accent-strong | `#D60068` | Filled buttons: white text on it is 5.2:1 (AA) |
| Glow | Magenta bloom on 3D and hero only (postprocessing), never on text blocks | Owner OK'd glow/particles (2026-11-29) |
| Texture | Film grain + Bayer dither on photos; one shader per page | 2027 surface, not the hero |
| Angle | **15°**, the logo's own slant | Cut corners, wipes, tags, kinetic type all lean 15° |
| Display type | **Archivo Expanded** (variable `wdth`, 800–900, free) | Matches the wide italic logo. Replaces Kanit. |
| Labels / HUD | **JetBrains Mono** 500–700, tracked, uppercase | Already in use |
| Body | **Sora** (or keep Poppins) | Calm, readable long-form |
| Motion | Arrivals `cubic-bezier(.16,1,.3,1)` 0.7–1 s, staggers 28–60 ms; wipes `(.76,0,.24,1)`; glitch ≤3 flashes/s | Your house timing, from the repo audit |

Photos: real event photos from the gallery, graded black-and-white with magenta duotone accents, dithered at the edges. No AI-generated people as "proof".

## 3. Homepage storyboard

The H1 is always painted at first load, so the intro sits **on top of** it.

| # | Section | What happens | Fallback (lite / no-WebGL / reduced motion) |
|---|---|---|---|
| 0 | **Boot** (first visit per session, under 800 ms) | The 12-part logo draws on, accents glitch in, slice-wipe reveals the page. The H1 is already painted underneath. | Skipped |
| 1 | **Control-room hero** | Server H1, proof line and CTAs. HUD chips: `● LIVE`, KL timecode, `EVENTS RUN 220+`, `SINCE 2015`. Behind them, the **3D extruded logo in a magenta particle field**: the particles are the logo, it deconstructs toward the cursor and reassembles, with bloom. | Dithered event-photo poster + static SVG logo |
| 2 | **Ops log** (the AI-native proof) | A terminal-style feed streams real ops lines as you arrive: "PTPTN 2026 · 64 teams seeded", "e-certs issued 352/360", "broadcast → FB · IG · TikTok · YT · Twitch", "13 officials rostered". Real facts, playable feel. | Static list (same HTML) |
| 3 | **One controller, four services** | Sticky stage. A **KITAMEN-styled procedural controller** (our own design, no Sony/Xbox likeness) explodes on scroll. Each part is a service: grips = activations, triggers = broadcast, sticks/d-pad = tournament ops, core = PlayPod setups. Leader lines draw to server-rendered labels that link to `/services/*`. Blueprint edges turn solid. | The labels list + a still render |
| 4 | **Anatomy of an event** | An isometric SVG event (stage, LED wall, casters' desk, PC rows, crowd, stream encoder) builds layer by layer on scroll with anime.js, each layer labelled with what KITAMEN runs. | Static diagram |
| 5 | **Proof as a broadcast** | Stats as score bugs, the client list as a lower-third ticker, case studies as match cards (event · year · format · result). | Same, without motion |
| 6 | **Playable (phase 2)** | "Seed a bracket" (enter team count → instant bracket) or "Spec a setup" (stations → floor plan). Shows AI-native as a tool, not a claim. | Plain form |
| 7 | **Intel** | Knowledge Hub + wiki as an intel feed (latest posts, dated). | Same |
| 8 | **Go live** | The enquiry block as a "go live" control: WhatsApp primary. Giant interactive logo in the footer. | Same |

## 4. One site, two modes (owner decision 2026-11-29)

- **Lite = the server HTML.** It's complete: copy, facts, labels, images, JSON-LD. Googlebot and the AI crawlers (which don't run JS) read this.
- **Experience layer** loads only when the device is capable:
  - no Save-Data;
  - not on 2g/3g;
  - `deviceMemory ≥ 4`;
  - WebGL2 available;
  - no reduced-motion setting.

  It loads after LCP, in view, through `dynamic(..., { ssr:false })`.
- **A visible `LITE` toggle** in the HUD (plus `?lite=1`) remembers the choice. Same URLs, so no duplicate content.

## 5. Stack (verified 2026-11-29, see research-motion-tech §0)

- **Engine:** `animejs` 4.5.0 is the one animation engine, using its three.js adapter so one timeline moves DOM, SVG and meshes. `motion` (Framer) goes away as pages migrate.
- **3D:**
  - `three` 0.187 with `@react-three/fiber` 9.8 and `@react-three/drei` 10.7 for the controller scene.
  - Vanilla three for the single-shader pieces: the particle logo, the dither and the loader.
  - React stays on 19.3 because of the R3F cap.
- **Scroll:** `lenis` 1.3.29, desktop only, with native touch.
- **Pipeline:** `gltf-transform` with `--join false --flatten false`, so named parts survive for the explode.

## 6. 3D assets (see research-3d-assets)

- **Built in code** (procedural, kilobytes, no IP risk, parts separate by design):
  - the KITAMEN controller
  - a console/PlayPod unit
  - the extruded logo (from `logo-paths.ts`)
- **CC0 props:**
  - iPoly3D concert stage and spotlight (Poly Pizza)
  - CC0 trophy (Sketchfab)
  - HDRI `wooden_studio_09` (Poly Haven)
  - ambientCG materials
- **Never** a DualSense, Xbox or Quest likeness in hero or brand use. Real sim-racing pages use **photos of KITAMEN's own Fanatec and Logitech kit**.

## 7. Budgets and hard rules

- **Speed:** LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 (mid-range Android, 4G).
- **JS weight:** critical JS ≤ ~120 KB gz. The 3D island is ≤ ~320 KB gz and loads after LCP. Hero model ≤ 1.5 MB.
- **The H1 is never at opacity 0.** Glitches are aria-hidden clones.
- **Accessibility:**
  - a pause control for any loop over 5 s;
  - glitch and flicker ≤ 3 flashes per second;
  - every 3D label also exists as HTML.
- Only verified facts (`docs/revamp-2026/service-facts.md`).

## 8. Build plan (all local, owner reviews each step before anything ships)

1. **Foundation + hero:**
   - tokens and fonts
   - HUD chrome (nav, LIVE, timecode, LITE toggle)
   - boot sequence
   - control-room hero with the particle logo
   - lite mode end to end

   **→ owner review on localhost.**
2. **Controller deconstruct** section (procedural model + scroll timeline + labels) → review.
3. **Ops log + anatomy of an event + proof-as-broadcast** → review.
4. **Inner pages** in the new system: services, projects as match cards, about, contact, wiki skin.
5. **QA:**
   - Lighthouse and field budgets
   - crawl test (curl with JS off, AI-bot UAs)
   - reduced motion and lite mode

   Then merge and deploy.
6. Phase 2: the playable bracket or setup tool.

## 9. Owner decisions

1. **Concept OK?** "Control room" + "deconstruct → reassemble".
2. **Hero:** the particle-logo hero (recommended) or a MONS-style unmask on an event photo?
3. **Display font:** Archivo Expanded (recommended) or keep Kanit?
4. **Ops log:** OK to show real event lines (aggregates only, no client-confidential numbers)?
