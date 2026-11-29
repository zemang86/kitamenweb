"use client";

import { useEffect, useRef, useState } from "react";

// Design sheets for a THIRD brand colour (owner round 3, 2026-11-29): lime vs turquoise vs
// cyan-blue, each shown as palette, contrast, gradients, real UI pieces on both grounds, and the
// live controller lit with it. Nothing here is wired into the site: the owner picks first, then the
// winner becomes a token. Local review page, noindex.

type Option = {
  id: string;
  name: string;
  hex: string; // on the dark ground
  ink: string; // text-safe version for the fog ground (≥4.5:1)
  feel: string;
  good: string[];
  watch: string[];
};

const OPTIONS: Option[] = [
  {
    id: "lime",
    name: "Volt lime",
    hex: "#c6ff00",
    ink: "#556e00",
    feel: "Loud, sporty, a little acid. The furthest thing from magenta on the wheel, so the two never blur together.",
    good: [
      "Highest contrast of the three on black (16.7:1), so it reads at tiny HUD sizes",
      "Magenta = live, lime = go/ok: an instant two-signal system, and it can replace the emerald status green",
      "Gradient with magenta runs hot (red, orange, yellow): energy, heat, race-day",
    ],
    watch: [
      "Invisible as text on the light ground: there it must be a fill with black text, or the olive ink",
      "Easy to overdo. It should stay under about 10% of any screen",
    ],
  },
  {
    id: "turquoise",
    name: "Turquoise",
    hex: "#19e6d2",
    ink: "#0c7369",
    feel: "Cool, technical, broadcast-graphics clean. Sits beside magenta the way cyan sits beside magenta in print.",
    good: [
      "The smoothest gradient with magenta (through violet and blue): best of the three for glows and lighting",
      "Reads as data / telemetry / signal, which is what the HUD layer is",
      "Calmer than lime, so it can cover more area without shouting",
    ],
    watch: [
      "Magenta + cyan-ish is a familiar pairing (synthwave); it needs the dither, grain and hard shapes to stay ours",
      "The gradient's middle is purple. Keep it to light and glow, never text or buttons",
    ],
  },
  {
    id: "cyan",
    name: "Cyan blue",
    hex: "#00c2ff",
    ink: "#006f91",
    feel: "Turquoise pushed toward blue: more screen-light, more 'tech company', less sport.",
    good: [
      "Looks the most like light from a monitor, good for the controller's rim light",
      "Safest with partner logos (many clients are blue)",
    ],
    watch: [
      "Lowest contrast against magenta of the three (1.8:1): the two merge when they touch",
      "The magenta-to-blue gradient is the most generic of the three; purple dominates",
    ],
  },
];

const GROUND = "#0a0a0b";
const FOG = "#e6e8ea";
const MAGENTA = "#ff007f";

const lum = (hex: string) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (c: number) => {
    const v = c / 255;
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * f((n >> 16) & 255) + 0.7152 * f((n >> 8) & 255) + 0.0722 * f(n & 255);
};
const contrast = (a: string, b: string) => {
  const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
  return ((hi + 0.05) / (lo + 0.05)).toFixed(1);
};

function Swatch({ hex, name, note, dark }: { hex: string; name: string; note: string; dark?: boolean }) {
  return (
    <div className="shape flex min-h-28 flex-col justify-between border border-zinc-800 p-3" style={{ background: hex, color: dark ? "#fff" : "#0a0a0b" }}>
      <p className="text-label-xs">{name}</p>
      <p className="text-data-sm">
        {hex.toUpperCase()}
        <br />
        {note}
      </p>
    </div>
  );
}

/** The real controller scene, lit with the candidate colour. Drag to orbit; the slider deconstructs it. */
function ControllerPreview({ second }: { second: string }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const api = useRef<{ setProgress: (p: number) => void } | null>(null);
  const [p, setP] = useState(0.86);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    let disposed = false;
    let cleanup = () => {};
    import("@/components/controller/v2/controller-scene-v2")
      .then(({ createControllerV2 }) => {
        if (disposed) return;
        const scene = createControllerV2(canvas, { second, zoom: 1.55 });
        api.current = scene;
        scene.setProgress(0.86);
        cleanup = () => {
          api.current = null;
          scene.dispose();
        };
      })
      .catch(() => setFailed(true));
    return () => {
      disposed = true;
      cleanup();
    };
  }, [second]);

  return (
    <div>
      <div className="shape-lg relative h-[420px] cursor-grab touch-pan-y select-none overflow-hidden border border-zinc-800 bg-[#0a0a0b] data-[dragging]:cursor-grabbing md:h-[520px]">
        {/* key: a fresh canvas per colour (the old WebGL context is disposed with its scene) */}
        <canvas key={second} ref={ref} aria-hidden="true" className="absolute inset-0 h-full w-full" />
        {failed && <p className="text-label-sm absolute inset-0 grid place-items-center text-zinc-500">3D preview needs WebGL</p>}
      </div>
      <label className="text-label-xs mt-3 flex items-center gap-3 text-zinc-500">
        Deconstruct
        <input
          type="range"
          min={0}
          max={1}
          step={0.01}
          value={p}
          onChange={(e) => {
            const v = Number(e.target.value);
            setP(v);
            api.current?.setProgress(v);
          }}
          className="flex-1 accent-[#ff007f]"
        />
        <span className="hidden sm:inline">drag the controller to orbit</span>
      </label>
    </div>
  );
}

function Sheet({ o }: { o: Option }) {
  const vars = { "--third": o.hex, "--third-ink": o.ink } as React.CSSProperties;
  const h3 = "text-label-sm mb-4 text-zinc-500";
  return (
    <div style={vars} className="space-y-16">
      {/* 1. Palette */}
      <section>
        <h3 className={h3}>1 · Palette and contrast</h3>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
          <Swatch hex={GROUND} name="Ground" note="near-black" dark />
          <Swatch hex={FOG} name="Fog" note="light ground" />
          <Swatch hex={MAGENTA} name="Magenta · live" note={`${contrast(MAGENTA, GROUND)}:1 on black`} dark />
          <Swatch hex={o.hex} name={`${o.name} · data`} note={`${contrast(o.hex, GROUND)}:1 on black`} />
          <Swatch hex={o.ink} name={`${o.name} ink`} note={`${contrast(o.ink, FOG)}:1 on fog`} dark />
        </div>
        <p className="text-body-sm mt-4 max-w-[760px] text-zinc-400">
          Roles: <span className="text-white">magenta</span> stays the brand, the live state and every call to action.{" "}
          <span style={{ color: o.hex }}>{o.name}</span>{" "}
          is for data, telemetry and &ldquo;ok / done&rdquo;, never a second button colour. Against
          magenta it is {contrast(o.hex, MAGENTA)}:1, and black text on it is {contrast(GROUND, o.hex)}:1.
        </p>
      </section>

      {/* 2. Gradients */}
      <section>
        <h3 className={h3}>2 · Gradients and light</h3>
        <div className="grid gap-3 md:grid-cols-3">
          <figure>
            <div className="shape-lg h-40" style={{ background: `linear-gradient(105deg in oklch, ${MAGENTA}, ${o.hex})` }} />
            <figcaption className="text-label-xs mt-2 text-zinc-500">105° sweep, mixed in OKLCH (keeps its punch)</figcaption>
          </figure>
          <figure>
            <div className="shape-lg h-40" style={{ background: `linear-gradient(105deg, ${MAGENTA}, ${o.hex})` }} />
            <figcaption className="text-label-xs mt-2 text-zinc-500">Same sweep, plain sRGB (what most sites ship)</figcaption>
          </figure>
          <figure>
            <div
              className="shape-lg h-40 border border-zinc-800"
              style={{
                background: `radial-gradient(60% 90% at 22% 60%, ${MAGENTA}66, transparent 70%), radial-gradient(55% 85% at 80% 40%, ${o.hex}55, transparent 70%), ${GROUND}`,
              }}
            />
            <figcaption className="text-label-xs mt-2 text-zinc-500">Two-light glow on black (controller, hero, CTA)</figcaption>
          </figure>
        </div>

        <div className="mt-3 grid gap-3 md:grid-cols-2">
          {/* stinger band */}
          <figure>
            <div className="shape-lg relative h-32 overflow-hidden border border-zinc-700" style={{ background: FOG }}>
              <i className="absolute -bottom-8 -top-8 left-[14%] w-[36%] -skew-x-[15deg] bg-accent-strong" />
              <i className="absolute -bottom-8 -top-8 left-[49%] w-[9%] -skew-x-[15deg] bg-[#0a0a0b]" />
              <i className="absolute -bottom-8 -top-8 left-[57.5%] w-[9%] -skew-x-[15deg]" style={{ background: o.hex }} />
            </div>
            <figcaption className="text-label-xs mt-2 text-zinc-500">Section stinger with a third stripe</figcaption>
          </figure>
          {/* HUD bar + hairline */}
          <figure>
            <div className="shape-lg flex h-32 flex-col justify-center gap-4 border border-zinc-800 bg-[#0a0a0b] px-5">
              <p className="text-label-xs flex items-center gap-2">
                <span className="text-accent">Next</span>
                <span className="flex-1 text-white">02 Anatomy of an event</span>
                <span style={{ color: o.hex }}>64%</span>
              </p>
              <div
                className="h-1"
                style={{
                  background: `linear-gradient(90deg in oklch, ${MAGENTA}, ${o.hex} 64%, #27272a 64%)`,
                  WebkitMaskImage: "repeating-linear-gradient(90deg,#000 0 9px,transparent 9px 12px)",
                  maskImage: "repeating-linear-gradient(90deg,#000 0 9px,transparent 9px 12px)",
                }}
              />
              <div className="h-px" style={{ background: `linear-gradient(90deg in oklch, ${MAGENTA}, ${o.hex}, transparent)` }} />
            </div>
            <figcaption className="text-label-xs mt-2 text-zinc-500">Progress bar and hairline rule</figcaption>
          </figure>
        </div>
      </section>

      {/* 3. UI on both grounds */}
      <section>
        <h3 className={h3}>3 · In the interface</h3>
        <div className="grid gap-3 lg:grid-cols-2">
          {(["dark", "light"] as const).map((g) => {
            const third = g === "dark" ? o.hex : o.ink;
            return (
              <div key={g} data-ground={g} className="shape-lg space-y-6 border border-line p-6">
                <p className="text-label text-ink-mute">
                  (<span className="text-accent-ink">02</span>) On the {g === "dark" ? "dark" : "fog"} ground
                </p>
                <div className="flex flex-wrap items-center gap-3">
                  <span className="btn btn-primary">Start a project</span>
                  <span className="btn">See our work</span>
                  <span className="btn" style={{ borderColor: third, color: third }}>
                    View the data
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="chip">
                    <span className="h-1.5 w-1.5 rounded-full bg-accent" /> Live
                  </span>
                  <span className="chip" style={{ borderColor: third, color: third }}>
                    <span className="h-1.5 w-1.5 rounded-full" style={{ background: third }} /> Delivered
                  </span>
                  <span className="chip" style={{ background: o.hex, borderColor: o.hex, color: GROUND }}>
                    Signal ok
                  </span>
                  <span className="chip">PlaySuite</span>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div className="hud-panel flex border border-line bg-panel">
                    <span className="w-1.5 shrink-0 bg-accent" />
                    <div className="px-4 py-3">
                      <p className="text-label-sm text-ink-mute">Events run</p>
                      <p className="display mt-1 text-[32px] leading-none text-ink">220+</p>
                    </div>
                  </div>
                  <div className="hud-panel flex border border-line bg-panel">
                    <span className="w-1.5 shrink-0" style={{ background: o.hex }} />
                    <div className="px-4 py-3">
                      <p className="text-label-sm text-ink-mute">Teams seeded</p>
                      <p className="display mt-1 text-[32px] leading-none" style={{ color: third }}>
                        64
                      </p>
                    </div>
                  </div>
                </div>
                <div data-ground="dark" className="hud-panel text-data border border-zinc-800">
                  {[
                    ["2026-09", "PTPTN Esports Challenge", "64 teams · 360 players", "done", o.hex],
                    ["2021-11", "Level Up KL Free Fire", "FB · IG · TikTok · YT · Twitch", "streamed", o.hex],
                    ["2023", "PTPTN Esports Challenge", "publisher licence", "review", "#f59e0b"],
                  ].map(([when, ev, val, st, col]) => (
                    <div key={ev + st} className="grid grid-cols-[4rem_1fr_auto] items-baseline gap-3 border-b border-zinc-900 px-4 py-2 last:border-0">
                      <span className="text-zinc-500">{when}</span>
                      <span className="min-w-0">
                        <span className="block truncate text-zinc-300">{ev}</span>
                        <span className="block truncate text-zinc-500">{val}</span>
                      </span>
                      <span className="text-label-xs flex items-center gap-1.5" style={{ color: col }}>
                        <span className="h-1.5 w-1.5 rounded-full" style={{ background: col }} />
                        {st}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 4. Controller */}
      <section>
        <h3 className={h3}>4 · On the controller (live, not a mock-up)</h3>
        <ControllerPreview second={o.hex} />
        <p className="text-body-sm mt-4 max-w-[760px] text-zinc-400">
          Lighting only, so the comparison is fair: a second rim light and softbox from the right, a two-tone glow behind, and the circuit traces
          inside the core. The seam, triggers and stick rings are still magenta. The controller&rsquo;s own design comes after the colour is chosen.
        </p>
      </section>

      {/* 5. Verdict */}
      <section className="grid gap-6 md:grid-cols-2">
        <div>
          <h3 className={h3}>Works for</h3>
          <ul className="text-body-sm space-y-2 text-zinc-300">
            {o.good.map((t) => (
              <li key={t} className="flex gap-3">
                <span style={{ color: o.hex }}>+</span>
                {t}
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h3 className={h3}>Watch out for</h3>
          <ul className="text-body-sm space-y-2 text-zinc-300">
            {o.watch.map((t) => (
              <li key={t} className="flex gap-3">
                <span className="text-amber-400">!</span>
                {t}
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}

export function ColourLab() {
  const [id, setId] = useState(OPTIONS[0].id);
  const o = OPTIONS.find((x) => x.id === id)!;
  return (
    <main className="mx-auto max-w-[1280px] px-6 py-16 md:px-10">
      <p className="text-label text-zinc-400">KITAMEN 2027 · design sheets</p>
      <h1 className="display mt-3 text-[clamp(30px,4.4vw,60px)] leading-[1.02] text-white">A third colour</h1>
      <p className="text-body mt-4 max-w-[760px] text-zinc-300">
        Black, fog and magenta stay. This adds one more colour for data and light, so gradients and the controller have somewhere to go. Three
        candidates, each on the same sheet. Nothing here is on the site yet.
      </p>

      {/* overview: all three at a glance */}
      <div className="mt-10 grid gap-3 md:grid-cols-3">
        {OPTIONS.map((x) => (
          <button
            key={x.id}
            type="button"
            onClick={() => setId(x.id)}
            aria-pressed={x.id === id}
            className={`shape-lg border p-4 text-left transition-colors ${x.id === id ? "border-white" : "border-zinc-800 hover:border-zinc-600"}`}
          >
            <div className="shape h-20" style={{ background: `linear-gradient(105deg in oklch, ${MAGENTA}, ${x.hex})` }} />
            <div className="mt-3 flex items-center gap-2">
              <span className="h-4 w-4 bg-[#0a0a0b] ring-1 ring-zinc-700" />
              <span className="h-4 w-4" style={{ background: FOG }} />
              <span className="h-4 w-4 bg-accent" />
              <span className="h-4 w-4" style={{ background: x.hex }} />
              <span className="text-label-sm ml-2 text-white">{x.name}</span>
              <span className="text-label-xs ml-auto text-zinc-500">{x.hex.toUpperCase()}</span>
            </div>
            <p className="text-body-sm mt-3 text-zinc-400">{x.feel}</p>
          </button>
        ))}
      </div>

      <div className="mt-14 border-t border-zinc-800 pt-10">
        <h2 className="display mb-10 text-[clamp(22px,2.6vw,36px)] text-white">
          Sheet: magenta + <span style={{ color: o.hex }}>{o.name}</span>
        </h2>
        <Sheet o={o} />
      </div>
    </main>
  );
}
