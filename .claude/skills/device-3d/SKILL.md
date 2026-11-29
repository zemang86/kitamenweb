---
name: device-3d
description: Build and refine procedural 3D models of electronic devices and gaming hardware for this site in three.js (game controller, mouse, keyboard, monitor, sim racing wheel and pedals, headset, console, VR headset, arcade stick): hollow moulded cases with real wall thickness and cut-outs, ergonomic sculpting, finishes, textures, an exploded "deconstruct" animation and a solid-to-wireframe view. Use this whenever the user wants a new 3D device or hardware asset, or wants to change an existing one (shape, ergonomics, holes, buttons, materials, colours, texture, glow, exploded positions, wireframe, performance of the 3D), or mentions a /lab device page, "the model", "the 3D", "3D asset", even if they only say something like "make the mouse" or "do the wheel next".
---

# Procedural 3D devices

How this project models hardware in the browser: no model files, everything generated in code, so each
object is our own design, weighs almost nothing to download, and can be taken apart piece by piece.
The game controller (`src/components/controller/v2/`) is the reference build. Read it before starting a
new device: this skill explains why it is built the way it is, so the next device can reuse the same
engine and avoid the same mistakes.

Two reference files go deeper. Read them when you reach that step, not before:
- `references/technique.md`: the shell mesher, turned parts, materials, the wireframe pass, performance.
  Read before writing geometry or touching the render loop.
- `references/devices.md`: how to break down a mouse, keyboard, monitor, sim wheel and others into
  shells, parts and deconstruct groups. Read when starting a device other than the controller.

## What "good" means here

The owner judges these by eye, on a dark page, and reacts to specifics. From the controller rounds:

- **It must read as a real manufactured object.** The first controller was two flat extrusions with
  primitive buttons and the owner called it out. What fixed it: a hollow case "like an actual case in a
  mould", a hole wherever something passes through the case, sculpted (not boxy) hand surfaces.
- **Matte body, glossy controls.** Texture where fingers go (the same dot texture on grips, triggers
  and bumpers: one texture family per object).
- **Our own design.** No likeness to a real product (no DualSense, Xbox, Switch, Quest; equally no
  recognisable Logitech, Razer, Fanatec, Apple shapes). Generic category shapes are fine; signature
  details of a specific product are not (`docs/revamp-2027/DIRECTION.md`, search "likeness").
  The same document says pages about the real rental gear use **photos of KITAMEN's own kit**: a 3D
  device is brand illustration, never a stand-in for a product the page is selling.
- **Brand colour on the object:** magenta = the seam light, one accent control, triggers. Volt
  (`#c6ff00`) = the second light and one accent. The logo is drawn as a glowing outline, never a
  raised filled mesh.
- **White is the default finish** because the page is near-black. Black, silver and pink are options.
- **Every part the owner cannot name is a defect.** They asked "what are the 2 things at the bottom"
  about two plain capsules that were meant to be grips. If a part does not read as what it is, redesign it.

## The workflow

Work in this order. Each step has a reason; skipping one is how the earlier rounds lost time.

### 1. Say what you are building, then build in the lab

Start every new device or redesign on its own review page, `/lab/<device>`, never straight on a real
page. The page that visitors see keeps what it has until the owner approves the new model. Copy the
template in this skill's `assets/lab-page/` (page + client component, taken from the controller's lab)
into `src/app/lab/<device>/`: it gives free orbit, scroll zoom, every control, and **state in the URL**
(`?finish=white&p=1&wire=1&yaw=0.6&pitch=0.95&zoom=2`), which is what makes headless screenshots of
any state possible. **`src/app/lab/` is git-ignored** (owner, 2026-11-30): lab pages live on this
machine for `next dev` only and are never committed or deployed. Do not un-ignore them.

If a request could mean two different interactions, state your reading in one line and carry on
(do not stop to ask). "A slider to showcase wireframe" was built as a before/after split; the owner
meant the whole object turning into wireframe. The split was thrown away.

Write the plan in `tasks/todo.md` first (project rule) and check `tasks/lessons.md`.

### 2. Break the device down before writing geometry

List, for this device:
- **Shells:** the moulded pieces of the case. Each becomes a "sheet" (see technique.md). Where is the
  parting line? What does each half look like from inside?
- **Cut-outs:** every place something passes through a shell: buttons, sticks, wheels, ports, vents,
  screw holes, windows for inlaid panels. Holes are what sell the hollow case.
- **Parts that sit in the holes:** turned (round) parts, sculpted box parts, inlaid panels.
- **The inside:** a board cut to follow the case, and one recognisable thing under each hole (a
  contact, a switch, a socket, a motor). It only has to be believable when the case opens.
- **Deconstruct groups:** which parts leave together, in what order, and what each group stands for
  on the page. Four groups worked for the controller, mapped to the four services.

Put positions and sizes in one layout object that both the hole and the part read from
(`STICK`, `DPAD`, `FACE` in `form.ts`). A hole and its part defined separately drift apart.

### 3. Form: define it as fields, not as meshes

A shell is described by functions of (x, y): an outline (signed distance, negative inside), an outer
height, an inner height, optionally a bend. `buildSheet()` turns that into a watertight hollow
moulding with exact cut-outs. Details and gotchas are in technique.md.

Ergonomics comes from a few deliberate moves, each a term in a height function, so each can be tuned
by itself: where the hand rests the form swells; where a thumb lands the surface dishes; the whole
object curves to meet the hand. The controller's three are written at the top of `form.ts`.
Write the equivalent three for your device before coding them.

Not everything is a sheet. Use the right generator per part:
round things = lathe a profile; a bar bent along a path (wheel rim, headband, cable) = tube or
extrusion along a curve; small sculpted solids = a rounded box reshaped vertex by vertex.

### 4. Look at it from every side before showing anyone

Use `scripts/stage-shots.sh` (in this skill) to shoot a contact sheet, then read the image:

```
.claude/skills/device-3d/scripts/stage-shots.sh /lab/<device> <out-dir> form 2 \
  "finish=white" "finish=white&yaw=0.6&pitch=0.95" "finish=white&yaw=3.74&pitch=0.95" \
  "finish=white&yaw=2.17&pitch=0.95" "finish=white&yaw=0.6&pitch=2.3" "finish=white&p=1"
```

Those six are: page pose, face on, back, side, top edge, fully open. Review on the white finish
first: black hides shape problems. Then shoot every finish, every deconstruct step, the wireframe at
0.5 and 1, and one close-up at `zoom=2` or more. Expect two or three passes on the form alone; the
controller took three (silhouette, handle length and splay, trigger size).

What to look for, because each of these happened:
- a part pokes through a sloped wall (screw posts did: measure the wall around the part's whole
  footprint, not at its centre)
- flicker or a scratchy look where two surfaces share a plane (a raised logo on a plate did: draw it
  as a texture instead)
- anything cropped at the stage edge, especially fully open and orbited
- a blank canvas after the stage changes size
- a wireframe that is a solid blob (dense turned parts need a coarser copy for their lines)
- a part that does not read as what it is

### 5. Materials, finishes, light

Rules that held up, with the reasons, are in technique.md. The short version: body
`MeshPhysicalMaterial` roughness about 0.6 to 0.7 and no clearcoat; controls clearcoat 1 with low
roughness; anything bump-textured must be satin (clearcoat hides bump); glow is a canvas texture
drawn additive with tone mapping off. Finishes are a small table of colours applied to shared
materials through `setFinish()`, so switching is instant.

### 6. Deconstruct

Each moving part is registered with a phase, an offset, and a `lift` (extra travel in the last
phase). Check the **fully open** state from the side: every part must end clear of every other, in an
order that makes sense (controls above the lifted top shell; front panels just behind the controls;
back panels beyond the dropped bottom shell). A part that leaves early but stays near the body ends
up hidden under a shell that leaves later; `lift` exists for that. When the open object is much
bigger than the closed one, pull the camera back with `zoomOpen` instead of shrinking the closed view.

### 7. Performance is part of the design

Budgets and how to hit them are in technique.md. The rules of thumb: about 200k triangles at desktop
detail and 100k at phone detail is fine, because the scene only draws while something moves. The
cost that matters is **building** the geometry: do it in steps, one per task, and share geometry and
line sets between mirrored parts. Measure before optimising: in headless Chrome most of the time is
the software renderer, not your code.

### 8. Move it onto a real page only after the owner approves the form

Then: reuse the existing stage component pattern (`ControllerStage.tsx`): lazy import when the
section is about two screens away, show the canvas when `scene.ready` resolves, scroll drives
`setProgress`. Controls laid over the stage are real buttons with 44px targets; the scene already
ignores a press that starts on a `button`, `a`, `input` or `[data-no-orbit]`. Lite mode shows no 3D at
all, so nothing a reader needs may live only in the model. Site rules (tokens, phone rules, QA,
commits, never push) are in `docs/revamp-2027/SYSTEM.md`; follow them, they are not repeated here.

## Reuse, do not copy

The engine pieces are generic already: `sheet.ts` (the mesher) and most of `parts.ts` (`quadWire`,
the bump textures, the lathe and reshape helpers). Import them.

`controller-scene-v2.ts` mixes the generic runtime (renderer, studio light, orbit, zoom, the stepped
build, layers, the wireframe pass, finishes, render-on-demand) with the controller's own parts.
**When you build the second device, extract the generic runtime into a shared module first**
(for example `src/components/device3d/`) and make the controller use it, rather than copying 600
lines. Do that as its own commit, verify the controller is pixel-for-pixel unchanged with the contact
sheet, and only then start the new device. The paths in this skill describe the repo as of
2026-11-30; if they have moved, find the files by name before relying on them.

## Reporting to the owner

Lead with where to look (the lab URL), then what changed in their words, then anything you decided
for them, then what you could not verify (frame rate on a real phone is the usual one: the lab shows
ms/frame live so they can check). Commit each change separately and locally. The owner iterates in
small visual steps ("positioning first, design after"), so make the small change they asked for and
do not bundle redesigns into it.
