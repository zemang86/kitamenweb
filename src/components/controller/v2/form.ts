// The controller's FORM: its plan outline, how thick it is where, and where the cut-outs go.
// Our own design on purpose (no DualSense / Xbox / Switch likeness, see research-3d-assets.md §IP).
// Units: the body is about 6.3 wide. x = left/right, y = up the face, z = out of the face.
//
// Ergonomics, in three moves:
//   1. the handles are round in section and swell at the BACK, where the palm sits
//   2. the handles sweep backwards (`bend`), so the face tips towards the thumbs
//   3. the face is crowned, and each stick sits in a shallow dish

import { buildSheet, type Field, type Sheet } from "./sheet";

const clamp01 = (v: number) => Math.min(1, Math.max(0, v));
/** smoothstep that also works with a > b (falling edge) */
const sstep = (a: number, b: number, x: number) => {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
const smin = (a: number, b: number, k: number) => {
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k * 0.25;
};
const smax = (a: number, b: number, k: number) => -smin(-a, -b, k);
const circle = (x: number, y: number, cx: number, cy: number, r: number) => Math.hypot(x - cx, y - cy) - r;
const rbox = (x: number, y: number, cx: number, cy: number, hx: number, hy: number, r: number) => {
  const qx = Math.abs(x - cx) - hx + r;
  const qy = Math.abs(y - cy) - hy + r;
  return Math.min(Math.max(qx, qy), 0) + Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) - r;
};
/** a capsule whose radius goes from ra at a to rb at b */
const taper = (x: number, y: number, ax: number, ay: number, ra: number, bx: number, by: number, rb: number) => {
  const dx = bx - ax;
  const dy = by - ay;
  const t = clamp01(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy));
  return Math.hypot(x - ax - dx * t, y - ay - dy * t) - (ra + (rb - ra) * t);
};

// --- layout (one place, so the holes and the parts that sit in them can't drift apart) ---
export const STICK = { x: 1.05, y: -0.45, hole: 0.44 };
export const DPAD = { x: -2.05, y: 0.3, arm: 0.4, half: 0.13, gap: 0.045 };
export const FACE = { x: 2.05, y: 0.3, spread: 0.34, r: 0.15, hole: 0.178 };
export const PILL = { x: 1.3, y: 0.62, hx: 0.15, hy: 0.065 };
export const LOGO = { x: 0, y: 0.5, hx: 0.92, hy: 0.33 };
export const SHOULDER = { x: 2.05, y: 1.45, hx: 0.56, hy: 0.5 };
export const BOSSES: [number, number][] = [
  [-1.15, 0.95],
  [1.15, 0.95],
  [-0.4, -0.8],
  [0.4, -0.8],
];
export const WALL = 0.07;
export const BOARD_Z = -0.12; // top of the circuit board
export const BOARD_T = 0.05;
const BOUNDS: [number, number, number, number] = [-3.5, -3.0, 3.5, 1.6];

// --- outline ---
const handle = (ax: number, y: number) => taper(ax, y, 2.15, 0.2, 0.98, 2.66, -2.0, 0.62);
export const outline: Field = (x, y) => {
  const ax = Math.abs(x);
  let d = rbox(ax, y, 0, 0, 2.5, 1.25, 0.85);
  d = smax(d, -circle(ax, y, 0, -4.1, 3.05), 0.3); // the arch between the handles
  d = smax(d, -circle(ax, y, 0, 3.45, 2.3), 0.3); // a shallow dip in the top edge
  return smin(d, handle(ax, y), 0.7);
};

// --- thickness ---
const EDGE = 0.75; // how far in from the rim the face keeps curving
const SQUARE = 2.3; // 2 = a quarter circle; higher = flatter face, tighter edge
const dome = (u: number) => Math.pow(1 - Math.pow(1 - u, SQUARE), 1 / SQUARE);
const palm = (x: number, y: number) => sstep(0.05, -0.55, handle(Math.abs(x), y)) * sstep(0.5, -0.9, y);
const dish = (x: number, y: number) => 0.05 * sstep(0.82, STICK.hole, Math.hypot(Math.abs(x) - STICK.x, y - STICK.y));
const topH = (x: number, y: number) => 0.42 - 0.012 * x * x + 0.05 * palm(x, y) - dish(x, y);
const botH = (x: number, y: number) => 0.5 + 0.4 * palm(x, y);
const lifted = (h: Field, wall: number): Field => (x, y) => {
  const d = outline(x, y) + wall;
  return d >= 0 ? 0 : Math.max(0, (h(x, y) - wall) * dome(clamp01(-d / (EDGE - wall))));
};
const topOuter = lifted(topH, 0);
const topInner = lifted(topH, WALL);
const botOuter = lifted(botH, 0);
const botInner = lifted(botH, WALL);
/** The handles sweep backwards below the face. */
export const bend: Field = (_x, y) => {
  const s = clamp01((-0.1 - y) / 2.6);
  return -0.62 * s * s;
};

/** z of the finished surfaces, for seating parts. */
export const faceZ: Field = (x, y) => topOuter(x, y) + bend(x, y);
export const backZ: Field = (x, y) => -botOuter(x, y) + bend(x, y);
export const faceInnerZ: Field = (x, y) => topInner(x, y) + bend(x, y);
export const backInnerZ: Field = (x, y) => -botInner(x, y) + bend(x, y);

// --- cut-outs ---
const shoulder = (ax: number, y: number) => rbox(ax, y, SHOULDER.x, SHOULDER.y, SHOULDER.hx, SHOULDER.hy, 0.1);
/** The grip panel's window: the lower handle, a constant margin in from the rim. Same on both shells. */
const grip = (ax: number, y: number) =>
  smax(outline(ax, y) + 0.2, taper(ax, y, 2.36, -1.0, 0.5, 2.66, -2.0, 0.5), 0.12);
const topHoles: Field = (x, y) => {
  const ax = Math.abs(x);
  let d = circle(ax, y, STICK.x, STICK.y, STICK.hole);
  const L = DPAD.arm + DPAD.gap;
  const w = DPAD.half + DPAD.gap;
  d = Math.min(d, rbox(x, y, DPAD.x, DPAD.y, L, w, 0.05), rbox(x, y, DPAD.x, DPAD.y, w, L, 0.05));
  d = Math.min(d, faceButtons(x, y));
  d = Math.min(d, rbox(ax, y, PILL.x, PILL.y, PILL.hx, PILL.hy, PILL.hy));
  d = Math.min(d, rbox(x, y, LOGO.x, LOGO.y, LOGO.hx, LOGO.hy, 0.1));
  return Math.min(d, shoulder(ax, y), grip(ax, y));
};
function faceButtons(x: number, y: number) {
  const s = FACE.spread;
  return Math.min(
    circle(x, y, FACE.x, FACE.y + s, FACE.hole),
    circle(x, y, FACE.x + s, FACE.y, FACE.hole),
    circle(x, y, FACE.x, FACE.y - s, FACE.hole),
    circle(x, y, FACE.x - s, FACE.y, FACE.hole),
  );
}
const botHoles: Field = (x, y) => {
  const ax = Math.abs(x);
  let d = Math.min(shoulder(ax, y), grip(ax, y));
  for (const [bx, by] of BOSSES) d = Math.min(d, circle(x, y, bx, by, 0.06)); // screw holes
  for (let i = -3; i <= 3; i++) d = Math.min(d, rbox(x, y, i * 0.15, 0.28, 0.034, 0.24, 0.034)); // vent
  return d;
};

const RIM = { dist: outline, t: WALL, falloff: 0.5 };

export const topShell = (cell: number): Sheet =>
  buildSheet({
    domain: (x, y) => Math.max(outline(x, y), -topHoles(x, y)),
    bounds: BOUNDS,
    cell,
    outer: topOuter,
    inner: topInner,
    rim: RIM,
    bend,
  });

export const bottomShell = (cell: number): Sheet =>
  buildSheet({
    domain: (x, y) => Math.max(outline(x, y), -botHoles(x, y)),
    bounds: BOUNDS,
    cell,
    outer: botOuter,
    inner: botInner,
    rim: RIM,
    bend,
    side: -1,
  });

/** A rubber grip panel: the piece of shell that fills one grip window. sx = -1 left, 1 right. */
export const gripPanel = (sx: 1 | -1, side: 1 | -1, cell: number): Sheet =>
  buildSheet({
    domain: (x, y) => grip(Math.abs(x), y) + 0.014,
    bounds: sx > 0 ? [1.5, -2.9, 3.45, -0.2] : [-3.45, -2.9, -1.5, -0.2],
    cell,
    outer: side > 0 ? topOuter : botOuter,
    inner: side > 0 ? topInner : botInner,
    rim: RIM,
    bend,
    side,
    wireStep: 4,
  });

/** The circuit board: a flat plate cut to follow the inside of the case. */
export const board = (cell: number): Sheet =>
  buildSheet({
    domain: (x, y) => {
      let d = Math.max(outline(x, y) + 0.36, rbox(x, y, 0, 0.02, 2.4, 1.0, 0.3));
      for (const [bx, by] of BOSSES) d = Math.max(d, -circle(x, y, bx, by, 0.05));
      return d;
    },
    bounds: [-2.7, -1.3, 2.7, 1.3],
    cell,
    outer: () => BOARD_Z,
    inner: () => BOARD_Z - BOARD_T,
    wireStep: 4,
  });

/** The d-pad: one moulded cross with rounded shoulders and a dished middle. Origin = the face. */
export const dpadCap = (cell: number): Sheet => {
  const d: Field = (x, y) =>
    smin(rbox(x, y, 0, 0, DPAD.arm, DPAD.half, 0.05), rbox(x, y, 0, 0, DPAD.half, DPAD.arm, 0.05), 0.05);
  return buildSheet({
    domain: d,
    bounds: [-0.5, -0.5, 0.5, 0.5],
    cell,
    outer: (x, y) => 0.02 + 0.075 * dome(clamp01(-d(x, y) / 0.07)) - 0.03 * sstep(0.3, 0, Math.hypot(x, y)),
    inner: () => -0.14,
    wireStep: 6,
  });
};
