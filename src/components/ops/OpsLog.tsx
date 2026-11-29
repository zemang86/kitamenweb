import { OpsFeed } from "@/components/ops/OpsFeed";

// Ops log (DIRECTION.md §3 row 2; owner OK'd real event lines, aggregates only, 2026-11-29).
// Data + sourcing rules: ops-data.ts. Every line is in the server HTML (LITE + crawlers);
// FULL mode turns the replay half into a live-feeling feed (OpsFeed).
export function OpsLog() {
  return (
    <section aria-labelledby="ops-log" className="ops-log border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
      <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-12 lg:grid-cols-[minmax(0,4fr)_minmax(0,8fr)]">
        <div>
          <p className="text-h6sm text-zinc-400">
            (<span className="text-accent">00</span>) Ops log
          </p>
          <h2 id="ops-log" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-white">
            The work, as data.
          </h2>
          <p className="text-body mt-4 max-w-[440px] text-zinc-300">
            Brackets seeded, players checked in, licences cleared, streams pushed to five platforms.
            Every line is replayed from our own event reports. Hover or tap one for the spec.
          </p>
        </div>
        <OpsFeed />
      </div>
    </section>
  );
}
