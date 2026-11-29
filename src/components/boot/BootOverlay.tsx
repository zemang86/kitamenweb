"use client";

import { useEffect, useRef } from "react";
import { createTimeline, cubicBezier, stagger, utils, type FunctionValue } from "animejs";
import { createDrawable } from "animejs/svg";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

// Boot sequence (DIRECTION.md §3 row 0). Rendered on the server but hidden unless the inline
// head script set html[data-boot] before first paint. The page (and its H1) is painted underneath;
// this plays ≈800 ms: logo outlines draw on, fill, then the strips wipe out sideways.
const STRIPS = 8;
const sideways: FunctionValue = (_t, i = 0) => (i % 2 ? "104%" : "-104%");

export function BootOverlay() {
  const root = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const html = document.documentElement;
    const el = root.current;
    if (!el || !html.hasAttribute("data-boot")) return;
    const parts = el.querySelectorAll<SVGPathElement>("path");
    const strips = el.querySelectorAll<HTMLElement>(".boot-strip");
    utils.set(parts, { fillOpacity: 0 });

    const tl = createTimeline({ onComplete: () => html.removeAttribute("data-boot") })
      .add(createDrawable(parts), { draw: ["0 0", "0 1"], duration: 380, delay: stagger(18), ease: "inOutCubic" }, 0)
      .add(parts, { fillOpacity: [0, 1], duration: 140, ease: "outQuad" }, 360)
      .add(el.querySelector(".boot-logo")!, { opacity: [1, 0], duration: 90 }, 560)
      .add(
        strips,
        {
          x: sideways,
          duration: 260,
          delay: () => utils.random(0, 110),
          ease: cubicBezier(0.7, 0, 0.3, 1),
        },
        560,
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
          />
        ))}
      </svg>
    </div>
  );
}
