"use client";

import { useState } from "react";
import { WorkCard } from "@/components/proof/MatchCards";
import type { MatchCard } from "@/lib/match-cards";

// The /projects index: every work as a match card, with a filter by service line. All the cards
// are always in the HTML (crawlers and lite get the full list); a filter only hides the others.

const SERVICES = ["PlaySuite", "PlayLab", "PlayPod"] as const;
type Filter = "All" | (typeof SERVICES)[number];
/** A work can belong to two lines ("PlayPod + PlaySuite"). */
const lines = (m: MatchCard) => m.service.split(" + ");

export function WorksGrid({ works }: { works: MatchCard[] }) {
  const [filter, setFilter] = useState<Filter>("All");
  const shown = works.filter((m) => filter === "All" || lines(m).includes(filter));
  const options: { id: Filter; count: number }[] = [
    { id: "All", count: works.length },
    ...SERVICES.map((id) => ({ id, count: works.filter((m) => lines(m).includes(id)).length })),
  ];

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-2">
        <div role="group" aria-label="Filter by service" className="-ml-1 flex flex-wrap">
          {options.map((o) => (
            <button key={o.id} type="button" aria-pressed={filter === o.id} onClick={() => setFilter(o.id)} className="group grid h-11 place-items-center px-1">
              <span className="chip transition-colors group-hover:border-ink group-hover:text-ink group-aria-pressed:border-ink group-aria-pressed:bg-ink group-aria-pressed:text-ground">
                {o.id} <span className="opacity-60">{o.count}</span>
              </span>
            </button>
          ))}
        </div>
        <p aria-live="polite" className="text-label-xs text-ink-mute">
          Showing {shown.length} of {works.length}
        </p>
      </div>
      <ul className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 md:mt-8 md:gap-5 lg:grid-cols-3">
        {works.map((m, i) => (
          <li key={m.slug} hidden={!shown.includes(m)}>
            <WorkCard m={m} n={i + 1} first={i === 0} />
          </li>
        ))}
      </ul>
    </>
  );
}
