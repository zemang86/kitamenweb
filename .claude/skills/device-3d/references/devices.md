# Breaking down other devices

Only the controller has been built. Everything below is a **starting plan**, reasoned from how the
controller went, not a record of something that worked. Treat sizes as first guesses, build in the
lab, and correct this file when a device is done (add what you learned under its heading).

For each device: the shells, the cut-outs, the parts, the inside, the deconstruct groups, the
ergonomic moves, and what to keep away from so it stays our own design.

Shared conventions (same as the controller, so devices look like one family):
- matte body, glossy controls, the dot texture where hands touch
- a magenta seam light on the main parting line; volt as the second light and one accent
- the KITAMEN wordmark as a glowing outline on one flat surface
- finishes white (default), silver, black, pink
- about 6 units across for a hand-held object; keep one scale per page so objects can sit together

## Contents
1. Mouse
2. Keyboard
3. Monitor
4. Sim racing wheel (wheel, base, pedals)
5. Headset
6. Console / PC box
7. VR headset
8. Arcade stick

## 1. Mouse

The closest relative of the controller: one top shell, one bottom plate, a clear parting line.

- **Shells:** top shell = a sheet over an egg-shaped outline (a `taper` capsule, wider at the back,
  blended with a rounder front). Bottom = a nearly flat sheet (low `H`, small `EDGE`).
- **Ergonomic moves:** the hump is behind the middle (palm); the two button fingers lie in shallow
  grooves running front to back (a `dish` that is long in y); for a right-handed shape add a thumb
  scoop on the left side (subtract from the outline with `smax` and lower `H` there). Decide
  symmetric or right-handed first; symmetric is simpler and more "ours".
- **Cut-outs:** the split between the two main buttons and the body (a thin slot: the buttons can be
  separate sheets using the top shell's own height functions, like the grip panels), the wheel slot,
  two side-button windows, a DPI pill, on the bottom the sensor window, screw holes, a switch slot.
- **Parts:** scroll wheel (lathe: a tyre profile with a ribbed bump texture), side buttons (reshaped
  boxes), feet/skates (thin sheets or flat capsules, glossy white), cable or none.
- **Inside:** board cut to the outline, two micro-switches under the buttons, the wheel encoder, the
  sensor with a lens (a small glowing ring facing down), a battery.
- **Deconstruct groups (suggested):** 1 main buttons lift, 2 wheel and side buttons, 3 top shell
  lifts, 4 board and sensor light up.
- **Avoid:** honeycomb shells as the signature look of specific brands; any recognisable flagship
  silhouette. Keep vents to plain slots.
- **Watch:** it is small. On a shared stage scale it up rather than letting it look like a pebble.

## 2. Keyboard

Mostly repetition, so performance is the design problem.

- **Shells:** case = a sheet over a rounded rectangle with a low dome and a typing slope (use `bend`
  as a linear tilt, or build flat and rotate the group). Top plate = a flat sheet with one square hole
  per key (the hole field is a loop over the layout).
- **Keycaps:** one sheet per **distinct cap size** (1u, 1.25u, 1.5u, 2u, the space bar...), each a
  rounded square domain with a dished top (the d-pad cap is the pattern). Then draw them with
  `InstancedMesh` per size and per colour group. About 80 to 100 individual meshes with their own line
  sets would be slow to build and draw; instancing is the point. Line sets for instances: build once
  per size and instance those too, or skip per-key wireframes and draw only the plate and case.
- **Layout:** a table of rows, each a list of key widths. Generate hole positions and instance
  matrices from the same table (the one-layout-object rule). A 65% or 75% layout reads as "keyboard"
  with far fewer keys than full size.
- **Parts:** switches under the caps (one instanced low-poly shape: a box with a cross stem),
  stabilisers optional, a knob (lathe) as the accent control, a USB port cut-out, feet.
- **Inside:** board following the case, a row of glowing points under the keys (emissive instanced
  quads make an under-glow in magenta to volt across the board: cheap and on brand).
- **Deconstruct groups:** 1 caps rise (stagger by row for a wave), 2 switches, 3 top plate, 4 board.
- **Ergonomic moves:** row sculpt (each row's cap height and tilt differ slightly), the typing slope.
- **Avoid:** copying a specific board's proportions or a brand's knob-and-screen corner.
- **Watch:** many small bevels alias at page scale. Larger gaps and bolder cap radius read better than
  realistic ones. Legends: none, or a few as a texture; 80 extruded letters is wasted cost.

## 3. Monitor

Few parts, big flat surfaces: the light and the screen content carry it.

- **Shells:** rear shell = a sheet over a rounded rectangle with a deep dome and a thick `EDGE`
  (monitors bulge at the back centre); front bezel = a thin sheet with one big rectangular hole.
- **Screen:** a plane in the bezel's hole with a canvas texture (emissive, tone mapping off). This is
  the place for real content: a score bug, a bracket, the ops log from the homepage. For a curved
  screen bend the plane's vertices on a cylinder and bend the shells with the same function.
- **Stand:** neck = an extrusion or a lathe; foot = a sheet (a flat plate with a shaped outline) or a
  reshaped box. A VESA plate with four screw holes on the back sells it.
- **Cut-outs:** vents (a row of slots, as on the controller's back), port bay underneath, the stand
  mount, a small joystick or button row under the chin.
- **Inside:** a backlight frame, a board and a power block, a ribbon to the panel.
- **Deconstruct groups:** 1 stand drops away, 2 bezel comes forward, 3 panel (the lit screen) floats
  out, 4 rear shell back, board glows.
- **Ergonomic moves:** not hand ergonomics; here it is tilt, height and curve. Model the tilt hinge
  so the pose can change.
- **Avoid:** a named product's stand shape (the wishbone and the ring-light backs are signatures).
- **Watch:** a huge glossy black rectangle mirrors the environment strips. Either design those
  reflections on purpose or make the screen emissive enough that they do not matter. Light bleeding
  onto the bezel (a soft additive plane around the screen) makes it feel on.

## 4. Sim racing wheel

Three objects: the wheel, the base (motor), the pedals. Decide the scope first; the wheel alone is
enough for one stage. KITAMEN rents Fanatec and Logitech gear, so be especially careful not to draw
either, and remember the rental pages themselves show photos of the real kit, not this model.

- **Rim:** not a sheet. A closed path (round, D-shaped, or a flat-bottomed "formula" shape) with a
  cross-section that varies along it: fat at the grips (9 and 3 o'clock), slimmer elsewhere, thumb
  rests inside the grips. Build it as a custom sweep: sample the path, at each sample place a ring of
  points (an ellipse whose radii are functions of the path parameter), connect the rings. That is 60
  lines and gives full control, including a UV that runs along the path for a stitched-leather or dot
  texture on the grip arcs only. `TubeGeometry` only does a constant round section.
- **Centre plate and spokes:** a sheet (flat with a bevel) with holes for buttons, rotary dials and a
  small screen; spokes are part of the same outline (smooth-blend arms into the hub).
- **Parts:** round buttons and rotary encoders (lathe, knurled bump texture), two shift paddles behind
  the spokes (sheets or reshaped boxes, glossy or carbon-look satin), a quick-release hub (lathe with
  a ribbed collar), a small emissive screen and a row of rev lights (instanced, magenta to volt).
- **Base:** a rounded box shell (two sheets, front and back, or a lathe for a cylindrical motor
  housing) with a shaft, cooling slots, a clamp.
- **Pedals:** a floor plate (sheet), two or three pedal arms (extrusions) with faces (sheets with
  holes, dot texture), springs (a helix tube: `TubeGeometry` along a parametric curve).
- **Inside:** the motor (lathe: can, rotor, windings as a ribbed texture), a board behind the screen.
- **Deconstruct groups:** 1 paddles, 2 buttons and dials, 3 rim off the hub, 4 centre plate opens,
  motor glows.
- **Ergonomic moves:** grip thickness at 9 and 3, thumb rests, paddle reach (paddles sit within a
  finger's length of the rim).
- **Pose:** a wheel reads best tilted towards the viewer about 20 degrees with a slight turn; let the
  hover tilt steer it a little.
- **Avoid:** a recognisable button layout or screen shape of a real rim; brand-coloured dials.

## 5. Headset

- **Headband:** a sweep along an arc with a flattened section, padded underneath (a second, fatter
  sweep in the dot texture). **Yokes:** small sweeps or extrusions.
- **Ear cups:** each a pair of sheets (outer shell, inner baffle) over a rounded oval; the cushion is
  a torus-like sweep around the oval with a soft matte material.
- **Cut-outs:** the driver grille (a field of small holes: loop a circle field over a grid inside the
  oval), a mic socket, a volume wheel slot.
- **Parts:** mic boom (tube along a curve with a capsule tip), wheel (lathe), a logo ring that glows.
- **Deconstruct:** 1 mic, 2 cushions, 3 cup shells, 4 drivers (lathe cones) glow.
- **Watch:** it is a very open shape; from the side it is thin. Choose a three-quarter pose.

## 6. Console or PC box

- Two or three large sheets with a deliberate parting line, a vent field, a front light bar, ports.
  The inside (board, fan as a lathe with blades as instanced reshaped boxes, heat sink fins as
  instances) is the interesting half. Keep the outside plain and generic: tower or slab shapes of
  real consoles are distinctive and off limits.

## 7. VR headset

- Front shell (sheet with camera windows), face gasket (a sweep around the face opening, soft
  material), head strap (sweeps), lenses (lathe, glass material with strong clearcoat).
- The Quest's look (white, four corner cameras) is explicitly off limits. Vary the camera count,
  placement and the front's shape.

## 8. Arcade stick

- A box case (two sheets, a top panel with eight button holes and a stick hole, a tilted wrist
  slope), a lever (lathe shaft and ball or bat top), buttons (the controller's `roundButton`, larger,
  with a rim ring), a gate under the lever. Deconstruct like the controller. A good second object
  because it reuses almost everything.
