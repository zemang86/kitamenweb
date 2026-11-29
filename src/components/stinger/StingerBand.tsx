"use client";

import { useEffect, useRef } from "react";

// The wipe that plays over a section when its stinger fires. Decorative; hidden unless FULL mode
// (globals.css). Put it first inside a section that carries `data-stinger="NN Label"`.
//
// Two looks:
//   "pixel" (default): the wipe is made of square blocks. A ragged, dithered front crosses the
//            section along the logo's 15° slant: magenta leads, a volt band follows, black closes,
//            then the blocks clear and the section is there. Same order and timing as the bars.
//   "bars":  the original three smooth slanted bars (pure CSS). Kept so the two can be compared:
//            <StingerBand look="bars" />.
//
// Stingers.tsx starts a stinger by adding `stinger-play` to the section; the pixel look watches for
// that class instead of being called, so the two files stay independent.

const MAGENTA = "#d60068"; // accent-strong, as the bars use
const VOLT = "#c6ff00";
const DURATION = 1050;
const SLANT = Math.tan((15 * Math.PI) / 180);
// how wide each band is, as a share of the sweep
const BAND = { magenta: 0.09, volt: 0.04, black: 0.5 };
const RAGGED = 0.12; // how far a block may run ahead of or behind the front

/** A fixed pseudo-random number per block, so the front is ragged the same way every frame. */
const hash = (x: number, y: number) => {
  const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return n - Math.floor(n);
};
const ease = (t: number) => (t < 0.5 ? 8 * t ** 4 : 1 - 8 * (1 - t) ** 4);

export function StingerBand({ look = "pixel" }: { look?: "pixel" | "bars" }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (look !== "pixel") return;
    const band = ref.current;
    const canvas = band?.querySelector("canvas");
    const section = band?.parentElement;
    const g = canvas?.getContext("2d");
    if (!band || !canvas || !section || !g) return;
    let raf = 0;
    let playing = false;

    const play = () => {
      const w = band.clientWidth;
      const h = band.clientHeight;
      if (!w || !h) return; // lite mode: the band is display:none
      cancelAnimationFrame(raf);
      canvas.width = w;
      canvas.height = h;
      const cell = Math.round(Math.min(30, Math.max(14, w / 46)));
      const cols = Math.ceil(w / cell);
      const rows = Math.ceil(h / cell);
      const reach = w + h * SLANT; // the sweep runs along the slant, so it has further to go than w
      const black = section.dataset.ground === "light" ? "#0a0a0b" : "#17171a";
      const tail = BAND.magenta + BAND.volt + BAND.black;
      const start = performance.now();
      const frame = () => {
        const t = Math.min(1, (performance.now() - start) / DURATION);
        // the front runs from before the left edge to past the right one, tail included
        const front = -RAGGED + ease(t) * (1 + tail + RAGGED * 2);
        g.clearRect(0, 0, w, h);
        for (let j = 0; j < rows; j++) {
          const lean = (h - j * cell) * SLANT;
          for (let i = 0; i < cols; i++) {
            const r = hash(i, j);
            // how long ago the front passed this block (in sweep units), ragged per block
            const since = front - (i * cell + lean) / reach - (r - 0.5) * RAGGED * 2;
            if (since < 0 || since > tail) continue;
            if (since < BAND.magenta) g.fillStyle = MAGENTA;
            else if (since < BAND.magenta + BAND.volt) g.fillStyle = VOLT;
            // a few blocks in the black field hold their colour a beat longer: signal noise
            else g.fillStyle = r > 0.955 && since < 0.3 ? MAGENTA : r < 0.03 && since < 0.22 ? VOLT : black;
            g.fillRect(i * cell, j * cell, cell, cell);
          }
        }
        if (t < 1) raf = requestAnimationFrame(frame);
        else g.clearRect(0, 0, w, h);
      };
      raf = requestAnimationFrame(frame);
    };

    const sync = () => {
      const on = section.classList.contains("stinger-play");
      if (on && !playing) play();
      if (!on) {
        cancelAnimationFrame(raf);
        g.clearRect(0, 0, canvas.width, canvas.height);
      }
      playing = on;
    };
    const watch = new MutationObserver(sync);
    watch.observe(section, { attributes: true, attributeFilter: ["class"] });
    return () => {
      watch.disconnect();
      cancelAnimationFrame(raf);
    };
  }, [look]);

  return (
    <div ref={ref} aria-hidden="true" className="stinger" data-look={look}>
      {look === "pixel" ? (
        <canvas className="absolute inset-0 h-full w-full" />
      ) : (
        <>
          <i />
          <i />
          <i />
        </>
      )}
    </div>
  );
}
