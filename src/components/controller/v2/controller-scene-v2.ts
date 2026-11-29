// Controller v2 (lab): the same "one controller, four services" object as controller-scene.ts,
// rebuilt as a moulded case. The two shells are hollow, with real wall thickness and a cut-out for
// everything that passes through them (see sheet.ts + form.ts). Same contract as v1: PHASES,
// setProgress, drag to orbit, { second, zoom }. New: finishes, a solid-to-wireframe view, stats.
//
//   0.00–0.12  assembled controller turns in
//   0.12–0.32  1 triggers + bumpers lift        → Broadcast
//   0.32–0.52  2 grip panels leave the handles  → Brand activations
//   0.52–0.72  3 sticks, d-pad, buttons rise    → Tournament ops
//   0.72–0.92  4 shells part, core glows        → Gaming setups (PlayPod)

import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";
import * as F from "./form";
import * as P from "./parts";
import type { Sheet } from "./sheet";

const MAGENTA = "#ff007f";
const BASE_FOV = 32;
export const PHASES = [0.12, 0.32, 0.52, 0.72, 0.92] as const;

/** Body is matte, controls are glossy: `rough`/`metal` are the body's. */
export const FINISHES = {
  black: { label: "Black", body: "#17171b", rough: 0.6, metal: 0, key: "#141418", rubber: "#0c0c0f", accent: MAGENTA },
  white: { label: "White", body: "#f3f3f5", rough: 0.66, metal: 0, key: "#141418", rubber: "#1c1c21", accent: MAGENTA },
  silver: { label: "Silver", body: "#b9bcc3", rough: 0.42, metal: 0.9, key: "#101014", rubber: "#17171b", accent: MAGENTA },
  pink: { label: "Pink", body: MAGENTA, rough: 0.62, metal: 0, key: "#f1f1f4", rubber: "#141418", accent: "#f1f1f4" },
} as const;
export type FinishId = keyof typeof FINISHES;

export type ControllerV2Options = {
  /** Second light colour opposite the magenta (rim light, glow, traces, one button). */
  second?: string;
  /** Camera zoom (1 = the homepage framing). */
  zoom?: number;
  /** Zoom once it is fully apart (defaults to `zoom`): close on the whole object, wider for the parts. */
  zoomOpen?: number;
  finish?: FinishId;
  /** 1 = phones, 2 = desktop. Sets the mesh density. */
  detail?: 1 | 2;
  /** Lab: the orbit stays where you leave it, and can go right over the top. */
  freeOrbit?: boolean;
};

export type ControllerV2Handle = {
  /** Resolves when every part has been built (the build is spread over several tasks). */
  ready: Promise<void>;
  setProgress: (p: number) => void;
  setFinish: (id: FinishId) => void;
  /** 0 = solid, 1 = wireframe you can see through (x-ray). The whole object eases between the two;
   *  `instant` skips the ease. */
  setWire: (amount: number, instant?: boolean) => void;
  setOrbit: (yaw: number, pitch: number) => void;
  stats: () => { triangles: number; parts: number; frameMs: number };
  dispose: () => void;
};

/** `lift`: extra travel along z during the last phase (negative = towards the back). */
type Part = { obj: THREE.Object3D; offset: THREE.Vector3; phase: number; lift: number };
type LineKind = "body" | "control" | "core";

const smooth = (x: number) => x * x * (3 - 2 * x);
const window01 = (p: number, a: number, b: number) => smooth(Math.min(1, Math.max(0, (p - a) / (b - a))));
const rgba = (hex: string, a: number) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

// layers: what each render pass draws
const SOLID = 0;
const WIRE = 1;
const EDGES = 2;
const BACKDROP = 3;

/** Dark studio for reflections: a black room lit by softbox strips. */
function studioEnvironment(second?: string) {
  const env = new THREE.Scene();
  env.background = new THREE.Color("#050506");
  const strip = (w: number, h: number, color: string, intensity: number, pos: [number, number, number]) => {
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(intensity), side: THREE.DoubleSide }),
    );
    m.position.set(...pos);
    m.lookAt(0, 0, 0);
    env.add(m);
  };
  strip(10, 0.8, "#ffffff", 2.6, [0, 7, 3]);
  strip(2, 8, "#ffffff", 2.2, [8, 1, 4]);
  strip(9, 5, "#ffffff", 0.5, [-2, 3, 9]); // big soft front fill: gives the matte body its shape
  strip(6, 1.2, MAGENTA, 3.5, [-7, -3, -2]);
  if (second) strip(6, 1.2, second, 3.2, [7, -3, -2]);
  return env;
}

/** The wordmark as a glowing outline (white-hot line, magenta halo), drawn to a texture.
 *  `width` is the logo's width in scene units; the returned size includes the room the glow needs. */
function neonLogo(width: number, px: number, anisotropy: number) {
  const [vx, vy, vw, vh] = LOGO_VIEWBOX.split(" ").map(Number);
  const pad = px * 0.06;
  const k = (px - pad * 2) / vw;
  const c = document.createElement("canvas");
  c.width = px;
  c.height = Math.ceil(vh * k + pad * 2);
  const g = c.getContext("2d")!;
  g.fillStyle = "#000";
  g.fillRect(0, 0, c.width, c.height);
  g.translate(pad, pad);
  g.scale(k, k);
  g.translate(-vx, -vy);
  g.lineJoin = "round";
  const paths = LOGO_PARTS.map((p) => new Path2D(p.d));
  const stroke = (color: string, linePx: number, blurPx: number, glow: string) => {
    g.strokeStyle = color;
    g.lineWidth = linePx / k;
    g.shadowColor = glow;
    g.shadowBlur = blurPx;
    for (const p of paths) g.stroke(p);
  };
  const u = px / 1024;
  stroke(MAGENTA, 5 * u, 26 * u, MAGENTA); // wide halo
  stroke(MAGENTA, 3.4 * u, 10 * u, MAGENTA); // tight glow
  stroke("#fff4fa", 1.5 * u, 3 * u, "#ff8cc6"); // the line itself
  const texture = new THREE.CanvasTexture(c);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = anisotropy;
  const full = (width * px) / (px - pad * 2);
  return { texture, width: full, height: (full * c.height) / c.width };
}

export function createControllerV2(canvas: HTMLCanvasElement, opts: ControllerV2Options = {}): ControllerV2Handle {
  const t0 = performance.now();
  const second = opts.second;
  const detail = opts.detail ?? (Math.min(window.innerWidth, window.innerHeight) < 700 ? 1 : 2);
  const cell = detail === 2 ? 0.034 : 0.052;
  const seg = detail === 2 ? 64 : 40;
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(dpr);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.autoClear = false;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = studioEnvironment(second);
  const envTex = pmrem.fromScene(envScene, 0.02).texture;
  scene.environment = envTex;

  const camera = new THREE.PerspectiveCamera(BASE_FOV, 1, 0.1, 100);
  camera.position.set(0, -0.15, 15); // the handles hang well below the face: look a little lower than v1 did

  const key = new THREE.DirectionalLight(0xffffff, 2.4);
  key.position.set(3, 6, 8);
  const back = new THREE.DirectionalLight(0xffffff, 1.2);
  back.position.set(-5, 4, -6);
  const fill = new THREE.HemisphereLight(0xffffff, 0x30303a, 0.9);
  const rim = new THREE.PointLight(new THREE.Color(MAGENTA), 40, 20, 2);
  rim.position.set(-4, -2, -3);
  scene.add(key, back, fill, rim);
  const rim2 = second ? new THREE.PointLight(new THREE.Color(second), 55, 20, 2) : null;
  if (rim2) {
    rim2.position.set(4.5, -1.5, -3);
    scene.add(rim2);
  }

  // soft glow behind the controller; swells as the core opens
  const glowTex = (() => {
    const c = document.createElement("canvas");
    c.width = c.height = 256;
    const g = c.getContext("2d")!;
    const blob = (cx: number, r: number, hex: string) => {
      const grad = g.createRadialGradient(cx, 128, 0, cx, 128, r);
      grad.addColorStop(0, rgba(hex, 0.55));
      grad.addColorStop(0.45, rgba(hex, 0.14));
      grad.addColorStop(1, rgba(hex, 0));
      g.fillStyle = grad;
      g.fillRect(0, 0, 256, 256);
    };
    if (second) {
      g.globalCompositeOperation = "lighter";
      blob(100, 100, MAGENTA);
      blob(156, 100, second);
    } else blob(128, 128, MAGENTA);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  })();
  const glowMat = new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 });
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(13, 9), glowMat);
  glow.position.set(0, -0.4, -4);
  glow.layers.set(BACKDROP);
  scene.add(glow);

  // --- materials: matte body, glossy controls ---
  const bumpTex = P.dotBump();
  const bodyMat = new THREE.MeshPhysicalMaterial({ roughness: 0.62, metalness: 0 });
  const keyMat = new THREE.MeshPhysicalMaterial({ roughness: 0.14, metalness: 0.05, clearcoat: 1, clearcoatRoughness: 0.05 });
  const padMat = new THREE.MeshStandardMaterial({ roughness: 0.92, bumpMap: bumpTex, bumpScale: 1.4 });
  const capMat = new THREE.MeshStandardMaterial({ roughness: 0.85 });
  const accentMat = new THREE.MeshPhysicalMaterial({ roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.06, emissiveIntensity: 0.35 });
  // triggers (back) and bumpers (front): the grip's dot texture. Satin, not lacquered, or the dots
  // would not catch the light.
  const shoulder = { roughness: 0.4, clearcoat: 0.15, clearcoatRoughness: 0.35, bumpMap: bumpTex, bumpScale: 1.8 };
  const triggerMat = new THREE.MeshPhysicalMaterial({ ...shoulder, emissiveIntensity: 0.12 });
  const bumperMat = new THREE.MeshPhysicalMaterial(shoulder);
  const secondMat = second
    ? new THREE.MeshPhysicalMaterial({ color: second, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.06, emissive: second, emissiveIntensity: 0.25 })
    : keyMat;
  const seamMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(MAGENTA).multiplyScalar(1.6) });
  const plateMat = new THREE.MeshPhysicalMaterial({ color: "#0b0b0d", roughness: 0.2, metalness: 0.6, clearcoat: 1 });
  const pcbMat = new THREE.MeshStandardMaterial({ color: "#101014", roughness: 0.6, metalness: 0.3 });
  const metalMat = new THREE.MeshStandardMaterial({ color: "#8d9099", roughness: 0.35, metalness: 1 });
  const goldMat = new THREE.MeshStandardMaterial({ color: "#d1a52c", roughness: 0.35, metalness: 1 });
  const traceColor = new THREE.Color(second ?? MAGENTA);
  const traceMat = new THREE.MeshStandardMaterial({ color: traceColor, emissive: traceColor, emissiveIntensity: 0.2 });
  // lines
  const edgeMat = new THREE.LineBasicMaterial({ color: MAGENTA, transparent: true, opacity: 0 });
  const wireMats: Record<LineKind, THREE.LineBasicMaterial> = {
    body: new THREE.LineBasicMaterial({ color: "#e6e8ea", transparent: true, opacity: 0.5 }),
    control: new THREE.LineBasicMaterial({ color: second ?? "#e6e8ea", transparent: true, opacity: 0.85 }),
    core: new THREE.LineBasicMaterial({ color: MAGENTA, transparent: true, opacity: 0.85 }),
  };
  // wireframe view: one full-screen quad that scales what is already drawn by (1 - opacity), colour
  // and alpha alike. Fading the finished picture of the solid, rather than every material, keeps
  // the materials opaque and the fade even.
  const fadeMat = new THREE.MeshBasicMaterial({
    color: 0x000000,
    transparent: true,
    opacity: 0,
    depthTest: false,
    depthWrite: false,
    blending: THREE.CustomBlending,
    blendSrc: THREE.ZeroFactor,
    blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.ZeroFactor,
    blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
  });
  const fadeScene = new THREE.Scene();
  const fadeQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fadeMat);
  fadeScene.add(fadeQuad);
  const fadeCamera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const materials: THREE.Material[] = [
    bodyMat, keyMat, padMat, capMat, accentMat, triggerMat, bumperMat, seamMat, plateMat, pcbMat, metalMat, goldMat, traceMat,
    edgeMat, fadeMat, glowMat, ...Object.values(wireMats),
  ];
  if (second) materials.push(secondMat);

  let finish: FinishId = opts.finish ?? "white";
  const applyFinish = () => {
    const f = FINISHES[finish];
    bodyMat.color.set(f.body);
    bodyMat.roughness = f.rough;
    bodyMat.metalness = f.metal;
    keyMat.color.set(f.key);
    bumperMat.color.set(f.key);
    padMat.color.set(f.rubber);
    capMat.color.set(f.rubber);
    accentMat.color.set(f.accent);
    accentMat.emissive.set(f.accent);
    triggerMat.color.set(f.accent);
    triggerMat.emissive.set(f.accent);
  };
  applyFinish();

  // the wordmark as a neon outline, used on the touchpad and on the core's chip
  const neon = neonLogo(1, detail === 2 ? 2048 : 1024, renderer.capabilities.getMaxAnisotropy());
  const neonMat = () => new THREE.MeshBasicMaterial({ map: neon.texture, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false });
  const logoMat = neonMat();
  const chipLogoMat = neonMat(); // its own material: it brightens as the core is revealed
  materials.push(logoMat, chipLogoMat);

  const root = new THREE.Group();
  root.rotation.set(-0.95, -0.35, 0);
  scene.add(root);
  const parts: Part[] = [];
  let triangles = 0;

  /** Give a mesh its blueprint edges and its wireframe. Sheets bring their own line sets; a dense
   *  turned part can pass a coarser copy of itself (`wireOf`) so its wireframe stays readable.
   *  Line sets are worked out once per geometry: the left and right parts share theirs. */
  const lineSets = new Map<THREE.BufferGeometry, { edges: THREE.BufferGeometry; wire: THREE.BufferGeometry }>();
  const dress = <T extends THREE.Mesh>(mesh: T, kind: LineKind, sheet?: Sheet, wireOf?: () => THREE.BufferGeometry): T => {
    const geo = mesh.geometry;
    triangles += (geo.getIndex()?.count ?? geo.getAttribute("position").count) / 3;
    let lines = lineSets.get(geo);
    if (!lines) {
      const coarse = wireOf?.();
      lines = sheet
        ? { edges: sheet.rims, wire: sheet.wire }
        : { edges: new THREE.EdgesGeometry(geo, 28), wire: P.quadWire(coarse ?? geo) };
      coarse?.dispose();
      lineSets.set(geo, lines);
    }
    const edges = new THREE.LineSegments(lines.edges, edgeMat);
    edges.layers.set(EDGES);
    const wire = new THREE.LineSegments(lines.wire, wireMats[kind]);
    wire.layers.set(WIRE);
    mesh.add(edges, wire);
    return mesh;
  };
  const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material, kind: LineKind, at?: [number, number, number], wireOf?: () => THREE.BufferGeometry) => {
    const m = dress(new THREE.Mesh(geo, mat), kind, undefined, wireOf);
    if (at) m.position.set(...at);
    return m;
  };
  const add = <T extends THREE.Object3D>(obj: T, phase: number, offset: [number, number, number], lift = 0): T => {
    root.add(obj);
    obj.userData.home = obj.position.clone();
    parts.push({ obj, offset: new THREE.Vector3(...offset), phase, lift });
    return obj;
  };

  // Extra travel along z while the shells part (phase 4), so parts that left earlier end clear of them.
  const CONTROLS_LIFT = 2.9; // sticks, d-pad, buttons: above the lifted top shell and its logo plate
  const BACK_LIFT = 2.6; // back grip panels: beyond the dropped bottom shell
  const s = F.FACE.spread;

  // The model is built in steps, one per task, so the main thread is never held for long: all of
  // it at once is a few hundred milliseconds on a phone, in the middle of someone's scroll.
  const steps: (() => void)[] = [];
  let top!: THREE.Mesh;
  let rimLoop!: THREE.Vector3[];

  // --- shells: two hollow halves, with a screw post under every screw hole ---
  // A post ends inside the wall, just short of the outside, measured where the wall is nearest
  // (the face slopes, so the middle of the post is not the lowest point above it).
  const around = (x: number, y: number, z: (x: number, y: number) => number) =>
    Array.from({ length: 8 }, (_, i) => z(x + 0.105 * Math.cos((i * Math.PI) / 4), y + 0.105 * Math.sin((i * Math.PI) / 4)));
  steps.push(() => {
    const sheet = F.topShell(cell);
    top = dress(new THREE.Mesh(sheet.geometry, bodyMat), "body", sheet);
    rimLoop = sheet.loops[0].filter((_, i) => i % 2 === 0);
    for (const [x, y] of F.BOSSES) {
      const end = F.BOARD_Z + 0.005;
      top.add(mesh(P.post(Math.min(...around(x, y, F.faceZ)) - 0.015 - end), bodyMat, "body", [x, y, end]));
    }
    add(top, 4, [0, 0, 2.6]);
  });
  steps.push(() => {
    const sheet = F.bottomShell(cell);
    const bottom = dress(new THREE.Mesh(sheet.geometry, bodyMat), "body", sheet);
    for (const [x, y] of F.BOSSES) {
      const start = Math.max(...around(x, y, F.backZ)) + 0.015;
      bottom.add(mesh(P.post(F.BOARD_Z - F.BOARD_T - 0.005 - start), bodyMat, "body", [x, y, start]));
    }
    add(bottom, 4, [0, 0, -1.4]);
  });

  steps.push(() => {
    // seam light on the parting line: stays put (with the core) when the shells part
    const seam = new THREE.Mesh(
      new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rimLoop, true), detail === 2 ? 520 : 320, 0.02, 6, true),
      seamMat,
    );
    root.add(seam);

    // --- core (stays; glows when revealed) ---
    const core = new THREE.Group();
    const boardSheet = F.board(cell * 1.4);
    core.add(dress(new THREE.Mesh(boardSheet.geometry, pcbMat), "core", boardSheet));
    let seed = 7;
    const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 11; i++) {
      const w = 0.7 + rand() * 1.5;
      const t = new THREE.Mesh(new THREE.BoxGeometry(w, 0.024, 0.016), traceMat);
      t.position.set(-1.5 + rand() * 3, -0.82 + i * 0.13, F.BOARD_Z + 0.008);
      core.add(t);
    }
    const chip = mesh(new RoundedBoxGeometry(0.62, 0.62, 0.1, 3, 0.03), plateMat, "core", [0, -0.15, F.BOARD_Z + 0.05]);
    const chipLogo = new THREE.Mesh(new THREE.PlaneGeometry(neon.width * 0.5, neon.height * 0.5), chipLogoMat);
    chipLogo.position.set(0, -0.15, F.BOARD_Z + 0.103);
    core.add(chip, chipLogo);
    // a contact under every button, a socket under each stick, a rumble motor in each handle
    const contact = new THREE.CylinderGeometry(0.11, 0.11, 0.012, 28).rotateX(Math.PI / 2);
    const contactAt: [number, number][] = [
      [F.FACE.x, F.FACE.y + s], [F.FACE.x + s, F.FACE.y], [F.FACE.x, F.FACE.y - s], [F.FACE.x - s, F.FACE.y],
      [F.DPAD.x, F.DPAD.y + 0.27], [F.DPAD.x + 0.27, F.DPAD.y], [F.DPAD.x, F.DPAD.y - 0.27], [F.DPAD.x - 0.27, F.DPAD.y],
    ];
    for (const [x, y] of contactAt) core.add(new THREE.Mesh(contact, goldMat).translateX(x).translateY(y).translateZ(F.BOARD_Z + 0.006));
    const socket = new RoundedBoxGeometry(0.64, 0.64, 0.09, 3, 0.03);
    const can = new THREE.CylinderGeometry(0.2, 0.2, 0.44, seg / 2);
    const weight = new THREE.CylinderGeometry(0.19, 0.19, 0.15, seg / 2, 1, false, 0, Math.PI);
    for (const sx of [-1, 1]) {
      core.add(mesh(socket, metalMat, "core", [sx * F.STICK.x, F.STICK.y, F.BOARD_Z + 0.045]));
      const motor = new THREE.Group();
      motor.add(mesh(can, metalMat, "core"), mesh(weight, accentMat, "core", [0, -0.31, 0]));
      const mx = sx * 2.52;
      const my = -1.5;
      motor.position.set(mx, my, (F.faceInnerZ(mx, my) + F.backInnerZ(mx, my)) / 2);
      motor.rotation.z = sx * 0.23;
      core.add(motor);
    }
    root.add(core);
  });

  // --- 1 · triggers + bumpers (broadcast) ---
  steps.push(() => {
    const trigger = P.trigger(detail);
    for (const sx of [-1, 1])
      add(mesh(trigger, triggerMat, "control", [sx * F.SHOULDER.x, 1.16, -0.34], () => P.trigger(0.5)), 1, [sx * 0.4, 1.3, 0.3]);
  });
  steps.push(() => {
    const bumper = P.bumper(detail);
    for (const sx of [-1, 1])
      add(mesh(bumper, bumperMat, "control", [sx * F.SHOULDER.x, 1.14, 0.17], () => P.bumper(0.6)), 1, [sx * 0.25, 0.8, 0.6]);
  });

  // --- 2 · grip panels: the rubber set into the front and the back of each handle (activations) ---
  steps.push(() => {
    for (const sx of [-1, 1] as const)
      for (const side of [1, -1] as const) {
        const sheet = F.gripPanel(sx, side, cell);
        const panel = dress(new THREE.Mesh(sheet.geometry, padMat), "control", sheet);
        // When the shells part, the panels travel with their own side: the front pair ends just behind
        // the buttons (clear of the lifted top shell), the back pair ends beyond the dropped bottom shell.
        add(panel, 2, [sx * 1.0, -0.75, side > 0 ? 0.95 : -0.7], side > 0 ? CONTROLS_LIFT : -BACK_LIFT);
      }
  });

  // --- 3 · sticks, d-pad, face buttons, menu pills (tournament ops) ---
  steps.push(() => {
    const ball = P.stickBall(seg);
    const stem = P.stickStem(seg / 2);
    const cap = P.stickCap(seg);
    const collarGeo = new THREE.TorusGeometry(F.STICK.hole - 0.025, 0.016, 8, seg);
    for (const sx of [-1, 1]) {
      const x = sx * F.STICK.x;
      const stick = new THREE.Group();
      stick.add(
        mesh(ball, keyMat, "control", undefined, () => P.stickBall(24)),
        mesh(stem, keyMat, "control", undefined, () => P.stickStem(12)),
        mesh(cap, capMat, "control", undefined, () => P.stickCap(24, 16)),
      );
      const collar = new THREE.Mesh(collarGeo, seamMat);
      collar.position.z = -0.035;
      stick.add(collar);
      // seat it on the low side of its well (the face slopes there)
      stick.position.set(x, F.STICK.y, F.faceZ(x, F.STICK.y - F.STICK.hole));
      add(stick, 3, [sx * 0.2, -0.2, 1.7], CONTROLS_LIFT);
    }
  });
  steps.push(() => {
    const dpadSheet = F.dpadCap(detail === 2 ? 0.012 : 0.02);
    const dpad = dress(new THREE.Mesh(dpadSheet.geometry, keyMat), "control", dpadSheet);
    dpad.position.set(F.DPAD.x, F.DPAD.y, F.faceZ(F.DPAD.x, F.DPAD.y));
    add(dpad, 3, [-0.3, 0.2, 1.4], CONTROLS_LIFT);
    const button = P.roundButton(F.FACE.r, 0.14, 0.085, seg);
    [
      [0, s],
      [s, 0],
      [0, -s],
      [-s, 0],
    ].forEach(([x, y], i) => {
      const b = dress(new THREE.Mesh(button, i === 0 ? accentMat : i === 2 ? secondMat : keyMat), "control", undefined, () => P.roundButton(F.FACE.r, 0.14, 0.085, 16));
      b.position.set(F.FACE.x + x, F.FACE.y + y, F.faceZ(F.FACE.x + x, F.FACE.y + y));
      add(b, 3, [0.3 + x, 0.2 + y, 1.4 + i * 0.12], CONTROLS_LIFT);
    });
    const pillGeo = P.pill(F.PILL.hx - 0.02, F.PILL.hy - 0.018);
    for (const sx of [-1, 1]) {
      const x = sx * F.PILL.x;
      add(mesh(pillGeo, keyMat, "control", [x, F.PILL.y, F.faceZ(x, F.PILL.y) - 0.012]), 3, [sx * 0.1, 0.3, 1.2], CONTROLS_LIFT);
    }

    // --- logo plate, seated in its window (rides with the top shell) ---
    const plateZ = F.faceZ(F.LOGO.x, F.LOGO.y) - 0.075;
    const plate = mesh(new RoundedBoxGeometry(F.LOGO.hx * 2 - 0.03, F.LOGO.hy * 2 - 0.03, 0.07, 4, 0.03), plateMat, "body", [F.LOGO.x, F.LOGO.y, plateZ]);
    add(plate, 4, [0, 0.3, 3.2]);
    // the wordmark on it is drawn as a neon outline: light only, so it glows on every finish
    const logo = new THREE.Mesh(new THREE.PlaneGeometry(neon.width * 1.42, neon.height * 1.42), logoMat);
    logo.position.set(F.LOGO.x, F.LOGO.y, plateZ + 0.037);
    add(logo, 4, [0, 0.3, 3.2]);
  });

  // --- sizing (same framing rules as v1: worked out from the stage, canvas may overscan it) ---
  const resize = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    const stage = canvas.parentElement;
    const sw = stage?.clientWidth || w;
    const sh = stage?.clientHeight || h;
    const half = Math.tan(THREE.MathUtils.degToRad(BASE_FOV / 2));
    renderer.setSize(w, h, false);
    camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(half * (h / sh)));
    baseZ = sw / sh < 1 ? 21 : 17;
    camera.position.z = baseZ / (opts.zoom ?? 1);
    const cx = stage ? stage.getBoundingClientRect().left - canvas.getBoundingClientRect().left + sw / 2 : w / 2;
    const fullW = 2 * Math.max(cx, w - cx);
    camera.aspect = fullW / h;
    camera.setViewOffset(fullW, h, fullW / 2 - cx, 0, w, h);
    const stageViewW = 2 * half * (camera.position.z - glow.position.z) * (sw / sh);
    glow.scale.x = Math.min(1, (stageViewW * 0.96) / 13);
    dirty = true;
    kick(); // setSize clears the canvas: draw again even if nothing is moving
  };
  let baseZ = 17;
  let wheelZoom = 1;
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);

  // --- pointer: hover tilts, drag orbits ---
  const tilt = new THREE.Vector2();
  const tiltNow = new THREE.Vector2();
  const orbit = new THREE.Vector2(); // x = yaw, y = pitch (radians)
  const orbitNow = new THREE.Vector2();
  const ORBIT_REST_MS = 1600;
  const PITCH = opts.freeOrbit ? 2.4 : 0.9;
  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  let releasedAt = 0;
  const host = canvas.parentElement ?? canvas;
  const onDown = (e: PointerEvent) => {
    if (e.pointerType === "mouse" && e.button !== 0) return;
    // controls laid over the stage (finish, wireframe) are not a drag: capturing the pointer here
    // would also swallow their click
    if (e.target instanceof Element && e.target.closest("button, a, input, [data-no-orbit]")) return;
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    host.setPointerCapture(e.pointerId);
    host.dataset.dragging = "";
    host.dataset.orbited = "";
    if (e.pointerType === "mouse") e.preventDefault();
    kick();
  };
  const onUp = (e: PointerEvent) => {
    if (!dragging) return;
    dragging = false;
    releasedAt = performance.now();
    if (host.hasPointerCapture(e.pointerId)) host.releasePointerCapture(e.pointerId);
    delete host.dataset.dragging;
    if (!opts.freeOrbit) {
      const turns = Math.round(orbit.x / (Math.PI * 2)) * Math.PI * 2;
      orbit.x -= turns;
      orbitNow.x -= turns;
    }
    kick();
  };
  const onMove = (e: PointerEvent) => {
    if (dragging) {
      orbit.x += (e.clientX - lastX) * 0.008;
      orbit.y = Math.min(PITCH, Math.max(-PITCH, orbit.y + (e.clientY - lastY) * 0.006));
      lastX = e.clientX;
      lastY = e.clientY;
      kick();
      return;
    }
    const r = host.getBoundingClientRect();
    tilt.set(((e.clientX - r.left) / r.width) * 2 - 1, ((e.clientY - r.top) / r.height) * 2 - 1);
    kick();
  };
  const onLeave = () => {
    tilt.set(0, 0);
    kick();
  };
  host.addEventListener("pointermove", onMove, { passive: true });
  host.addEventListener("pointerleave", onLeave);
  host.addEventListener("pointerdown", onDown);
  host.addEventListener("pointerup", onUp);
  host.addEventListener("pointercancel", onUp);
  // lab only: the wheel zooms (on the site the wheel must keep scrolling the page)
  const onWheel = (e: WheelEvent) => {
    e.preventDefault();
    wheelZoom = Math.min(2.4, Math.max(0.6, wheelZoom * Math.exp(-e.deltaY * 0.0012)));
    dirty = true;
    kick();
  };
  if (opts.freeOrbit) host.addEventListener("wheel", onWheel, { passive: false });

  // --- state → pose ---
  let progress = 0;
  let shown = 0;
  let dirty = true;
  let edgeOpacity = 0;
  let glowOpacity = 0.5;
  const pose = (p: number) => {
    root.rotation.y = -0.6 + window01(p, 0, PHASES[0]) * 0.35 + p * 0.25 + tiltNow.x * 0.12 + orbitNow.x;
    root.rotation.x = -0.95 + tiltNow.y * 0.08 + window01(p, PHASES[3], PHASES[4]) * 0.15 + orbitNow.y;
    const coreK = window01(p, PHASES[3], PHASES[4]);
    for (const { obj, offset, phase, lift } of parts) {
      const k = window01(p, PHASES[phase - 1], PHASES[phase]);
      obj.position.copy(obj.userData.home as THREE.Vector3).addScaledVector(offset, k);
      obj.position.z += lift * coreK;
    }
    traceMat.emissiveIntensity = 0.2 + coreK * 2.2;
    chipLogoMat.color.setScalar(0.55 + coreK * 0.75);
    accentMat.emissiveIntensity = 0.35 + coreK * 0.5;
    rim.intensity = 40 + coreK * 60;
    if (rim2) rim2.intensity = 55 + coreK * 60;
    glowOpacity = 0.45 + coreK * 0.45;
    edgeOpacity = window01(p, PHASES[0], PHASES[4]) * 0.55;
    const z0 = opts.zoom ?? 1;
    camera.position.z = baseZ / ((z0 + ((opts.zoomOpen ?? z0) - z0) * window01(p, PHASES[0], PHASES[4])) * wheelZoom);
  };

  // --- drawing ---
  // Solid: one pass. On the way to wireframe: draw the solid, fade that picture most of the way
  // out (what is left of it is the x-ray ghost), then draw every part's wireframe over it with the
  // depth buffer cleared, so the lines inside the case show through it.
  const GHOST = 0.14;
  const WIRE_OPACITY: Record<LineKind, number> = { body: 0.5, control: 0.85, core: 0.85 };
  let wireTarget = 0;
  let wireNow = 0;
  const layers = (...ids: number[]) => {
    camera.layers.disableAll();
    for (const id of ids) camera.layers.enable(id);
  };
  const draw = () => {
    const t = wireNow;
    renderer.clear();
    edgeMat.opacity = edgeOpacity;
    glowMat.opacity = glowOpacity;
    layers(BACKDROP, SOLID, EDGES);
    renderer.render(scene, camera);
    if (t < 0.002) return;
    fadeMat.opacity = t * (1 - GHOST);
    renderer.render(fadeScene, fadeCamera);
    renderer.clearDepth();
    glowMat.opacity = glowOpacity * t; // the glow the solid was hiding
    for (const kind of Object.keys(wireMats) as LineKind[]) wireMats[kind].opacity = WIRE_OPACITY[kind] * t;
    layers(BACKDROP, WIRE);
    renderer.render(scene, camera);
  };

  // --- loop: only on screen, only while settling ---
  // "On screen" is measured, not observed: an IntersectionObserver set up while the page is busy
  // can report late and then stay silent, which left the stage blank (see tasks/lessons.md).
  let raf = 0;
  let owed = true; // a frame was wanted while off screen: draw as soon as it scrolls into view
  let lastFrame = 0;
  let frameMs = 0;
  const onScreen = () => {
    const r = canvas.getBoundingClientRect();
    return r.bottom > 0 && r.top < window.innerHeight && r.width > 0;
  };
  const frame = (now: number) => {
    raf = 0;
    if (document.hidden || !onScreen()) {
      owed = true;
      return;
    }
    owed = false;
    if (lastFrame && now - lastFrame < 200) frameMs += (now - lastFrame - frameMs) * 0.15;
    lastFrame = now;
    shown += (progress - shown) * 0.18;
    tiltNow.lerp(tilt, 0.12);
    if (!opts.freeOrbit && !dragging && performance.now() - releasedAt > ORBIT_REST_MS) {
      orbit.multiplyScalar(0.93);
      if (orbit.lengthSq() < 1e-6) orbit.set(0, 0);
    }
    orbitNow.lerp(orbit, dragging ? 0.35 : 0.14);
    wireNow += (wireTarget - wireNow) * 0.12;
    if (Math.abs(wireTarget - wireNow) < 0.002) wireNow = wireTarget;
    pose(shown);
    draw();
    const moving =
      Math.abs(progress - shown) > 0.0005 ||
      tiltNow.distanceTo(tilt) > 0.001 ||
      dragging ||
      wireNow !== wireTarget ||
      orbitNow.distanceTo(orbit) > 1e-3 ||
      (!opts.freeOrbit && orbit.lengthSq() > 0);
    if (moving || dirty) {
      dirty = false;
      raf = requestAnimationFrame(frame);
    } else lastFrame = 0;
  };
  const kick = () => {
    if (!raf) raf = requestAnimationFrame(frame);
  };
  const onView = () => {
    if (owed) kick();
  };
  window.addEventListener("scroll", onView, { passive: true });
  document.addEventListener("visibilitychange", onView);
  resize();

  // run the build: one step per task; `ready` resolves when the last part is in
  let disposed = false;
  let buildMs = 0;
  let longestStep = 0;
  const ready = new Promise<void>((resolve) => {
    const next = () => {
      if (disposed) return;
      const step = steps.shift();
      if (!step) {
        // the sum of the steps, not the elapsed time (readable with performance.getEntriesByName)
        performance.measure("controller-build", { start: t0, end: t0 + buildMs, detail: { longestStep } });
        dirty = true;
        kick();
        resolve();
        return;
      }
      const t = performance.now();
      step();
      const ms = performance.now() - t;
      buildMs += ms;
      longestStep = Math.max(longestStep, ms);
      setTimeout(next, 0);
    };
    setTimeout(next, 0);
  });

  const redraw = () => {
    dirty = true;
    kick();
  };
  return {
    ready,
    setProgress: (p) => {
      progress = Math.min(1, Math.max(0, p));
      kick();
    },
    setFinish: (id) => {
      finish = id;
      applyFinish();
      redraw();
    },
    setWire: (amount, instant) => {
      wireTarget = Math.min(1, Math.max(0, amount));
      if (instant) wireNow = wireTarget;
      redraw();
    },
    setOrbit: (yaw, pitch) => {
      orbit.set(yaw, pitch);
      orbitNow.copy(orbit);
      releasedAt = performance.now();
      redraw();
    },
    stats: () => ({ triangles: Math.round(triangles), parts: parts.length, frameMs }),
    dispose: () => {
      disposed = true;
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", onView);
      document.removeEventListener("visibilitychange", onView);
      ro.disconnect();
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerleave", onLeave);
      host.removeEventListener("pointerdown", onDown);
      host.removeEventListener("pointerup", onUp);
      host.removeEventListener("pointercancel", onUp);
      host.removeEventListener("wheel", onWheel);
      delete host.dataset.dragging;
      delete host.dataset.orbited;
      scene.traverse((o) => {
        if (o instanceof THREE.Mesh || o instanceof THREE.LineSegments) o.geometry.dispose();
      });
      fadeQuad.geometry.dispose();
      materials.forEach((m) => m.dispose());
      glowTex.dispose();
      bumpTex.dispose();
      neon.texture.dispose();
      envScene.traverse((o) => {
        if (o instanceof THREE.Mesh) {
          o.geometry.dispose();
          (o.material as THREE.Material).dispose();
        }
      });
      envTex.dispose();
      pmrem.dispose();
      renderer.dispose();
    },
  };
}
