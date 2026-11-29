import type { Metadata } from "next";
import { ControlRoomHero } from "@/components/hero/ControlRoomHero";
import { ControllerSection } from "@/components/controller/ControllerSection";
import { OpsLog } from "@/components/ops/OpsLog";
import { EventAnatomy } from "@/components/anatomy/EventAnatomy";
import { ClientTicker, ScoreBugs } from "@/components/proof/BroadcastProof";
import { HeadingTitle } from "@/components/HeadingTitle";
import { Button } from "@/components/Button";
import { ProjectCard } from "@/components/ProjectCard";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { FadeIn } from "@/components/home2/FadeIn";
import { works } from "@/lib/works";
import { servicesHub } from "@/lib/services";

// Root layout no longer sets a canonical (it leaked "/" onto every page that
// forgot its own); the homepage declares it here. OG/Twitter come from the root.
export const metadata: Metadata = { alternates: { canonical: "/" } };

const KB = "https://kitamen.my";
const reading = [
  {
    title: "How to pitch an esports sponsorship proposal to a Malaysian brand",
    href: `${KB}/2026/11/21/esports-sponsorship-proposal-malaysia-2026/`,
  },
  {
    title: "How much does it cost to run an esports tournament in Malaysia?",
    href: `${KB}/2026/06/18/cost-to-run-esports-tournament-malaysia-2026/`,
  },
  {
    title: "How to organise an esports tournament in Malaysia",
    href: `${KB}/2026/06/18/how-to-organize-esports-tournament-malaysia-2026/`,
  },
];

export default function Home() {
  return (
    <>
      <ControlRoomHero rentalsHref={servicesHub.rentalsHref} />

      <ClientTicker />
      <OpsLog />

      <ControllerSection />
      <EventAnatomy />
      <ScoreBugs />

      <div className="mx-auto w-full max-w-[1600px]">
        {/* Selected work */}
        <section className="border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
          <FadeIn className="mx-auto max-w-[800px] text-center">
            <HeadingTitle title="Selected Work" index="03" />
            <p className="text-body mt-8 text-zinc-300">
              Tournaments, campus circuits and brand activations we&rsquo;ve
              built for agencies, media groups and brands.
            </p>
          </FadeIn>
          <div className="mt-16 grid grid-cols-1 gap-10 md:grid-cols-2">
            {works.slice(0, 4).map((w, i) => (
              <FadeIn key={w.slug} delay={(i % 2) * 0.1}>
                <ProjectCard work={w} />
              </FadeIn>
            ))}
          </div>
          <div className="mt-16 flex justify-center">
            <Button label="All Work" href="/projects" />
          </div>
        </section>

        {/* From the Knowledge Hub */}
        <section className="px-6 py-24 md:px-10 md:py-32">
          <div className="mx-auto grid max-w-[1200px] grid-cols-1 gap-12 md:grid-cols-2">
            <div>
              <HeadingTitle title="From the Knowledge Hub" index="04" />
              <p className="text-body mt-8 text-zinc-300">
                Guides for brands and organisers, plus a Malaysia esports wiki
                covering games, teams, players and tournaments.
              </p>
              <div className="mt-8">
                <Button label="Esports Wiki" href="/wiki" />
              </div>
            </div>
            <ul className="divide-y divide-zinc-800 border-y border-zinc-800">
              {reading.map((r) => (
                <li key={r.href}>
                  <a
                    href={r.href}
                    className="text-h5 flex items-center justify-between gap-6 py-6 text-zinc-200 hover:text-white"
                  >
                    {r.title}
                    <span aria-hidden="true" className="text-accent">
                      →
                    </span>
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </section>
      </div>

      <EnquiryCTA
        service="home"
        page="/"
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
