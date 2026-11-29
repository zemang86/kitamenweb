import { OpsFeed } from "@/components/ops/OpsFeed";
import { Eyebrow } from "@/components/Eyebrow";
import { StingerBand } from "@/components/stinger/StingerBand";

// Ops log (DIRECTION.md §3 row 2; owner OK'd real event lines, aggregates only, 2026-11-29).
// Data + sourcing rules: ops-data.ts. Every line is in the server HTML (LITE + crawlers);
// FULL mode turns the replay half into a live-feeling feed (OpsFeed).
// Light ground (owner round 2 #3); the terminal panel itself stays dark, like a monitor on a desk.
export function OpsLog() {
  return (
    <section aria-labelledby="ops-log" data-ground="light" data-stinger="00 Ops log" className="ops-log border-b border-line px-6 py-24 md:px-10 md:py-32">
      <StingerBand />
      <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-12 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]">
        <div>
          <Eyebrow n="00">Ops log</Eyebrow>
          <h2 id="ops-log" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-ink">
            The work, as data.
          </h2>
          <p className="text-body mt-4 max-w-[440px] text-ink-soft">
            Brackets seeded, players checked in, licences cleared, streams pushed to five platforms.
            Every line is replayed from our own event reports. Hover or tap one for the spec.
          </p>
        </div>
        <OpsFeed />
      </div>
    </section>
  );
}
