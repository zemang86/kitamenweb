// Mist behind the controller, with steam vents (owner round 4, 2026-11-29: "add some mist or
// cloud effects… maybe let out some steam", so the black shell has something to stand against).
//
// One fullscreen quad in raw WebGL2 behind the (transparent) three.js canvas:
// - mist: two warped noise fields drifting slowly, grey with a magenta tint to the left and volt
//   to the right, densest behind the controller so its silhouette reads; it thickens as the
//   controller opens;
// - steam: three plumes (straight up from the centre, and out of each side) that only show while
//   `steam` is above zero. ControllerStage feeds it: a little for every bit of scroll through the
//   deconstruct, a burst whenever a part group lets go. It dissipates in a couple of seconds.
// Half resolution, 30 fps cap, paused off screen and in hidden tabs. FULL mode only.

const VERT = /* glsl */ `#version 300 es
in vec2 aPos;
void main() { gl_Position = vec4(aPos, 0.0, 1.0); }
`;

const FRAG = /* glsl */ `#version 300 es
precision highp float;
uniform vec2 uRes;
uniform float uTime;
uniform float uOpen;
uniform float uSteam;
uniform vec3 uA;
uniform vec3 uB;
out vec4 outColor;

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
// A jet of steam from origin o along unit direction d: a widening, wobbling cone of rising puffs.
float plume(vec2 p, vec2 o, vec2 d, float seed) {
  vec2 r = p - o;
  float along = dot(r, d);
  float across = dot(r, vec2(-d.y, d.x));
  float wob = (vnoise(vec2(along * 3.0 - uTime * 0.8, seed)) - 0.5) * 0.24 * along;
  float width = 0.03 + along * 0.42;
  float cone = smoothstep(width, width * 0.15, abs(across + wob)) * smoothstep(0.0, 0.06, along) * smoothstep(0.62, 0.12, along);
  float puff = fbm(vec2(across * 5.0 + seed, along * 3.2 - uTime * 1.1));
  return cone * smoothstep(0.28, 0.7, puff);
}

void main() {
  vec2 uv = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y) / uRes; // top-left origin
  float aspect = uRes.x / uRes.y;
  vec2 p = (uv - 0.5) * vec2(aspect, 1.0);

  float warp = fbm(p * 1.2 + vec2(uTime * 0.02, -uTime * 0.012));
  float m = fbm(p * 1.9 + vec2(-uTime * 0.04, uTime * 0.014) + warp * 1.5);
  float mist = smoothstep(0.24, 0.72, m);

  // densest behind the controller, gone by the edges of the canvas
  // (an ellipse inscribed in the canvas, whatever its shape, so there is never a boxy edge)
  float body = smoothstep(1.0, 0.08, length((uv - 0.5) * 2.0));
  float edge = smoothstep(1.0, 0.72, length((uv - 0.5) * 2.0));

  vec3 tint = mix(uA, uB, smoothstep(-0.45, 0.45, p.x + (warp - 0.5) * 0.7));
  vec3 mistCol = mix(vec3(0.62, 0.64, 0.7), tint, 0.3);
  // a flat haze lifts the black behind the shell; the noise on top gives it movement
  float ma = body * (0.07 + mist * (0.36 + 0.16 * uOpen));

  float s = plume(p, vec2(0.0, 0.02), vec2(0.0, -1.0), 1.0)
          + plume(p, vec2(-0.2, 0.03), normalize(vec2(-0.8, -0.6)), 4.0)
          + plume(p, vec2(0.2, 0.03), normalize(vec2(0.8, -0.6)), 7.0);
  float sa = clamp(s, 0.0, 1.0) * uSteam * 0.5;
  vec3 steamCol = mix(vec3(0.86, 0.88, 0.9), tint, 0.12);

  vec3 rgb = (mistCol * ma + steamCol * sa) * edge; // light added over the dark ground (premultiplied)
  outColor = vec4(rgb, clamp(max(rgb.r, max(rgb.g, rgb.b)), 0.0, 1.0));
}
`;

const SCALE = 0.5;
const FRAME_MS = 1000 / 30;
const STEAM_HALF_LIFE_S = 0.9;

export type MistHandle = {
  /** Deconstruct progress 0..1: the mist thickens as the controller opens. */
  setOpen: (p: number) => void;
  /** Let out steam: 1 = a full burst. Adds up, then dissipates. */
  vent: (amount: number) => void;
  dispose: () => void;
};

const rgb = (hex: string): [number, number, number] => {
  const n = parseInt(hex.replace("#", ""), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
};

export function createControllerMist(canvas: HTMLCanvasElement, colours: { a: string; b: string }): MistHandle | null {
  const gl = canvas.getContext("webgl2", { alpha: true, antialias: false, depth: false, stencil: false, powerPreference: "low-power" });
  if (!gl) return null;
  const prog = gl.createProgram()!;
  for (const [type, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]] as const) {
    const sh = gl.createShader(type)!;
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) return null;
    gl.attachShader(prog, sh);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog);

  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(prog, "aPos");
  gl.enableVertexAttribArray(loc);
  gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

  const u = (n: string) => gl.getUniformLocation(prog, n);
  const U = { res: u("uRes"), time: u("uTime"), open: u("uOpen"), steam: u("uSteam") };
  gl.uniform3f(u("uA"), ...rgb(colours.a));
  gl.uniform3f(u("uB"), ...rgb(colours.b));

  const resize = () => {
    const w = Math.max(2, Math.round(canvas.clientWidth * SCALE));
    const h = Math.max(2, Math.round(canvas.clientHeight * SCALE));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    gl.uniform2f(U.res, w, h);
  };
  const ro = new ResizeObserver(resize);
  ro.observe(canvas);
  resize();

  let open = 0;
  let openNow = 0;
  let steam = 0;
  let time = 0;
  let raf = 0;
  let last = 0;
  let visible = false;
  let disposed = false;

  const tick = (now: number) => {
    raf = 0;
    if (!visible || document.hidden || disposed) return;
    const dt = now - last;
    if (dt >= FRAME_MS - 2) {
      last = now;
      const s = Math.min(dt, 100) / 1000;
      time += s;
      openNow += (open - openNow) * Math.min(1, s * 4);
      steam *= Math.pow(0.5, s / STEAM_HALF_LIFE_S);
      gl.uniform1f(U.time, time);
      gl.uniform1f(U.open, openNow);
      gl.uniform1f(U.steam, Math.min(1.25, steam));
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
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

  return {
    setOpen: (p) => {
      open = Math.min(1, Math.max(0, p));
    },
    vent: (amount) => {
      steam = Math.min(1.6, steam + amount);
    },
    dispose: () => {
      disposed = true;
      cancelAnimationFrame(raf);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener("visibilitychange", onVis);
      canvas.removeEventListener("webglcontextlost", onLost);
      gl.deleteBuffer(buf);
      gl.deleteProgram(prog);
    },
  };
}
