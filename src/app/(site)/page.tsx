import Link from "next/link";
import type { Metadata } from "next";
import { ControlRoomHero } from "@/components/hero/ControlRoomHero";
import { HeadingTitle } from "@/components/HeadingTitle";
import { Button } from "@/components/Button";
import { ProjectCard } from "@/components/ProjectCard";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { FadeIn } from "@/components/home2/FadeIn";
import { works } from "@/lib/works";
import { services, servicesHub } from "@/lib/services";

// Root layout no longer sets a canonical (it leaked "/" onto every page that
// forgot its own); the homepage declares it here. OG/Twitter come from the root.
export const metadata: Metadata = { alternates: { canonical: "/" } };

// Delivered clients with a document behind them (docs/revamp-2026/service-facts.md,
// "Global facts"). Text only until each client OKs logo use.
const clients = [
  "PTPTN",
  "Media Prima",
  "unifi",
  "Toyota Gazoo Racing",
  "MDEC",
  "Ministry of Higher Education",
  "University of Cyberjaya",
  "TGV Cinemas",
  "Rhinoshield",
  "Datum Jelatek",
  "ADFIM",
  "Red Bull",
];

// Every number here is sourced (service-facts.md "Global facts").
const stats = [
  {
    value: "220+",
    label: "Esports events run",
    context: "Logged event by event since 2015",
  },
  {
    value: "RM1M+",
    label: "In prize pools",
    context: "Across events we've run or supported",
  },
  { value: "4", label: "PTPTN editions in a row", context: "2023 – 2026" },
  {
    value: "13",
    label: "Official roles per event",
    context: "Our Game Official Standards",
  },
];

const steps = [
  {
    title: "Brief",
    body: "Tell us the goal, audience, date and budget range — WhatsApp is fastest.",
  },
  {
    title: "Plan & quote",
    body: "We propose the format, scope and run-of-show, and quote it upfront.",
  },
  {
    title: "Build & run",
    body: "Our crew sets up, referees, casts and streams — on site or online.",
  },
  {
    title: "Report",
    body: "You get participation, reach and video results against the goal we agreed.",
  },
];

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

      {/* Clients */}
      <section
        aria-labelledby="clients-heading"
        className="border-y border-zinc-800 px-6 py-10 md:px-10"
      >
        <div className="mx-auto flex max-w-[1600px] flex-col gap-6 md:flex-row md:items-center md:gap-12">
          <h2 id="clients-heading" className="text-h6sm shrink-0 text-zinc-400">
            Events delivered for
          </h2>
          <ul className="flex flex-wrap gap-x-8 gap-y-3">
            {clients.map((c) => (
              <li key={c} className="text-h6 text-zinc-300">
                {c}
              </li>
            ))}
          </ul>
        </div>
      </section>

      <div className="mx-auto w-full max-w-[1600px]">
        {/* Stats */}
        <section className="border-b border-zinc-800 px-6 py-16 md:px-10">
          <dl className="grid grid-cols-2 gap-x-6 gap-y-10 md:grid-cols-4">
            {stats.map((s) => (
              <div key={s.label} className="flex flex-col">
                <dt className="text-h6sm order-2 mt-2 text-zinc-300">
                  {s.label}
                </dt>
                <dd className="text-h2 order-1 text-white">{s.value}</dd>
                <dd className="text-body-sm order-3 mt-1 text-zinc-400">
                  {s.context}
                </dd>
              </div>
            ))}
          </dl>
        </section>

        {/* Services */}
        <section className="border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
          <FadeIn className="mx-auto max-w-[800px] text-center">
            <HeadingTitle title="What We Do" index="01" />
            <p className="text-body mt-8 text-zinc-300">
              Four ways to work with us. Pick one, or combine them — most
              projects mix a tournament, a brand activation and a livestream.
            </p>
          </FadeIn>
          <ul className="mx-auto mt-16 grid max-w-[1200px] grid-cols-1 gap-6 md:grid-cols-2">
            {services.map((s) => (
              <li key={s.slug}>
                <Link
                  href={`/services/${s.slug}`}
                  className="flex h-full flex-col rounded-2xl border border-zinc-800 bg-zinc-950 p-8 transition-colors hover:border-accent"
                >
                  {s.brand ? (
                    <p className="text-h6sm text-accent">{s.brand}</p>
                  ) : null}
                  <h3 className="text-h4 mt-3 text-white">{s.name}</h3>
                  <p className="text-body mt-4 flex-1 text-zinc-300">
                    {s.cardSummary}
                  </p>
                  <span className="text-h6sm mt-6 text-zinc-200">
                    See how it works →
                  </span>
                </Link>
              </li>
            ))}
          </ul>
          <p className="text-body-sm mt-10 text-center text-zinc-400">
            Just need a PS5, racing sim or VR for a party or small event?{" "}
            <a
              href={servicesHub.rentalsHref}
              className="text-zinc-200 underline decoration-zinc-600 underline-offset-4 hover:text-white"
            >
              See rentals
            </a>
            .
          </p>
        </section>

        {/* Selected work */}
        <section className="border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
          <FadeIn className="mx-auto max-w-[800px] text-center">
            <HeadingTitle title="Selected Work" index="02" />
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

        {/* How we work */}
        <section className="border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
          <FadeIn className="mx-auto max-w-[800px] text-center">
            <HeadingTitle title="How We Work" index="03" />
          </FadeIn>
          <ol className="mx-auto mt-16 grid max-w-[1200px] grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {steps.map((step, i) => (
              <li
                key={step.title}
                className="rounded-2xl border border-zinc-800 p-6"
              >
                <p className="text-h6sm text-accent">
                  {String(i + 1).padStart(2, "0")}
                </p>
                <h3 className="text-h5 mt-3 text-white">{step.title}</h3>
                <p className="text-body mt-3 text-zinc-300">{step.body}</p>
              </li>
            ))}
          </ol>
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
