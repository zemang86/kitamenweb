"use client";

import { useEffect, useRef } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";

// Section handovers, broadcast style (owner round 2 #2). FULL mode only; LITE, reduced motion
// and crawlers get the plain page.
//
// A section opts in with `data-stinger="NN Label"` and a <StingerBand/>. Sections that start
// below the fold are "armed" (content held back). As one approaches, a small NEXT bar fills with
// the scroll; when its top crosses the trigger line the stinger fires once: two slanted bars
// (15°, magenta then black) sweep the section and its content eases in behind them, and the bar
// reads ON AIR for a moment. Scroll back above a section and it re-arms.
//
// No scroll-jacking: nothing here moves or delays the page scroll. One sweep per handover, so
// nowhere near the 3-flashes-per-second limit. All styling is in globals.css (.stinger*).

const TRIGGER = 0.72; // section top crosses 72% of the viewport height → fire
const APPEAR = 1.3; // the NEXT bar shows from 30% below the fold
const REARM = 1.15;
const ON_AIR_MS = 1500;

export function Stingers() {
  const { mode } = useExperience();
  const hudRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const hud = hudRef.current;
    if (mode !== "full" || !hud) return;
    const sections = Array.from(document.querySelectorAll<HTMLElement>("[data-stinger]"));
    if (!sections.length) return;
    const kicker = hud.querySelector<HTMLElement>(".stinger-hud-kicker")!;
    const label = hud.querySelector<HTMLElement>(".stinger-hud-label")!;
    const count = hud.querySelector<HTMLElement>(".stinger-hud-count")!;
    const fill = hud.querySelector<HTMLElement>(".stinger-hud-bar i")!;

    const isArmed = (s: HTMLElement) => "armed" in s.dataset;
    const arm = (s: HTMLElement) => {
      s.classList.remove("stinger-play");
      s.dataset.armed = "";
    };
    const show = (state: "off" | "next" | "live", s?: HTMLElement, p = 0) => {
      hud.dataset.state = state;
      if (!s) return;
      kicker.textContent = state === "live" ? "On air" : "Next";
      label.textContent = s.dataset.stinger ?? "";
      count.textContent = `${sections.indexOf(s) + 1}/${sections.length}`;
      fill.style.transform = `scaleX(${state === "live" ? 1 : p.toFixed(3)})`;
    };

    let raf = 0;
    let onAir = 0;
    const update = () => {
      raf = 0;
      const h = window.innerHeight;
      let upcoming: HTMLElement | null = null;
      let progress = 0;
      for (const s of sections) {
        const r = s.getBoundingClientRect();
        if (isArmed(s) && r.top < h * TRIGGER) {
          delete s.dataset.armed;
          if (r.bottom > 0) {
            // fire
            s.classList.add("stinger-play");
            show("live", s);
            clearTimeout(onAir);
            onAir = window.setTimeout(() => {
              onAir = 0;
              request();
            }, ON_AIR_MS);
          } // else: jumped straight past it (End key, anchor): reveal without the show
        } else if (!isArmed(s) && r.top > h * REARM) {
          arm(s);
        }
        if (!upcoming && isArmed(s) && r.top < h * APPEAR) {
          upcoming = s;
          progress = (h * APPEAR - r.top) / (h * (APPEAR - TRIGGER));
        }
      }
      if (onAir) return; // the ON AIR slate holds
      // not on the untouched first screen: the hero keeps its own scroll cue
      if (upcoming && window.scrollY > 24) show("next", upcoming, progress);
      else show("off");
    };
    const request = () => {
      if (!raf) raf = requestAnimationFrame(update);
    };

    // Arm what starts below the fold; anything already on screen is left alone.
    sections.forEach((s) => s.getBoundingClientRect().top > window.innerHeight * 0.95 && arm(s));
    update();
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);

    return () => {
      cancelAnimationFrame(raf);
      clearTimeout(onAir);
      window.removeEventListener("scroll", request);
      window.removeEventListener("resize", request);
      sections.forEach((s) => {
        delete s.dataset.armed;
        s.classList.remove("stinger-play");
      });
      hud.dataset.state = "off";
    };
  }, [mode]);

  if (mode !== "full") return null;
  return (
    <div ref={hudRef} aria-hidden="true" data-state="off" className="stinger-hud">
      <p className="text-label-xs flex items-center gap-2">
        <span className="live-dot h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
        <span className="stinger-hud-kicker text-accent">Next</span>
        <span className="stinger-hud-label min-w-0 flex-1 truncate text-white" />
        <span className="stinger-hud-count text-zinc-500" />
      </p>
      <div className="stinger-hud-bar">
        <i />
      </div>
    </div>
  );
}
