"use client";

import { useCallback, useState } from "react";
import { InteractiveLogo, type InteractiveLogoHandle } from "@/components/brand/InteractiveLogo";

export function LogoLab() {
  const [ctl, setCtl] = useState<InteractiveLogoHandle | null>(null);
  const [explode, setExplode] = useState(true);
  const onReady = useCallback((h: InteractiveLogoHandle) => setCtl(h), []);

  const btn =
    "text-h6sm rounded-full border border-zinc-600 px-5 py-2.5 text-white transition-colors hover:border-accent";

  return (
    <main className="min-h-screen bg-black px-6 py-16 text-white md:px-12">
      <p className="text-h6sm text-zinc-400">Lab · local only · not indexed</p>
      <h1 className="text-h3 mt-3">KITAMEN interactive wordmark</h1>
      <p className="text-body mt-3 max-w-[720px] text-zinc-300">
        Vector from the official 2019 .ai — 12 live parts. Hover to deconstruct, move to tilt, leave to
        reassemble. Buttons replay the draw-on intro and fire the slice glitch.
      </p>

      <div className="mt-8 flex flex-wrap gap-3">
        <button type="button" className={btn} onClick={() => ctl?.replay()}>Replay intro</button>
        <button type="button" className={btn} onClick={() => ctl?.glitch()}>Glitch</button>
        <button type="button" className={btn} onClick={() => setExplode((v) => !v)}>
          Deconstruct on hover: {explode ? "on" : "off"}
        </button>
      </div>

      <section className="mt-12 flex min-h-[55vh] items-center justify-center rounded-3xl border border-zinc-800 bg-black p-10">
        <InteractiveLogo className="w-full max-w-[1100px] text-white" explodeOnHover={explode} onReady={onReady} />
      </section>

      <section className="mt-8 flex min-h-[30vh] items-center justify-center rounded-3xl bg-white p-10">
        <InteractiveLogo className="w-full max-w-[640px] text-black" explodeOnHover={explode} />
      </section>
    </main>
  );
}
