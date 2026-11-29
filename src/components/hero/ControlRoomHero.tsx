import Link from "next/link";
import { site } from "@/lib/site";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";
import { HeroParticles } from "@/components/hero/HeroParticles";
import { HudClock } from "@/components/hero/HudClock";

// Control-room hero (DIRECTION.md §3, row 1).
// Server-rendered: H1, proof, CTAs, HUD text and a static SVG logo poster = the LITE hero
// (and what crawlers read). FULL mode adds <HeroParticles/>: the same logo as a magenta/white
// particle field that assembles, reacts to the pointer and deconstructs on scroll; the poster
// fades out once the canvas is live (.hero-particles.is-live + .hero-poster).

const whatsappBrief = `https://wa.me/${site.phone.replace(/\D/g, "")}?text=${encodeURIComponent(
  "Hi KITAMEN! We're planning an event. Type (tournament/activation/broadcast/setup): ___ Date: ___ Location: ___",
)}`;

const hudStats = [
  { k: "Events run", v: "220+" },
  { k: "Since", v: site.foundingDate },
  { k: "Prize pools", v: "RM1M+" },
];

export function ControlRoomHero({ rentalsHref }: { rentalsHref: string }) {
  return (
    <section className="hud-grid relative flex min-h-[100svh] flex-col overflow-hidden bg-[#0a0a0b]">
      <div aria-hidden="true" className="hero-grain pointer-events-none absolute inset-0" />

      {/* HUD top rail */}
      <div className="relative z-10 mx-auto flex w-full max-w-[1600px] items-center justify-between px-6 pt-24 md:px-10 md:pt-28">
        <p className="text-h6sm flex items-center gap-2 text-zinc-300">
          <span
            aria-hidden="true"
            className="live-dot h-2 w-2 rounded-full bg-accent"
          />
          Live · Control room
        </p>
        <p className="text-h6sm flex gap-4 text-zinc-400">
          <HudClock />
          <span className="hidden sm:inline">Shah Alam · MY</span>
        </p>
      </div>

      {/* Logo stage: in normal flow so it never collides with the copy. The canvas overhangs
          the stage (negative inset) so scattered particles have room; the logo sits at its centre. */}
      <div className="relative z-0 min-h-[30vh] flex-1 md:min-h-[38vh]">
        <HeroParticles />
        <div
          aria-hidden="true"
          className="hero-poster pointer-events-none absolute left-1/2 top-1/2 w-[78vw] -translate-x-1/2 -translate-y-1/2 transition-opacity duration-700 portrait:w-[92vw]"
        >
          <svg viewBox={LOGO_VIEWBOX} className="h-auto w-full">
            {LOGO_PARTS.map((p) => (
              <path key={p.id} d={p.d} fill={p.accent ? "#FF007F" : "#f4f4f5"} />
            ))}
          </svg>
        </div>
      </div>

      {/* Copy */}
      <div className="relative z-10 mx-auto w-full max-w-[1600px] px-6 pb-12 md:px-10 md:pb-16">
        <div className="grid grid-cols-1 items-end gap-10 lg:grid-cols-[1fr_auto]">
          <div>
            <p className="text-h6sm text-zinc-400">
              Esports agency · Malaysia · Since {site.foundingDate}
            </p>
            <h1 className="display mt-5 max-w-[1150px] text-[clamp(26px,3.5vw,52px)] leading-[1.02] text-white">
              Esports tournaments, activations &amp; broadcasts — run end to
              end.
            </h1>
            <p className="text-body-lg mt-6 max-w-[680px] text-zinc-300">
              KITAMEN has run 220+ esports events since {site.foundingDate} for
              government agencies, universities, brands and corporates across
              Malaysia — from the rulebook and referees to the livestream and
              the results report.
            </p>
            <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:items-center">
              <a
                href={whatsappBrief}
                target="_blank"
                rel="noreferrer"
                className="text-h6sm inline-flex min-h-12 items-center justify-center rounded-full bg-accent-strong px-8 py-3 text-white transition-opacity hover:opacity-90"
              >
                Start a project
              </a>
              <Link
                href="/projects"
                className="text-h6sm inline-flex min-h-12 items-center justify-center rounded-full border border-zinc-600 px-8 py-3 text-white transition-colors hover:border-accent"
              >
                See our work
              </Link>
              <a
                href={rentalsHref}
                className="text-body-sm text-zinc-400 underline decoration-zinc-700 underline-offset-4 hover:text-white sm:ml-3"
              >
                Renting a PS5 or sim rig? →
              </a>
            </div>
          </div>
          <dl className="hud-panel grid grid-cols-3 gap-6 border border-zinc-800 bg-black/60 px-6 py-5 backdrop-blur-sm lg:grid-cols-1 lg:gap-4">
            {hudStats.map((s) => (
              <div
                key={s.k}
                className="flex flex-col lg:flex-row lg:items-baseline lg:justify-between lg:gap-10"
              >
                <dt className="text-h6sm text-zinc-500">{s.k}</dt>
                <dd className="display text-[clamp(20px,2.2vw,30px)] text-white">
                  {s.v}
                </dd>
              </div>
            ))}
          </dl>
        </div>
      </div>
    </section>
  );
}
