"use client";

import { useEffect, useRef, useState } from "react";
import { useExperience } from "@/components/experience/ExperienceProvider";
import { InteractiveLogo } from "@/components/brand/InteractiveLogo";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

// The footer's full-width wordmark: the official 12-part vector logo as an OUTLINE, no fill
// (owner, 2026-11-29). Stroke weight is set in globals.css (.footer-logo) so it stays visible on phones.
// LITE / server HTML: the finished mark. FULL: it waits as a ghost, draws itself on the first time
// it scrolls into view, then deconstructs under the pointer and springs back (InteractiveLogo).
export function FooterLogo() {
  const { mode } = useExperience();
  const ref = useRef<HTMLDivElement>(null);
  const [seen, setSeen] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (mode !== "full" || seen || !el) return;
    // A scroll check, not an IntersectionObserver: the footer is the last thing on the page, and an
    // observer created while the page is still busy loading can report its pre-scroll state late
    // and then stay silent (seen in headless Chrome after a jump to the bottom).
    let raf = 0;
    const check = () => {
      raf = 0;
      const r = el.getBoundingClientRect();
      const vh = window.innerHeight;
      // well into view, or fully in view (at the end of the page it may never climb to 80%)
      if (r.bottom > 0 && (r.top < vh * 0.8 || r.bottom <= vh)) setSeen(true);
    };
    const request = () => {
      if (!raf) raf = requestAnimationFrame(check);
    };
    request();
    window.addEventListener("scroll", request, { passive: true });
    window.addEventListener("resize", request);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", request);
      window.removeEventListener("resize", request);
    };
  }, [mode, seen]);

  const live = mode === "full" && seen;
  return (
    <div ref={ref} className="footer-logo text-zinc-100">
      {live ? (
        <InteractiveLogo className="w-full" outline />
      ) : (
        <svg
          viewBox={LOGO_VIEWBOX}
          role="img"
          aria-label="KITAMEN"
          className={`block h-auto w-full transition-opacity duration-500 ${mode === "full" ? "opacity-15" : ""}`}
        >
          <title>KITAMEN</title>
          {LOGO_PARTS.map((p) => (
            <path key={p.id} d={p.d} fill="none" stroke={p.accent ? "#FF007F" : "currentColor"} />
          ))}
        </svg>
      )}
    </div>
  );
}
