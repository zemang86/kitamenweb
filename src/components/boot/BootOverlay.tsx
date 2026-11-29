"use client";

import { useEffect, useRef } from "react";
import { createTimeline, cubicBezier, stagger, steps, utils, type FunctionValue } from "animejs";
import { createDrawable } from "animejs/svg";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

// Boot sequence (DIRECTION.md §3 row 0). Rendered on the server but hidden unless the inline
// head script set html[data-boot] before first paint. The page (and its H1) is painted underneath;
// this plays ≈2.4 s: logo outlines draw on, accents glitch in, fill, a short hold, then the
// strips wipe out sideways. (Owner: the first ~0.9 s cut felt too fast.)
const STRIPS = 8;
const sideways: FunctionValue = (_t, i = 0) => (i % 2 ? "104%" : "-104%");
const accentIn: FunctionValue = (_t, i = 0) => [i % 2 ? 16 : -16, 0];

export function BootOverlay() {
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const html = document.documentElement;
    const el = root.current;
    if (!el || !html.hasAttribute("data-boot")) return;
    const parts = el.querySelectorAll<SVGPathElement>("path");
    const strips = el.querySelectorAll<HTMLElement>(".boot-strip");
    utils.set(parts, { fillOpacity: 0 });

    const accents = el.querySelectorAll<SVGPathElement>("path[data-accent='true']");
    const tl = createTimeline({ onComplete: () => html.removeAttribute("data-boot") })
      .add(createDrawable(parts), { draw: ["0 0", "0 1"], duration: 950, delay: stagger(45), ease: "inOutCubic" }, 0)
      .add(accents, { x: accentIn, duration: 420, ease: steps(5) }, 700)
      .add(parts, { fillOpacity: [0, 1], duration: 380, delay: stagger(20), ease: "outQuad" }, 1100)
      .add(el.querySelector(".boot-logo")!, { opacity: [1, 0], scale: [1, 1.04], duration: 220, ease: "inQuad" }, 1750)
      .add(
        strips,
        {
          x: sideways,
          duration: 520,
          delay: () => utils.random(0, 180),
          ease: cubicBezier(0.7, 0, 0.3, 1),
        },
        1800,
      );
    return () => {
      tl.revert();
      html.removeAttribute("data-boot");
    };
  }, []);

  return (
    <div ref={root} aria-hidden="true" className="boot-overlay pointer-events-none fixed inset-0 z-[100]">
      {Array.from({ length: STRIPS }, (_, i) => (
        <div
          key={i}
          className="boot-strip absolute inset-x-0 bg-[#09090a]"
          style={{ top: `${(i * 100) / STRIPS}%`, height: `${100 / STRIPS + 0.5}%` }}
        />
      ))}
      <svg viewBox={LOGO_VIEWBOX} className="boot-logo absolute left-1/2 top-1/2 w-[min(52vw,560px)] -translate-x-1/2 -translate-y-1/2">
        {LOGO_PARTS.map((p) => (
          <path
            key={p.id}
            d={p.d}
            fill={p.accent ? "#FF007F" : "#f4f4f5"}
            stroke={p.accent ? "#FF007F" : "#f4f4f5"}
            strokeWidth={0.6}
            data-accent={p.accent}
          />
        ))}
      </svg>
    </div>
  );
}
