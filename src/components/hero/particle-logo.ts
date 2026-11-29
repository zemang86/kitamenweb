// Particle KITAMEN wordmark (vanilla three.js, no React). Loaded only in FULL mode.
//
// Points are sampled from the official 12-part logo paths (logo-paths.ts): letters → white,
// accents/K-wing → magenta. Each point has a home position and a scatter vector; uExplode
// mixes between them (1 = deconstructed cloud, 0 = assembled logo). The pointer repels points
// in a soft radius and lifts them in z; additive blending gives the glow. The loop only runs
// while the canvas is on screen and the tab is visible.

import * as THREE from "three";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

const VERT = /* glsl */ `
  uniform float uTime;
  uniform float uExplode;
  uniform vec2 uMouse;
  uniform float uMouseStrength;
  uniform float uSize;
  uniform float uPixelRatio;
  attribute vec3 aScatter;
  attribute float aAccent;
  attribute float aSeed;
  varying float vAccent;
  varying float vFade;

  void main() {
    // stagger the explode per point so the logo comes apart / together in waves
    float e = clamp(uExplode * 1.35 - aSeed * 0.35, 0.0, 1.0);
    e = e * e * (3.0 - 2.0 * e);
    vec3 pos = position + aScatter * e;

    // idle drift (tiny when assembled, larger when scattered)
    float t = uTime * 0.6 + aSeed * 6.2831;
    pos += vec3(sin(t), cos(t * 1.3), sin(t * 0.7)) * (0.012 + 0.08 * e);

    // pointer repel + lift
    vec2 d = pos.xy - uMouse;
    float dist = length(d);
    float f = (1.0 - smoothstep(0.0, 1.1, dist)) * uMouseStrength;
    pos.xy += (d / max(dist, 0.0001)) * f * 0.55;
    pos.z += f * 1.2;

    vec4 mv = modelViewMatrix * vec4(pos, 1.0);
    gl_Position = projectionMatrix * mv;
    gl_PointSize = uSize * uPixelRatio * (1.0 + aAccent * 0.35 + f * 0.8) / -mv.z;
    vAccent = aAccent;
    vFade = 1.0 - e * 0.45;
  }
`;

const FRAG = /* glsl */ `
  uniform vec3 uColor;
  uniform vec3 uAccentColor;
  varying float vAccent;
  varying float vFade;
  void main() {
    float r = length(gl_PointCoord - 0.5);
    if (r > 0.5) discard;
    float core = smoothstep(0.5, 0.0, r);
    float glow = core * core;
    vec3 col = mix(uColor, uAccentColor, vAccent);
    gl_FragColor = vec4(col * (0.55 * core + 0.9 * glow), core * vFade);
  }
`;

export type ParticleLogoHandle = {
  /** 0 = assembled, 1 = fully deconstructed (animate this). */
  explode: { value: number };
  dispose: () => void;
};

type Options = {
  count?: number;
  accent?: string;
  /** Lift the logo above centre, as a fraction of half the viewport height (landscape, portrait). */
  lift?: [number, number];
};

/** Sample point positions from the logo paths by rasterising them offscreen. */
function samplePoints(count: number) {
  const [vx, vy, vw, vh] = LOGO_VIEWBOX.split(" ").map(Number);
  const W = 1400;
  const H = Math.round((W * vh) / vw);
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const ctx = c.getContext("2d", { willReadFrequently: true })!;
  ctx.setTransform(W / vw, 0, 0, H / vh, (-vx * W) / vw, (-vy * H) / vh);
  for (const p of LOGO_PARTS) {
    ctx.fillStyle = p.accent ? "#ff0000" : "#ffffff"; // red channel only = accent tag
    ctx.fill(new Path2D(p.d));
  }
  const data = ctx.getImageData(0, 0, W, H).data;
  const hits: number[] = [];
  for (let i = 0; i < W * H; i++) if (data[i * 4 + 3] > 140) hits.push(i);

  const worldW = 10;
  const scale = worldW / W;
  const pos = new Float32Array(count * 3);
  const scatter = new Float32Array(count * 3);
  const accent = new Float32Array(count);
  const seed = new Float32Array(count);
  for (let k = 0; k < count; k++) {
    const i = hits[(Math.random() * hits.length) | 0];
    const x = i % W;
    const y = (i / W) | 0;
    pos[k * 3] = (x - W / 2) * scale;
    pos[k * 3 + 1] = -(y - H / 2) * scale;
    pos[k * 3 + 2] = (Math.random() - 0.5) * 0.18;
    // scatter: biased outward from centre, into depth
    const dirX = pos[k * 3] / (worldW / 2);
    const ang = Math.random() * Math.PI * 2;
    const rad = 1.5 + Math.random() * 4.5;
    scatter[k * 3] = dirX * 3.5 + Math.cos(ang) * rad;
    scatter[k * 3 + 1] = Math.sin(ang) * rad * 0.7;
    scatter[k * 3 + 2] = (Math.random() - 0.3) * 6;
    accent[k] = data[i * 4 + 1] < 128 ? 1 : 0; // white has green; accent (#f00) doesn't
    seed[k] = Math.random();
  }
  return { pos, scatter, accent, seed, aspect: W / H };
}

export function createParticleLogo(canvas: HTMLCanvasElement, opts: Options = {}): ParticleLogoHandle {
  const mobile = window.matchMedia("(max-width: 768px), (pointer: coarse)").matches;
  const count = opts.count ?? (mobile ? 3800 : 8500);
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);

  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false, powerPreference: "high-performance" });
  renderer.setPixelRatio(dpr);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);

  const { pos, scatter, accent, seed } = samplePoints(count);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("aScatter", new THREE.BufferAttribute(scatter, 3));
  geo.setAttribute("aAccent", new THREE.BufferAttribute(accent, 1));
  geo.setAttribute("aSeed", new THREE.BufferAttribute(seed, 1));

  const uniforms = {
    uTime: { value: 0 },
    uExplode: { value: 1 },
    uMouse: { value: new THREE.Vector2(99, 99) },
    uMouseStrength: { value: 0 },
    uSize: { value: 40 }, // set in resize() from the logo's on-screen width
    uPixelRatio: { value: dpr },
    uColor: { value: new THREE.Color("#f4f4f5") },
    uAccentColor: { value: new THREE.Color(opts.accent ?? "#ff007f") },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: VERT,
    fragmentShader: FRAG,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });
  const points = new THREE.Points(geo, mat);
  const group = new THREE.Group();
  group.add(points);
  scene.add(group);

  // --- sizing: fit the 10-unit-wide logo to 78% of the viewport width (88% on portrait) ---
  let halfW = 1;
  let halfH = 1;
  const resize = () => {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // same widths as the static poster in ControlRoomHero (78vw, portrait 88vw) so the
    // poster → particles crossfade lines up; orientation from the viewport, like CSS `portrait:`
    const portrait = window.innerWidth < window.innerHeight;
    const fill = (portrait ? 0.88 : 0.78) * (window.innerWidth / w);
    const visibleW = 10 / fill;
    const dist = visibleW / 2 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / camera.aspect;
    camera.position.set(0, 0, dist);
    // gl_PointSize = uSize / depth, so tie it to the logo's pixel width: points keep the same
    // size relative to the letters whatever the stage height (≈0.46% of the logo width).
    uniforms.uSize.value = 0.0046 * fill * w * dist;
    camera.updateProjectionMatrix();
    halfH = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * dist;
    halfW = halfH * camera.aspect;
    const [liftL, liftP] = opts.lift ?? [0.3, 0.42];
    group.position.y = halfH * (portrait ? liftP : liftL);
  };
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);
  resize();

  // --- pointer ---
  const target = new THREE.Vector2(99, 99);
  let pointerIn = false;
  const tilt = new THREE.Vector2();
  const onMove = (e: PointerEvent) => {
    const r = canvas.getBoundingClientRect();
    const nx = ((e.clientX - r.left) / r.width) * 2 - 1;
    const ny = -(((e.clientY - r.top) / r.height) * 2 - 1);
    target.set(nx * halfW, ny * halfH - group.position.y);
    tilt.set(nx, ny);
    pointerIn = true;
  };
  const onLeave = () => {
    pointerIn = false;
    tilt.set(0, 0);
  };
  const host = canvas.parentElement ?? canvas;
  host.addEventListener("pointermove", onMove, { passive: true });
  host.addEventListener("pointerleave", onLeave);

  // --- loop, only while visible ---
  let raf = 0;
  let visible = true;
  const timer = new THREE.Timer();
  const tick = () => {
    raf = 0;
    if (!visible || document.hidden) return;
    timer.update();
    const dt = Math.min(timer.getDelta(), 0.05);
    uniforms.uTime.value += dt;
    uniforms.uMouse.value.lerp(target, 1 - Math.exp(-dt / 0.08));
    uniforms.uMouseStrength.value += ((pointerIn ? 1 : 0) - uniforms.uMouseStrength.value) * (1 - Math.exp(-dt / 0.25));
    group.rotation.y += (tilt.x * 0.18 - group.rotation.y) * (1 - Math.exp(-dt / 0.4));
    group.rotation.x += (-tilt.y * 0.12 - group.rotation.x) * (1 - Math.exp(-dt / 0.4));
    renderer.render(scene, camera);
    raf = requestAnimationFrame(tick);
  };
  const start = () => {
    if (!raf) {
      timer.update(); // drop the time spent paused
      raf = requestAnimationFrame(tick);
    }
  };
  const io = new IntersectionObserver(([en]) => {
    visible = en.isIntersecting;
    if (visible) start();
  });
  io.observe(canvas);
  const onVis = () => !document.hidden && start();
  document.addEventListener("visibilitychange", onVis);
  start();

  return {
    explode: uniforms.uExplode,
    dispose: () => {
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener("visibilitychange", onVis);
      host.removeEventListener("pointermove", onMove);
      host.removeEventListener("pointerleave", onLeave);
      geo.dispose();
      mat.dispose();
      timer.dispose();
      renderer.dispose();
    },
  };
}
