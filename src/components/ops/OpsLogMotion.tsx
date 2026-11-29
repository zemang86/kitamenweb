"use client";

import { useEffect } from "react";
import { animate, createTimeline, stagger, steps, utils } from "animejs";
import { useExperience } from "@/components/experience/ExperienceProvider";

// FULL mode only: when the log scrolls into view, lines replay in sequence like a live feed and
// numeric values count up. The text is already in the DOM (LITE/crawlers see the final state).
export function OpsLogMotion() {
  const { mode } = useExperience();

  useEffect(() => {
    if (mode !== "full") return;
    const section = document.querySelector<HTMLElement>(".ops-log");
    if (!section) return;
    const lines = section.querySelectorAll<HTMLElement>(".ops-line");
    const counters = section.querySelectorAll<HTMLElement>("[data-count]");
    const caret = section.querySelector<HTMLElement>(".ops-caret");
    utils.set(lines, { opacity: 0, x: -12 });
    let played = false;
    let tl: ReturnType<typeof createTimeline> | null = null;
    const blink = caret ? animate(caret, { opacity: [1, 0], duration: 520, loop: true, alternate: true, ease: steps(1) }) : null;

    const io = new IntersectionObserver(
      ([en]) => {
        if (!en.isIntersecting || played) return;
        played = true;
        tl = createTimeline().add(lines, { opacity: [0, 1], x: [-12, 0], duration: 380, delay: stagger(140), ease: "outQuart" });
        counters.forEach((el) => {
          const target = Number(el.dataset.count);
          const idx = Array.from(lines).findIndex((l) => l.contains(el));
          const n = { v: 0 };
          animate(n, {
            v: target,
            duration: 700,
            delay: idx * 140,
            ease: "outQuad",
            onUpdate: () => (el.textContent = String(Math.round(n.v))),
          });
        });
      },
      { threshold: 0.35 },
    );
    io.observe(section);

    return () => {
      io.disconnect();
      tl?.revert();
      blink?.revert();
      utils.set(lines, { opacity: 1, x: 0 });
      counters.forEach((el) => (el.textContent = el.dataset.count ?? el.textContent));
    };
  }, [mode]);

  return null;
}
