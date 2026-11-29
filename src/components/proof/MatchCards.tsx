import Image from "next/image";
import Link from "next/link";
import { homeMatches, type MatchCard as Match } from "@/lib/match-cards";
import { Eyebrow } from "@/components/Eyebrow";

// Selected work as broadcast "match cards" (owner feedback 2026-11-29 #4). One featured match and
// three compact ones, each: event · client · year · format · result, over a hero photo from the
// project's own gallery. Photos sit graded black-and-white with a magenta wash from one corner and come back to full colour
// on hover/focus (DIRECTION.md §2 photo treatment). Pure server HTML; the motion is CSS only.
// The section sits on the light ground (owner round 2 #3); the cards stay dark, so each card
// sets data-ground="dark" and the tokens inside resolve to their dark values.

/** The graded photo: black and white with a magenta wash from one corner, colour on hover/focus of
 *  the nearest `.group`. Put `.photo-develop` on an ancestor and, on touch screens, it develops into
 *  colour as it scrolls into view instead (globals.css).
 *  `first`: this photo is the page's largest paint, so it loads eagerly at high priority (Next 16
 *  also preloads an eager image from the <head>). Every other photo is lazy: an eager one would be
 *  preloaded too and compete with the first on a phone, where only one card is on screen.
 *  `scrim`: the dark top and bottom fade that keeps chips and text legible over the photo.
 *  `focus`: CSS object-position, for a photo cropped hard (a wide banner of a 3:2 group shot). */
export function Photo({ src, alt, sizes, first, scrim = true, focus }: { src: string; alt: string; sizes: string; first?: boolean; scrim?: boolean; focus?: string }) {
  return (
    <>
      <Image
        src={src}
        alt={alt}
        fill
        sizes={sizes}
        loading={first ? "eager" : "lazy"}
        fetchPriority={first ? "high" : undefined}
        style={focus ? { objectPosition: focus } : undefined}
        className="photo-img object-cover brightness-[.85] contrast-[1.12] grayscale transition-[filter,transform] duration-700 ease-out group-hover:scale-[1.03] group-hover:brightness-100 group-hover:grayscale-0 group-focus-visible:brightness-100 group-focus-visible:grayscale-0"
      />
      <div
        aria-hidden="true"
        className="photo-wash absolute inset-0 bg-[linear-gradient(20deg,rgba(255,0,127,0.85),rgba(255,0,127,0.25)_45%,transparent_75%)] mix-blend-multiply transition-opacity duration-700 group-hover:opacity-0 group-focus-visible:opacity-0"
      />
      {scrim && <div aria-hidden="true" className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-black/40" />}
    </>
  );
}

export function Chips({ n }: { n: number }) {
  return (
    <div className="absolute inset-x-0 top-0 flex items-center justify-between p-4">
      <span className="chip chip-plate">Match {String(n).padStart(2, "0")}</span>
      <span className="chip chip-plate">
        <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-volt" />
        Delivered
      </span>
    </div>
  );
}

function Meta({ m }: { m: Match }) {
  return (
    <p className="text-label-sm text-zinc-500">
      {m.client} · {m.years} · <span className="text-accent-ink">{m.service}</span>
    </p>
  );
}

const Arrow = ({ className = "text-accent-ink" }: { className?: string }) => (
  <span aria-hidden="true" className={`${className} transition-transform duration-300 group-hover:translate-x-1`}>
    →
  </span>
);

function Featured({ m }: { m: Match }) {
  return (
    <Link href={`/projects/${m.slug}`} data-ground="dark" className="shape-lg group flex h-full flex-col overflow-hidden border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none">
      <div className="relative aspect-[16/10] overflow-hidden lg:aspect-auto lg:min-h-[340px] lg:flex-1">
        <Photo src={m.photo} alt={m.alt} sizes="(max-width: 1024px) 100vw, 58vw" />
        <Chips n={1} />
      </div>
      <div className="p-6 md:p-8">
        <Meta m={m} />
        <h3 className="display mt-3 text-[clamp(22px,2.3vw,36px)] leading-[1.04] text-white">{m.event}</h3>
        <dl className="mt-6 grid gap-5 border-t border-zinc-800 pt-5 md:grid-cols-2">
          <div>
            <dt className="text-label-xs text-zinc-500">Format</dt>
            <dd className="text-body-sm mt-1.5 text-zinc-300">{m.format}</dd>
          </div>
          <div>
            <dt className="text-label-xs text-zinc-500">Result</dt>
            <dd className="text-body-sm mt-1.5 text-white">{m.result}</dd>
          </div>
        </dl>
        <p className="text-label-sm mt-6 flex items-center gap-2 text-white">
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
      data-ground="dark"
      // Phones: a thumbnail row (photo left, the result beside it) instead of a full photo card each,
      // which made this section nearly three screens tall. The format line shows from sm up.
      className="shape-lg group grid h-full grid-cols-[104px_minmax(0,1fr)] overflow-hidden border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none sm:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]"
    >
      <div className="relative overflow-hidden sm:min-h-[200px]">
        <Photo src={m.photo} alt={m.alt} sizes="(max-width: 640px) 104px, (max-width: 1024px) 40vw, 17vw" />
        <div className="max-sm:hidden">
          <Chips n={n} />
        </div>
      </div>
      <div className="flex flex-col p-4 sm:p-5">
        <Meta m={m} />
        <h3 className="display mt-2 text-[clamp(16px,1.3vw,20px)] leading-[1.08] text-white">{m.event}</h3>
        <dl className="mt-3 grid grid-cols-1 gap-x-3 gap-y-2 border-t border-zinc-800 pt-3 sm:mt-4 sm:grid-cols-[4.25rem_minmax(0,1fr)] sm:pt-3.5">
          <dt className="text-label-xs pt-0.5 text-zinc-500 max-sm:hidden">Format</dt>
          <dd className="text-body-sm text-zinc-300 max-sm:hidden">{m.format}</dd>
          <dt className="text-label-xs pt-0.5 text-zinc-500 max-sm:sr-only">Result</dt>
          <dd className="text-body-sm text-white">{m.result}</dd>
        </dl>
      </div>
    </Link>
  );
}

/** One work on the /projects index. Phones: a thumbnail row (photo left, result beside it).
 *  From sm up: photo on top, then format and result. One element for both, so each work is one link. */
export function WorkCard({ m, n, first }: { m: Match; n: number; first?: boolean }) {
  return (
    <Link
      href={`/projects/${m.slug}`}
      data-ground="dark"
      className="shape-lg group grid h-full grid-cols-[104px_minmax(0,1fr)] overflow-hidden border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none sm:flex sm:flex-col"
    >
      <div className="relative overflow-hidden sm:aspect-[16/10]">
        <Photo src={m.photo} alt={m.alt} sizes="(max-width: 640px) 104px, (max-width: 1024px) 50vw, 33vw" first={first} />
        <div className="max-sm:hidden">
          <Chips n={n} />
        </div>
      </div>
      <div className="flex flex-1 flex-col p-4 sm:p-6">
        <Meta m={m} />
        <h2 className="display mt-2 text-[clamp(16px,1.5vw,23px)] leading-[1.06] text-white">{m.event}</h2>
        <dl className="mt-3 grid gap-y-3 border-t border-zinc-800 pt-3 sm:mt-5 sm:pt-4">
          <div className="max-sm:hidden">
            <dt className="text-label-xs text-zinc-500">Format</dt>
            <dd className="text-body-sm mt-1 text-zinc-300">{m.format}</dd>
          </div>
          <div>
            <dt className="text-label-xs text-zinc-500 max-sm:sr-only">Result</dt>
            <dd className="text-body-sm text-white sm:mt-1">{m.result}</dd>
          </div>
        </dl>
        <p className="text-label-sm mt-auto flex items-center gap-2 pt-6 text-white max-sm:hidden">
          View the case <Arrow />
        </p>
      </div>
    </Link>
  );
}

export function SelectedWork() {
  const [lead, ...rest] = homeMatches;
  return (
    <section aria-labelledby="selected-work" data-ground="light" className="px-6 pb-16 pt-12 md:px-10 md:pb-32 md:pt-20">
      <div className="mx-auto max-w-[1600px]">
        <div className="flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <div>
            <Eyebrow n="03">Selected work</Eyebrow>
            <h2 id="selected-work" className="display mt-4 text-[clamp(26px,2.7vw,42px)] leading-[1.02] text-ink">
              Results on record.
            </h2>
            <p className="text-body mt-4 max-w-[560px] text-ink-soft">
              Tournaments, campus circuits and brand activations, by format and result. Every figure
              comes from our event reports and project records.
            </p>
          </div>
          <Link
            href="/projects"
            className="btn group self-start md:self-auto"
          >
            All work <Arrow className="" />
          </Link>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-4 md:mt-12 md:gap-5 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <Featured m={lead} />
          </div>
          <div className="grid gap-4 md:gap-5 lg:col-span-5 lg:grid-rows-3">
            {rest.map((m, i) => (
              <Compact key={m.slug} m={m} n={i + 2} />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
