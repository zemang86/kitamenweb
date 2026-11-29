"use client";

import { useEffect, useRef } from "react";
import { usePathname } from "next/navigation";
import { useExperience } from "@/components/experience/ExperienceProvider";

// Section handovers (owner rounds 2 and 6). FULL mode only; LITE, reduced motion and crawlers get
// the plain page. A section opts in with `data-stinger="NN Label"` and arrives one of two ways:
//
// - STINGER (default; needs a <StingerBand/>): the big chapter breaks. A section that starts below
//   the fold is "armed" (content held back). When its top crosses the trigger line three slanted
//   bars (15°: magenta, volt, black) sweep it once and the content eases in behind them.
// - PARALLAX (`data-enter="parallax"`): the quieter ones. Nothing is hidden. As the section rises
//   into view its `[data-depth]` layers drift up into place at different rates and fade in, scrubbed
//   by the scroll and smoothed (`--enter` 0 → 1; the CSS is in globals.css).
//
// Both kinds share the NEXT bar: it fills with the scroll as the next section approaches, reads
// ON AIR as it takes over, then leaves. Scroll back above a section and it plays again.
// No scroll-jacking: nothing here moves or delays the page scroll.

const TRIGGER = 0.72; // section top crosses 72% of the viewport height → it is "on air"
const APPEAR = 1.3; // the NEXT bar shows from 30% below the fold
const REARM = 1.15;
const ON_AIR_MS = 1500;
const ENTER_FROM = 1.0; // parallax: starts when the section's top reaches the bottom of the viewport…
const ENTER_TO = 0.34; // …and has settled by the time it is a third of the way down from the top
const SMOOTH = 0.14;

type State = { parallax: boolean; armed: boolean; enter: number };

export function Stingers() {
  const { mode } = useExperience();
  // mounted once in the site layout: the sections are found again on every navigation
  const pathname = usePathname();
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

    const state = new Map<HTMLElement, State>();
    const arm = (s: HTMLElement, st: State) => {
      st.armed = true;
      if (st.parallax) return;
      s.classList.remove("stinger-play");
      s.dataset.armed = "";
    };
    const show = (kind: "off" | "next" | "live", s?: HTMLElement, p = 0) => {
      hud.dataset.state = kind;
      if (!s) return;
      kicker.textContent = kind === "live" ? "On air" : "Next";
      label.textContent = s.dataset.stinger ?? "";
      // a page with a single chapter break has nothing to count
      count.textContent = sections.length > 1 ? `${sections.indexOf(s) + 1}/${sections.length}` : "";
      fill.style.transform = `scaleX(${kind === "live" ? 1 : p.toFixed(3)})`;
    };

    let raf = 0;
    let onAir = 0;
    const goLive = (s: HTMLElement) => {
      show("live", s);
      clearTimeout(onAir);
      onAir = window.setTimeout(() => {
        onAir = 0;
        request();
      }, ON_AIR_MS);
    };

    const update = () => {
      raf = 0;
      const h = window.innerHeight;
      let upcoming: HTMLElement | null = null;
      let progress = 0;
      let settling = false;
      for (const s of sections) {
        const st = state.get(s)!;
        const r = s.getBoundingClientRect();

        if (st.parallax) {
          // scrubbed by scroll, eased, then smoothed so a flick of the wheel still glides
          const raw = Math.min(1, Math.max(0, (h * ENTER_FROM - r.top) / (h * (ENTER_FROM - ENTER_TO))));
          const target = 1 - Math.pow(1 - raw, 3);
          const next = Math.abs(target - st.enter) < 0.002 ? target : st.enter + (target - st.enter) * SMOOTH;
          if (next !== st.enter) {
            st.enter = next;
            s.style.setProperty("--enter", next.toFixed(4));
            settling = settling || next !== target;
          }
        }

        if (st.armed && r.top < h * TRIGGER) {
          st.armed = false;
          delete s.dataset.armed;
          if (r.bottom > 0) {
            if (!st.parallax) s.classList.add("stinger-play");
            goLive(s);
          } // else: jumped straight past it (End key, anchor): reveal without the show
        } else if (!st.armed && r.top > h * REARM) {
          arm(s, st);
        }
        // data-next-at: where (in viewport heights) this section's NEXT bar may first appear. The
        // section after the pinned controller sets 1, so the bar waits until the deconstruct is done.
        const appear = Number(s.dataset.nextAt) || APPEAR;
        if (!upcoming && st.armed && r.top < h * appear) {
          upcoming = s;
          progress = (h * appear - r.top) / (h * (appear - TRIGGER));
        }
      }
      if (settling) request();
      if (onAir) return; // the ON AIR slate holds
      // not on the untouched first screen: the hero keeps its own scroll cue
      if (upcoming && window.scrollY > 24) show("next", upcoming, progress);
      else show("off");
    };
    const request = () => {
      if (!raf) raf = requestAnimationFrame(update);
    };

    // Arm what starts below the fold; anything already on screen is left alone.
    for (const s of sections) {
      const st: State = { parallax: s.dataset.enter === "parallax", armed: false, enter: 1 };
      state.set(s, st);
      const top = s.getBoundingClientRect().top;
      if (top > window.innerHeight * 0.95) arm(s, st);
      if (st.parallax && top >= window.innerHeight) {
        st.enter = 0;
        s.style.setProperty("--enter", "0");
      }
    }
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
        s.style.removeProperty("--enter");
      });
      hud.dataset.state = "off";
    };
  }, [mode, pathname]);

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
