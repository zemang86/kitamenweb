"use client";

import { useEffect, useRef, useState } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";
import type { ControllerV2Handle, FinishId } from "./v2/controller-scene-v2";

// FULL-mode island for the controller section: loads the three.js scene as its own chunk,
// maps the sticky section's scroll to deconstruction progress, and marks which service is
// active (section[data-active]) so the server-rendered list highlights in step.
// Behind the controller sits a mist canvas (controller-mist.ts) that vents steam as parts let go.
// Two controls sit on the stage: the case finish, and a solid / wireframe view. Across its top
// runs the "Breakdown" meter: how far apart the controller is, one segment per group of parts.
const MAGENTA = "#ff007f";
const VOLT = "#c6ff00";
const FINISHES: { id: FinishId; label: string; hex: string }[] = [
  { id: "white", label: "White", hex: "#f3f3f5" },
  { id: "silver", label: "Silver", hex: "#b9bcc3" },
  { id: "black", label: "Black", hex: "#17171b" },
  { id: "pink", label: "Pink", hex: MAGENTA },
];
// the same part names as the service list beside it (ControllerSection)
const PARTS = ["Triggers", "Grips", "Sticks & buttons", "The core"];
export function ControllerStage() {
  const { mode } = useExperience();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mistRef = useRef<HTMLCanvasElement>(null);
  const sceneRef = useRef<ControllerV2Handle | null>(null);
  const meterRef = useRef<HTMLDivElement>(null);
  const [finish, setFinish] = useState<FinishId>("white");
  const [wire, setWire] = useState(false);
  const [live, setLive] = useState(false);
  // the scene is built later, from inside an effect: it must start from whatever is chosen by then
  const view = useRef({ finish, wire });
  useEffect(() => {
    view.current = { finish, wire };
  }, [finish, wire]);

  useEffect(() => {
    if (mode !== "full" || !canvasRef.current) return;
    let disposed = false;
    let cleanup = () => {};

    const start = () =>
      Promise.all([import("./v2/controller-scene-v2"), import("./controller-mist")]).then(([{ createControllerV2, PHASES }, { createControllerMist }]) => {
      const canvas = canvasRef.current;
      const section = canvas?.closest<HTMLElement>(".deconstruct");
      if (disposed || !canvas || !section) return;
      // it pulls back as it comes apart: fully open, the parts span about twice the closed controller
      const scene = createControllerV2(canvas, { second: VOLT, finish: view.current.finish, zoom: 1.08, zoomOpen: 0.8 });
      scene.setWire(view.current.wire ? 1 : 0, true);
      sceneRef.current = scene;
      // the model is built over several tasks: show it, and its controls, once it is whole
      scene.ready.then(() => {
        if (disposed) return;
        canvas.classList.add("is-live");
        setLive(true);
      });
      const mist = mistRef.current ? createControllerMist(mistRef.current, { a: MAGENTA, b: VOLT }) : null;
      if (mist) mistRef.current!.style.opacity = "1";
      let lastP = -1;
      let lastActive = -1;
      // the meter is written straight to the DOM: it changes on every scroll frame
      const meter = meterRef.current;
      const fills = Array.from(meter?.querySelectorAll<HTMLElement>("b") ?? []);
      const partEl = meter?.querySelector<HTMLElement>("[data-part]");
      const pctEl = meter?.querySelector<HTMLElement>("[data-pct]");
      let lastPct = -1;
      let lastShown = -1;
      const setMeter = (p: number, active: number) => {
        fills.forEach((f, i) => {
          const k = Math.min(1, Math.max(0, (p - PHASES[i]) / (PHASES[i + 1] - PHASES[i])));
          f.style.transform = `scaleX(${k.toFixed(3)})`;
        });
        const pct = Math.round(Math.min(1, Math.max(0, (p - PHASES[0]) / (PHASES[4] - PHASES[0]))) * 100);
        // the group named is the one whose row is lit in the list, so the two never disagree
        const shown = pct === 0 ? 0 : Math.max(1, active);
        if (pct === lastPct && shown === lastShown) return;
        lastPct = pct;
        lastShown = shown;
        const done = pct === 100;
        if (pctEl) {
          pctEl.textContent = `${pct}%`;
          pctEl.style.color = done ? VOLT : "";
        }
        if (partEl) partEl.textContent = shown === 0 ? "Assembled" : done ? "Fully apart" : `${shown}/4 ${PARTS[shown - 1]}`;
        fills.forEach((f) => (f.style.backgroundColor = done ? VOLT : ""));
      };

      // Desktop: the section is a tall sticky stage → progress = how far through it we are.
      // Mobile (no sticky): progress = how far the canvas has travelled through the viewport.
      const onScroll = () => {
        const vh = window.innerHeight;
        const travel = section.offsetHeight - vh;
        let p: number;
        if (travel > vh) {
          p = -section.getBoundingClientRect().top / travel;
        } else {
          const r = canvas.getBoundingClientRect();
          p = (vh * 0.85 - r.top) / (r.height + vh * 0.35);
        }
        p = Math.min(1, Math.max(0, p));
        scene.setProgress(p);
        let active = 0;
        for (let i = 0; i < 4; i++) if (p >= PHASES[i] + 0.04) active = i + 1;
        section.dataset.active = String(active);
        setMeter(p, active);
        // steam: a wisp for every bit of travel through the deconstruct, a burst when a group lets go
        if (mist && lastP >= 0) {
          mist.setOpen(p);
          const dp = Math.abs(p - lastP);
          if (dp > 0 && dp < 0.2) mist.vent(dp * 9);
          if (active !== lastActive) mist.vent(0.9);
        }
        lastP = p;
        lastActive = active;
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("resize", onScroll);
      onScroll();

      cleanup = () => {
        window.removeEventListener("scroll", onScroll);
        window.removeEventListener("resize", onScroll);
        delete section.dataset.active;
        sceneRef.current = null;
        setLive(false);
        scene.dispose();
        mist?.dispose();
      };
    });

    // Build the scene only when the section is getting close (about two screens away), not at page
    // load: three.js, the environment map and the geometry cost real main-thread time, and at load
    // that time belongs to the hero (audit 2026-11-29: this was most of the FX blocking time).
    const sectionEl = canvasRef.current.closest<HTMLElement>(".deconstruct");
    let raf = 0;
    const near = () => {
      raf = 0;
      if (disposed || !sectionEl) return;
      const r = sectionEl.getBoundingClientRect();
      if (r.top > window.innerHeight * 2.2 || r.bottom < -window.innerHeight) return;
      window.removeEventListener("scroll", request);
      start();
    };
    const request = () => {
      if (!raf) raf = requestAnimationFrame(near);
    };
    window.addEventListener("scroll", request, { passive: true });
    request();

    return () => {
      disposed = true;
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", request);
      cleanup();
    };
  }, [mode]);

  if (mode !== "full") return null;
  return (
    // The scene listens on this wrapper: hover tilts, drag orbits (data-dragging / data-orbited are set there).
    <div
      data-live={live ? "" : undefined}
      className="group relative h-full min-h-[200px] cursor-grab touch-pan-y select-none data-[dragging]:cursor-grabbing lg:h-[86vh]"
    >
      {/* mist + steam: bigger than the stage so it has no visible edge (the shader fades it out) */}
      <canvas
        ref={mistRef}
        aria-hidden="true"
        className="pointer-events-none absolute -inset-x-[14%] -inset-y-[7%] h-[114%] w-[128%] opacity-0 transition-opacity duration-1000"
      />
      {/* The controller's canvas overscans the stage (the scene keeps the framing): orbiting a fully
          deconstructed controller swings parts well outside the column, and they pass behind the
          service list instead of being cut off at the column's edge. Most of the extra room is on
          the list's side; the section clips whatever runs past the viewport. */}
      <canvas
        ref={canvasRef}
        aria-hidden="true"
        className="absolute -inset-y-[12%] -left-[90%] h-[124%] w-[204%] opacity-0 transition-opacity duration-700 [&.is-live]:opacity-100"
      />
      {/* Breakdown meter: scroll progress through the deconstruct, one segment per group of parts */}
      <div
        ref={meterRef}
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 z-10 opacity-0 transition-opacity duration-700 group-data-[live]:opacity-100"
      >
        <div className="text-label-xs flex items-baseline justify-between gap-4">
          <span className="flex items-center gap-2 text-zinc-300">
            <span className="size-1.5 bg-accent" />
            Breakdown
          </span>
          <span className="text-zinc-500">
            <span data-part>Assembled</span> · <span data-pct className="text-white">0%</span>
          </span>
        </div>
        <div className="mt-2 flex gap-1.5">
          {PARTS.map((part) => (
            <i key={part} className="relative block h-[3px] flex-1 overflow-hidden bg-zinc-800">
              <b className="absolute inset-0 origin-left bg-accent" style={{ transform: "scaleX(0)" }} />
            </i>
          ))}
        </div>
      </div>
      <p
        aria-hidden="true"
        className="chip pointer-events-none absolute right-0 top-10 opacity-0 transition-opacity duration-500 group-data-[live]:opacity-100 group-data-[orbited]:opacity-0"
      >
        <span className="text-accent">↔</span> Drag to orbit
      </p>
      {/* Finish + view. Real buttons over the canvas: the scene ignores a press that starts on one,
          so they click instead of starting an orbit. Each is a 44px target. */}
      <div
        role="group"
        aria-label="Controller view"
        className="pointer-events-none invisible absolute inset-x-0 bottom-0 z-10 flex cursor-default items-center justify-between gap-2 opacity-0 transition-opacity duration-700 group-data-[live]:visible group-data-[live]:opacity-100 lg:bottom-2"
      >
        <div className="pointer-events-auto -ml-2.5 flex">
          {FINISHES.map((f) => (
            <button
              key={f.id}
              type="button"
              aria-label={`${f.label} controller`}
              aria-pressed={finish === f.id}
              onClick={() => {
                setFinish(f.id);
                sceneRef.current?.setFinish(f.id);
              }}
              className="group/swatch grid size-11 place-items-center"
            >
              <span
                className="shape-sm block size-5 border border-white/25 outline-2 outline-offset-2 outline-transparent transition-[outline-color,transform] group-hover/swatch:scale-110 group-aria-pressed/swatch:outline-white"
                style={{ background: f.hex, outlineStyle: "solid" }}
              />
            </button>
          ))}
        </div>
        <button
          type="button"
          aria-pressed={wire}
          onClick={() => {
            setWire(!wire);
            sceneRef.current?.setWire(wire ? 0 : 1);
          }}
          className="group/wire pointer-events-auto grid h-11 place-items-center"
        >
          <span className="chip bg-black/50 backdrop-blur-sm transition-colors group-hover/wire:text-white group-aria-pressed/wire:border-volt group-aria-pressed/wire:text-volt">
            <svg aria-hidden="true" viewBox="0 0 12 12" className="size-3" fill="none" stroke="currentColor" strokeWidth="1">
              <path d="M.5.5h11v11H.5zM4.2.5v11M7.8.5v11M.5 4.2h11M.5 7.8h11" />
            </svg>
            Wireframe
          </span>
        </button>
      </div>
    </div>
  );
}
