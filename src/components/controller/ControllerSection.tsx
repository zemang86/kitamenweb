import Link from "next/link";
import { getService, servicesHub } from "@/lib/services";
import { ControllerStage } from "@/components/controller/ControllerStage";
import { Eyebrow } from "@/components/Eyebrow";

// "One controller, four services" (DIRECTION.md §3 row 3).
// The list is the content (server-rendered, links to each service page) and is the whole
// section in LITE mode. FULL mode turns the section into a tall sticky stage where scroll
// deconstructs the controller; each phase highlights its service (section[data-active]).
//   ≥1024px: list on the left (inactive rows dim), controller on the right.
//   <1024px: the stage is pinned too, laid out heading → controller → ONE card. The four services
//            are stacked in that card's spot and swap as each part group lets go (owner, 2026-11-29:
//            unpinned, the list had scrolled away before the controller finished coming apart).
// The layout switch is CSS (globals.css, "Controller deconstruct").
const steps = [
  {
    part: "Triggers",
    slug: "esports-broadcast-production",
    line: "Cameras, observers, casting and the stream.",
  },
  {
    part: "Grips",
    slug: "esports-brand-activations",
    line: "How the crowd gets hold of your brand.",
  },
  {
    part: "Sticks & buttons",
    slug: "esports-tournament-organiser",
    line: "Rules, referees, brackets and match control.",
  },
  {
    part: "The core",
    slug: "event-gaming-setups",
    line: "PS5s, sim rigs and VR, set up and staffed.",
  },
];

export function ControllerSection() {
  return (
    <section
      aria-labelledby="what-we-do"
      data-stinger="01 What we do"
      data-enter="parallax"
      className="deconstruct relative overflow-x-clip border-b border-zinc-800"
    >
      <div className="deconstruct-stage mx-auto grid w-full max-w-[1600px] grid-cols-1 items-center gap-8 px-6 py-16 md:px-10 md:py-24 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        <div className="deconstruct-copy relative z-10">
          <div data-depth="1" className="deconstruct-head">
            <Eyebrow n="01">What we do</Eyebrow>
            <h2
              id="what-we-do"
              className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-white"
            >
              One controller. Four services.
            </h2>
          </div>
          <div data-depth="1" className="deconstruct-body">
          {/* phones, pinned: which of the four is showing */}
          <div aria-hidden="true" className="deconstruct-pips">
            <i />
            <i />
            <i />
            <i />
          </div>
          <p className="deconstruct-intro text-body mt-4 max-w-[520px] text-zinc-300">
            Pull an event apart and it&rsquo;s four jobs. We do all four — on
            their own or together.
          </p>
          <ol className="deconstruct-list mt-7 border-t border-zinc-800">
            {steps.map((s, i) => {
              const svc = getService(s.slug)!;
              return (
                <li
                  key={s.slug}
                  data-step={i + 1}
                  className="border-b border-zinc-800 transition-opacity duration-300"
                >
                  <Link
                    href={`/services/${svc.slug}`}
                    className="group grid grid-cols-[auto_1fr] gap-x-5 py-3.5"
                  >
                    <span className="text-label pt-1 text-accent">
                      {String(i + 1).padStart(2, "0")}
                    </span>
                    <span>
                      <span className="text-label block text-zinc-500">
                        {s.part}
                      </span>
                      <span className="display mt-1 block text-[clamp(15px,1.3vw,19px)] text-white group-hover:text-accent">
                        {svc.name}
                      </span>
                      <span className="text-body-sm mt-1 block text-zinc-400">
                        {s.line}
                      </span>
                    </span>
                  </Link>
                </li>
              );
            })}
          </ol>
          <p className="deconstruct-rentals text-body-sm mt-6 text-zinc-400">
            Just need a PS5, racing sim or VR for a party?{" "}
            <a
              href={servicesHub.rentalsHref}
              className="text-zinc-200 underline decoration-zinc-600 underline-offset-4 hover:text-white"
            >
              See rentals
            </a>
            .
          </p>
          </div>
        </div>
        {/* empty in LITE (no stage): hidden so it leaves no gap */}
        <div data-depth="2" className="deconstruct-visual empty:hidden">
          <ControllerStage />
        </div>
      </div>
    </section>
  );
}
