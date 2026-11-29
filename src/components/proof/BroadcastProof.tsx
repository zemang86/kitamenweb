import Image from "next/image";
import { clients, type Client, type LogoAsset } from "@/lib/clients";

// Proof, styled as broadcast graphics (DIRECTION.md §3 row 5):
// - clients as a lower-third ticker with real marks (scrolls in FULL mode only; a static,
//   wrapping list otherwise, which is also what crawlers read)
// - stats as score bugs
// Who may appear in the ticker, and why, is in src/lib/clients.ts. Numbers are sourced in
// docs/revamp-2026/service-facts.md ("Global facts").

const stats = [
  { label: "Events run", value: "220+", context: "since 2015" },
  { label: "Prize pools", value: "RM1M+", context: "run or supported" },
  { label: "PTPTN editions", value: "4", context: "in a row, 2023–26" },
  {
    label: "Officials / event",
    value: "13",
    context: "Game Official Standards",
  },
];

/** Copies of the roster in the track. Even, because the loop travels -50%: half the copies
 *  scroll past per cycle. Four keeps the bar gap-free on very wide screens. */
const COPIES = 4;
/** Seconds per client for one loop, so adding a client slows the loop instead of speeding it up. */
const SECONDS_PER_CLIENT = 8;

/** Marks are sized by area, not height, so a 6:1 wordmark and a square crest carry the same
 *  weight: height = sqrt(area / ratio), capped. The ticker scales this down on small screens. */
const markHeight = (a: LogoAsset) => Math.round(Math.min(40, Math.sqrt(4200 / (a.width / a.height))));

function Mark({ client, ground }: { client: Client; ground: "light" | "dark" }) {
  const asset = ground === "dark" ? client.logoDark : client.logo;
  if (!asset) return <span className="text-label whitespace-nowrap text-ink-soft">{client.name}</span>;
  const h = markHeight(asset);
  return (
    <Image
      src={asset.src}
      alt={client.name}
      // the PAINTED size, not the file's intrinsic size: next/image builds the 1x/2x srcset from this
      // (passing 2x here made phones fetch 4x: a 640px file for a 120px mark)
      width={Math.round((h * asset.width) / asset.height)}
      height={h}
      unoptimized={asset.src.endsWith(".svg")}
      style={{ "--mark-h": `${h}px` } as React.CSSProperties}
      className="ticker-mark w-auto max-w-none object-contain"
    />
  );
}

export function ClientTicker({ ground = "light" }: { ground?: "light" | "dark" }) {
  return (
    <section
      aria-labelledby="clients-heading"
      data-ground={ground}
      className="ticker relative z-10 flex flex-col border-y border-line md:flex-row"
    >
      <h2
        id="clients-heading"
        className="text-label-sm md:text-label flex shrink-0 items-center bg-accent-strong px-6 py-2 text-white md:px-8 md:py-3"
      >
        Events delivered for
      </h2>
      <div className="relative min-w-0 flex-1 overflow-hidden">
        <div
          className="ticker-track flex items-center py-4 pl-6 md:pl-10"
          style={{ "--ticker-duration": `${clients.length * SECONDS_PER_CLIENT}s` } as React.CSSProperties}
        >
          {Array.from({ length: COPIES }, (_, copy) => (
            // Copies after the first only make the loop seamless: hidden from screen readers,
            // and from everyone in LITE (globals.css), where the first copy wraps instead.
            <ul key={copy} className="ticker-row" aria-hidden={copy > 0 || undefined} data-clone={copy > 0 ? "" : undefined}>
              {clients.map((c) => (
                <li key={c.name} className="flex shrink-0 items-center gap-[var(--ticker-gap)]">
                  <Mark client={c} ground={ground} />
                  <span aria-hidden="true" className="text-[10px] text-accent-ink">
                    ◆
                  </span>
                </li>
              ))}
            </ul>
          ))}
        </div>
      </div>
    </section>
  );
}

export function ScoreBugs() {
  return (
    <section
      aria-label="KITAMEN in numbers"
      data-ground="light"
      className="px-6 pb-4 pt-20 md:px-10 md:pt-24"
    >
      <dl className="mx-auto grid max-w-[1600px] grid-cols-2 gap-4 md:grid-cols-4">
        {stats.map((s) => (
          // dt/dd sit directly in the group div (valid <dl>); the magenta bar is an inset shadow
          <div
            key={s.label}
            className="hud-panel flex flex-col border border-line bg-panel py-4 pl-[22px] pr-4 shadow-[inset_6px_0_0_var(--color-accent)]"
          >
            <dt className="text-label text-ink-mute">{s.label}</dt>
            <dd className="display mt-2 text-[clamp(26px,3vw,44px)] leading-none text-ink">
              {s.value}
            </dd>
            <dd className="text-body-sm mt-2 text-ink-faint">
              {s.context}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
