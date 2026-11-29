import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { PageHeader } from "@/components/PageHeader";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { Photo } from "@/components/proof/MatchCards";
import { team } from "@/lib/site";

const aboutDescription =
  "Since 2015, KITAMEN has produced 220+ esports events and distributed over RM1 million in prize pools. Gamers first, founders second.";

export const metadata: Metadata = pageMeta({
  title: "About",
  description: aboutDescription,
  path: "/about",
});

const stats = [
  { value: "220+", label: "Esports events produced" },
  { value: "RM1M+", label: "Distributed in prize pools" },
  { value: "2015", label: "Building esports culture since" },
];

const teamImage =
  "/images/site/abikjm9cwn.jpg";

// KITAMEN Game Official Standards (GOS, 2022 R0): 13 roles in 5 groups.
// Source: docs/revamp-2026/service-facts.md §1 "How it works", step 3.
const roster: { group: string; roles: string[] }[] = [
  { group: "Management", roles: ["Head of Game Officials"] },
  { group: "Game Control", roles: ["Chief Coordinator", "Clerk of Game", "Game Observer"] },
  { group: "Game Tournament", roles: ["Game Marshal (the referee)", "Asst. Game Marshal"] },
  { group: "Non-Tournament", roles: ["Secretary of Events (Event Floor Manager)", "General Crew"] },
  {
    group: "Broadcasting Support",
    roles: ["Broadcast Director/Producer", "Creative Assistant", "Broadcast Observer", "Livestream Monitoring Personnel", "Editor (Social Network)"],
  },
];

// Milestones, each one a fact already on the site or in service-facts.md:
// 2015 = founding year (Global facts); 2017 = TERAJU SUPERB (KITAMEN deck, research-drive-B; owner
// confirmed true 2026-11-30); 2018/2019/2025 = delivered works (match-cards.ts);
// 2021 = Uni-League + MDEC Level Up KL (§1 "Who it's for", Global facts); 2022 = GOS 2022 R0;
// 2023/2026 = PTPTN editions (§1 proof points; 2026 aggregates are published on the PTPTN card).
const timeline: { year: string; lines: { text: string; href?: string }[] }[] = [
  { year: "2015", lines: [{ text: "KITAMEN is founded." }] },
  { year: "2017", lines: [{ text: "KITAMEN wins a SUPERB grant from TERAJU." }] },
  {
    year: "2018",
    lines: [
      { text: "Malaysia Cyber Games: the FIFA tournament segment at PWTC, Kuala Lumpur, with Mineski.", href: "/projects/mcg" },
      { text: "Gegaria Fest: the MyGameOn eSports Zone on Media Prima's multi-city festival tour.", href: "/projects/gegaria" },
    ],
  },
  {
    year: "2019",
    lines: [
      { text: "Kejohanan E-Sukan Kampus with Media Prima and Celcom XPAX: 921 teams across 266 campuses in Season 2.", href: "/projects/kek" },
      { text: "UTOPIA by unifi, the first edition, at Level Up KL.", href: "/projects/utopia" },
    ],
  },
  {
    year: "2021",
    lines: [
      { text: "Strategic partner on the Varsity Esports Uni-League, organised by the Ministry of Higher Education with MASISWA and MASKOM." },
      { text: "Level Up KL events for MDEC, 2020 and 2021." },
    ],
  },
  { year: "2022", lines: [{ text: "Our Game Official Standards are written down: 13 roles in 5 groups." }] },
  { year: "2023", lines: [{ text: "The PTPTN Esports Challenge begins, on PUBG Mobile.", href: "/projects/ptptn" }] },
  {
    year: "2025",
    lines: [
      { text: "A sim-racing fan booth for Toyota Gazoo Racing at Super GT Sepang.", href: "/projects/tgr" },
      { text: "An activation with TGV Cinemas." },
    ],
  },
  {
    year: "2026",
    lines: [
      {
        text: "The fourth PTPTN Esports Challenge in a row: 64 teams and 360 players, qualifiers broadcast from KITAMEN DOJO in Shah Alam and the finals at Central i-City.",
        href: "/projects/ptptn",
      },
    ],
  },
];

const h2 = "display text-[clamp(22px,2.2vw,32px)] leading-[1.04]";

export default function AboutPage() {
  const crew = team.filter((member) => ["Riaz"].includes(member.name));
  const roles = roster.reduce((n, g) => n + g.roles.length, 0);

  return (
    <>
      <PageHeader
        path="About"
        title="Who We Are"
        meta="Since 2015"
        lede={
          <>
            Since 2015, we&rsquo;ve produced 220+ esports events and distributed over RM1 million in prize pools,
            partnering with Media Prima, TM, MDEC, and KBS along the way&mdash;and earning TERAJU&rsquo;s SUPERB grant.
          </>
        }
      >
        <p className="text-body mt-4 max-w-[640px] text-zinc-400">
          We&rsquo;re gamers first, founders second. We build what we&rsquo;d play&mdash;not just what sells. After years
          fixing half-baked events run by middlemen, clients now return&mdash;not for price, but for outcomes. KITAMEN
          isn&rsquo;t your average esports vendor. We set standards, shape culture, and execute with precision.
        </p>
      </PageHeader>

      {/* The crew at work, graded like every photo on the site */}
      <div className="px-6 md:px-10">
        <div className="photo-develop shape-lg group relative mx-auto aspect-[4/3] max-w-[1600px] overflow-clip bg-zinc-900 sm:aspect-[16/9] lg:aspect-[21/9]">
          {/* a 3:2 group shot in a wide frame: keep the faces, crop the floor */}
          <Photo src={teamImage} alt="The KITAMEN team" sizes="(max-width: 1600px) 100vw, 1600px" first scrim={false} focus="50% 20%" />
        </div>
      </div>

      {/* Light band: the three numbers as score tiles */}
      <section aria-label="KITAMEN in numbers" data-ground="light" className="mt-12 px-6 py-12 md:mt-16 md:px-10 md:py-16">
        <dl className="mx-auto grid max-w-[1600px] grid-cols-1 gap-4 sm:grid-cols-3">
          {stats.map((s) => (
            <div key={s.label} className="hud-panel flex flex-col border border-line bg-panel py-4 pl-[22px] pr-4 shadow-[inset_6px_0_0_var(--color-accent)]">
              <dt className="text-label text-ink-mute">{s.label}</dt>
              <dd className="display mt-2 text-[clamp(26px,3vw,44px)] leading-none text-ink">{s.value}</dd>
            </div>
          ))}
        </dl>
      </section>

      {/* The crew roster: the roles every event is staffed to */}
      <section aria-labelledby="standards" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-8 lg:grid-cols-12 lg:gap-16">
          <div className="lg:col-span-4">
            <h2 id="standards" className={`${h2} text-white`}>
              Game Official Standards
            </h2>
            <p className="text-body mt-4 max-w-[440px] text-zinc-400">
              Every event is staffed to KITAMEN&rsquo;s Game Official Standards: 13 defined roles in 5 groups, from Head of
              Game Officials and Game Marshal (the referee) to Broadcast Producer, each with minimum experience requirements.
            </p>
          </div>
          <div className="hud-panel border border-zinc-800 bg-zinc-950 lg:col-span-8">
            <p className="text-label-xs flex items-center justify-between gap-4 border-b border-zinc-800 px-5 py-3 text-zinc-400">
              <span className="flex items-center gap-2">
                <span aria-hidden="true" className="size-1.5 bg-accent" />
                Crew roster
              </span>
              <span>
                {roles} roles · {roster.length} groups
              </span>
            </p>
            <dl className="divide-y divide-zinc-900">
              {roster.map((g, i) => (
                <div key={g.group} className="grid gap-x-6 gap-y-2 px-5 py-4 md:grid-cols-[13rem_minmax(0,1fr)] md:py-5">
                  <dt className="text-label-sm flex items-baseline gap-3 text-zinc-500">
                    <span className="text-data text-accent">{String(i + 1).padStart(2, "0")}</span>
                    {g.group}
                  </dt>
                  <dd>
                    <ul className="flex flex-wrap gap-2">
                      {g.roles.map((r) => (
                        <li key={r} className="text-body-sm shape-sm border border-zinc-800 px-3 py-1.5 text-zinc-200">
                          {r}
                        </li>
                      ))}
                    </ul>
                  </dd>
                </div>
              ))}
            </dl>
          </div>
        </div>
      </section>

      {/* Light band: the record, year by year */}
      <section aria-labelledby="timeline" data-ground="light" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-8 lg:grid-cols-12 lg:gap-16">
          <h2 id="timeline" className={`${h2} text-ink lg:col-span-4`}>
            Since 2015
          </h2>
          <ol className="border-t border-line lg:col-span-8">
            {timeline.map((t) => (
              <li key={t.year} className="grid grid-cols-[4.5rem_minmax(0,1fr)] gap-x-4 border-b border-line py-4 md:grid-cols-[7rem_minmax(0,1fr)] md:py-5">
                <span className="display text-[clamp(20px,2vw,30px)] leading-none text-accent-ink">{t.year}</span>
                <ul className="space-y-2">
                  {t.lines.map((l) => (
                    <li key={l.text} className="text-body text-ink-soft">
                      {l.href ? (
                        <Link href={l.href} className="group hover:text-ink">
                          {l.text}{" "}
                          <span aria-hidden="true" className="text-accent-ink transition-transform duration-300 group-hover:translate-x-1">
                            →
                          </span>
                        </Link>
                      ) : (
                        l.text
                      )}
                    </li>
                  ))}
                </ul>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* Meet the Team */}
      <section aria-labelledby="team" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-8 lg:grid-cols-12 lg:gap-16">
          <div className="lg:col-span-4">
            <h2 id="team" className={`${h2} text-white`}>
              Meet the Team
            </h2>
            <p className="text-body mt-4 max-w-[440px] text-zinc-400">
              Command &amp; dominate. A tight crew of operators, broadcasters, and builders behind every KITAMEN production.
            </p>
          </div>
          <ul className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:col-span-8">
            {crew.map((member) => (
              <li key={member.name} className="hud-panel border border-zinc-800 bg-zinc-950 p-5 shadow-[inset_6px_0_0_var(--color-accent)] md:p-6">
                <p className="display text-[clamp(20px,1.8vw,26px)] leading-none text-white">{member.name}</p>
                <p className="text-label mt-3 text-zinc-500">{member.role}</p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <EnquiryCTA
        service="about"
        page="/about"
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
