"use client";

import { useEffect, useRef, useState } from "react";
import { animate, createTimeline, stagger, utils, type JSAnimation, type Timeline } from "animejs";
import { createDrawable } from "animejs/svg";
import { useExperience } from "@/components/experience/ExperienceProvider";

// FULL mode: wraps the server-rendered anatomy SVG with three controls (owner feedback 2026-11-29).
//   Construct: the floor draws, layers drop in 1→6, labels and leader lines follow (plays on first view).
//   Tear down: labels go, then layers lift away in reverse, 6→1.
//   Action:    the event running: crew walking, casters talking, the LED wall cycling, the stream
//              signal pulsing, the crowd reacting. A loop, so it pauses off-screen and toggles off.
// LITE / crawlers: no controls, the finished diagram and the full legend.

type Phase = "built" | "torn" | "action";
type Anim = JSAnimation | Timeline;

export function AnatomyStage({ children }: { children: React.ReactNode }) {
  const { mode } = useExperience();
  const rootRef = useRef<HTMLDivElement>(null);
  const [phase, setPhase] = useState<Phase>("built");
  const api = useRef<{ go: (p: Phase) => void } | null>(null);

  useEffect(() => {
    const root = rootRef.current;
    const svg = root?.querySelector<SVGSVGElement>(".anatomy-svg");
    const section = root?.closest("section");
    if (mode !== "full" || !root || !svg || !section) return;

    const $ = <T extends Element>(sel: string, scope: ParentNode = svg) => Array.from(scope.querySelectorAll<T>(sel));
    const grid = $<SVGPathElement>(".anatomy-grid");
    const layers = $<SVGGElement>("g[data-layer]").filter((g) => g.dataset.layer !== "0");
    const labels = $<SVGGElement>(".anatomy-label");
    const leaders = $<SVGPolylineElement>(".anatomy-leader");
    const legend = $<HTMLElement>(".anatomy-legend li", section);
    const fx = $<SVGElement>(".anatomy-fx");

    let step: Anim | null = null; // the current construct / tear-down timeline
    let loops: Anim[] = []; // action loops
    let token = 0; // bumps on every request, so a stale .then() does nothing
    let built = false;
    let visible = false;

    utils.set(layers, { opacity: 0, y: -26 });
    utils.set(labels, { opacity: 0 });
    utils.set(legend, { opacity: 0.35 });

    const stopAction = () => {
      loops.forEach((a) => a.revert());
      loops = [];
    };

    const construct = () => {
      const first = !built;
      built = true;
      const tl = createTimeline({ defaults: { ease: "outQuart" } });
      if (first) tl.add(createDrawable(grid), { draw: ["0 0", "0 1"], duration: 700, delay: stagger(25) }, 0);
      const t0 = first ? 450 : 0;
      tl.add(layers, { opacity: 1, y: 0, duration: 520, delay: stagger(220) }, t0)
        .add(legend, { opacity: 1, duration: 300, delay: stagger(220) }, t0)
        .add(labels, { opacity: 1, duration: 200, delay: stagger(220) }, t0 + 250)
        .add(createDrawable(leaders), { draw: ["0 0", "0 1"], duration: 360, delay: stagger(220), ease: "inOutCubic" }, t0 + 250);
      return tl;
    };

    const tearDown = () =>
      createTimeline({ defaults: { ease: "inQuart" } })
        .add(labels, { opacity: 0, duration: 220 }, 0)
        .add(layers, { opacity: 0, y: -70, duration: 480, delay: stagger(170, { reversed: true }) }, 150)
        .add(legend, { opacity: 0.35, duration: 260, delay: stagger(170, { reversed: true }) }, 150);

    const startAction = () => {
      const q = <T extends Element>(sel: string) => $<T>(sel);
      // labels step back so the moving parts read
      loops.push(animate(labels, { opacity: 0.45, duration: 300 }));
      loops.push(animate(fx, { opacity: 1, duration: 400, ease: "outQuad" }));

      // LED wall: three frames cut in turn
      const frames = q<SVGGElement>(".led-frame");
      const led = createTimeline({ loop: true });
      frames.forEach((f, i) => {
        led.add(f, { opacity: [0, 1], duration: 90, ease: "linear" }, i * 1500).add(f, { opacity: 0, duration: 90, ease: "linear" }, i * 1500 + 1400);
      });
      loops.push(led);

      // stream signal: rings pulse off the broadcast rack
      loops.push(
        animate(q(".anatomy-ring"), { r: [3, 30], opacity: [0.9, 0], duration: 1800, delay: stagger(600), loop: true, ease: "outQuad" }),
      );

      // casters: level meters, the two voices trading
      q<SVGRectElement>(".caster-meter").forEach((bar, i) => {
        const caster = Number(bar.dataset.caster);
        const levels = [0.25, 1, 0.45, 0.85, 0.3, 0.95, 0.5, 0.2];
        loops.push(
          animate(bar, {
            scaleY: caster === 0 ? [...levels, 0.15, 0.15, 0.15, 0.15] : [0.15, 0.15, 0.15, 0.15, ...levels],
            duration: 2400,
            delay: (i % 3) * 60,
            loop: true,
            ease: "linear",
          }),
        );
      });

      // crowd: a wave runs through the stands, then a pause
      loops.push(
        animate(q(".crowd-dot"), { y: [0, -6, 0], duration: 520, delay: stagger(22), loop: true, loopDelay: 1400, ease: "outQuad" }),
      );

      // crew: each dot walks its route (keyframes come from data-route, world → screen in EventAnatomy)
      q<SVGCircleElement>(".crew-dot").forEach((dot) => {
        const pts: [number, number][] = JSON.parse(dot.dataset.route ?? "[]");
        const kf = pts.slice(1).map(([cx, cy], i) => {
          const [px, py] = pts[i];
          return { cx, cy, duration: Math.hypot(cx - px, cy - py) * 38 };
        });
        loops.push(animate(dot, { keyframes: kf, loop: true, ease: "linear" }));
      });
      if (!visible) loops.forEach((a) => a.pause());
    };

    const go = (next: Phase) => {
      const t = ++token;
      step?.pause();
      stopAction();
      if (next === "torn") step = tearDown();
      else if (next === "built") step = construct();
      else {
        step = construct();
        step.then(() => t === token && startAction());
      }
      setPhase(next);
    };
    api.current = { go };

    // First view: construct, as before. After that the loops only run while on screen.
    const io = new IntersectionObserver(
      ([en]) => {
        visible = en.isIntersecting;
        if (visible && !built) go("built");
        loops.forEach((a) => (visible ? a.resume() : a.pause()));
      },
      { threshold: 0.3 },
    );
    io.observe(root);

    return () => {
      io.disconnect();
      step?.revert();
      stopAction();
      utils.set(layers, { opacity: 1, y: 0 });
      utils.set(labels, { opacity: 1 });
      utils.set(legend, { opacity: 1 });
      api.current = null;
    };
  }, [mode]);

  const btn = (p: Phase, label: string, icon: string) => {
    const on = phase === p;
    return (
      <button
        type="button"
        aria-pressed={on}
        title={p === "action" && on ? "Stop the action" : undefined}
        onClick={() => api.current?.go(p === "action" && on ? "built" : p)}
        className={`text-h6sm flex items-center justify-center gap-2 whitespace-nowrap px-2 py-2.5 text-[12px] transition-colors sm:px-4 ${
          on ? "bg-accent-strong text-white" : "text-zinc-400 hover:bg-white/5 hover:text-white"
        }`}
      >
        <span aria-hidden="true" className={p === "action" && on ? "live-dot inline-block h-1.5 w-1.5 rounded-full bg-white" : ""}>
          {p === "action" && on ? "" : icon}
        </span>
        {label}
      </button>
    );
  };

  return (
    <div ref={rootRef}>
      {mode === "full" && (
        <div role="group" aria-label="Diagram controls" className="mb-5 flex lg:justify-end">
          <div className="grid w-full grid-cols-3 border border-zinc-800 bg-black/60 lg:inline-flex lg:w-auto">
            {btn("torn", "Tear down", "↑")}
            {btn("built", "Construct", "↓")}
            {btn("action", "Action", "▶")}
          </div>
        </div>
      )}
      {children}
    </div>
  );
}
