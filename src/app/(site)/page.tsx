import type { Metadata } from "next";
import { ControlRoomHero } from "@/components/hero/ControlRoomHero";
import { ControllerSection } from "@/components/controller/ControllerSection";
import { OpsLog } from "@/components/ops/OpsLog";
import { EventAnatomy } from "@/components/anatomy/EventAnatomy";
import { ClientTicker, ScoreBugs } from "@/components/proof/BroadcastProof";
import { SelectedWork } from "@/components/proof/MatchCards";
import { Eyebrow } from "@/components/Eyebrow";
import { StingerBand } from "@/components/stinger/StingerBand";
import { Stingers } from "@/components/stinger/Stingers";
import { Button } from "@/components/Button";
import { EnquiryCTA } from "@/components/EnquiryCTA";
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
      {/* One light band, one stinger: the numbers, then the work behind them.
          data-next-at: its NEXT bar waits until this band is nearly on screen. The anatomy before it
          is about one screen tall with its legend at the bottom, so at the default the bar sat on
          top of the legend for as long as the diagram was in view (on phones: over the tiles). */}
      <div data-ground="light" data-stinger="03 Selected work" data-next-at="0.9">
        <StingerBand />
        <ScoreBugs />
        <SelectedWork />
      </div>

      {/* From the Knowledge Hub */}
      <section aria-labelledby="knowledge-hub" data-stinger="04 Knowledge Hub" data-enter="parallax" className="px-6 py-16 md:px-10 md:py-32">
        <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-12 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]">
          <div data-depth="1">
            <Eyebrow n="04">Knowledge Hub</Eyebrow>
            <h2 id="knowledge-hub" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-white">
              Guides &amp; the wiki.
            </h2>
            <p className="text-body mt-4 max-w-[440px] text-zinc-300">
              Guides for brands and organisers, plus a Malaysia esports wiki
              covering games, teams, players and tournaments.
            </p>
            <div className="mt-8">
              <Button label="Esports Wiki" href="/wiki" />
            </div>
          </div>
          <div data-depth="2">
            <ul className="divide-y divide-zinc-800 border-y border-zinc-800">
              {reading.map((r) => (
                <li key={r.href}>
                  <a
                    href={r.href}
                    className="text-h5 flex items-center justify-between gap-6 py-4 text-zinc-200 hover:text-white md:py-6"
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
        </div>
      </section>
      <Stingers />

      <EnquiryCTA
        service="home"
        page="/"
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
