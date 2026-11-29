import { AnatomyStage } from "@/components/anatomy/AnatomyStage";
import { Eyebrow } from "@/components/Eyebrow";
import { NAME_X, P, PLATE_H, VB_H, VB_W, plateWidth, platePath, pts, route, type V3 } from "@/components/anatomy/anatomy-geometry";

// "Anatomy of an event" (DIRECTION.md §3 row 4). A generated isometric SVG of a typical
// KITAMEN esports event, one <g data-layer> per job, plus a server-rendered legend that says
// what KITAMEN runs at each layer (the crawlable content).
//
// Round 5 (owner, 2026-11-29): the event floor is a lit board sitting on a faint isometric circuit
// board. Feed traces run into it from all sides and carry volt pulses (FULL mode); a signal run
// goes from the broadcast rack to the stage. Callouts are plates with right-angle leaders and can
// be dragged (AnatomyStage re-routes the line). Magenta = the things people look at (LED wall,
// brand booth); volt = signal, data and power.
//
// Tear down leaves a blueprint behind: every footprint as a floor marking (MARKS), looping.
//
// FULL mode (AnatomyStage) builds it layer by layer and adds Tear down / Construct / Action. The
// Action-only parts (.anatomy-fx, .led-frame, .anatomy-ring, .crew-dot) start hidden and are decorative.

const VOLT = "#c6ff00";
const MAGENTA = "#ff007f";

type Tone = "base" | "screen" | "accent" | "desk" | "volt";
const TONES: Record<Tone, [string, string, string]> = {
  // top, right face (x+w), left face (y+d)
  base: ["#2a2a31", "#1c1c21", "#151519"],
  desk: ["#33333b", "#222228", "#1a1a1f"],
  screen: ["#2a0016", MAGENTA, "#1a000e"],
  accent: [MAGENTA, "#b3005a", "#80003f"],
  volt: [VOLT, "#8fb800", "#5f7a00"],
};

function Box({ x, y, z = 0, w, d, h, tone = "base" }: { x: number; y: number; z?: number; w: number; d: number; h: number; tone?: Tone }) {
  const [t, r, l] = TONES[tone];
  const stroke = "#4a4a54";
  return (
    <g>
      <polygon points={pts([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]])} fill={r} stroke={stroke} strokeWidth={0.6} />
      <polygon points={pts([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]])} fill={l} stroke={stroke} strokeWidth={0.6} />
      <polygon points={pts([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]])} fill={t} stroke={stroke} strokeWidth={0.6} />
    </g>
  );
}

/** A rectangle on the LED wall's visible face (the plane x = 1.0), for the Action-mode frames. */
const screenRect = (y0: number, y1: number, z0: number, z1: number) =>
  pts([[1, y0, z0], [1, y1, z0], [1, y1, z1], [1, y0, z1]]);

/** Crew walking routes in world units (closed loops), kept to open floor so no dot crosses a box. */
const CREW: [number, number][][] = [
  [[5.2, 2], [5.2, 9.6], [8.8, 9.6], [8.8, 2], [5.2, 2]],
  [[11.2, 12.6], [11.2, 1.8], [14.2, 1.8], [11.2, 1.8], [11.2, 12.6]],
  [[11.6, 13.6], [19.4, 13.6], [19.4, 3.2], [19.4, 13.6], [11.6, 13.6]],
];
const CASTERS = [11.75, 12.85];

// ---------------------------------------------------------------------------
// The circuit board under the event (all on the floor plane, z = 0)
// ---------------------------------------------------------------------------
type V2 = [number, number];
const FLOOR = { w: 20, d: 14 };
const line2 = (ps: V2[]) => ps.map(([x, y], i) => `${i ? "L" : "M"}${P([x, y, 0]).map((n) => n.toFixed(1)).join(",")}`).join(" ");

/** Feed traces: each starts far out and ENDS on the board's edge, so a pulse travels inward. */
const FEEDS: V2[][] = [
  [[-13, 2], [-6, 2], [-4, 4], [0, 4]],
  [[-11, 11], [-5, 11], [-3, 9], [0, 9]],
  [[6, -12], [6, -5], [4, -3], [4, 0]],
  [[14, -10], [14, -4], [16, -2], [16, 0]],
  [[31, 5], [25, 5], [23, 7], [20, 7]],
  [[29, 13], [24, 13], [22, 11], [20, 11]],
  [[9, 25], [9, 19], [10, 18], [10, 14]],
  [[3, 24], [3, 18], [5, 16], [5, 14]],
];
/** Signal runs on the board itself: broadcast rack → stage, and rack → caster desk. */
const SIGNALS: V2[][] = [
  [[9.9, 12.4], [9.9, 10.6], [8.4, 9.1], [4.5, 9.1]],
  [[9.2, 13.4], [7.5, 13.4]],
];
const CHIPS: [number, number, number, number][] = [
  [-9, 5, 3, 2],
  [24, -5, 3, 2],
  [12, 19, 2, 3],
  [-7, 16, 2, 2],
  [26, 8, 2, 3],
  [1, -8, 3, 2],
];

/** Background traces, generated once from a fixed seed (same on server and client, every build). */
function backgroundTraces() {
  let s = 2027;
  const rnd = () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const near = (x: number, y: number, m = 1.4) => x > -m && x < FLOOR.w + m && y > -m && y < FLOOR.d + m;
  const out: V2[][] = [];
  for (let i = 0; i < 160 && out.length < 46; i++) {
    let x = Math.round(-20 + rnd() * 60);
    let y = Math.round(-16 + rnd() * 46);
    if (near(x, y)) continue;
    const dir: V2 = rnd() < 0.5 ? [rnd() < 0.5 ? 1 : -1, 0] : [0, rnd() < 0.5 ? 1 : -1];
    const path: V2[] = [[x, y]];
    let ok = true;
    for (let seg = 0; seg < 3 && ok; seg++) {
      const len = 2 + Math.floor(rnd() * 6);
      for (let t = 1; t <= len; t++) if (near(x + dir[0] * t, y + dir[1] * t)) ok = false;
      if (!ok) break;
      x += dir[0] * len;
      y += dir[1] * len;
      path.push([x, y]);
      if (seg < 2) {
        // a 45° jog, the way board traces change lanes
        const j = 1 + Math.floor(rnd() * 2);
        const side = rnd() < 0.5 ? 1 : -1;
        const jx = x + (dir[0] + (dir[0] ? 0 : side)) * j;
        const jy = y + (dir[1] + (dir[1] ? 0 : side)) * j;
        if (near(jx, jy)) break;
        x = jx;
        y = jy;
        path.push([x, y]);
      }
    }
    if (ok && path.length > 2) out.push(path);
  }
  return out;
}

// ---------------------------------------------------------------------------
// Blueprint: the setup as flat floor markings, shown while the event is torn down
// ---------------------------------------------------------------------------
// Each mark is the footprint [x, y, w, d] of something that stands on the board. Labels lie flat on
// the floor, reading along the board's x or y axis. No dimensions: the diagram is a typical event,
// not a measured plan, so it carries names only.
const MARKS: { r: [number, number, number, number]; label?: string; at?: V2; along?: "x" | "y"; zone?: boolean }[] = [
  { r: [0.5, 1, 4, 12], label: "01 STAGE", at: [0.6, 0.78], along: "x" },
  { r: [0.5, 3, 0.5, 8], label: "LED WALL", at: [1.45, 10.8], along: "y" },
  { r: [2, 1.8, 1.4, 3.6], label: "02 STATIONS", at: [3.95, 5.35], along: "y" },
  { r: [2, 8.6, 1.4, 3.6], label: "02 STATIONS", at: [3.95, 12.15], along: "y" },
  { r: [6.6, 5.6, 1.5, 2.8], label: "03 REFEREES", at: [8.6, 8.35], along: "y" },
  { r: [6, 11, 1.5, 2.5], label: "04 CASTERS", at: [6, 10.7], along: "x" },
  { r: [9.2, 12.4, 1.4, 1.2], label: "05 RACK", at: [10.9, 13.55], along: "x" },
  { r: [15, 0.6, 3, 1.8], label: "06 BRAND BOOTH", at: [15, 2.95], along: "x" },
  { r: [12.2, 3.3, 6.8, 8.5], label: "06 CROWD", at: [12.5, 11.45], along: "x", zone: true },
];
/** SVG matrix that lays text flat on the floor, along world +x, or along world -y (reads up-right). */
const flat = (at: V2, along: "x" | "y" = "x") => {
  const [px, py] = P([at[0], at[1], 0]);
  const c = Math.cos(Math.PI / 6).toFixed(4);
  return along === "x" ? `matrix(${c},0.5,-${c},0.5,${px.toFixed(1)},${py.toFixed(1)})` : `matrix(${c},-0.5,${c},0.5,${px.toFixed(1)},${py.toFixed(1)})`;
};
/** Solid corner brackets for a footprint: the tape marks a crew lays down first. */
const corners = ([x, y, w, d]: [number, number, number, number]) => {
  const t = Math.min(0.45, w / 3, d / 3);
  return [
    [[x + t, y], [x, y], [x, y + t]],
    [[x + w - t, y], [x + w, y], [x + w, y + t]],
    [[x + w, y + d - t], [x + w, y + d], [x + w - t, y + d]],
    [[x + t, y + d], [x, y + d], [x, y + d - t]],
  ].map((c) => line2(c as V2[]));
};

// ---------------------------------------------------------------------------
// Callouts: anchor on the model (world), plate position on the sheet (screen)
// ---------------------------------------------------------------------------
const CALLOUTS: { name: string; at: V3; x: number; y: number }[] = [
  { name: "Stage & LED wall", at: [0.75, 7, 6.3], x: 170, y: 36 }, // straight up
  { name: "Player stations", at: [2.7, 10.4, 2], x: 10, y: 239 }, // straight across
  { name: "Referee desk", at: [7.35, 7, 0.9], x: 460, y: 277 }, // straight across
  { name: "Caster desk", at: [6.75, 12.25, 0.9], x: 150, y: 440 }, // straight down
  { name: "Broadcast rack", at: [9.9, 13, 2.95], x: 300, y: 478 }, // straight down, one row lower
  { name: "Crowd & brand zone", at: [16.5, 1.5, 1.85], x: 566, y: 204 }, // straight up
];

const layers = [
  {
    title: "Stage & LED wall",
    body: "Stage build, the main screen and show graphics — the frame every camera and every fan looks at.",
  },
  {
    title: "Player stations",
    body: "PCs or consoles, network and power, with device parity so no team is disadvantaged by hardware.",
  },
  {
    title: "Referee desk",
    body: "Game Marshals, observers and a clerk of game — staffed to our 13-role Game Official Standards.",
  },
  {
    title: "Caster desk",
    body: "Hosts and shoutcasters in Malay and English, cued from one run-of-show.",
  },
  {
    title: "Broadcast rack",
    body: "Vision mixing, replays, overlays and a stable stream to every platform your audience uses.",
  },
  {
    title: "Crowd & brand zone",
    body: "Queues, free-play stations and sponsor booths — where the audience meets your brand.",
  },
];

export function EventAnatomy() {
  // board grid: a line every unit, every second one heavier
  const grid: { d: string; major: boolean }[] = [];
  for (let i = 0; i <= FLOOR.w; i++) grid.push({ d: line2([[i, 0], [i, FLOOR.d]]), major: i % 2 === 0 });
  for (let j = 0; j <= FLOOR.d; j++) grid.push({ d: line2([[0, j], [FLOOR.w, j]]), major: j % 2 === 0 });
  // the wider sheet the board sits on
  const sheet: string[] = [];
  for (let i = -20; i <= 40; i += 2) sheet.push(line2([[i, -16], [i, 30]]));
  for (let j = -16; j <= 30; j += 2) sheet.push(line2([[-20, j], [40, j]]));
  const traces = backgroundTraces();

  const crowd: V3[] = [];
  for (let x = 12.5; x <= 18.5; x += 1.2) for (let y = 3; y <= 11.5; y += 1.1) crowd.push([x + ((y * 7) % 0.5), y, 0]);

  const [fx, fy] = P([FLOOR.w / 2, FLOOR.d / 2, 0]);

  return (
    <section aria-labelledby="anatomy" data-stinger="02 Anatomy of an event" data-enter="parallax" data-next-at="0.9" className="anatomy overflow-clip border-b border-zinc-800 px-6 py-16 md:px-10 md:py-32">
      <div className="mx-auto grid max-w-[1600px] grid-cols-1 items-center gap-8 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)] lg:gap-12">
        {/* Below lg this column dissolves (display: contents) so the order can be heading → diagram
            → legend: on a phone the diagram should come before the list that explains it.
            Under 640px (with JS) the legend becomes a 3×2 grid of tiles with ONE description line
            above it; tap a tile or a pin to pick the layer (AnatomyStage + globals.css). Without
            JS it stays the full list. */}
        <div className="relative z-10 max-lg:contents">
          <div data-depth="1" className="max-lg:order-1">
            <Eyebrow n="02">Anatomy of an event</Eyebrow>
            <h2 id="anatomy" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-white">
              Six layers. One crew.
            </h2>
          </div>
          <ol data-depth="1" className="anatomy-legend border-t border-zinc-800 max-lg:order-3 lg:mt-8">
            {layers.map((l, i) => (
              <li key={l.title} data-layer={i + 1} className="grid grid-cols-[auto_1fr] gap-x-4 border-b border-zinc-800 py-2.5 transition-opacity duration-300 sm:py-3.5">
                <span className="anatomy-num text-label pt-0.5 text-accent">{String(i + 1).padStart(2, "0")}</span>
                <span>
                  <span className="anatomy-title display block text-[clamp(14px,1.2vw,17px)] text-white">{l.title}</span>
                  <span className="anatomy-body text-body-sm mt-1 block text-zinc-400">{l.body}</span>
                </span>
              </li>
            ))}
          </ol>
        </div>

        <div data-depth="2" className="max-lg:order-2">
        <AnatomyStage>
          <svg viewBox={`0 0 ${VB_W} ${VB_H}`} role="img" aria-labelledby="anatomy-svg-title" className="anatomy-svg h-auto w-full overflow-visible max-sm:-mx-[13%] max-sm:w-[126%] max-sm:max-w-none">
            <title id="anatomy-svg-title">Isometric diagram of an esports event: stage and LED wall, player stations, referee desk, caster desk, broadcast rack, crowd and brand zone</title>
            <defs>
              <radialGradient id="anatomy-fade" gradientUnits="userSpaceOnUse" cx={fx} cy={fy} r={620}>
                <stop offset="0" stopColor="#fff" />
                <stop offset="0.5" stopColor="#fff" stopOpacity="0.75" />
                <stop offset="1" stopColor="#fff" stopOpacity="0" />
              </radialGradient>
              <mask id="anatomy-mask" maskUnits="userSpaceOnUse" x={-900} y={-700} width={2600} height={2000}>
                <rect x={-900} y={-700} width={2600} height={2000} fill="url(#anatomy-fade)" />
              </mask>
            </defs>

            {/* The circuit board the event sits on: decorative, bleeds past the diagram and fades out */}
            <g aria-hidden="true" mask="url(#anatomy-mask)" fill="none">
              {sheet.map((d, i) => (
                <path key={i} d={d} stroke="#19191e" strokeWidth={0.7} />
              ))}
              {traces.map((t, i) => (
                <g key={i} stroke="#34343e">
                  <path d={line2(t)} strokeWidth={1} strokeLinejoin="round" />
                  {[t[0], t[t.length - 1]].map(([x, y], k) => {
                    const [cx, cy] = P([x, y, 0]);
                    return <circle key={k} cx={cx} cy={cy} r={1.9} fill="#0a0a0b" strokeWidth={1} />;
                  })}
                </g>
              ))}
              {CHIPS.map(([x, y, w, d], i) => (
                <g key={i}>
                  <polygon points={pts([[x, y, 0], [x + w, y, 0], [x + w, y + d, 0], [x, y + d, 0]])} fill="#0f0f12" stroke="#34343c" strokeWidth={1} />
                  {Array.from({ length: Math.round(w * 2) }, (_, k) => (
                    <path key={k} d={line2([[x + 0.25 + k * 0.5, y - 0.45], [x + 0.25 + k * 0.5, y]])} stroke="#34343c" strokeWidth={1} />
                  ))}
                </g>
              ))}
              {FEEDS.map((f, i) => {
                const [cx, cy] = P([f[0][0], f[0][1], 0]);
                return (
                  <g key={i}>
                    <path className="anatomy-feed" d={line2(f)} stroke="#4a4a56" strokeWidth={1.3} strokeLinejoin="round" />
                    <circle cx={cx} cy={cy} r={2.6} fill="#0a0a0b" stroke="#4a4a56" strokeWidth={1.2} />
                  </g>
                );
              })}
            </g>
            {/* Power and data arriving: volt pulses along the feeds (FULL mode; static and hidden otherwise) */}
            <g aria-hidden="true" fill="none">
              {FEEDS.map((f, i) => (
                <path
                  key={i}
                  className="anatomy-pulse"
                  d={line2(f)}
                  pathLength={100}
                  stroke={VOLT}
                  strokeWidth={1.6}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  style={{ animationDelay: `${-(i * 0.83) % 3.4}s` }}
                />
              ))}
            </g>

            <g data-layer="0">
              {/* the board: a lit slab with an edge, so the event reads as sitting ON something */}
              <polygon points={pts([[FLOOR.w, 0, 0], [FLOOR.w, FLOOR.d, 0], [FLOOR.w, FLOOR.d, -0.35], [FLOOR.w, 0, -0.35]])} fill="#111114" stroke="#3a3a44" strokeWidth={0.7} />
              <polygon points={pts([[0, FLOOR.d, 0], [FLOOR.w, FLOOR.d, 0], [FLOOR.w, FLOOR.d, -0.35], [0, FLOOR.d, -0.35]])} fill="#0d0d10" stroke="#3a3a44" strokeWidth={0.7} />
              <polygon points={pts([[0, 0, 0], [FLOOR.w, 0, 0], [FLOOR.w, FLOOR.d, 0], [0, FLOOR.d, 0]])} fill="#1a1a20" stroke="#565662" strokeWidth={0.9} />
              {grid.map((g, i) => (
                <path key={i} className="anatomy-grid" d={g.d} stroke={g.major ? "#3a3a45" : "#27272e"} strokeWidth={g.major ? 0.8 : 0.5} fill="none" />
              ))}
              {/* where each feed lands on the board's edge */}
              {FEEDS.map((f, i) => {
                const [cx, cy] = P([f[f.length - 1][0], f[f.length - 1][1], 0]);
                return <rect key={i} x={cx - 2.5} y={cy - 2.5} width={5} height={5} fill={VOLT} opacity={0.85} />;
              })}
              {/* Blueprint (Tear down only, FULL mode): every footprint as a floor marking with marching
                  dashes, flat labels, and a scan line that keeps sweeping the board */}
              <g className="anatomy-blueprint" aria-hidden="true" fill="none">
                {MARKS.map((m, i) => {
                  const [x, y, w, d] = m.r;
                  return (
                    <g key={i}>
                      <polygon
                        className="anatomy-mark"
                        points={pts([[x, y, 0], [x + w, y, 0], [x + w, y + d, 0], [x, y + d, 0]])}
                        fill={VOLT}
                        fillOpacity={m.zone ? 0.03 : 0.06}
                        stroke={VOLT}
                        strokeOpacity={m.zone ? 0.55 : 0.9}
                        strokeWidth={1}
                        strokeDasharray={m.zone ? "2 5" : "5 4"}
                      />
                      {m.zone && <path d={`${line2([[x, y], [x + w, y + d]])} ${line2([[x + w, y], [x, y + d]])}`} stroke={VOLT} strokeOpacity={0.18} strokeWidth={0.8} />}
                      {corners(m.r).map((c, k) => (
                        <path key={k} d={c} stroke={VOLT} strokeWidth={1.6} strokeLinecap="square" />
                      ))}
                      {m.label && m.at && (
                        <text transform={flat(m.at, m.along)} fill={VOLT} fillOpacity={0.9} fontSize={7.5} fontFamily="var(--font-mono)" letterSpacing="0.1em">
                          {m.label}
                        </text>
                      )}
                    </g>
                  );
                })}
                <g className="anatomy-scan" style={{ "--sx": `${(P([FLOOR.w, 0, 0])[0] - P([0, 0, 0])[0]).toFixed(1)}px`, "--sy": `${(P([FLOOR.w, 0, 0])[1] - P([0, 0, 0])[1]).toFixed(1)}px` } as React.CSSProperties}>
                  <path d={line2([[0, 0], [0, FLOOR.d]])} stroke={VOLT} strokeWidth={1.6} />
                  <path d={line2([[-0.5, 0], [-0.5, FLOOR.d]])} stroke={VOLT} strokeOpacity={0.35} strokeWidth={1} />
                  <path d={line2([[-1.1, 0], [-1.1, FLOOR.d]])} stroke={VOLT} strokeOpacity={0.14} strokeWidth={1} />
                </g>
              </g>
              {/* signal runs on the board: broadcast rack → stage, rack → caster desk */}
              {SIGNALS.map((sg, i) => (
                <g key={i} className="anatomy-signal" aria-hidden="true" fill="none" strokeLinejoin="round">
                  <path d={line2(sg)} stroke={VOLT} strokeOpacity={0.3} strokeWidth={1.2} />
                  <path className="anatomy-pulse" d={line2(sg)} pathLength={100} stroke={VOLT} strokeWidth={1.8} strokeLinecap="round" style={{ animationDelay: `${-i * 1.3}s` }} />
                </g>
              ))}
            </g>
            <g data-layer="1">
              <Box x={0.5} y={1} w={4} d={12} h={0.8} />
              <Box x={0.5} y={3} z={0.8} w={0.5} d={8} h={5.5} tone="screen" />
              <g aria-hidden="true">
                <g className="led-frame" opacity={0}>
                  <polygon points={screenRect(3.5, 6.6, 1.6, 5)} fill="#0a0a0b" />
                  <polygon points={screenRect(7.4, 10.5, 1.6, 5)} fill="#0a0a0b" />
                  <polygon points={screenRect(6.8, 7.2, 3, 3.6)} fill="#fafafa" />
                </g>
                <g className="led-frame" opacity={0}>
                  <polygon points={screenRect(3.5, 10.5, 5, 5.7)} fill="#0a0a0b" />
                  <polygon points={screenRect(3.5, 10.5, 1.4, 4.4)} fill="#0a0a0b" />
                  <polygon points={screenRect(4.6, 5.6, 2.2, 3.8)} fill="#fafafa" />
                  <polygon points={screenRect(8.4, 9.4, 2.2, 3.8)} fill="#fafafa" />
                </g>
                <g className="led-frame" opacity={0}>
                  {[1.4, 2.6, 3.8, 5].map((z, i) => (
                    <polygon key={z} points={screenRect(3.5 + i * 0.9, 10.5, z, z + 0.55)} fill={i % 2 ? "#0a0a0b" : "#fafafa"} />
                  ))}
                </g>
              </g>
            </g>
            <g data-layer="2">
              <Box x={2} y={1.8} z={0.8} w={1.4} d={3.6} h={0.6} tone="desk" />
              <Box x={2} y={8.6} z={0.8} w={1.4} d={3.6} h={0.6} tone="desk" />
              {[2.2, 3.3, 4.4].map((y) => (
                <Box key={`a${y}`} x={2.1} y={y} z={1.4} w={0.25} d={0.8} h={0.6} />
              ))}
              {[9.0, 10.1, 11.2].map((y) => (
                <Box key={`b${y}`} x={2.1} y={y} z={1.4} w={0.25} d={0.8} h={0.6} />
              ))}
            </g>
            <g data-layer="3">
              <Box x={6.6} y={5.6} w={1.5} d={2.8} h={0.9} tone="desk" />
              <Box x={6.7} y={6.4} z={0.9} w={0.2} d={1.2} h={0.5} tone="accent" />
            </g>
            <g data-layer="4">
              <g className="anatomy-fx" opacity={0} aria-hidden="true">
                {CASTERS.map((y) => {
                  const [hx, hy] = P([5.42, y, 1.55]);
                  return (
                    <g key={y}>
                      <Box x={5.2} y={y - 0.3} w={0.45} d={0.6} h={1.1} tone="desk" />
                      <circle cx={hx} cy={hy} r={3.4} fill="#d4d4d8" />
                    </g>
                  );
                })}
              </g>
              <Box x={6} y={11} w={1.5} d={2.5} h={0.9} tone="desk" />
              <Box x={6.1} y={11.6} z={0.9} w={0.2} d={1.2} h={0.5} />
              <g className="anatomy-fx" opacity={0} aria-hidden="true">
                {CASTERS.map((y, c) => {
                  const [hx, hy] = P([5.42, y, 1.55]);
                  return [-4, 0, 4].map((dx) => (
                    <rect key={`${c}${dx}`} className="caster-meter" data-caster={c} x={hx + dx - 1.1} y={hy - 18} width={2.2} height={9} fill={MAGENTA} style={{ transformBox: "fill-box", transformOrigin: "50% 100%" }} />
                  ));
                })}
              </g>
            </g>
            <g data-layer="5">
              <Box x={9.2} y={12.4} w={1.4} d={1.2} h={2.6} />
              <Box x={9.25} y={12.5} z={2.6} w={0.2} d={1} h={0.35} tone="volt" />
              {[0, 1, 2].map((i) => {
                const [rx, ry] = P([9.35, 13, 3.1]);
                return <circle key={i} className="anatomy-ring" aria-hidden="true" cx={rx} cy={ry} r={3} fill="none" stroke={VOLT} strokeWidth={1.2} opacity={0} />;
              })}
            </g>
            <g data-layer="6">
              {crowd.map(([x, y], i) => {
                const [cx, cy] = P([x, y, 0.35]);
                return <circle key={i} className="crowd-dot" cx={cx} cy={cy} r={2.6} fill={i % 9 === 0 ? MAGENTA : i % 9 === 4 ? VOLT : "#6b6b76"} />;
              })}
              <Box x={15} y={0.6} w={3} d={1.8} h={1.6} />
              <Box x={15} y={0.6} z={1.6} w={3} d={1.8} h={0.25} tone="accent" />
            </g>
            <g className="anatomy-fx" opacity={0} aria-hidden="true">
              {CREW.map((r, i) => {
                const sp = r.map((v) => P([v[0], v[1], 0.3]).map((n) => Number(n.toFixed(1))));
                return (
                  <circle key={i} className="crew-dot" data-route={JSON.stringify(sp)} cx={sp[0][0]} cy={sp[0][1]} r={3.2} fill="#fafafa" stroke={MAGENTA} strokeWidth={1.5} />
                );
              })}
            </g>

            {/* Callouts. ≥640px: a plate + right-angle leader per layer, draggable (AnatomyStage).
                Below that the plates would be unreadably small, so each anchor gets a numbered pin
                that matches the legend. */}
            {CALLOUTS.map((c, i) => {
              const [ax, ay] = P(c.at);
              const w = plateWidth(c.name);
              const n = String(i + 1).padStart(2, "0");
              return (
                <g key={c.name} className="anatomy-label">
                  <path className="anatomy-leader max-sm:hidden" data-n={i} d={route(ax, ay, c.x, c.y, w)} fill="none" stroke="#b4b4be" strokeWidth={1} />
                  <circle className="max-sm:hidden" cx={ax} cy={ay} r={6} fill="none" stroke={VOLT} strokeOpacity={0.35} strokeWidth={1} />
                  <circle className="max-sm:hidden" cx={ax} cy={ay} r={2.6} fill={VOLT} />
                  <g className="anatomy-pin sm:hidden" data-n={i} aria-hidden="true">
                    {/* a bigger invisible target: the visible pin is only about 16px across on a phone */}
                    <circle cx={ax} cy={ay} r={28} fill="transparent" />
                    <circle cx={ax} cy={ay} r={15} fill="#0d0d10" stroke={VOLT} strokeWidth={1.5} />
                    <text x={ax} y={ay + 5.5} textAnchor="middle" fill="#fafafa" fontSize={15} fontFamily="var(--font-mono)">
                      {i + 1}
                    </text>
                  </g>
                  <g
                    className="anatomy-callout max-sm:hidden"
                    data-n={i}
                    data-ax={ax.toFixed(1)}
                    data-ay={ay.toFixed(1)}
                    data-x={c.x}
                    data-y={c.y}
                    data-w={w}
                    transform={`translate(${c.x},${c.y})`}
                  >
                    <path d={platePath(w)} fill="#0d0d10" stroke="#52525b" strokeWidth={1} />
                    <text x={10} y={PLATE_H / 2 + 4} fill={VOLT} fontSize={11} fontFamily="var(--font-mono)" letterSpacing="0.08em">
                      {n}
                    </text>
                    <text x={NAME_X} y={PLATE_H / 2 + 4} fill="#f4f4f5" fontSize={11} fontFamily="var(--font-mono)" letterSpacing="0.08em">
                      {c.name.toUpperCase()}
                    </text>
                  </g>
                </g>
              );
            })}
          </svg>
        </AnatomyStage>
        </div>
      </div>
    </section>
  );
}
