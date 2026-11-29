import Image from "next/image";
import Link from "next/link";
import { homeMatches, type MatchCard as Match } from "@/lib/match-cards";

// Selected work as broadcast "match cards" (owner feedback 2026-11-29 #4). One featured match and
// three compact ones, each: event · client · year · format · result, over a hero photo from the
// project's own gallery. Photos sit graded black-and-white with a magenta wash from one corner and come back to full colour
// on hover/focus (DIRECTION.md §2 photo treatment). Pure server HTML; the motion is CSS only.

function Photo({ m, sizes }: { m: Match; sizes: string }) {
  return (
    <>
      <Image
        src={m.photo}
        alt={m.alt}
        fill
        sizes={sizes}
        className="object-cover brightness-[.85] contrast-[1.12] grayscale transition-[filter,transform] duration-700 ease-out group-hover:scale-[1.03] group-hover:brightness-100 group-hover:grayscale-0 group-focus-visible:brightness-100 group-focus-visible:grayscale-0"
      />
      <div
        aria-hidden="true"
        className="absolute inset-0 bg-[linear-gradient(20deg,rgba(255,0,127,0.85),rgba(255,0,127,0.25)_45%,transparent_75%)] mix-blend-multiply transition-opacity duration-700 group-hover:opacity-0 group-focus-visible:opacity-0"
      />
      <div aria-hidden="true" className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-black/40" />
    </>
  );
}

function Chips({ n }: { n: number }) {
  return (
    <div className="text-h6sm absolute inset-x-0 top-0 flex items-center justify-between p-4 text-[11px] text-white">
      <span className="bg-black/60 px-2 py-1 backdrop-blur-sm">Match {String(n).padStart(2, "0")}</span>
      <span className="flex items-center gap-1.5 bg-black/60 px-2 py-1 backdrop-blur-sm">
        <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
        Delivered
      </span>
    </div>
  );
}

function Meta({ m }: { m: Match }) {
  return (
    <p className="text-h6sm text-[12px] text-zinc-500">
      {m.client} · {m.years} · <span className="text-accent">{m.service}</span>
    </p>
  );
}

const Arrow = () => (
  <span aria-hidden="true" className="text-accent transition-transform duration-300 group-hover:translate-x-1">
    →
  </span>
);

function Featured({ m }: { m: Match }) {
  return (
    <Link href={`/projects/${m.slug}`} className="group flex h-full flex-col border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none">
      <div className="relative aspect-[16/10] overflow-hidden lg:aspect-auto lg:min-h-[340px] lg:flex-1">
        <Photo m={m} sizes="(max-width: 1024px) 100vw, 58vw" />
        <Chips n={1} />
      </div>
      <div className="p-6 md:p-8">
        <Meta m={m} />
        <h3 className="display mt-3 text-[clamp(22px,2.3vw,36px)] leading-[1.04] text-white">{m.event}</h3>
        <dl className="mt-6 grid gap-5 border-t border-zinc-800 pt-5 md:grid-cols-2">
          <div>
            <dt className="text-h6sm text-[11px] text-zinc-500">Format</dt>
            <dd className="text-body-sm mt-1.5 text-zinc-300">{m.format}</dd>
          </div>
          <div>
            <dt className="text-h6sm text-[11px] text-zinc-500">Result</dt>
            <dd className="text-body-sm mt-1.5 text-white">{m.result}</dd>
          </div>
        </dl>
        <p className="text-h6sm mt-6 flex items-center gap-2 text-[12px] text-white">
          View the case <Arrow />
        </p>
      </div>
    </Link>
  );
}

function Compact({ m, n }: { m: Match; n: number }) {
  return (
    <Link
      href={`/projects/${m.slug}`}
      className="group grid h-full grid-cols-1 border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none sm:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]"
    >
      <div className="relative aspect-[16/9] overflow-hidden sm:aspect-auto sm:min-h-[200px]">
        <Photo m={m} sizes="(max-width: 640px) 100vw, (max-width: 1024px) 40vw, 17vw" />
        <Chips n={n} />
      </div>
      <div className="flex flex-col p-5">
        <Meta m={m} />
        <h3 className="display mt-2 text-[clamp(16px,1.3vw,20px)] leading-[1.08] text-white">{m.event}</h3>
        <dl className="mt-4 grid grid-cols-[4.25rem_minmax(0,1fr)] gap-x-3 gap-y-2 border-t border-zinc-800 pt-3.5">
          <dt className="text-h6sm pt-0.5 text-[11px] text-zinc-500">Format</dt>
          <dd className="text-body-sm text-zinc-300">{m.format}</dd>
          <dt className="text-h6sm pt-0.5 text-[11px] text-zinc-500">Result</dt>
          <dd className="text-body-sm text-white">{m.result}</dd>
        </dl>
      </div>
    </Link>
  );
}

export function SelectedWork() {
  const [lead, ...rest] = homeMatches;
  return (
    <section aria-labelledby="selected-work" className="border-b border-zinc-800 px-6 py-24 md:px-10 md:py-32">
      <div className="mx-auto max-w-[1600px]">
        <div className="flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <div>
            <p className="text-h6sm text-zinc-400">
              (<span className="text-accent">03</span>) Selected work
            </p>
            <h2 id="selected-work" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-white">
              Results on record.
            </h2>
            <p className="text-body mt-4 max-w-[560px] text-zinc-300">
              Tournaments, campus circuits and brand activations, by format and result. Every figure
              comes from our event reports and project records.
            </p>
          </div>
          <Link
            href="/projects"
            className="text-h6sm group inline-flex min-h-12 items-center gap-2 self-start rounded-full border border-zinc-700 px-6 py-3 text-white transition-colors hover:border-accent md:self-auto"
          >
            All work <Arrow />
          </Link>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-5 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <Featured m={lead} />
          </div>
          <div className="grid gap-5 lg:col-span-5 lg:grid-rows-3">
            {rest.map((m, i) => (
              <Compact key={m.slug} m={m} n={i + 2} />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
