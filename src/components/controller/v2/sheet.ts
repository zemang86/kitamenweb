// A "sheet" is a moulded-plastic wall: an outer face, an inner face a wall-thickness away, and the
// walls that join them at the rim and around every cut-out. That is what makes the controller's case
// read as a hollow moulding instead of a solid block.
//
// How: the part's plan view is a 2D signed-distance field (negative = plastic). Marching squares
// turns it into a flat triangle mesh whose edges follow the outline and the holes exactly. Each
// vertex is then lifted twice, once by the outer height field and once by the inner one, and every
// boundary edge gets a wall quad between the two. One topology, three surfaces, watertight.

import * as THREE from "three";

export type Field = (x: number, y: number) => number;

export type SheetSpec = {
  /** Plan view. Negative inside the plastic. Must be positive along `bounds`. */
  domain: Field;
  bounds: [x0: number, y0: number, x1: number, y1: number];
  /** Grid size. Smaller = more triangles. */
  cell: number;
  /** z of the outer face and of the inner face (before `side` and `bend`). outer >= inner. */
  outer: Field;
  inner: Field;
  /** Near the outline the inner face is pulled inwards by `t`, so the rim is a flat lip of real
   *  width (the parting line of a moulding) instead of a knife edge. `dist` is the outline's field. */
  rim?: { dist: Field; t: number; falloff: number };
  /** Added to z after everything else (the handles sweep backwards). */
  bend?: Field;
  /** -1 mirrors the sheet in z: the bottom half of the case. */
  side?: 1 | -1;
  /** Draw every n-th grid line in the wireframe. */
  wireStep?: number;
};

export type Sheet = {
  geometry: THREE.BufferGeometry;
  /** Quad-style wireframe: grid lines draped over the outer face, plus every edge loop. */
  wire: THREE.BufferGeometry;
  /** Edge loops only (outline and cut-outs), for the blueprint lines. */
  rims: THREE.BufferGeometry;
  /** The same loops as point lists, longest first. */
  loops: THREE.Vector3[][];
  triangles: number;
};

const clamp01 = (v: number) => Math.min(1, Math.max(0, v));

export function buildSheet(s: SheetSpec): Sheet {
  const [x0, y0, x1, y1] = s.bounds;
  const c = s.cell;
  const nx = Math.ceil((x1 - x0) / c);
  const ny = Math.ceil((y1 - y0) / c);
  const W = nx + 1;
  const side = s.side ?? 1;

  // --- field on the grid ---
  const f = new Float32Array(W * (ny + 1));
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      let v = s.domain(x0 + i * c, y0 + j * c);
      if (i === 0 || j === 0 || i === nx || j === ny) v = Math.max(v, 1e-3); // loops always close
      f[j * W + i] = v === 0 ? -1e-6 : v;
    }

  // --- 2D vertices: grid nodes inside, plus one where the outline crosses a grid edge ---
  const px: number[] = [];
  const py: number[] = [];
  const nodeId = new Int32Array(f.length).fill(-1);
  const hId = new Int32Array(f.length).fill(-1); // crossing on (i,j)-(i+1,j)
  const vId = new Int32Array(f.length).fill(-1); // crossing on (i,j)-(i,j+1)
  const node = (i: number, j: number) => {
    const k = j * W + i;
    if (nodeId[k] < 0) {
      nodeId[k] = px.length;
      px.push(x0 + i * c);
      py.push(y0 + j * c);
    }
    return nodeId[k];
  };
  const e = c * 0.2;
  const cross = (i: number, j: number, horizontal: boolean) => {
    const k = j * W + i;
    const ids = horizontal ? hId : vId;
    if (ids[k] >= 0) return ids[k];
    const a = f[k];
    const b = f[horizontal ? k + 1 : k + W];
    const t = Math.min(0.999, Math.max(0.001, a / (a - b)));
    let x = x0 + (i + (horizontal ? t : 0)) * c;
    let y = y0 + (j + (horizontal ? 0 : t)) * c;
    // one Newton step onto the true outline: circles come out round, not faceted by the grid
    const v = s.domain(x, y);
    const gx = (s.domain(x + e, y) - s.domain(x - e, y)) / (2 * e);
    const gy = (s.domain(x, y + e) - s.domain(x, y - e)) / (2 * e);
    const g2 = gx * gx + gy * gy;
    if (g2 > 0.25 && g2 < 4) {
      const dx = (-v * gx) / g2;
      const dy = (-v * gy) / g2;
      if (Math.hypot(dx, dy) < c * 0.5) {
        x += dx;
        y += dy;
      }
    }
    ids[k] = px.length;
    px.push(x);
    py.push(y);
    return ids[k];
  };

  // --- marching squares ---
  const tris: number[] = []; // flat (2D) triangles, counter-clockwise seen from +z
  const edges: number[] = []; // boundary edges a→b, plastic on the left
  const poly: number[] = [];
  const cut: number[] = []; // 0 = grid node, 1 = crossing where we leave the plastic, 2 = where we enter
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < nx; i++) {
      const k = j * W + i;
      const in0 = f[k] < 0;
      const in1 = f[k + 1] < 0;
      const in2 = f[k + W + 1] < 0;
      const in3 = f[k + W] < 0;
      if (!in0 && !in1 && !in2 && !in3) continue;
      if (in0 && in1 && in2 && in3) {
        const a = node(i, j);
        const b = node(i + 1, j);
        const cc = node(i + 1, j + 1);
        const d = node(i, j + 1);
        tris.push(a, b, cc, a, cc, d);
        continue;
      }
      poly.length = 0;
      cut.length = 0;
      const push = (id: number, kind: number) => {
        poly.push(id);
        cut.push(kind);
      };
      if (in0) push(node(i, j), 0);
      if (in0 !== in1) push(cross(i, j, true), in0 ? 1 : 2);
      if (in1) push(node(i + 1, j), 0);
      if (in1 !== in2) push(cross(i + 1, j, false), in1 ? 1 : 2);
      if (in2) push(node(i + 1, j + 1), 0);
      if (in2 !== in3) push(cross(i, j + 1, true), in2 ? 1 : 2);
      if (in3) push(node(i, j + 1), 0);
      if (in3 !== in0) push(cross(i, j, false), in3 ? 1 : 2);
      for (let m = 1; m < poly.length - 1; m++) tris.push(poly[0], poly[m], poly[m + 1]);
      for (let m = 0; m < poly.length; m++) {
        const n = (m + 1) % poly.length;
        if (cut[m] === 1 && cut[n] === 2) edges.push(poly[m], poly[n]);
      }
    }

  // --- lift to 3D: outer face [0,N), inner face [N,2N), then wall vertices ---
  const N = px.length;
  const pos: number[] = new Array(N * 6);
  const uv: number[] = new Array(N * 4);
  const bend = s.bend ?? (() => 0);
  for (let v = 0; v < N; v++) {
    const x = px[v];
    const y = py[v];
    pos[v * 3] = x;
    pos[v * 3 + 1] = y;
    pos[v * 3 + 2] = side * s.outer(x, y) + bend(x, y);
    let xi = x;
    let yi = y;
    if (s.rim) {
      const d = s.rim.dist(x, y);
      const k = s.rim.t * clamp01(1 + d / s.rim.falloff);
      if (k > 0) {
        const h = 0.01;
        const gx = s.rim.dist(x + h, y) - s.rim.dist(x - h, y);
        const gy = s.rim.dist(x, y + h) - s.rim.dist(x, y - h);
        const g = Math.hypot(gx, gy) || 1;
        xi -= (gx / g) * k;
        yi -= (gy / g) * k;
      }
    }
    const o = (N + v) * 3;
    pos[o] = xi;
    pos[o + 1] = yi;
    pos[o + 2] = side * s.inner(xi, yi) + bend(xi, yi);
    uv[v * 2] = x;
    uv[v * 2 + 1] = y;
    uv[(N + v) * 2] = xi;
    uv[(N + v) * 2 + 1] = yi;
  }

  const index: number[] = [];
  const flip = side < 0;
  const tri = (a: number, b: number, cc: number) => (flip ? index.push(a, cc, b) : index.push(a, b, cc));
  for (let t = 0; t < tris.length; t += 3) {
    tri(tris[t], tris[t + 1], tris[t + 2]); // outer face
    tri(N + tris[t], N + tris[t + 2], N + tris[t + 1]); // inner face looks the other way
  }
  // walls: their own vertices, so the edge between a face and its wall stays crisp
  const wallOf = new Map<number, number>();
  const wall = (v: number) => {
    let w = wallOf.get(v);
    if (w === undefined) {
      w = pos.length / 3;
      wallOf.set(v, w);
      pos.push(pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]);
      const o = (N + v) * 3;
      pos.push(pos[o], pos[o + 1], pos[o + 2]);
      uv.push(px[v], py[v], px[v], py[v]);
    }
    return w;
  };
  for (let m = 0; m < edges.length; m += 2) {
    const a = wall(edges[m]);
    const b = wall(edges[m + 1]);
    tri(a, b + 1, b);
    tri(a, a + 1, b + 1);
  }

  const position = new THREE.Float32BufferAttribute(pos, 3);
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", position);
  geometry.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geometry.setIndex(index);
  geometry.computeVertexNormals();

  // --- line sets (they share the mesh's vertex buffer) ---
  const rimIdx: number[] = [];
  for (let m = 0; m < edges.length; m += 2) rimIdx.push(edges[m], edges[m + 1], N + edges[m], N + edges[m + 1]);
  const wireIdx = rimIdx.slice();
  const step = s.wireStep ?? 3;
  for (let j = 0; j <= ny; j++)
    for (let i = 0; i <= nx; i++) {
      const k = j * W + i;
      const here = f[k] < 0;
      if (j % step === 0 && i < nx) {
        const there = f[k + 1] < 0;
        if (here && there) wireIdx.push(nodeId[k], nodeId[k + 1]);
        else if (here !== there && hId[k] >= 0) wireIdx.push(here ? nodeId[k] : nodeId[k + 1], hId[k]);
      }
      if (i % step === 0 && j < ny) {
        const there = f[k + W] < 0;
        if (here && there) wireIdx.push(nodeId[k], nodeId[k + W]);
        else if (here !== there && vId[k] >= 0) wireIdx.push(here ? nodeId[k] : nodeId[k + W], vId[k]);
      }
    }
  const lines = (idx: number[]) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", position);
    g.setIndex(idx);
    return g;
  };

  // --- loops as point lists ---
  const next = new Map<number, number>();
  for (let m = 0; m < edges.length; m += 2) next.set(edges[m], edges[m + 1]);
  const loops: THREE.Vector3[][] = [];
  const seen = new Set<number>();
  for (const start of next.keys()) {
    if (seen.has(start)) continue;
    const loop: THREE.Vector3[] = [];
    let v: number | undefined = start;
    while (v !== undefined && !seen.has(v)) {
      seen.add(v);
      loop.push(new THREE.Vector3(pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]));
      v = next.get(v);
    }
    if (loop.length > 2) loops.push(loop);
  }
  const length = (l: THREE.Vector3[]) => l.reduce((sum, p, i) => sum + p.distanceTo(l[(i + 1) % l.length]), 0);
  loops.sort((a, b) => length(b) - length(a));

  return { geometry, wire: lines(wireIdx), rims: lines(rimIdx), loops, triangles: index.length / 3 };
}
