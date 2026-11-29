"use client";

import { useEffect, useRef, useState } from "react";
import { animate, createTimeline, stagger, utils, type JSAnimation, type Timeline } from "animejs";
import { createDrawable } from "animejs/svg";
import { useExperience } from "@/components/experience/ExperienceProvider";
import { VB_H, VB_W, route } from "@/components/anatomy/anatomy-geometry";

// FULL mode: wraps the server-rendered anatomy SVG with three controls (owner feedback 2026-11-29).
//   Construct: the floor draws, layers drop in 1→6, labels and leader lines follow (plays on first view).
//   Tear down: labels go, then layers lift away in reverse, 6→1.
//   Action:    the event running: crew walking, casters talking, the LED wall cycling, the stream
//              signal pulsing, the crowd reacting. A loop, so it pauses off-screen and toggles off.
// LITE / crawlers: no controls, the finished diagram and the full legend.
// Both modes: the callout plates can be dragged; the leader re-routes in right angles as they move.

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
    const feeds = $<SVGPathElement>(".anatomy-feed");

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
      // first build: the feeds power up toward the board, then its grid lights
      if (first) {
        tl.add(createDrawable(feeds), { draw: ["0 0", "0 1"], duration: 600, delay: stagger(50), ease: "inOutCubic" }, 0);
        tl.add(createDrawable(grid), { draw: ["0 0", "0 1"], duration: 700, delay: stagger(14) }, 350);
      }
      const t0 = first ? 900 : 0;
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

    // First view: construct. After that the loops only run while on screen. A scroll check rather
    // than an IntersectionObserver: an observer set up during a busy page load can report its
    // pre-scroll state late and then stay silent (seen in headless Chrome), leaving the stage unbuilt.
    let raf = 0;
    const check = () => {
      raf = 0;
      const r = root.getBoundingClientRect();
      const vh = window.innerHeight;
      const shown = Math.min(r.bottom, vh) - Math.max(r.top, 0);
      const now = shown >= Math.min(r.height, vh) * 0.3;
      if (now === visible) return;
      visible = now;
      if (visible && !built) go("built");
      loops.forEach((a) => (visible ? a.resume() : a.pause()));
    };
    const request = () => {
      if (!raf) raf = requestAnimationFrame(check);
    };
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    request();

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", request);
      window.removeEventListener("resize", request);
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
      >
        <span aria-hidden="true" className={p === "action" && on ? "live-dot inline-block h-1.5 w-1.5 rounded-full bg-white" : ""}>
          {p === "action" && on ? "" : icon}
        </span>
        {label}
      </button>
    );
  };

  // Phones: the legend is a 3×2 grid of tiles with one description line above it. Tap a tile, or a
  // numbered pin on the diagram, to pick the layer. (Unpicked, layers 5 and 6 sat below the fold.)
  useEffect(() => {
    const root = rootRef.current;
    const list = root?.closest("section")?.querySelector<HTMLElement>(".anatomy-legend");
    const svg = root?.querySelector<SVGSVGElement>(".anatomy-svg");
    if (!list || !svg) return;
    const items = Array.from(list.children) as HTMLElement[];
    const pins = Array.from(svg.querySelectorAll<SVGGElement>(".anatomy-pin"));
    const mq = window.matchMedia("(max-width: 639px)");
    let picked = 0;
    const pick = (i: number) => {
      picked = i;
      items.forEach((li, k) => {
        li.toggleAttribute("data-on", k === i);
        li.setAttribute("aria-pressed", String(k === i));
      });
      pins.forEach((p) => p.toggleAttribute("data-on", Number(p.dataset.n) === i));
    };
    const clear = () => {
      delete list.dataset.tabs;
      list.removeAttribute("role");
      list.removeAttribute("aria-label");
      items.forEach((li) => ["role", "tabindex", "aria-pressed", "data-on"].forEach((a) => li.removeAttribute(a)));
    };
    const apply = () => {
      if (mq.matches) {
        list.dataset.tabs = "";
        // the tiles become buttons, and a list may only hold list items: it is a group while they are
        list.setAttribute("role", "group");
        list.setAttribute("aria-label", "Layers of an event");
        items.forEach((li) => {
          li.setAttribute("role", "button");
          li.tabIndex = 0;
        });
        pick(picked);
      } else {
        clear();
        pins.forEach((p) => p.removeAttribute("data-on"));
      }
    };
    const onList = (e: Event) => {
      if (!("tabs" in list.dataset)) return;
      if (e instanceof KeyboardEvent && e.key !== "Enter" && e.key !== " ") return;
      const li = (e.target as Element).closest("li");
      const i = li ? items.indexOf(li as HTMLElement) : -1;
      if (i < 0) return;
      if (e instanceof KeyboardEvent) e.preventDefault();
      pick(i);
    };
    const onPin = (e: Event) => {
      const pin = (e.target as Element).closest<SVGGElement>(".anatomy-pin");
      if (pin && "tabs" in list.dataset) pick(Number(pin.dataset.n));
    };
    list.addEventListener("click", onList);
    list.addEventListener("keydown", onList);
    svg.addEventListener("click", onPin);
    mq.addEventListener("change", apply);
    apply();
    return () => {
      list.removeEventListener("click", onList);
      list.removeEventListener("keydown", onList);
      svg.removeEventListener("click", onPin);
      mq.removeEventListener("change", apply);
      clear();
    };
  }, []);

  // Drag a callout: the plate follows the pointer (in SVG units) and its leader is re-routed.
  useEffect(() => {
    const svg = rootRef.current?.querySelector<SVGSVGElement>(".anatomy-svg");
    if (!svg) return;
    let drag: { el: SVGGElement; dx: number; dy: number } | null = null;
    const toSvg = (e: PointerEvent) => {
      const m = svg.getScreenCTM();
      return m ? new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse()) : new DOMPoint();
    };
    const onDown = (e: PointerEvent) => {
      const el = (e.target as Element).closest<SVGGElement>(".anatomy-callout");
      if (!el || (e.pointerType === "mouse" && e.button !== 0)) return;
      e.preventDefault();
      const p = toSvg(e);
      drag = { el, dx: p.x - Number(el.dataset.x), dy: p.y - Number(el.dataset.y) };
      el.setPointerCapture(e.pointerId);
      el.dataset.dragging = "";
      svg.appendChild(el.parentNode!); // bring this callout (leader, dot, plate) to the front
    };
    const onMove = (e: PointerEvent) => {
      if (!drag) return;
      const { el, dx, dy } = drag;
      const p = toSvg(e);
      const w = Number(el.dataset.w);
      // free to leave the sheet a little, never to get lost
      const x = Math.min(VB_W + 140 - w, Math.max(-140, p.x - dx));
      const y = Math.min(VB_H + 40, Math.max(-60, p.y - dy));
      el.dataset.x = String(x);
      el.dataset.y = String(y);
      el.setAttribute("transform", `translate(${x.toFixed(1)},${y.toFixed(1)})`);
      svg.querySelector(`.anatomy-leader[data-n="${el.dataset.n}"]`)?.setAttribute("d", route(Number(el.dataset.ax), Number(el.dataset.ay), x, y, w));
    };
    const onUp = (e: PointerEvent) => {
      if (!drag) return;
      if (drag.el.hasPointerCapture(e.pointerId)) drag.el.releasePointerCapture(e.pointerId);
      delete drag.el.dataset.dragging;
      drag = null;
    };
    svg.addEventListener("pointerdown", onDown);
    svg.addEventListener("pointermove", onMove);
    svg.addEventListener("pointerup", onUp);
    svg.addEventListener("pointercancel", onUp);
    return () => {
      svg.removeEventListener("pointerdown", onDown);
      svg.removeEventListener("pointermove", onMove);
      svg.removeEventListener("pointerup", onUp);
      svg.removeEventListener("pointercancel", onUp);
    };
  }, []);

  return (
    <div ref={rootRef} data-phase={phase}>
      {mode === "full" && (
        <div role="group" aria-label="Diagram controls" className="relative z-10 mb-5 flex items-center justify-between gap-4 lg:justify-end">
          <p aria-hidden="true" className="chip max-sm:hidden">
            <span className="text-volt">↔</span> Drag the callouts
          </p>
          <div className="seg w-full lg:w-auto">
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
