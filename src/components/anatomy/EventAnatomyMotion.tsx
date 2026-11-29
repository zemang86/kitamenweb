"use client";

import { useEffect } from "react";
import { createTimeline, stagger, utils } from "animejs";
import { createDrawable } from "animejs/svg";
import { useExperience } from "@/components/experience/ExperienceProvider";

// FULL mode only: when the diagram enters view, the floor grid draws on, then each layer drops
// into place with its legend item lighting up, then the leader lines draw to their labels.
// LITE / crawlers get the finished diagram and full legend.
export function EventAnatomyMotion() {
  const { mode } = useExperience();

  useEffect(() => {
    if (mode !== "full") return;
    const section = document.querySelector<HTMLElement>(".anatomy");
    const svg = section?.querySelector<SVGSVGElement>(".anatomy-svg");
    if (!section || !svg) return;
    const grid = svg.querySelectorAll<SVGPathElement>(".anatomy-grid");
    const layers = Array.from(svg.querySelectorAll<SVGGElement>("g[data-layer]")).filter((g) => g.dataset.layer !== "0");
    const labels = svg.querySelectorAll<SVGGElement>(".anatomy-label");
    const leaders = svg.querySelectorAll<SVGPolylineElement>(".anatomy-leader");
    const legend = section.querySelectorAll<HTMLElement>(".anatomy-legend li");

    utils.set(layers, { opacity: 0, y: -26 });
    utils.set(labels, { opacity: 0 });
    utils.set(legend, { opacity: 0.35 });
    let tl: ReturnType<typeof createTimeline> | null = null;

    const io = new IntersectionObserver(
      ([en]) => {
        if (!en.isIntersecting || tl) return;
        tl = createTimeline({ defaults: { ease: "outQuart" } })
          .add(createDrawable(grid), { draw: ["0 0", "0 1"], duration: 700, delay: stagger(25) }, 0)
          .add(layers, { opacity: [0, 1], y: [-26, 0], duration: 520, delay: stagger(260) }, 450)
          .add(legend, { opacity: [0.35, 1], duration: 300, delay: stagger(260) }, 450)
          .add(labels, { opacity: [0, 1], duration: 200, delay: stagger(260) }, 700)
          .add(createDrawable(leaders), { draw: ["0 0", "0 1"], duration: 360, delay: stagger(260), ease: "inOutCubic" }, 700);
      },
      { threshold: 0.3 },
    );
    io.observe(section);

    return () => {
      io.disconnect();
      tl?.revert();
      utils.set(layers, { opacity: 1, y: 0 });
      utils.set(labels, { opacity: 1 });
      utils.set(legend, { opacity: 1 });
    };
  }, [mode]);

  return null;
}
