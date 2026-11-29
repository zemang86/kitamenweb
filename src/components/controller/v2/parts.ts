// The small parts: turned (lathe) sticks and buttons, sculpted triggers, screw posts, plus the
// quad-style wireframe used by the lab's wireframe view.

import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";

type RZ = [r: number, z: number];

/** Spin a profile (radius, height) around the z axis. Profile runs bottom to top. */
const turn = (pts: RZ[], segments: number) =>
  new THREE.LatheGeometry(
    pts.map(([r, z]) => new THREE.Vector2(Math.max(0, r), z)),
    segments,
  ).rotateX(Math.PI / 2);

const spline = (pts: RZ[], n: number): RZ[] =>
  new THREE.SplineCurve(pts.map(([r, z]) => new THREE.Vector2(r, z))).getPoints(n).map((p) => [p.x, p.y]);

/** Thumbstick cap: concave top, raised lip, undercut. Top of the lip is at z = 0.33. */
export const stickCap = (segments: number, rings = 56) =>
  turn(
    spline(
      [
        [0.105, -0.16],
        [0.16, -0.145],
        [0.28, -0.125],
        [0.355, -0.1],
        [0.388, -0.058],
        [0.39, -0.018],
        [0.372, 0.014],
        [0.335, 0.028],
        [0.27, 0.012],
        [0.15, -0.01],
        [0, -0.02],
      ],
      rings,
    ),
    segments,
  ).translate(0, 0, 0.3);

export const stickStem = (segments: number) =>
  new THREE.CylinderGeometry(0.105, 0.13, 0.42, segments, 1, true).rotateX(Math.PI / 2).translate(0, 0, -0.05);

/** The dome the stick pivots on, seen through the hole in the face. */
export const stickBall = (segments: number) =>
  new THREE.SphereGeometry(0.4, segments, Math.round(segments / 3), 0, Math.PI * 2, 0, Math.PI / 2)
    .rotateX(Math.PI / 2)
    .translate(0, 0, -0.42);

/** A round button: straight skirt, rounded shoulder, domed top. Sits in z -depth..height. */
export const roundButton = (r: number, depth: number, height: number, segments: number) => {
  const bevel = r * 0.28;
  const pts: RZ[] = [
    [r, -depth],
    [r, height - bevel],
  ];
  for (let i = 1; i <= 8; i++) {
    const a = (i / 8) * (Math.PI / 2);
    pts.push([r - bevel + bevel * Math.cos(a), height - bevel + bevel * Math.sin(a)]);
  }
  for (let i = 1; i <= 8; i++) {
    const t = i / 8;
    pts.push([(r - bevel) * (1 - t), height + r * 0.12 * (1 - (1 - t) * (1 - t))]);
  }
  return turn(pts, segments);
};

/** RoundedBox is not indexed, so reshaping it would leave facets. Weld it and smooth it again. */
const resmooth = (geo: THREE.BufferGeometry) => {
  geo.deleteAttribute("normal");
  geo.deleteAttribute("uv");
  const g = mergeVertices(geo, 1e-4);
  g.computeVertexNormals();
  return g;
};
const reshape = (geo: THREE.BufferGeometry, fn: (p: THREE.Vector3) => void) => {
  const pos = geo.getAttribute("position");
  const p = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    fn(p.fromBufferAttribute(pos, i));
    pos.setXYZ(i, p.x, p.y, p.z);
  }
  return resmooth(geo);
};

/** Trigger: a pill-section paddle that narrows downwards, with a finger scoop. y = outwards.
 *  Its UVs run v = z - y, so a ribbed texture wraps from the top, over the finger face, to the lip
 *  as unbroken horizontal ribs. */
export const trigger = (detail: number) => {
  const geo = triggerBody(detail);
  const pos = geo.getAttribute("position");
  const uv = new Float32Array(pos.count * 2);
  for (let i = 0; i < pos.count; i++) {
    uv[i * 2] = pos.getX(i);
    uv[i * 2 + 1] = pos.getZ(i) - pos.getY(i);
  }
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  return geo;
};
const triggerBody = (detail: number) =>
  reshape(new RoundedBoxGeometry(1.04, 0.4, 0.62, Math.round(7 * detail), 0.195), (p) => {
    const down = Math.min(1, Math.max(0, -p.z / 0.31)); // 0 at the middle, 1 at the lower end
    p.x *= 1 - 0.16 * down;
    const across = 1 - (p.x / 0.6) ** 2;
    if (p.y > 0) p.y += 0.08 * down * down - 0.06 * (1 - (p.z / 0.31) ** 2) * across;
    p.y += 0.05 * down; // the lower end kicks outwards a touch
  });

/** Bumper: a low bar whose top falls away towards the edge, following the face. */
export const bumper = (detail: number) =>
  reshape(new RoundedBoxGeometry(1.04, 0.34, 0.27, Math.round(5 * detail), 0.11), (p) => {
    if (p.z > 0) p.z -= 0.22 * Math.max(0, p.y + 0.05) + 0.03 * (p.x / 0.52) ** 2;
  });

export const pill = (hx: number, r: number) =>
  new THREE.CapsuleGeometry(r, (hx - r) * 2, 8, 20).rotateZ(Math.PI / 2).scale(1, 1, 0.7);

/** A screw post (a tube), from z = 0 up to z = h. */
export const post = (h: number) => {
  const ro = 0.105;
  const ri = 0.045;
  const b = 0.012;
  return turn(
    [
      [ro, 0],
      [ro, h - b],
      [ro - b, h],
      [ri + b, h],
      [ri, h - b],
      [ri, 0],
    ],
    24,
  );
};

/** Trigger texture: horizontal ribs (flat-topped ridges, narrow grooves), used as a bump map. */
export function ribBump(ribsPerUnit: number) {
  const c = document.createElement("canvas");
  c.width = 4;
  c.height = 64;
  const g = c.getContext("2d")!;
  for (let y = 0; y < 64; y++) {
    const h = Math.pow(0.5 - 0.5 * Math.cos((y / 64) * Math.PI * 2), 0.55);
    const v = Math.round(h * 255);
    g.fillStyle = `rgb(${v},${v},${v})`;
    g.fillRect(0, y, 4, 1);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(1, ribsPerUnit);
  return t;
}

/** Rubber grip texture: a fine dot grid, used as a bump map. */
export function dotBump() {
  const c = document.createElement("canvas");
  c.width = c.height = 64;
  const g = c.getContext("2d")!;
  g.fillStyle = "#000";
  g.fillRect(0, 0, 64, 64);
  const grad = g.createRadialGradient(32, 32, 0, 32, 32, 22);
  grad.addColorStop(0, "#fff");
  grad.addColorStop(0.6, "#bbb");
  grad.addColorStop(1, "#000");
  g.fillStyle = grad;
  g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(13, 13);
  return t;
}

/** Wireframe without the diagonals: where two triangles make a quad, the edge they share is
 *  dropped, so a part reads as the grid it was modelled on rather than a mess of triangles. */
export function quadWire(geo: THREE.BufferGeometry) {
  const pos = geo.getAttribute("position");
  const idx = geo.getIndex();
  const count = idx ? idx.count : pos.count;
  // weld by position: hard edges and lathe seams duplicate their vertices
  const weld = new Int32Array(pos.count);
  const seen = new Map<string, number>();
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i < pos.count; i++) {
    const key = `${Math.round(pos.getX(i) * 1e4)},${Math.round(pos.getY(i) * 1e4)},${Math.round(pos.getZ(i) * 1e4)}`;
    let id = seen.get(key);
    if (id === undefined) {
      id = pts.length;
      seen.set(key, id);
      pts.push(new THREE.Vector3().fromBufferAttribute(pos, i));
    }
    weld[i] = id;
  }
  type Edge = { a: number; b: number; uses: number; longest: number; across: number[] };
  const edges = new Map<number, Edge>();
  const M = pts.length;
  for (let t = 0; t < count; t += 3) {
    const v = [0, 1, 2].map((k) => weld[idx ? idx.getX(t + k) : t + k]);
    if (v[0] === v[1] || v[1] === v[2] || v[2] === v[0]) continue;
    const len = [0, 1, 2].map((k) => pts[v[k]].distanceTo(pts[v[(k + 1) % 3]]));
    const max = Math.max(...len);
    for (let k = 0; k < 3; k++) {
      const a = Math.min(v[k], v[(k + 1) % 3]);
      const b = Math.max(v[k], v[(k + 1) % 3]);
      let e = edges.get(a * M + b);
      if (!e) edges.set(a * M + b, (e = { a, b, uses: 0, longest: 0, across: [] }));
      e.uses++;
      if (len[k] >= max * 0.999) e.longest++;
      e.across.push(v[(k + 2) % 3]);
    }
  }
  const out: number[] = [];
  for (const e of edges.values()) {
    if (e.uses === 2 && e.longest === 2) {
      // a true quad diagonal is about as long as the quad's other diagonal
      const ratio = pts[e.across[0]].distanceTo(pts[e.across[1]]) / pts[e.a].distanceTo(pts[e.b]);
      if (ratio > 0.6 && ratio < 1.67) continue;
    }
    out.push(pts[e.a].x, pts[e.a].y, pts[e.a].z, pts[e.b].x, pts[e.b].y, pts[e.b].z);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(out, 3));
  return g;
}
