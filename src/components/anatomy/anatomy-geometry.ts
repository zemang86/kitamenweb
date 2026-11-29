// Shared by the server-rendered diagram (EventAnatomy) and the client stage (AnatomyStage):
// the isometric projection, callout sizes and the leader-line router.

export const VB_W = 820;
export const VB_H = 560;

const C = Math.cos(Math.PI / 6);
const S = 0.5;
const U = 22; // px per world unit
const OX = 370;
const OY = 150;

export type V3 = [number, number, number];
/** World (x right-forward, y left-forward, z up) → screen. */
export const P = ([x, y, z]: V3) => [(x - y) * C * U + OX, (x + y) * S * U - z * U + OY] as const;
export const pts = (vs: V3[]) => vs.map((v) => P(v).map((n) => n.toFixed(1)).join(",")).join(" ");

// Callout plates: JetBrains Mono 11px with 0.08em tracking, so widths are predictable.
const CHAR = 11 * 0.6 + 11 * 0.08;
export const PLATE_H = 22;
export const NAME_X = 10 + 2 * CHAR + 8;
export const plateWidth = (name: string) => Math.round(NAME_X + name.length * CHAR + 10);
/** The house shape (top-left + bottom-right rounded) as a path. */
export const platePath = (w: number, h = PLATE_H, r = 6) => `M${r},0H${w}V${h - r}Q${w},${h} ${w - r},${h}H0V${r}Q0,0 ${r},0Z`;

/** Leader from an anchor to a plate, always in right angles: straight down/up when the plate sits
 *  over or under the anchor, straight across when it sits beside it, otherwise one elbow
 *  (vertical first, then across to the plate's near side). */
export function route(ax: number, ay: number, x: number, y: number, w: number, h = PLATE_H) {
  const f = (n: number) => n.toFixed(1);
  if (ax >= x + 8 && ax <= x + w - 8) return `M${f(ax)},${f(ay)}V${f(ay < y ? y : y + h)}`;
  const side = ax < x ? x : x + w;
  if (ay >= y + 3 && ay <= y + h - 3) return `M${f(ax)},${f(ay)}H${f(side)}`;
  return `M${f(ax)},${f(ay)}V${f(y + h / 2)}H${f(side)}`;
}
