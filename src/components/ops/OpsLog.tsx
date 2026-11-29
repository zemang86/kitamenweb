import { OpsLogMotion } from "@/components/ops/OpsLogMotion";

// Ops log (DIRECTION.md §3 row 2; owner OK'd real event lines, aggregates only, 2026-11-29).
// Every line is a verified fact from docs/revamp-2026/service-facts.md (post-event reports,
// KITAMEN's Game Official Standards, the Master Event DB). Server-rendered = readable by
// crawlers and in LITE mode; FULL mode replays the lines in like a live feed.
type Line = { when: string; event: string; action: string; value: string; status: string; count?: number };

const lines: Line[] = [
  { when: "2026-09", event: "PTPTN Esports Challenge 2026", action: "teams seeded", value: "64", count: 64, status: "done" },
  { when: "2026-09", event: "PTPTN Esports Challenge 2026", action: "players registered", value: "360", count: 360, status: "done" },
  { when: "2026-09", event: "PTPTN Esports Challenge 2026", action: "e-certificates issued", value: "352 / 360", status: "done" },
  { when: "2026-09", event: "PTPTN Esports Challenge 2026", action: "prize pool", value: "RM16,250 + 30,000 Diamonds", status: "set" },
  { when: "2023-10", event: "UOC Cup · University of Cyberjaya", action: "teams checked in", value: "68 teams · 340 players", status: "done" },
  { when: "2023", event: "PTPTN Esports Challenge 2023", action: "publisher licence", value: "KRAFTON · TikTok", status: "approved" },
  { when: "2022", event: "Game Official Standards", action: "officials per event", value: "13 roles · 5 groups", status: "standard" },
  { when: "2021-12", event: "Varsity Esports Uni-League", action: "titles run", value: "5 titles · 559 players", status: "done" },
  { when: "2021-11", event: "Level Up KL Free Fire", action: "bracket", value: "144 teams → 24 → grand final", status: "done" },
  { when: "2021-11", event: "Level Up KL Free Fire", action: "broadcast", value: "FB · IG · TikTok · YT · Twitch", status: "streamed" },
  { when: "2015 →", event: "KITAMEN", action: "events logged", value: "220+", status: "running" },
];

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
            Every line below comes from our own event reports.
          </p>
        </div>

        <div className="hud-panel border border-zinc-800 bg-black/60">
          <div className="text-h6sm flex items-center justify-between border-b border-zinc-800 px-5 py-3 text-zinc-400">
            <span className="flex items-center gap-2">
              <span aria-hidden="true" className="live-dot h-2 w-2 rounded-full bg-accent" />
              kitamen/ops
            </span>
            <span className="hidden sm:inline">source: event reports</span>
          </div>
          <ol className="ops-lines divide-y divide-zinc-900 font-mono text-[13px] leading-relaxed">
            {lines.map((l, i) => (
              <li
                key={i}
                className="ops-line grid grid-cols-[4.5rem_minmax(0,1fr)_auto] items-baseline gap-x-4 px-5 py-2.5 md:grid-cols-[4.5rem_minmax(0,1.2fr)_minmax(0,1fr)_auto]"
              >
                <span className="text-zinc-500">{l.when}</span>
                <span className="min-w-0">
                  <span className="block text-zinc-300">{l.event}</span>
                  <span className="block text-zinc-500">{l.action}</span>
                </span>
                <span className="col-start-2 text-white md:col-start-auto" data-count={l.count}>
                  {l.value}
                </span>
                <span className="col-start-3 row-start-1 justify-self-end text-[11px] uppercase tracking-wider text-accent md:col-start-auto md:row-start-auto">
                  [{l.status}]
                </span>
              </li>
            ))}
          </ol>
          <div className="text-h6sm flex items-center gap-2 border-t border-zinc-800 px-5 py-3 text-zinc-500">
            <span aria-hidden="true" className="ops-caret inline-block h-3.5 w-2 bg-accent" />
            awaiting your brief
          </div>
        </div>
      </div>
      <OpsLogMotion />
    </section>
  );
}
