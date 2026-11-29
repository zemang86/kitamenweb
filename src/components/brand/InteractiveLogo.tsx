"use client";

import { useEffect, useRef } from "react";
import { animate, createScope, createTimeline, spring, stagger, steps, utils, type FunctionValue, type Scope } from "animejs";
import { createDrawable } from "animejs/svg";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

// The official KITAMEN wordmark as 12 live SVG parts (see logo-paths.ts).
// - intro: outlines draw on, then fill in; magenta accents glitch in from the sides
// - hover: the wordmark deconstructs (parts fly apart along their offset from the
//   centre) and springs back together on leave
// - pointer: the whole mark tilts toward the cursor
// - methods.glitch(): slice-jitter, callable from outside
// Reduced motion: renders the static mark, no listeners.
// SSR output is the complete, filled logo (with <title>) — crawlers and no-JS get it as-is.

const ACCENT = "#FF007F";
const [vbX, vbY, vbW, vbH] = LOGO_VIEWBOX.split(" ").map(Number);
const CX = vbX + vbW / 2;
const CY = vbY + vbH / 2;

export type InteractiveLogoHandle = { replay: () => void; glitch: () => void };

type Props = {
  className?: string;
  /** Deconstruct on hover (default true). */
  explodeOnHover?: boolean;
  /** Play the draw-on intro on mount (default true). */
  intro?: boolean;
  /** Outline only: the mark is drawn as strokes and never filled (the footer's wordmark). */
  outline?: boolean;
  /** One colour: the accents take the text colour too, instead of magenta. */
  mono?: boolean;
  /** Receives replay/glitch controls once mounted. */
  onReady?: (handle: InteractiveLogoHandle) => void;
};

export function InteractiveLogo({ className, explodeOnHover = true, intro = true, outline = false, mono = false, onReady }: Props) {
  const root = useRef<HTMLDivElement>(null);
  const scope = useRef<Scope | null>(null);

  useEffect(() => {
    const el = root.current;
    if (!el) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    scope.current = createScope({ root: el }).add((self) => {
      const svgEl = el.querySelector("svg")!;
      const parts = Array.from(el.querySelectorAll<SVGPathElement>("[data-part]"));
      const accents = parts.filter((p) => p.dataset.accent === "true");

      // Each part's offset from the logo centre drives where it flies when deconstructed.
      // anime.js function values receive (target, index); index is always set for array targets.
      const perPart = (fn: (i: number) => number | number[]): FunctionValue =>
        (_t, i = 0) => fn(i);

      const vectors = parts.map((p) => {
        const [x0, y0, x1, y1] = LOGO_PARTS.find((d) => d.id === p.dataset.part)!.bbox;
        return { dx: (x0 + x1) / 2 - CX, dy: (y0 + y1) / 2 - CY };
      });

      const playIntro = () => {
        utils.set(parts, { x: 0, y: 0, rotate: 0, fillOpacity: 0, strokeOpacity: 1 });
        const tl = createTimeline({ defaults: { ease: "inOutCubic" } }).add(
          createDrawable(parts),
          { draw: ["0 0", "0 1"], duration: outline ? 1300 : 900, delay: stagger(55) },
          0,
        );
        // filled mark: the fill arrives and the outline retires. Outline mark: the strokes are the mark.
        if (!outline) {
          tl.add(parts, { fillOpacity: [0, 1], duration: 420, delay: stagger(35), ease: "outQuad" }, 650).add(
            parts,
            { strokeOpacity: [1, 0], duration: 300 },
            1100,
          );
        }
        tl.add(
            accents,
            {
              x: perPart((i) => [i % 2 ? 14 : -14, 0]),
              duration: 360,
              ease: steps(5),
            },
            700,
          );
      };

      let exploded = false;
      const explode = () => {
        exploded = true;
        animate(parts, {
          x: perPart((i) => vectors[i].dx * 0.22 + utils.random(-5, 5)),
          y: perPart((i) => vectors[i].dy * 1.3 + utils.random(-14, 14)),
          rotate: () => utils.random(-28, 28),
          duration: 700,
          delay: stagger(18, { from: "center" }),
          ease: "outExpo",
        });
      };
      const assemble = () => {
        exploded = false;
        animate(parts, {
          x: 0,
          y: 0,
          rotate: 0,
          duration: 900,
          delay: stagger(14, { from: "last" }),
          ease: spring({ bounce: 0.35, duration: 700 }),
        });
      };

      const glitch = () => {
        if (exploded) return;
        createTimeline()
          .add(parts, { x: () => utils.random(-9, 9), duration: 70, ease: steps(2), delay: stagger(6) })
          .add(parts, { x: () => utils.random(-4, 4), skewX: () => utils.random(-12, 12), duration: 60, ease: steps(2) })
          .add(parts, { x: 0, skewX: 0, duration: 120, ease: steps(3) });
      };

      // Tilt toward the pointer (whole mark, cheap).
      const onMove = (e: PointerEvent) => {
        const r = el.getBoundingClientRect();
        const nx = (e.clientX - r.left) / r.width - 0.5;
        const ny = (e.clientY - r.top) / r.height - 0.5;
        animate(svgEl, { rotateY: nx * 16, rotateX: -ny * 22, duration: 500, ease: "outQuad", composition: "replace" });
      };
      const onLeave = () => {
        animate(svgEl, { rotateY: 0, rotateX: 0, duration: 700, ease: "outQuad", composition: "replace" });
        if (explodeOnHover) assemble();
      };
      const onEnter = () => {
        if (explodeOnHover) explode();
      };

      el.addEventListener("pointermove", onMove);
      el.addEventListener("pointerleave", onLeave);
      el.addEventListener("pointerenter", onEnter);
      self?.add("replay", playIntro);
      self?.add("glitch", glitch);

      if (intro) playIntro();

      return () => {
        el.removeEventListener("pointermove", onMove);
        el.removeEventListener("pointerleave", onLeave);
        el.removeEventListener("pointerenter", onEnter);
      };
    });

    onReady?.({
      replay: () => scope.current?.methods.replay(),
      glitch: () => scope.current?.methods.glitch(),
    });

    return () => scope.current?.revert();
  }, [explodeOnHover, intro, outline, onReady]);

  return (
    <div ref={root} className={className} style={{ perspective: "900px" }}>
      <svg
        viewBox={LOGO_VIEWBOX}
        role="img"
        aria-label="KITAMEN"
        className="block h-auto w-full overflow-visible"
        style={{ transformStyle: "preserve-3d" }}
      >
        <title>KITAMEN</title>
        {LOGO_PARTS.map((p) => (
          <path
            key={p.id}
            data-part={p.id}
            data-accent={p.accent}
            d={p.d}
            fill={p.accent && !mono ? ACCENT : "currentColor"}
            stroke={p.accent && !mono ? ACCENT : "currentColor"}
            strokeWidth={0.5}
            strokeOpacity={outline ? 1 : 0}
            fillOpacity={outline ? 0 : undefined}
            style={{ transformBox: "fill-box", transformOrigin: "center" }}
          />
        ))}
      </svg>
    </div>
  );
}
