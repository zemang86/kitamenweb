"use client";

import { useEffect, useRef } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";

// FULL-mode island for the controller section: loads the three.js scene as its own chunk,
// maps the sticky section's scroll to deconstruction progress, and marks which service is
// active (section[data-active]) so the server-rendered list highlights in step.
// Behind the controller sits a mist canvas (controller-mist.ts) that vents steam as parts let go.
const MAGENTA = "#ff007f";
const VOLT = "#c6ff00";
export function ControllerStage() {
  const { mode } = useExperience();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mistRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (mode !== "full" || !canvasRef.current) return;
    let disposed = false;
    let cleanup = () => {};

    const start = () =>
      Promise.all([import("./controller-scene"), import("./controller-mist")]).then(([{ createControllerScene, PHASES }, { createControllerMist }]) => {
      const canvas = canvasRef.current;
      const section = canvas?.closest<HTMLElement>(".deconstruct");
      if (disposed || !canvas || !section) return;
      const scene = createControllerScene(canvas, { second: VOLT });
      const mist = mistRef.current ? createControllerMist(mistRef.current, { a: MAGENTA, b: VOLT }) : null;
      if (mist) mistRef.current!.style.opacity = "1";
      let lastP = -1;
      let lastActive = -1;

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
      canvas.classList.add("is-live");

      cleanup = () => {
        window.removeEventListener("scroll", onScroll);
        window.removeEventListener("resize", onScroll);
        delete section.dataset.active;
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
    <div className="group relative h-full min-h-[200px] cursor-grab touch-pan-y select-none data-[dragging]:cursor-grabbing lg:h-[86vh]">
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
      <p
        aria-hidden="true"
        className="chip pointer-events-none absolute bottom-3 right-3 transition-opacity duration-500 group-data-[orbited]:opacity-0"
      >
        <span className="text-accent">↔</span> Drag to orbit
      </p>
    </div>
  );
}
