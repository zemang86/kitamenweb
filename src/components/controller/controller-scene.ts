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
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

const MAGENTA = new THREE.Color("#ff007f");
export const PHASES = [0.12, 0.32, 0.52, 0.72, 0.92] as const;

type Part = { obj: THREE.Object3D; offset: THREE.Vector3; phase: number };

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

export type ControllerHandle = {
  setProgress: (p: number) => void;
  dispose: () => void;
};

export function createControllerScene(
  canvas: HTMLCanvasElement,
): ControllerHandle {
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  const renderer = new THREE.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(dpr);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex;

  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
  camera.position.set(0, 0.6, 15);

  const key = new THREE.DirectionalLight(0xffffff, 1.4);
  key.position.set(3, 6, 8);
  const rim = new THREE.PointLight(MAGENTA, 40, 20, 2);
  rim.position.set(-4, -2, -3);
  scene.add(key, rim, new THREE.AmbientLight(0xffffff, 0.15));

  // --- materials ---
  const shellMat = new THREE.MeshPhysicalMaterial({
    color: "#16161a",
    roughness: 0.55,
    metalness: 0.1,
    clearcoat: 0.4,
    clearcoatRoughness: 0.5,
  });
  const shellBackMat = new THREE.MeshStandardMaterial({
    color: "#0e0e10",
    roughness: 0.7,
  });
  const rubberMat = new THREE.MeshStandardMaterial({
    color: "#232327",
    roughness: 0.95,
  });
  const keyMat = new THREE.MeshStandardMaterial({
    color: "#3a3a40",
    roughness: 0.45,
    metalness: 0.2,
  });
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
  const traceMat = new THREE.MeshStandardMaterial({
    color: MAGENTA,
    emissive: MAGENTA,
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
  ) => {
    root.add(obj);
    obj.userData.home = obj.position.clone();
    parts.push({ obj, offset: new THREE.Vector3(...offset), phase });
    return obj;
  };

  // shells
  const shape = controllerShape();
  const topGeo = new THREE.ExtrudeGeometry(shape, {
    depth: 0.28,
    bevelEnabled: true,
    bevelThickness: 0.12,
    bevelSize: 0.1,
    bevelSegments: 6,
    curveSegments: 48,
  });
  const top = new THREE.Mesh(topGeo, shellMat);
  top.position.z = 0.05;
  add(top, 4, [0, 0, 2.6]);
  const bottom = new THREE.Mesh(
    new THREE.ExtrudeGeometry(shape, {
      depth: 0.3,
      bevelEnabled: true,
      bevelThickness: 0.12,
      bevelSize: 0.1,
      bevelSegments: 6,
      curveSegments: 48,
    }),
    shellBackMat,
  );
  bottom.position.z = -0.55;
  add(bottom, 4, [0, 0, -1.4]);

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
      sx < 0 ? keyMat : accentMat,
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
    stick.add(stem, cap);
    stick.position.set(sx * 1.0, -0.45, 0.45);
    add(stick, 3, [sx * 0.2, -0.2, 1.7]);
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
  add(dpad, 3, [-0.3, 0.2, 1.4]);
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
    add(b, 3, [0.3 + x, 0.2 + y, 1.4 + i * 0.12]);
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
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.position.z = w / h < 1 ? 21 : 17;
    camera.updateProjectionMatrix();
    dirty = true;
  };
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);

  // --- pointer tilt ---
  const tilt = new THREE.Vector2();
  const tiltNow = new THREE.Vector2();
  const host = canvas.parentElement ?? canvas;
  const onMove = (e: PointerEvent) => {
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

  // --- state → pose ---
  let progress = 0;
  let shown = 0; // eased progress
  let dirty = true;
  const pose = (p: number) => {
    root.rotation.y =
      -0.6 + window01(p, 0, PHASES[0]) * 0.35 + p * 0.25 + tiltNow.x * 0.12;
    root.rotation.x =
      -0.95 + tiltNow.y * 0.08 + window01(p, PHASES[3], PHASES[4]) * 0.15;
    for (const { obj, offset, phase } of parts) {
      const k = window01(p, PHASES[phase - 1], PHASES[phase]);
      obj.position
        .copy(obj.userData.home as THREE.Vector3)
        .addScaledVector(offset, k);
    }
    const coreK = window01(p, PHASES[3], PHASES[4]);
    traceMat.emissiveIntensity = 0.2 + coreK * 2.2;
    accentMat.emissiveIntensity = 0.35 + coreK * 0.6;
    rim.intensity = 40 + coreK * 60;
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
    pose(shown);
    renderer.render(scene, camera);
    const moving =
      Math.abs(progress - shown) > 0.0005 || tiltNow.distanceTo(tilt) > 0.001;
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
      ].forEach((m) => m.dispose());
      envTex.dispose();
      pmrem.dispose();
      renderer.dispose();
    },
  };
}
