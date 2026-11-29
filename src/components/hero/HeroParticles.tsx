"use client";

import { useEffect, useRef } from "react";
import { animate } from "animejs";
import { useExperience } from "@/components/experience/ExperienceProvider";

// FULL-mode island: mounts the particle logo behind the hero copy. The engine (three.js)
// is a separate chunk loaded only here, after hydration — LITE never downloads it.
// Intro: the cloud assembles into the logo. Scroll: it deconstructs as the hero leaves.
export function HeroParticles() {
  const { mode } = useExperience();
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (mode !== "full" || !canvasRef.current) return;
    let disposed = false;
    let cleanup = () => {};

    // Start after the page has loaded and the main thread has a gap: the static poster logo is already
    // on screen, and three.js parsing then never sits in front of the first paint (audit 2026-11-29).
    let idle = 0;
    const begin = () => import("./particle-logo").then(({ createParticleLogo }) => {
      const canvas = canvasRef.current;
      if (disposed || !canvas) return;
      const logo = createParticleLogo(canvas, { lift: [0, 0] });
      const hero = canvas.closest("section");
      let scrollP = 0;
      const intro = { v: 1 };
      const apply = () => (logo.explode.value = Math.max(intro.v, scrollP));

      const onScroll = () => {
        const h = hero?.offsetHeight ?? window.innerHeight;
        scrollP = Math.min(1, Math.max(0, window.scrollY / (h * 0.85)));
        apply();
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      onScroll();

      const bootDelay = document.documentElement.hasAttribute("data-boot") ? 1750 : 120;
      const anim = animate(intro, { v: [1, 0], duration: 2200, delay: bootDelay, ease: "outExpo", onUpdate: apply });
      canvas.classList.add("is-live");

      cleanup = () => {
        anim.revert();
        window.removeEventListener("scroll", onScroll);
        logo.dispose();
      };
    });

    const whenIdle = () => {
      const ric = window.requestIdleCallback;
      idle = ric ? ric(begin, { timeout: 700 }) : window.setTimeout(begin, 200);
    };
    if (document.readyState === "complete") whenIdle();
    else window.addEventListener("load", whenIdle, { once: true });

    return () => {
      disposed = true;
      window.removeEventListener("load", whenIdle);
      if (window.cancelIdleCallback) window.cancelIdleCallback(idle);
      clearTimeout(idle);
      cleanup();
    };
  }, [mode]);

  if (mode !== "full") return null;
  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="hero-particles pointer-events-none absolute inset-x-0 -inset-y-[45%] h-[190%] w-full opacity-0 transition-opacity duration-700"
    />
  );
}
