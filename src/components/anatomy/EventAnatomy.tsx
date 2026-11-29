import { AnatomyStage } from "@/components/anatomy/AnatomyStage";
import { Eyebrow } from "@/components/Eyebrow";
import { StingerBand } from "@/components/stinger/StingerBand";

// "Anatomy of an event" (DIRECTION.md §3 row 4). A generated isometric SVG of a typical
// KITAMEN esports event, one <g data-layer> per job, plus a server-rendered legend that says
// what KITAMEN runs at each layer (the crawlable content). FULL mode (AnatomyStage) builds it
// layer by layer and adds Tear down / Construct / Action. The Action-only parts below
// (.anatomy-fx, .led-frame, .anatomy-ring, .crew-dot) start hidden and are decorative.

const C = Math.cos(Math.PI / 6);
const S = 0.5;
const U = 22; // px per world unit
const OX = 320;
const OY = 125;

type V3 = [number, number, number];
const P = ([x, y, z]: V3) => [(x - y) * C * U + OX, (x + y) * S * U - z * U + OY] as const;
const pts = (vs: V3[]) => vs.map((v) => P(v).map((n) => n.toFixed(1)).join(",")).join(" ");

type Tone = "base" | "screen" | "accent" | "desk";
const TONES: Record<Tone, [string, string, string]> = {
  // top, right face (x+w), left face (y+d)
  base: ["#232329", "#18181c", "#121215"],
  desk: ["#2b2b31", "#1d1d22", "#16161a"],
  screen: ["#2a0016", "#ff007f", "#1a000e"],
  accent: ["#ff007f", "#b3005a", "#80003f"],
};

function Box({ x, y, z = 0, w, d, h, tone = "base" }: { x: number; y: number; z?: number; w: number; d: number; h: number; tone?: Tone }) {
  const [t, r, l] = TONES[tone];
  const stroke = "#3f3f46";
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

/** Leader line from a world point to a label parked in a side column (left or right edge). */
function Label({ at, side, y, text, n }: { at: V3; side: "left" | "right"; y: number; text: string; n: number }) {
  const [ax, ay] = P(at);
  const tx = side === "left" ? 16 : 744;
  const end = side === "left" ? 176 : 584;
  const elbow = side === "left" ? Math.max(end + 14, ax - 40) : Math.min(end - 14, ax + 40);
  return (
    <g className="anatomy-label">
      <circle cx={ax} cy={ay} r={2.5} fill="#ff007f" />
      <polyline className="anatomy-leader" points={`${ax},${ay} ${elbow},${y} ${end},${y}`} fill="none" stroke="#ff007f" strokeWidth={1} />
      <text x={tx} y={y + 4} textAnchor={side === "left" ? "start" : "end"} fill="#e4e4e7" fontSize={11} fontFamily="var(--font-mono)" letterSpacing="0.08em">
        {String(n).padStart(2, "0")} {text.toUpperCase()}
      </text>
    </g>
  );
}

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
  const grid: string[] = [];
  for (let i = 0; i <= 20; i += 2) grid.push(`M${P([i, 0, 0]).join(",")} L${P([i, 14, 0]).join(",")}`);
  for (let j = 0; j <= 14; j += 2) grid.push(`M${P([0, j, 0]).join(",")} L${P([20, j, 0]).join(",")}`);

  const crowd: V3[] = [];
  for (let x = 12.5; x <= 18.5; x += 1.2) for (let y = 3; y <= 11.5; y += 1.1) crowd.push([x + ((y * 7) % 0.5), y, 0]);

  return (
    <section aria-labelledby="anatomy" data-stinger="02 Anatomy of an event" className="anatomy border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
      <StingerBand />
      <div className="mx-auto grid max-w-[1600px] grid-cols-1 items-center gap-12 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]">
        <div>
          <Eyebrow n="02">Anatomy of an event</Eyebrow>
          <h2 id="anatomy" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-white">
            Six layers. One crew.
          </h2>
          <ol className="anatomy-legend mt-8 border-t border-zinc-800">
            {layers.map((l, i) => (
              <li key={l.title} data-layer={i + 1} className="grid grid-cols-[auto_1fr] gap-x-4 border-b border-zinc-800 py-3.5 transition-opacity duration-300">
                <span className="text-label pt-0.5 text-accent">{String(i + 1).padStart(2, "0")}</span>
                <span>
                  <span className="display block text-[clamp(14px,1.2vw,17px)] text-white">{l.title}</span>
                  <span className="text-body-sm mt-1 block text-zinc-400">{l.body}</span>
                </span>
              </li>
            ))}
          </ol>
        </div>

        <AnatomyStage>
          <svg viewBox="0 0 760 520" role="img" aria-labelledby="anatomy-svg-title" className="anatomy-svg h-auto w-full">
            <title id="anatomy-svg-title">Isometric diagram of an esports event: stage and LED wall, player stations, referee desk, caster desk, broadcast rack, crowd and brand zone</title>
            <g data-layer="0">
              <polygon points={pts([[0, 0, 0], [20, 0, 0], [20, 14, 0], [0, 14, 0]])} fill="#0d0d10" />
              {grid.map((d, i) => (
                <path key={i} className="anatomy-grid" d={d} stroke="#27272a" strokeWidth={0.7} fill="none" />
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
                    <rect key={`${c}${dx}`} className="caster-meter" data-caster={c} x={hx + dx - 1.1} y={hy - 18} width={2.2} height={9} fill="#ff007f" style={{ transformBox: "fill-box", transformOrigin: "50% 100%" }} />
                  ));
                })}
              </g>
            </g>
            <g data-layer="5">
              <Box x={9.2} y={12.4} w={1.4} d={1.2} h={2.6} />
              <Box x={9.25} y={12.5} z={2.6} w={0.2} d={1} h={0.35} tone="accent" />
              {[0, 1, 2].map((i) => {
                const [rx, ry] = P([9.35, 13, 3.1]);
                return <circle key={i} className="anatomy-ring" aria-hidden="true" cx={rx} cy={ry} r={3} fill="none" stroke="#ff007f" strokeWidth={1.2} opacity={0} />;
              })}
            </g>
            <g data-layer="6">
              {crowd.map(([x, y], i) => {
                const [cx, cy] = P([x, y, 0.35]);
                return <circle key={i} className="crowd-dot" cx={cx} cy={cy} r={2.6} fill={i % 9 === 0 ? "#ff007f" : "#52525b"} />;
              })}
              <Box x={15} y={0.6} w={3} d={1.8} h={1.6} />
              <Box x={15} y={0.6} z={1.6} w={3} d={1.8} h={0.25} tone="accent" />
            </g>
            <g className="anatomy-fx" opacity={0} aria-hidden="true">
              {CREW.map((route, i) => {
                const sp = route.map((v) => P([v[0], v[1], 0.3]).map((n) => Number(n.toFixed(1))));
                return (
                  <circle key={i} className="crew-dot" data-route={JSON.stringify(sp)} cx={sp[0][0]} cy={sp[0][1]} r={3.2} fill="#fafafa" stroke="#ff007f" strokeWidth={1.5} />
                );
              })}
            </g>
            <Label n={1} at={[0.75, 9, 5.6]} side="left" y={70} text="Stage & LED wall" />
            <Label n={2} at={[2.7, 10.4, 2]} side="left" y={205} text="Player stations" />
            <Label n={3} at={[7.35, 7, 0.9]} side="right" y={140} text="Referee desk" />
            <Label n={4} at={[6.75, 12.25, 0.9]} side="left" y={390} text="Caster desk" />
            <Label n={5} at={[9.9, 13, 2.95]} side="left" y={450} text="Broadcast rack" />
            <Label n={6} at={[16.5, 1.5, 1.85]} side="right" y={225} text="Crowd & brand zone" />
          </svg>
        </AnatomyStage>
      </div>
    </section>
  );
}
