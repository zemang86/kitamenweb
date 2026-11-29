// Proof, styled as broadcast graphics (DIRECTION.md §3 row 5):
// - clients as a lower-third ticker (scrolls in FULL mode only; static list otherwise)
// - stats as score bugs
// Names and numbers are sourced in docs/revamp-2026/service-facts.md ("Global facts").
// Client names are text only until each client OKs logo use.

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

export function ClientTicker() {
  const items = clients.map((c) => (
    <li key={c} className="flex items-center gap-8 whitespace-nowrap">
      <span>{c}</span>
      <span aria-hidden="true" className="text-accent-ink">
        ◆
      </span>
    </li>
  ));
  return (
    <section
      aria-labelledby="clients-heading"
      data-ground="light"
      className="ticker relative z-10 flex border-y border-line"
    >
      <h2
        id="clients-heading"
        className="text-label flex shrink-0 items-center bg-accent-strong px-5 py-3 text-white md:px-8"
      >
        Events delivered for
      </h2>
      <div className="relative flex-1 overflow-hidden">
        <div className="ticker-track text-h6 flex w-max items-center gap-8 py-3 pl-8 text-ink-soft">
          <ul className="flex items-center gap-8">{items}</ul>
          <ul aria-hidden="true" className="ticker-dup flex items-center gap-8">
            {items}
          </ul>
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
          <div
            key={s.label}
            className="hud-panel flex border border-line bg-panel"
          >
            <span aria-hidden="true" className="w-1.5 shrink-0 bg-accent" />
            <div className="flex flex-1 flex-col px-4 py-4">
              <dt className="text-label order-1 text-ink-mute">{s.label}</dt>
              <dd className="display order-2 mt-2 text-[clamp(26px,3vw,44px)] leading-none text-ink">
                {s.value}
              </dd>
              <dd className="text-body-sm order-3 mt-2 text-ink-faint">
                {s.context}
              </dd>
            </div>
          </div>
        ))}
      </dl>
    </section>
  );
}
