// "One controller, four services" — a procedural, KITAMEN-styled gamepad (vanilla three.js).
// Generic design on purpose (no DualSense/Xbox likeness — see research-3d-assets.md §IP).
// Every part is its own mesh so it can be pulled out. setProgress(p) scrubs the deconstruction:
//   0.00–0.12  assembled controller turns in
//   0.12–0.32  1 triggers + bumpers lift      → Broadcast
//   0.32–0.52  2 grips slide out              → Brand activations
//   0.52–0.72  3 sticks, d-pad, buttons rise  → Tournament ops
//   0.72–0.92  4 top shell lifts, core glows  → Gaming setups (PlayPod)
//   0.92–1.00  hold, blueprint edges at full
// Renders only while on screen and only when something changed.

import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { SVGLoader } from "three/examples/jsm/loaders/SVGLoader.js";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

const MAGENTA = new THREE.Color("#ff007f");
const BASE_FOV = 32;
export const PHASES = [0.12, 0.32, 0.52, 0.72, 0.92] as const;

/** `lift`: extra travel along z during the LAST phase, when the shells part. The sticks and buttons
 *  pop out in phase 3, so without it the top shell rises straight through them and hides them. */
type Part = { obj: THREE.Object3D; offset: THREE.Vector3; phase: number; lift: number };

const smooth = (x: number) => x * x * (3 - 2 * x);
const window01 = (p: number, a: number, b: number) =>
  smooth(Math.min(1, Math.max(0, (p - a) / (b - a))));

function controllerShape() {
  const s = new THREE.Shape();
  s.moveTo(-1.6, 1.0);
  s.lineTo(1.6, 1.0);
  s.bezierCurveTo(2.4, 1.0, 2.9, 0.6, 3.0, -0.1);
  s.bezierCurveTo(3.15, -1.0, 3.0, -2.0, 2.45, -2.25);
  s.bezierCurveTo(2.0, -2.45, 1.55, -2.0, 1.35, -1.3);
  s.bezierCurveTo(1.2, -0.9, 0.8, -0.75, 0, -0.75);
  s.bezierCurveTo(-0.8, -0.75, -1.2, -0.9, -1.35, -1.3);
  s.bezierCurveTo(-1.55, -2.0, -2.0, -2.45, -2.45, -2.25);
  s.bezierCurveTo(-3.0, -2.0, -3.15, -1.0, -3.0, -0.1);
  s.bezierCurveTo(-2.9, 0.6, -2.4, 1.0, -1.6, 1.0);
  return s;
}

/** Dark studio for reflections: a black room lit by three softbox strips (two white, one magenta).
 *  Gives the glossy shell crisp streak highlights instead of the flat grey of a bright room. */
function studioEnvironment(second?: string) {
  const env = new THREE.Scene();
  env.background = new THREE.Color("#050506");
  const strip = (w: number, h: number, color: string, intensity: number, pos: [number, number, number], look: [number, number, number]) => {
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(intensity), side: THREE.DoubleSide }),
    );
    m.position.set(...pos);
    m.lookAt(...look);
    env.add(m);
  };
  strip(10, 0.8, "#ffffff", 2.6, [0, 7, 3], [0, 0, 0]); // overhead softbox: a narrow strip = a streak, not a wash
  strip(2, 8, "#ffffff", 2.2, [8, 1, 4], [0, 0, 0]); // right side strip
  strip(6, 1.2, "#ff007f", 3.5, [-7, -3, -2], [0, 0, 0]); // magenta kicker, low left behind
  if (second) strip(6, 1.2, second, 3.2, [7, -3, -2], [0, 0, 0]); // second-colour kicker, low right behind
  return env;
}

/** Outline of the controller shape pushed outward by `d` (for the seam light between shells). */
function offsetOutline(shape: THREE.Shape, d: number, n = 240) {
  const pts = shape.getSpacedPoints(n).slice(0, n);
  // winding decides which side is "out"
  let area = 0;
  pts.forEach((a, i) => {
    const b = pts[(i + 1) % pts.length];
    area += a.x * b.y - b.x * a.y;
  });
  const sign = area > 0 ? 1 : -1;
  return pts.map((p, i) => {
    const a = pts[(i - 1 + pts.length) % pts.length];
    const b = pts[(i + 1) % pts.length];
    const t = new THREE.Vector2(b.x - a.x, b.y - a.y).normalize();
    return new THREE.Vector3(p.x + t.y * d * sign, p.y - t.x * d * sign, 0);
  });
}

function logoMesh(material: THREE.Material, width: number) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${LOGO_VIEWBOX}">${LOGO_PARTS.map(
    (p) => `<path d="${p.d}"/>`,
  ).join("")}</svg>`;
  const data = new SVGLoader().parse(svg);
  const shapes = data.paths.flatMap((p) => SVGLoader.createShapes(p));
  const geo = new THREE.ExtrudeGeometry(shapes, {
    depth: 6,
    bevelEnabled: false,
  });
  geo.computeBoundingBox();
  const bb = geo.boundingBox!;
  geo.translate(-(bb.min.x + bb.max.x) / 2, -(bb.min.y + bb.max.y) / 2, 0);
  const s = width / (bb.max.x - bb.min.x);
  geo.scale(s, -s, s); // SVG y-down → three y-up
  return new THREE.Mesh(geo, material);
}

export type ControllerOptions = {
  /** A second light colour opposite the magenta: rim light, backdrop glow and the core's circuit
   *  traces. Used by the colour design sheets (/lab/colour); the homepage passes none. */
  second?: string;
  /** Camera zoom (1 = the homepage framing). */
  zoom?: number;
};

const rgba = (hex: string, a: number) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

export type ControllerHandle = {
  setProgress: (p: number) => void;
  dispose: () => void;
};

export function createControllerScene(
  canvas: HTMLCanvasElement,
  opts: ControllerOptions = {},
): ControllerHandle {
  const second = opts.second;
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  const renderer = new THREE.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(dpr);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = studioEnvironment(second);
  const envTex = pmrem.fromScene(envScene, 0.02).texture;
  scene.environment = envTex;

  const camera = new THREE.PerspectiveCamera(BASE_FOV, 1, 0.1, 100);
  camera.position.set(0, 0.6, 15);

  const key = new THREE.DirectionalLight(0xffffff, 0.9);
  key.position.set(3, 6, 8);
  const back = new THREE.DirectionalLight(0xffffff, 0.9); // white edge light from behind
  back.position.set(-5, 4, -6);
  const rim = new THREE.PointLight(MAGENTA, 40, 20, 2);
  rim.position.set(-4, -2, -3);
  scene.add(key, back, rim);
  const rim2 = second ? new THREE.PointLight(new THREE.Color(second), 55, 20, 2) : null;
  if (rim2) {
    rim2.position.set(4.5, -1.5, -3);
    scene.add(rim2);
  }

  // soft magenta glow behind the controller (a product-shot backdrop); swells as the core opens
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
      // two-tone: magenta pooled left, the second colour right
      g.globalCompositeOperation = "lighter";
      // radii stop at the texture's edge, or the plane shows as a faint rectangle
      blob(100, 100, "#ff007f");
      blob(156, 100, second);
    } else blob(128, 128, "#ff007f");
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  })();
  const glowMat = new THREE.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 });
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(13, 9), glowMat);
  glow.position.set(0, -0.4, -4);
  scene.add(glow);

  // --- materials ---
  // glossy black top shell over a gunmetal bottom, rubber grips, glassy dark keys
  const shellMat = new THREE.MeshPhysicalMaterial({
    color: "#0c0c0f",
    roughness: 0.5, // soft base lobe; the sharp gloss comes from the clearcoat
    metalness: 0,
    clearcoat: 1,
    clearcoatRoughness: 0.12,
  });
  const shellBackMat = new THREE.MeshPhysicalMaterial({
    color: "#26262c",
    roughness: 0.42,
    metalness: 0.65,
  });
  const rubberMat = new THREE.MeshStandardMaterial({
    color: "#141417",
    roughness: 0.88,
  });
  const keyMat = new THREE.MeshPhysicalMaterial({
    color: "#1d1d22",
    roughness: 0.22,
    metalness: 0.1,
    clearcoat: 1,
    clearcoatRoughness: 0.08,
  });
  const seamMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(MAGENTA).multiplyScalar(1.6) });
  const accentMat = new THREE.MeshStandardMaterial({
    color: MAGENTA,
    roughness: 0.35,
    emissive: MAGENTA,
    emissiveIntensity: 0.35,
  });
  const plateMat = new THREE.MeshPhysicalMaterial({
    color: "#0b0b0d",
    roughness: 0.2,
    metalness: 0.6,
    clearcoat: 1,
  });
  const logoMat = new THREE.MeshStandardMaterial({
    color: "#f4f4f5",
    roughness: 0.3,
    emissive: "#ffffff",
    emissiveIntensity: 0.15,
  });
  const pcbMat = new THREE.MeshStandardMaterial({
    color: "#101014",
    roughness: 0.6,
    metalness: 0.3,
  });
  const traceColor = second ? new THREE.Color(second) : MAGENTA;
  const traceMat = new THREE.MeshStandardMaterial({
    color: traceColor,
    emissive: traceColor,
    emissiveIntensity: 0.2,
  });

  const root = new THREE.Group();
  root.rotation.set(-0.95, -0.35, 0);
  scene.add(root);
  const parts: Part[] = [];
  const add = (
    obj: THREE.Object3D,
    phase: number,
    offset: [number, number, number],
    lift = 0,
  ) => {
    root.add(obj);
    obj.userData.home = obj.position.clone();
    parts.push({ obj, offset: new THREE.Vector3(...offset), phase, lift });
    return obj;
  };

  // shells
  const shape = controllerShape();
  const topGeo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.22,
    bevelEnabled: true,
    bevelThickness: 0.2,
    bevelSize: 0.14,
    bevelSegments: 10,
    curveSegments: 48,
  });
  const top = new THREE.Mesh(topGeo, shellMat);
  top.position.z = 0.05;
  add(top, 4, [0, 0, 2.6]);
  const bottom = new THREE.Mesh(
    new THREE.ExtrudeGeometry(shape, {
      depth: 0.26,
      bevelEnabled: true,
      bevelThickness: 0.16,
      bevelSize: 0.14,
      bevelSegments: 8,
      curveSegments: 48,
    }),
    shellBackMat,
  );
  bottom.position.z = -0.55;
  add(bottom, 4, [0, 0, -1.4]);

  // seam light between the shells: stays put (with the core) when the shells part
  const seamCurve = new THREE.CatmullRomCurve3(offsetOutline(shape, 0.13), true);
  const seam = new THREE.Mesh(new THREE.TubeGeometry(seamCurve, 360, 0.03, 6, true), seamMat);
  seam.position.z = -0.12;
  root.add(seam);

  // core (stays; glows when revealed)
  const core = new THREE.Group();
  const pcb = new THREE.Mesh(
    new RoundedBoxGeometry(4.2, 1.5, 0.08, 3, 0.06),
    pcbMat,
  );
  core.add(pcb);
  for (let i = 0; i < 9; i++) {
    const t = new THREE.Mesh(
      new THREE.BoxGeometry(0.9 + Math.random() * 1.6, 0.025, 0.02),
      traceMat,
    );
    t.position.set(-1.4 + Math.random() * 2.8, -0.6 + i * 0.15, 0.05);
    core.add(t);
  }
  const chip = new THREE.Mesh(
    new RoundedBoxGeometry(0.7, 0.7, 0.12, 2, 0.04),
    plateMat,
  );
  chip.position.z = 0.1;
  core.add(chip);
  const chipLogo = logoMesh(accentMat, 0.55);
  chipLogo.scale.z = 0.004;
  chipLogo.position.z = 0.17;
  core.add(chipLogo);
  core.position.z = -0.2;
  root.add(core);

  // 1 · triggers + bumpers (broadcast)
  for (const sx of [-1, 1]) {
    const trig = new THREE.Mesh(
      new RoundedBoxGeometry(1.15, 0.42, 0.55, 4, 0.16),
      accentMat,
    );
    trig.position.set(sx * 2.05, 1.12, -0.25);
    add(trig, 1, [sx * 0.4, 1.3, 0.3]);
    const bump = new THREE.Mesh(
      new RoundedBoxGeometry(1.0, 0.18, 0.35, 3, 0.08),
      keyMat,
    );
    bump.position.set(sx * 2.05, 1.05, 0.2);
    add(bump, 1, [sx * 0.25, 0.8, 0.6]);
  }

  // 2 · grips (activations)
  for (const sx of [-1, 1]) {
    const grip = new THREE.Mesh(
      new THREE.CapsuleGeometry(0.42, 0.9, 6, 16),
      rubberMat,
    );
    grip.rotation.z = sx * -0.35;
    grip.scale.z = 0.55;
    grip.position.set(sx * 2.3, -1.55, -0.1);
    add(grip, 2, [sx * 0.95, -1.05, 0.25]);
  }

  // 3 · sticks, d-pad, face buttons (tournament ops)
  // They end above the lifted top shell (2.65) and its logo plate (3.7), clear of both.
  const CONTROLS_LIFT = 2.9;
  for (const sx of [-1, 1]) {
    const stick = new THREE.Group();
    const stem = new THREE.Mesh(
      new THREE.CylinderGeometry(0.12, 0.16, 0.4, 16),
      keyMat,
    );
    stem.rotation.x = Math.PI / 2;
    const cap = new THREE.Mesh(
      new THREE.CylinderGeometry(0.34, 0.3, 0.14, 32),
      rubberMat,
    );
    cap.rotation.x = Math.PI / 2;
    cap.position.z = 0.24;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.025, 8, 48), seamMat);
    ring.position.z = 0.02;
    stick.add(stem, cap, ring);
    stick.position.set(sx * 1.0, -0.45, 0.45);
    add(stick, 3, [sx * 0.2, -0.2, 1.7], CONTROLS_LIFT);
  }
  const dpad = new THREE.Group();
  dpad.add(
    new THREE.Mesh(new RoundedBoxGeometry(0.75, 0.24, 0.12, 2, 0.05), keyMat),
  );
  const dv = new THREE.Mesh(
    new RoundedBoxGeometry(0.24, 0.75, 0.12, 2, 0.05),
    keyMat,
  );
  dpad.add(dv);
  dpad.position.set(-2.05, 0.15, 0.48);
  add(dpad, 3, [-0.3, 0.2, 1.4], CONTROLS_LIFT);
  [
    [0, 0.32],
    [0.32, 0],
    [0, -0.32],
    [-0.32, 0],
  ].forEach(([x, y], i) => {
    const b = new THREE.Mesh(
      new THREE.CylinderGeometry(0.14, 0.14, 0.12, 24),
      i === 0 ? accentMat : keyMat,
    );
    b.rotation.x = Math.PI / 2;
    b.position.set(2.05 + x, 0.15 + y, 0.48);
    add(b, 3, [0.3 + x, 0.2 + y, 1.4 + i * 0.12], CONTROLS_LIFT);
  });

  // centre plate with the extruded KITAMEN logo (rides with the top shell)
  const plate = new THREE.Mesh(
    new RoundedBoxGeometry(1.8, 0.62, 0.08, 3, 0.05),
    plateMat,
  );
  plate.position.set(0, 0.42, 0.47);
  add(plate, 4, [0, 0.3, 3.2]);
  const logo = logoMesh(logoMat, 1.45);
  logo.scale.z = 0.006;
  logo.position.set(0, 0.42, 0.52);
  add(logo, 4, [0, 0.3, 3.3]);

  // blueprint edges on every moving part (fade in as it comes apart)
  const edgeMat = new THREE.LineBasicMaterial({
    color: MAGENTA,
    transparent: true,
    opacity: 0,
  });
  for (const { obj } of parts)
    obj.traverse((o) => {
      if (o instanceof THREE.Mesh)
        o.add(
          new THREE.LineSegments(
            new THREE.EdgesGeometry(o.geometry, 28),
            edgeMat,
          ),
        );
    });

  // --- sizing ---
  const resize = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    // The canvas may overscan its stage (ControllerStage makes it wider and taller than the column,
    // so an orbited, fully deconstructed controller isn't cut off at the column's edge). Framing is
    // worked out from the STAGE: same controller size and position as a stage-sized canvas, just
    // with more room around it.
    const stage = canvas.parentElement;
    const sw = stage?.clientWidth || w;
    const sh = stage?.clientHeight || h;
    const half = Math.tan(THREE.MathUtils.degToRad(BASE_FOV / 2));
    renderer.setSize(w, h, false);
    camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(half * (h / sh)));
    camera.position.z = (sw / sh < 1 ? 21 : 17) / (opts.zoom ?? 1);
    // The overscan can be lopsided (lots of room on the list's side, little on the other), so the
    // controller sits off the canvas's centre: render the matching slice of a wider, centred view.
    const cx = stage ? stage.getBoundingClientRect().left - canvas.getBoundingClientRect().left + sw / 2 : w / 2;
    const fullW = 2 * Math.max(cx, w - cx);
    camera.aspect = fullW / h;
    camera.setViewOffset(fullW, h, fullW / 2 - cx, 0, w, h); // also updates the projection matrix
    // keep the backdrop glow inside the stage on narrow screens
    const stageViewW = 2 * half * (camera.position.z - glow.position.z) * (sw / sh);
    glow.scale.x = Math.min(1, (stageViewW * 0.96) / 13);
    dirty = true;
  };
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);

  // --- pointer: hover tilts, drag orbits ---
  // Drag (mouse, pen, or a sideways touch drag: the host is touch-action: pan-y, so a vertical
  // swipe still scrolls the page) adds a yaw/pitch offset on top of the scripted pose. A beat
  // after release the offset eases back to zero, so the scroll choreography always reads right.
  const tilt = new THREE.Vector2();
  const tiltNow = new THREE.Vector2();
  const orbit = new THREE.Vector2(); // x = yaw, y = pitch (radians)
  const orbitNow = new THREE.Vector2();
  const ORBIT_REST_MS = 1600;
  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  let releasedAt = 0;
  const host = canvas.parentElement ?? canvas;
  const onDown = (e: PointerEvent) => {
    if (e.pointerType === "mouse" && e.button !== 0) return;
    dragging = true;
    lastX = e.clientX;
    lastY = e.clientY;
    host.setPointerCapture(e.pointerId);
    host.dataset.dragging = "";
    host.dataset.orbited = "";
    if (e.pointerType === "mouse") e.preventDefault(); // no text selection while dragging
    kick();
  };
  const onUp = (e: PointerEvent) => {
    if (!dragging) return;
    dragging = false;
    releasedAt = performance.now();
    if (host.hasPointerCapture(e.pointerId)) host.releasePointerCapture(e.pointerId);
    delete host.dataset.dragging;
    // come home the short way round, however many turns were made
    const turns = Math.round(orbit.x / (Math.PI * 2)) * Math.PI * 2;
    orbit.x -= turns;
    orbitNow.x -= turns;
    kick();
  };
  const onMove = (e: PointerEvent) => {
    if (dragging) {
      orbit.x += (e.clientX - lastX) * 0.008;
      orbit.y = Math.min(0.9, Math.max(-0.9, orbit.y + (e.clientY - lastY) * 0.006));
      lastX = e.clientX;
      lastY = e.clientY;
      kick();
      return;
    }
    const r = host.getBoundingClientRect();
    tilt.set(
      ((e.clientX - r.left) / r.width) * 2 - 1,
      ((e.clientY - r.top) / r.height) * 2 - 1,
    );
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

  // --- state → pose ---
  let progress = 0;
  let shown = 0; // eased progress
  let dirty = true;
  const pose = (p: number) => {
    root.rotation.y =
      -0.6 + window01(p, 0, PHASES[0]) * 0.35 + p * 0.25 + tiltNow.x * 0.12 + orbitNow.x;
    root.rotation.x =
      -0.95 + tiltNow.y * 0.08 + window01(p, PHASES[3], PHASES[4]) * 0.15 + orbitNow.y;
    const coreK = window01(p, PHASES[3], PHASES[4]);
    for (const { obj, offset, phase, lift } of parts) {
      const k = window01(p, PHASES[phase - 1], PHASES[phase]);
      obj.position
        .copy(obj.userData.home as THREE.Vector3)
        .addScaledVector(offset, k);
      obj.position.z += lift * coreK;
    }
    traceMat.emissiveIntensity = 0.2 + coreK * 2.2;
    accentMat.emissiveIntensity = 0.35 + coreK * 0.6;
    rim.intensity = 40 + coreK * 60;
    if (rim2) rim2.intensity = 55 + coreK * 60;
    glowMat.opacity = 0.45 + coreK * 0.45;
    edgeMat.opacity = window01(p, PHASES[0], PHASES[4]) * 0.55;
  };

  // --- loop: only on screen, only while settling ---
  let raf = 0;
  let visible = false;
  const frame = () => {
    raf = 0;
    if (!visible || document.hidden) return;
    shown += (progress - shown) * 0.18;
    tiltNow.lerp(tilt, 0.12);
    if (!dragging && performance.now() - releasedAt > ORBIT_REST_MS) {
      orbit.multiplyScalar(0.93);
      if (orbit.lengthSq() < 1e-6) orbit.set(0, 0);
    }
    orbitNow.lerp(orbit, dragging ? 0.35 : 0.14);
    pose(shown);
    renderer.render(scene, camera);
    const moving =
      Math.abs(progress - shown) > 0.0005 ||
      tiltNow.distanceTo(tilt) > 0.001 ||
      dragging ||
      orbit.lengthSq() > 0 ||
      orbitNow.lengthSq() > 1e-6;
    if (moving || dirty) {
      dirty = false;
      raf = requestAnimationFrame(frame);
    }
  };
  const kick = () => {
    if (!raf && visible) raf = requestAnimationFrame(frame);
  };
  const io = new IntersectionObserver(([en]) => {
    visible = en.isIntersecting;
    if (visible) {
      dirty = true;
      kick();
    }
  });
  io.observe(canvas);
  resize();

  return {
    setProgress: (p) => {
      progress = Math.min(1, Math.max(0, p));
      kick();
    },
    dispose: () => {
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerleave", onLeave);
      host.removeEventListener("pointerdown", onDown);
      host.removeEventListener("pointerup", onUp);
      host.removeEventListener("pointercancel", onUp);
      delete host.dataset.dragging;
      delete host.dataset.orbited;
      scene.traverse((o) => {
        if (o instanceof THREE.Mesh || o instanceof THREE.LineSegments)
          o.geometry.dispose();
      });
      [
        shellMat,
        shellBackMat,
        rubberMat,
        keyMat,
        accentMat,
        plateMat,
        logoMat,
        pcbMat,
        traceMat,
        edgeMat,
        seamMat,
        glowMat,
      ].forEach((m) => m.dispose());
      glowTex.dispose();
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
