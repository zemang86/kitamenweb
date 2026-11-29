import Link from "next/link";
import { site } from "@/lib/site";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";
import { HeroParticles } from "@/components/hero/HeroParticles";
import { HudClock } from "@/components/hero/HudClock";
import { HeroBackdrop } from "@/components/hero/HeroBackdrop";

// Control-room hero (DIRECTION.md §3, row 1).
// Server-rendered: H1, proof line, CTAs, HUD text and a static SVG logo poster = the LITE hero
// (and what crawlers read). FULL mode adds <HeroParticles/>: the same logo as a magenta/white
// particle field that assembles, reacts to the pointer and deconstructs on scroll; the poster
// fades out once the canvas is live (.hero-particles.is-live + .hero-poster).
// Behind everything, <HeroBackdrop/>: faint event photos (pixelating under clouds in FULL, one
// dithered still in LITE), painted after load so it never competes with the H1.
//
// Hierarchy (owner 2026-11-29: "unfinished, too busy"): logo → H1 → CTAs → HUD.
// One viewfinder frame holds everything; HUD text is quiet and sits on the frame's rails.
// Stats live in the score bugs further down, not here. The nav hides its wordmark while
// this logo is on screen (Navigation.tsx), so the brand appears once.

const whatsappBrief = `https://wa.me/${site.phone.replace(/\D/g, "")}?text=${encodeURIComponent(
  "Hi KITAMEN! We're planning an event. Type (tournament/activation/broadcast/setup): ___ Date: ___ Location: ___",
)}`;

const corner = "absolute h-4 w-4 border-zinc-600";

export function ControlRoomHero({ rentalsHref }: { rentalsHref: string }) {
  return (
    <section className="relative flex min-h-[100svh] flex-col overflow-hidden bg-[#0a0a0b]">
      <HeroBackdrop />
      <div aria-hidden="true" className="hud-grid hero-grid-fade pointer-events-none absolute inset-0" />
      <div aria-hidden="true" className="hero-grain pointer-events-none absolute inset-0" />

      {/* Viewfinder: four corner marks, inset under the nav */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-3 bottom-3 top-[72px] z-10 md:inset-x-6 md:bottom-6 md:top-[84px]"
      >
        <span className={`${corner} left-0 top-0 border-l border-t`} />
        <span className={`${corner} right-0 top-0 border-r border-t`} />
        <span className={`${corner} bottom-0 left-0 border-b border-l`} />
        <span className={`${corner} bottom-0 right-0 border-b border-r`} />
      </div>

      {/* Top rail */}
      <div className="relative z-10 mx-auto flex w-full max-w-[1600px] items-center justify-between px-6 pt-[88px] md:px-10 md:pt-[104px]">
        <p className="text-label-sm flex items-center gap-2 text-zinc-400">
          <span aria-hidden="true" className="live-dot h-1.5 w-1.5 rounded-full bg-accent" />
          Live · Control room
        </p>
        <p className="text-label-sm text-zinc-500">
          <HudClock />
        </p>
      </div>

      {/* Logo stage: in normal flow so it never collides with the copy. The canvas overhangs
          the stage (negative inset) so scattered particles have room; the logo sits at its centre. */}
      <div className="relative z-0 min-h-[19vh] flex-1 md:min-h-[40vh]">
        <HeroParticles />
        <div
          aria-hidden="true"
          className="hero-poster pointer-events-none absolute left-1/2 top-1/2 w-[78vw] -translate-x-1/2 -translate-y-1/2 transition-opacity duration-700 portrait:w-[88vw]"
        >
          <svg viewBox={LOGO_VIEWBOX} className="h-auto w-full">
            {LOGO_PARTS.map((p) => (
              <path key={p.id} d={p.d} fill={p.accent ? "#FF007F" : "#f4f4f5"} />
            ))}
          </svg>
        </div>
      </div>

      {/* Copy: H1 left, proof + CTAs right, bottom-aligned on one line */}
      <div className="relative z-10 mx-auto w-full max-w-[1600px] px-6 md:px-10">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-end lg:gap-10">
          <h1 className="display text-[clamp(28px,3.15vw,48px)] leading-[1.02] text-white lg:col-span-8">
            Esports tournaments, activations &amp; broadcasts — run end to
            end.
          </h1>
          <div className="lg:col-span-4">
            <p className="text-body-sm text-zinc-300 md:text-[16px] md:leading-[1.6]">
              KITAMEN has run 220+ esports events since {site.foundingDate} for
              government agencies, universities, brands and corporates across
              Malaysia — from the rulebook and referees to the livestream and
              the results report.
            </p>
            <div className="mt-6 flex gap-3">
              <a
                href={whatsappBrief}
                target="_blank"
                rel="noreferrer"
                className="btn btn-primary flex-1 px-4 sm:flex-none sm:px-6"
              >
                Start a project
              </a>
              <Link
                href="/projects"
                className="btn flex-1 px-4 sm:flex-none sm:px-6"
              >
                See our work
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom rail */}
      <div className="relative z-10 mx-auto flex w-full max-w-[1600px] items-center justify-between gap-6 px-6 pb-6 pt-6 md:px-10 md:pb-10 md:pt-10">
        <a
          href={rentalsHref}
          className="text-body-sm -my-2 py-2 text-zinc-500 underline decoration-zinc-700 underline-offset-4 transition-colors hover:text-white"
        >
          Renting a PS5 or sim rig? →
        </a>
        <p aria-hidden="true" className="text-label-sm hidden items-center gap-3 text-zinc-500 sm:flex">
          Scroll
          <span className="scroll-cue relative block h-px w-12 overflow-hidden bg-zinc-700" />
        </p>
      </div>
    </section>
  );
}
