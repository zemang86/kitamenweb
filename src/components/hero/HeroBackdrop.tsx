"use client";

import { useEffect, useRef } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";
import { CELL_CSS, HERO_PHOTOS } from "@/components/hero/hero-photos";

// Faint event photos behind the hero (owner round 2 #1). Decorative: an aria-hidden canvas, not
// in the server HTML's content, and never an LCP candidate (canvases aren't; a full-bleed <img>
// or CSS background would be, and would push LCP out to its own load).
//   FULL: photos pixelate in and out under drifting clouds (hero-backdrop.ts, WebGL2, lazy chunk).
//   LITE: one photo, dithered once on a 2D canvas, static.
// Both start after window load + idle, so the H1 and CTAs are painted and interactive first.

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/** LITE still: same grade as the shader (4-level Bayer dither, magenta duotone, same masks). */
async function drawStill(canvas: HTMLCanvasElement, src: string) {
  const img = new Image();
  img.decoding = "async";
  img.src = src;
  await img.decode();
  const W = Math.max(2, Math.round(canvas.clientWidth / CELL_CSS));
  const H = Math.max(2, Math.round(canvas.clientHeight / CELL_CSS));
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return;
  const s = Math.max(W / img.width, H / img.height);
  ctx.drawImage(img, (W - img.width * s) / 2, (H - img.height * s) / 2, img.width * s, img.height * s);
  const portrait = H > W;
  const [q0, q1] = portrait ? [0.36, 0.8] : [0.5, 0.95]; // same as QUIET in hero-backdrop.ts
  const strength = portrait ? 0.15 : 0.2; // same as PHOTO_ALPHA
  const px = ctx.getImageData(0, 0, W, H);
  const d = px.data;
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4;
      const u = x / W;
      const v = y / H;
      const lum = smooth(0.06, 0.9, d[i] / 255);
      const q = Math.floor(lum * 4 + (BAYER[(x & 3) + (y & 3) * 4] + 0.5) / 16) / 4;
      const vig = smooth(1.05, 0.25, Math.hypot(u - 0.5, (v - 0.42) * 1.25));
      const quiet =
        (0.35 + 0.65 * smooth(q1, q0, v)) * (0.45 + 0.55 * smooth(0.35, 1, Math.hypot((u - 0.5) / 0.46, (v - 0.4) / 0.2)));
      const hi = smooth(0.45, 1, q);
      d[i] = 255;
      d[i + 1] = 128 * hi;
      d[i + 2] = 128 + 66 * hi;
      d[i + 3] = 255 * q * vig * quiet * strength;
    }
  }
  ctx.putImageData(px, 0, 0);
}

export function HeroBackdrop() {
  const { mode, ready } = useExperience();
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    if (!ready || !canvas) return;
    let disposed = false;
    let cleanup = () => {};
    let idle = 0;

    const begin = () => {
      if (disposed) return;
      if (mode === "full") {
        // wait out the boot wipe and the logo assembling before anything moves behind it
        const delay = document.documentElement.hasAttribute("data-boot") ? 3200 : 1500;
        import("./hero-backdrop").then(({ createHeroBackdrop }) => {
          if (disposed) return;
          const h = createHeroBackdrop(canvas, HERO_PHOTOS, delay);
          if (!h) return;
          canvas.style.opacity = "1";
          cleanup = h.dispose;
        });
      } else {
        const paint = () =>
          drawStill(canvas, HERO_PHOTOS[0])
            .then(() => !disposed && (canvas.style.opacity = "1"))
            .catch(() => {});
        paint();
        let t = 0;
        const ro = new ResizeObserver(() => {
          clearTimeout(t);
          t = window.setTimeout(paint, 250);
        });
        ro.observe(canvas);
        cleanup = () => {
          clearTimeout(t);
          ro.disconnect();
        };
      }
    };
    const whenIdle = () => {
      idle = window.setTimeout(begin, 300);
    };
    if (document.readyState === "complete") whenIdle();
    else window.addEventListener("load", whenIdle, { once: true });

    return () => {
      disposed = true;
      clearTimeout(idle);
      window.removeEventListener("load", whenIdle);
      cleanup();
    };
  }, [mode, ready]);

  // Keyed by mode: a canvas can't change context type (2D ↔ WebGL), so a mode switch gets a new one.
  return (
    <canvas
      key={mode}
      ref={ref}
      aria-hidden="true"
      style={{ imageRendering: "pixelated" }}
      className="hero-backdrop pointer-events-none absolute inset-0 h-full w-full opacity-0 transition-opacity duration-1000"
    />
  );
}
