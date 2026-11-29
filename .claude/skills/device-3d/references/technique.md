# Technique reference

Everything here is implemented in `src/components/controller/v2/`. Read the named function next to
its section; the code is commented with the same reasoning.

Contents:
1. The shell mesher (`sheet.ts`)
2. Writing a form (`form.ts`)
3. Parts that are not sheets (`parts.ts`)
4. Materials, light, glow
5. Lines: blueprint edges and the wireframe view
6. The scene runtime (`controller-scene-v2.ts`)
7. Performance and how to measure it
8. Pitfalls, in one list

## 1. The shell mesher: `buildSheet(spec)`

A "sheet" is a moulded wall: an outer face, an inner face one wall-thickness away, and walls joining
them at the rim and around every hole.

How it works:
1. `domain(x, y)` is a 2D signed distance field of the part's plan view, negative inside the plastic.
   Holes are simply `max(outline, -holes)`.
2. Marching squares over a grid of `cell` size makes a flat triangle mesh. Vertices are shared, and
   where the outline crosses a grid edge the vertex is pushed onto the true outline with one Newton
   step, so circles are round rather than faceted.
3. Every 2D vertex is lifted twice: `outer(x, y)` and `inner(x, y)`. Same topology for both faces.
4. Every boundary edge gets a wall quad between its outer and inner vertex. Because both faces share
   topology, the result is watertight with no stitching.
5. `rim: { dist, t, falloff }` pulls the inner face's vertices inwards near the outline by `t`, so the
   edge of the shell is a flat lip of real width (the parting line), not a knife edge.
6. `bend(x, y)` is added to z last. `side: -1` mirrors the sheet for the other half of a case.

It returns `{ geometry, wire, rims, loops, triangles }`: the mesh, a quad-style wireframe (grid lines
draped on the outer face plus edge loops), the edge loops only, and the loops as point lists, longest
first (`loops[0]` is the outline: the controller's seam light is a tube along it).

Things that matter when using it:
- `bounds` must contain the whole domain with margin. The grid border is forced outside so loops
  always close; a domain touching the border is silently clipped.
- `cell`: the controller uses 0.034 (desktop) and 0.052 (phone) on a body 6.5 units wide. Small parts
  get their own finer cell (the d-pad uses 0.012).
- The height at the outline should be 0 (or the same for outer and inner) so the two halves meet.
- `wireStep`: every n-th grid line is drawn in the wireframe. Smaller parts want a bigger step in
  cells, or their lines turn into a blob.
- A flat plate is a sheet with constant `outer` and `inner` (the circuit board).
- An inlaid panel is a sheet whose domain is the hole's field plus a small gap, using the **same**
  height functions as the shell it sits in. It then sits flush by construction (the grip panels).
- A sculpted button can be a sheet too: domain = its plan shape, `outer` = a dome profile of its own
  distance field minus a dish (the d-pad).

## 2. Writing a form

A form file holds: distance helpers, the layout constants, the outline, the height fields, the bend,
the hole fields, and one exported function per sheet.

**Outline.** Compose primitives (`rbox`, `circle`, `taper` capsule) with `smin` (smooth union) and
`smax` (smooth subtraction). Smooth blends are what make a silhouette look designed rather than
assembled. Mirror with `Math.abs(x)` for symmetric objects.

**Height.** The controller's is `H(x, y) * dome(distance from rim / EDGE)`:
- `dome(u) = (1 - (1 - u)^p)^(1/p)`: p = 2 is a quarter circle; about 2.3 gives a flatter face with a
  tighter edge. The surface meets the rim vertically, which is what lets two halves mate.
- `EDGE` is how far in from the rim the face keeps curving. Where the outline is narrower than
  `2 * EDGE` (a handle tip) the form tapers by itself.
- `H` is a base thickness plus terms: `+ k * palm(x, y)` thickens the back of the handles,
  `- dish(x, y)` sinks a well around each stick, `- c * x * x` crowns the face.
- The inner face is the same function of the inset outline with `H - WALL`.

**Bend.** A function of position added to both halves, so they still mate. Keep it zero where flat
internals sit (the board), or bend those too.

**Export seating functions** (`faceZ`, `backZ`, `faceInnerZ`): every part is positioned from these,
never from a number typed by hand. When the form changes, the parts follow.

**Iterating.** Change one term, shoot the six views, look. Thickness and silhouette interact with
the view angle: a handle that is long in plan looks short once it bends backwards and is
foreshortened. Judge length in the page pose, not face on.

## 3. Parts that are not sheets

- **Turned parts** (`turn(points, segments)`): a profile of (radius, height) points, bottom to top,
  spun around z. Bottom-to-top order is what makes the normals face out. Smooth a hand-written profile
  with `spline()`. Sticks, round buttons, screw posts, knobs, wheels, feet.
- **Reshaped boxes** (`reshape(new RoundedBoxGeometry(...), fn)`): move vertices with a function for
  a taper, a scoop, a flare. `RoundedBoxGeometry` is not indexed, so `reshape` welds it and
  recomputes normals; that also drops its UVs. If the part needs a texture, give it UVs afterwards
  (`wrapUV`: u = x, v = z - y lets a texture run from the top, over the front, to the lower lip with
  no seam).
- **Mirrored parts:** build the geometry once and make two meshes. The scene caches line sets per
  geometry, so the second one is nearly free.
- **Posts and anything standing on a sloped wall:** work out its end from the wall's height sampled
  around the part's footprint (`around()` in the scene), not at the centre.
- **Bars along a path** (not used on the controller yet): `TubeGeometry` along a `CatmullRomCurve3`
  for round sections; for a shaped section, extrude a `Shape` along the curve with `ExtrudeGeometry`'s
  `extrudePath`, and check the twist.

## 4. Materials, light, glow

- **Body:** `MeshPhysicalMaterial`, roughness 0.6 to 0.7, metalness 0, no clearcoat. Silver is
  metalness 0.9 with roughness about 0.42 (satin, not chrome).
- **Controls:** clearcoat 1, clearcoat roughness about 0.05, base roughness about 0.14.
- **Textured parts:** a bump map on a **satin** material (roughness about 0.4, clearcoat 0.15 or
  less). The clearcoat layer ignores the bump map, so a lacquered part looks smooth however strong
  the bump is. The dot texture is `dotBump()`; UVs are in scene units and `repeat` sets dots per unit,
  so the same texture is the same size on every part.
- **White needs light.** A matte white body under a dark studio renders grey. The scene uses a key
  directional at 2.4, a back light at 1.2, a hemisphere fill at 0.9, plus a big soft front strip in
  the environment. Tune light on the white finish; check the black finish still reads through its
  rim light and seam.
- **Environment:** a small procedural studio (black room, softbox strips, one magenta, one in the
  second colour) through `PMREMGenerator`. Narrow strips give streak highlights on gloss.
- **Glow and logos:** draw them to a canvas (stroke with `shadowBlur` for the halo, then a thin
  bright core), use as the map of a `MeshBasicMaterial` with additive blending, `depthWrite: false`,
  `toneMapped: false`, on a plane a hair above the surface. Light-only, so it looks the same on every
  finish. Do not extrude a logo and lay it on a plate: coplanar faces flicker.
- **Emissive that follows the story:** traces, the chip logo, rim lights and the backdrop glow all
  scale with `coreK` (how open the case is) in `pose()`.
- **Finishes:** one table (`FINISHES`), applied by setting colours on the shared materials. A finish
  may also swap the control colour (pink body, white controls) and the accent.

## 5. Lines

Every mesh is "dressed" with two line sets as children:
- **blueprint edges** (layer 2): edge loops for sheets, `EdgesGeometry` for other parts. They fade
  in as the object comes apart.
- **wireframe** (layer 1): for sheets, the mesher's grid lines; for other parts `quadWire(geo)`,
  which drops the diagonal of every quad so the part reads as the grid it was modelled on. Dense
  turned parts pass a coarser copy of themselves for this (`wireOf`).

**The wireframe view** is a transition of the whole object, `setWire(0..1)`, eased:
1. draw the solid normally;
2. draw one full-screen quad that multiplies what is on screen by `(1 - opacity)`, colour and alpha
   (custom blending: source factor zero, destination factor one-minus-source-alpha). This fades the
   finished picture, so no material has to become transparent. It stops at a 14% ghost;
3. clear the depth buffer and draw the wireframe layer with opacity `t`, so lines inside the case
   show through.
At 0 only step 1 runs, so the normal page pays nothing for the feature.

## 6. The scene runtime

`createControllerV2(canvas, opts)` returns `{ ready, setProgress, setFinish, setWire, setOrbit,
stats, dispose }`. The generic parts, to extract when a second device exists:
- **Framing:** worked out from the canvas's parent (the stage), with `camera.setViewOffset`, so the
  canvas may be larger than the stage (overscan) without moving or scaling the object. That is what
  stops an orbited, open object being cut at a column edge.
- **Zoom:** `zoom` when closed, `zoomOpen` when fully apart, interpolated on progress. Wheel zoom
  only with `freeOrbit` (on a normal page the wheel must scroll the page).
- **Orbit:** drag adds yaw and pitch on top of the scripted pose; on a page it eases home after a
  rest, in the lab it stays. A press that starts on a control is ignored.
- **Render on demand:** the loop runs only while something is changing and the canvas is on screen.
  `resize()` must request a frame: `setSize` clears the canvas. "On screen" is measured with
  `getBoundingClientRect` each frame, and a frame that was wanted while off screen is drawn on the
  next scroll. Do not use an `IntersectionObserver` for this: set up during a busy load it stayed
  silent and the stage was blank although the model was built.
- **Stepped build:** parts are built by a queue of steps, one per task; `ready` resolves at the end.
- **Layers:** 0 solids, 1 wireframe, 2 blueprint edges, 3 backdrop.
- **`PHASES`** is the contract with the page: progress thresholds for each deconstruct group.

## 7. Performance

- **Triangles:** 216k (desktop detail) and 99k (phone detail) for the controller. Fine, because it is
  drawn only while moving. Pick detail from the viewport, expose it as an option.
- **Build time is the real budget.** All at once it was about 230 ms on a fast laptop. In steps:
  150 ms total, longest step 38 ms; with 4x CPU throttling at phone detail 329 ms, longest 85 ms.
  Keep every step under about 50 ms on desktop. Split a step that is too long; share geometry
  between mirrored parts.
- **Measure:** the scene records `performance.measure("controller-build")` with `detail.longestStep`.
  Read it in a headless page with `performance.getEntriesByName(...)`. To find a slow stage, time
  stages separately before changing anything: in headless Chrome the software renderer makes the
  environment map look like 1.5 s, which is not real on a GPU.
- **Loading:** the scene module is imported lazily from an effect, when its section is about two
  screens away. Nothing of it is in the page's first load.
- **Pixel ratio** is capped at 1.5.
- **Not measurable headless:** real frame time. The lab shows ms/frame; ask the owner to check on
  their machine and a phone, and say in the report that it was not measured.

## 8. Pitfalls, in one list

- A hole and its part defined in two places drift apart: one layout object.
- Parts placed by typed z values break when the form changes: seat them with `faceZ` and friends.
- Lathe profile top-to-bottom gives inside-out normals.
- Reshaping a `RoundedBoxGeometry` without welding gives facets; welding drops UVs.
- Clearcoat hides bump maps.
- A filled, raised logo on a plate flickers: draw it as a texture.
- A matte white body needs about three times the light a glossy black one did.
- A post on a sloped wall pokes through unless measured around its footprint.
- After a resize nothing redraws unless a frame is requested.
- An `IntersectionObserver` deciding whether to render can stay silent after a busy load: measure instead.
- An overlay button inside the orbit area gets no click if the stage captures the pointer first.
- A wireframe of a 64-segment lathe is a blob: give it a coarse copy for lines.
- The fully open object is about twice the size of the closed one: check the stage edges and use
  `zoomOpen`.
- Black is the worst finish to review form on. Use white.
- Judge build time per stage, never as one headless number.
