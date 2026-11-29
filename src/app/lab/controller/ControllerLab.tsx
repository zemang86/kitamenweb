"use client";

import { useEffect, useRef, useState } from "react";
import type { ControllerV2Handle, FinishId, WipeMode } from "@/components/controller/v2/controller-scene-v2";

// Lab for the v2 controller model (owner round, 2026-11-29): a hollow moulded case with cut-outs,
// four finishes, a wireframe / x-ray wipe. Nothing here is wired into the homepage: that still
// runs controller-scene.ts until this is approved. Local review page, noindex.

export type LabState = { finish: FinishId; progress: number; wipe: number; mode: WipeMode; yaw: number; pitch: number; zoom: number };

const FINISHES: { id: FinishId; label: string; hex: string }[] = [
  { id: "white", label: "White", hex: "#e9e9ed" },
  { id: "silver", label: "Silver", hex: "#b9bcc3" },
  { id: "black", label: "Black", hex: "#17171b" },
  { id: "pink", label: "Pink", hex: "#ff007f" },
];

const STEPS = [
  { at: 0, label: "Whole" },
  { at: 0.32, label: "Triggers" },
  { at: 0.52, label: "Grips" },
  { at: 0.72, label: "Controls" },
  { at: 1, label: "Core" },
];

const VIEWS = [
  { label: "Three-quarter", yaw: 0, pitch: 0 },
  { label: "Face on", yaw: 0.6, pitch: 0.95 },
  { label: "Back", yaw: 3.74, pitch: 0.95 },
  { label: "Top edge", yaw: 0.6, pitch: 2.3 },
  { label: "Side", yaw: 2.17, pitch: 0.95 },
];

export function ControllerLab({ initial }: { initial: LabState }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const api = useRef<ControllerV2Handle | null>(null);
  const [finish, setFinish] = useState(initial.finish);
  const [progress, setProgress] = useState(initial.progress);
  const [wipe, setWipe] = useState(initial.wipe);
  const [mode, setMode] = useState(initial.mode);
  const [stats, setStats] = useState<{ triangles: number; parts: number; frameMs: number } | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    let disposed = false;
    let cleanup = () => {};
    import("@/components/controller/v2/controller-scene-v2")
      .then(({ createControllerV2 }) => {
        if (disposed) return;
        const scene = createControllerV2(canvas, { second: "#c6ff00", zoom: 1.35 * initial.zoom, zoomOpen: 0.86 * initial.zoom, finish: initial.finish, freeOrbit: true });
        api.current = scene;
        scene.setProgress(initial.progress);
        scene.setWipe(initial.wipe, initial.mode);
        scene.setOrbit(initial.yaw, initial.pitch);
        setStats(scene.stats());
        const timer = window.setInterval(() => setStats(scene.stats()), 500);
        cleanup = () => {
          window.clearInterval(timer);
          api.current = null;
          scene.dispose();
        };
      })
      .catch(() => setFailed(true));
    return () => {
      disposed = true;
      cleanup();
    };
  }, [initial]);

  const label = "text-label-xs mb-3 block text-zinc-500";
  const range = "w-full accent-[#ff007f]";
  return (
    <main className="bg-ground min-h-svh px-4 pb-10 pt-24 text-white md:px-8">
      <div className="mx-auto max-w-[1500px]">
        <div className="flex flex-wrap items-baseline justify-between gap-x-8 gap-y-2">
          <h1 className="display text-[clamp(24px,2.6vw,36px)]">Controller v2</h1>
          <p className="text-label-xs text-zinc-500">Lab · drag to orbit, scroll to zoom · the homepage keeps the old model until this is approved</p>
        </div>

        <div className="mt-5 grid gap-4 lg:grid-cols-[minmax(0,1fr)_340px]">
          <div className="shape-lg relative h-[58svh] min-h-[360px] lab-stage cursor-grab touch-pan-y select-none overflow-hidden border border-zinc-800 bg-[#0a0a0b] data-[dragging]:cursor-grabbing lg:h-[calc(100svh-190px)]">
            <canvas ref={canvasRef} aria-hidden="true" className="absolute inset-0 h-full w-full" />
            {wipe > 0.005 && wipe < 0.995 && (
              <div aria-hidden="true" className="pointer-events-none absolute inset-y-0 w-px bg-white/50" style={{ left: `${wipe * 100}%` }}>
                <span className="text-label-xs absolute right-2 top-3 whitespace-nowrap text-zinc-400">{mode === "wire" ? "Wireframe" : "X-ray"}</span>
                <span className="text-label-xs absolute left-2 top-3 whitespace-nowrap text-zinc-400">Solid</span>
              </div>
            )}
            {failed && <p className="text-label-sm absolute inset-0 grid place-items-center text-zinc-500">3D preview needs WebGL</p>}
            {stats && (
              <p className="text-data-sm pointer-events-none absolute bottom-3 left-4 text-zinc-500">
                {stats.triangles.toLocaleString("en")} triangles · {stats.parts} moving parts
                {stats.frameMs > 0 && ` · ${stats.frameMs.toFixed(1)} ms/frame`}
              </p>
            )}
          </div>

          <div className="hud-panel space-y-7 border border-zinc-800 bg-black/40 p-5">
            <fieldset>
              <legend className={label}>Finish · matte body, glossy controls</legend>
              <div className="grid grid-cols-4 gap-2">
                {FINISHES.map((f) => (
                  <button
                    key={f.id}
                    type="button"
                    aria-pressed={finish === f.id}
                    onClick={() => {
                      setFinish(f.id);
                      api.current?.setFinish(f.id);
                    }}
                    className="shape-sm group border border-zinc-800 p-2 text-left transition-colors hover:border-zinc-600 aria-pressed:border-white"
                  >
                    <span className="shape-sm block h-9 border border-white/10" style={{ background: f.hex }} />
                    <span className="text-label-xs mt-2 block text-zinc-400 group-aria-pressed:text-white">{f.label}</span>
                  </button>
                ))}
              </div>
            </fieldset>

            <div>
              <label htmlFor="lab-p" className={label}>
                Deconstruct · {Math.round(progress * 100)}%
              </label>
              <input
                id="lab-p"
                type="range"
                min={0}
                max={1}
                step={0.005}
                value={progress}
                onChange={(e) => {
                  const v = Number(e.target.value);
                  setProgress(v);
                  api.current?.setProgress(v);
                }}
                className={range}
              />
              <div className="mt-3 flex flex-wrap gap-1.5">
                {STEPS.map((s) => (
                  <button
                    key={s.label}
                    type="button"
                    onClick={() => {
                      setProgress(s.at);
                      api.current?.setProgress(s.at);
                    }}
                    className="chip hover:text-white"
                  >
                    {s.label}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <span className={label}>Show the build · drag the split across</span>
              <div className="seg mb-3 w-full">
                {(["wire", "xray"] as const).map((m) => (
                  <button
                    key={m}
                    type="button"
                    aria-pressed={mode === m}
                    onClick={() => {
                      setMode(m);
                      const amount = wipe < 0.01 ? 0.5 : wipe;
                      setWipe(amount);
                      api.current?.setWipe(amount, m);
                    }}
                  >
                    {m === "wire" ? "Wireframe" : "X-ray"}
                  </button>
                ))}
              </div>
              <input
                aria-label="How much of the controller is shown as wireframe or x-ray"
                type="range"
                min={0}
                max={1}
                step={0.005}
                value={wipe}
                onChange={(e) => {
                  const v = Number(e.target.value);
                  setWipe(v);
                  api.current?.setWipe(v, mode);
                }}
                className={range}
              />
              <div className="text-label-xs mt-1 flex justify-between text-zinc-600">
                <span>Solid</span>
                <span>{mode === "wire" ? "All wireframe" : "All x-ray"}</span>
              </div>
            </div>

            <div>
              <span className={label}>View</span>
              <div className="flex flex-wrap gap-1.5">
                {VIEWS.map((v) => (
                  <button key={v.label} type="button" onClick={() => api.current?.setOrbit(v.yaw, v.pitch)} className="chip hover:text-white">
                    {v.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
