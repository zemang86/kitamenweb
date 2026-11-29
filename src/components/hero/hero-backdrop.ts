// Hero backdrop, FULL mode (owner round 2 #1: "faint images, like pixelating in the background
// with some clouds"). One fullscreen quad in raw WebGL2, no three.js: two photo textures and a
// noise field.
//
// - Photos: greyscale event photos, shown as a 4-level Bayer-dithered magenta duotone at a
//   4 px mosaic. A handover steps the mosaic up in powers of two (4 → 64 px) while cells flip
//   from the old photo to the new one, then steps back down: the picture "pixelates" in and out.
// - Clouds: two octaved noise fields drifting slowly; the photo shows through the gaps.
// - Faint by design: the logo, H1 and CTAs stay on top of the hierarchy. Masks keep it quieter
//   toward the edges and under the copy.
// Rendered at half resolution (it is pixelated anyway), capped at 30 fps, and paused while the
// hero is off screen or the tab is hidden.

import { CELL_CSS } from "@/components/hero/hero-photos";

const VERT = /* glsl */ `#version 300 es
in vec2 aPos;
void main() { gl_Position = vec4(aPos, 0.0, 1.0); }
`;

const FRAG = /* glsl */ `#version 300 es
precision highp float;
uniform vec2 uRes;
uniform float uTime;
uniform float uCell;
uniform sampler2D uA;
uniform sampler2D uB;
uniform float uHasA;
uniform float uMix;
uniform float uFade;
uniform float uPhoto;
uniform float uCloud;
uniform vec2 uQuiet; // y range (top-left origin) over which the copy block takes over
out vec4 outColor;

const float PI = 3.14159265;
const float BAYER[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);

float hash(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}
float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
  float a = 0.5;
  float s = 0.0;
  for (int i = 0; i < 5; i++) {
    s += a * vnoise(p);
    p = p * 2.02 + vec2(17.1, 9.2);
    a *= 0.5;
  }
  return s;
}
// object-fit: cover for a 16:9 photo
vec2 cover(vec2 uv, float aspect) {
  float ta = 16.0 / 9.0;
  vec2 s = aspect > ta ? vec2(1.0, ta / aspect) : vec2(aspect / ta, 1.0);
  return (uv - 0.5) * s + 0.5;
}

void main() {
  vec2 frag = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y); // top-left origin
  vec2 uv = frag / uRes;
  float aspect = uRes.x / uRes.y;

  // mosaic: the cell doubles 4 times toward the middle of a handover, then halves back
  float bump = sin(uMix * PI);
  float cell = uCell * exp2(floor(bump * 4.999));
  vec2 id = floor(frag / cell);
  vec2 cuv = cover((id + 0.5) * cell / uRes, aspect);
  float a = texture(uA, cuv).r * uHasA;
  float b = texture(uB, cuv).r;
  float flip = step(hash(id + 7.0), smoothstep(0.2, 0.8, uMix)); // each cell flips at its own moment
  float lum = smoothstep(0.06, 0.9, mix(a, b, flip));

  // clouds
  vec2 p = vec2(uv.x * aspect, uv.y) * 1.35;
  float warp = fbm(p * 0.8 + vec2(uTime * 0.012, -uTime * 0.006));
  float cloud = smoothstep(0.38, 0.78, fbm(p + vec2(uTime * 0.03, uTime * 0.01) + warp * 1.6));

  // 4-level ordered dither on the resolved cell grid, so the pattern holds still
  ivec2 bi = ivec2(mod(floor(frag / uCell), 4.0));
  float q = floor(lum * 4.0 + (BAYER[bi.x + bi.y * 4] + 0.5) / 16.0) / 4.0;

  float vig = smoothstep(1.05, 0.25, length((uv - vec2(0.5, 0.42)) * vec2(1.0, 1.25)));
  float quiet = mix(0.35, 1.0, smoothstep(uQuiet.y, uQuiet.x, uv.y)); // under the H1 and CTAs
  // and behind the logo, so the particles stay the brightest thing on screen
  quiet *= mix(0.45, 1.0, smoothstep(0.35, 1.0, length((uv - vec2(0.5, 0.4)) / vec2(0.46, 0.2))));
  float mask = vig * quiet * uFade;

  // big blocks carry more light than fine ones, so a handover dims as the cells grow
  float pa = q * (0.55 + 0.45 * (1.0 - cloud)) * (1.0 - 0.5 * bump) * mask * uPhoto;
  vec3 pc = mix(vec3(1.0, 0.0, 0.5), vec3(1.0, 0.5, 0.76), smoothstep(0.45, 1.0, q));
  float ka = cloud * (0.6 + 0.4 * warp) * mask * uCloud;
  vec3 kc = mix(vec3(0.72, 0.75, 0.82), vec3(1.0, 0.25, 0.62), 0.3 * warp + 0.1);

  vec3 rgb = pc * pa + kc * ka; // light added over the dark ground (premultiplied)
  outColor = vec4(rgb, clamp(max(rgb.r, max(rgb.g, rgb.b)), 0.0, 1.0));
}
`;

const HOLD_MS = 6500; // a photo sits resolved this long
const MIX_MS = 2600; // pixelate out → swap → pixelate in
const SCALE = 0.5; // render at half the CSS size
const FRAME_MS = 1000 / 30;
/** How strong the photo is at its brightest. Keep it faint: logo → H1 → CTAs come first. */
export const PHOTO_ALPHA = { landscape: 0.2, portrait: 0.15 };
/** [from, to] as a fraction of the hero height: the photo fades to 35% across the copy block. */
export const QUIET = { landscape: [0.5, 0.95], portrait: [0.36, 0.8] } as const;

export type BackdropHandle = { dispose: () => void };

function compile(gl: WebGL2RenderingContext, type: number, src: string) {
  const sh = gl.createShader(type)!;
  gl.shaderSource(sh, src);
  gl.compileShader(sh);
  if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh) ?? "shader");
  return sh;
}

/** Start the backdrop on `canvas`. `delay` (ms) holds it back until the boot and logo intro are done. */
export function createHeroBackdrop(canvas: HTMLCanvasElement, photos: string[], delay = 0): BackdropHandle | null {
  const gl = canvas.getContext("webgl2", { alpha: true, antialias: false, depth: false, stencil: false, powerPreference: "low-power" });
  if (!gl) return null;

  const prog = gl.createProgram()!;
  try {
    gl.attachShader(prog, compile(gl, gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, compile(gl, gl.FRAGMENT_SHADER, FRAG));
  } catch {
    return null;
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog);

  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); // one big triangle
  const loc = gl.getAttribLocation(prog, "aPos");
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

  const u = (n: string) => gl.getUniformLocation(prog, n);
  const U = { res: u("uRes"), time: u("uTime"), cell: u("uCell"), a: u("uA"), b: u("uB"), hasA: u("uHasA"), mix: u("uMix"), fade: u("uFade"), photo: u("uPhoto"), cloud: u("uCloud"), quiet: u("uQuiet") };
  gl.uniform1i(U.a, 0);
  gl.uniform1i(U.b, 1);
  gl.uniform1f(U.cell, CELL_CSS * SCALE);
  gl.uniform1f(U.cloud, 0.19);

  // --- textures: loaded one ahead, never all at once ---
  let disposed = false;
  const blank = () => {
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
    return t;
  };
  const texCache = new Map<number, WebGLTexture>();
  const load = async (i: number) => {
    const img = new Image();
    img.decoding = "async";
    img.src = photos[i];
    await img.decode();
    if (disposed) return;
    const t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    texCache.set(i, t);
  };

  let texA: WebGLTexture | null = blank();
  let texB: WebGLTexture | null = texA;
  let hasA = 0;
  let next = 0; // index of the photo waiting in / heading for slot B
  let phase: "wait" | "mix" | "hold" = "wait";
  let phaseT = -delay; // negative = still holding back for the intro
  let fade = 0;
  let time = 0;

  const resize = () => {
    const w = Math.max(2, Math.round(canvas.clientWidth * SCALE));
    const h = Math.max(2, Math.round(canvas.clientHeight * SCALE));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    gl.uniform2f(U.res, w, h);
    // portrait: the copy block starts higher and the logo is smaller, so the photo backs off sooner
    const portrait = h > w;
    gl.uniform1f(U.photo, portrait ? PHOTO_ALPHA.portrait : PHOTO_ALPHA.landscape);
    const [from, to] = portrait ? QUIET.portrait : QUIET.landscape;
    gl.uniform2f(U.quiet, from, to);
  };
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);
  resize();

  const draw = () => {
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texA);
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, texB);
    gl.uniform1f(U.hasA, hasA);
    gl.uniform1f(U.mix, phase === "mix" ? Math.min(1, phaseT / MIX_MS) : 0);
    gl.uniform1f(U.fade, fade);
    gl.uniform1f(U.time, time);
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };

  const step = (dt: number) => {
    time += dt / 1000;
    phaseT += dt;
    if (phaseT < 0) return; // intro hold
    fade = Math.min(1, fade + dt / 1800);
    const ready = texCache.get(next);
    if (phase === "wait" && ready) {
      // start a handover: slot B takes the next photo
      texB = ready;
      phase = "mix";
      phaseT = 0;
    } else if (phase === "mix" && phaseT >= MIX_MS) {
      // handover done: B becomes the resolved photo in slot A
      texA = texB;
      hasA = 1;
      phase = "hold";
      phaseT = 0;
      if (photos.length > 1) {
        next = (next + 1) % photos.length;
        if (!texCache.has(next)) load(next).catch(() => {});
      }
    } else if (phase === "hold" && phaseT >= HOLD_MS && photos.length > 1) {
      phase = "wait";
    }
  };

  // --- loop: only while on screen and the tab is visible ---
  let raf = 0;
  let last = 0;
  let visible = true;
  const tick = (now: number) => {
    raf = 0;
    if (!visible || document.hidden || disposed) return;
    const dt = now - last;
    if (dt >= FRAME_MS - 2) {
      last = now;
      step(Math.min(dt, 100));
      draw();
    }
    raf = requestAnimationFrame(tick);
  };
  const start = () => {
    if (!raf && !disposed) {
      last = performance.now();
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
  const onLost = (e: Event) => {
    e.preventDefault();
    disposed = true;
    canvas.style.opacity = "0";
  };
  canvas.addEventListener("webglcontextlost", onLost);

  load(0).catch(() => {});
  start();

  return {
    dispose: () => {
      disposed = true;
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener("visibilitychange", onVis);
      canvas.removeEventListener("webglcontextlost", onLost);
      texCache.forEach((t) => gl.deleteTexture(t));
      gl.deleteBuffer(buf);
      gl.deleteProgram(prog);
    },
  };
}
