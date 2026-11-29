"use client";

import { useEffect, useRef } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";

// FULL-mode island for the controller section: loads the three.js scene as its own chunk,
// maps the sticky section's scroll to deconstruction progress, and marks which service is
// active (section[data-active]) so the server-rendered list highlights in step.
export function ControllerStage() {
  const { mode } = useExperience();
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (mode !== "full" || !canvasRef.current) return;
    let disposed = false;
    let cleanup = () => {};

    import("./controller-scene").then(({ createControllerScene, PHASES }) => {
      const canvas = canvasRef.current;
      const section = canvas?.closest<HTMLElement>(".deconstruct");
      if (disposed || !canvas || !section) return;
      const scene = createControllerScene(canvas);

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
      };
    });

    return () => {
      disposed = true;
      cleanup();
    };
  }, [mode]);

  if (mode !== "full") return null;
  return (
    <div className="relative h-[52vh] lg:h-[86vh]">
      <canvas
        ref={canvasRef}
        aria-hidden="true"
        className="absolute inset-0 h-full w-full opacity-0 transition-opacity duration-700 [&.is-live]:opacity-100"
      />
    </div>
  );
}
