import Image from "next/image";
import Link from "next/link";
import { site } from "@/lib/site";

// Static hero: headline, proof and both CTAs are visible at first paint
// (the old curtain hero kept the H1 at opacity 0 until the visitor scrolled).
// The photo collage stays as texture behind a dark scrim.
const collage = [
  { src: "/images/works/utopia/utopia-3.jpg", alt: "UTOPIA by unifi, 2019" },
  { src: "/images/works/kek/kek-1.jpg", alt: "Kejohanan E-Sukan Kampus, 2019" },
  { src: "/images/works/ptptn/ptptn-4.jpg", alt: "PTPTN Esports Challenge" },
  { src: "/images/works/gegaria/gegaria-4.jpg", alt: "Gegaria Fest, 2018" },
  { src: "/images/works/mcg/mcg-3.jpg", alt: "Malaysia Cyber Games, 2018" },
  {
    src: "/images/works/tgr/tgr-6.jpg",
    alt: "Toyota Gazoo Racing sim booth, 2025",
  },
];

const whatsappBrief = `https://wa.me/${site.phone.replace(/\D/g, "")}?text=${encodeURIComponent(
  "Hi KITAMEN! We're planning an event. Type (tournament/activation/broadcast/setup): ___ Date: ___ Location: ___",
)}`;

export function HomeHero({ rentalsHref }: { rentalsHref: string }) {
  return (
    <section className="relative flex min-h-[92svh] items-end overflow-hidden bg-black">
      <div
        aria-hidden="true"
        className="absolute inset-0 grid grid-cols-2 grid-rows-3 md:grid-cols-3 md:grid-rows-2"
      >
        {collage.map((img, i) => (
          <div key={img.src} className="relative">
            <Image
              src={img.src}
              alt=""
              fill
              sizes="(min-width: 768px) 34vw, 50vw"
              preload={i < 2}
              className="object-cover"
            />
          </div>
        ))}
      </div>
      <div
        aria-hidden="true"
        className="absolute inset-0 bg-gradient-to-t from-black via-black/85 to-black/70"
      />

      <div className="relative z-10 mx-auto w-full max-w-[1600px] px-6 pb-16 pt-40 md:px-10 md:pb-24">
        <p className="text-h6sm text-zinc-300">
          Esports agency · Shah Alam, Malaysia · Since {site.foundingDate}
        </p>
        <h1 className="text-h2 mt-6 max-w-[1100px] text-white">
          Esports tournaments, activations &amp; broadcasts — run end to end.
        </h1>
        <p className="text-body-lg mt-6 max-w-[720px] text-zinc-200">
          KITAMEN has run 220+ esports events since {site.foundingDate} for
          government agencies, universities, brands and corporates across
          Malaysia — from the rulebook and referees to the livestream and the
          results report.
        </p>
        <div className="mt-10 flex flex-col gap-4 sm:flex-row sm:items-center">
          <a
            href={whatsappBrief}
            target="_blank"
            rel="noreferrer"
            className="text-h6sm inline-flex min-h-12 items-center justify-center rounded-full bg-accent-strong px-8 py-3 text-white transition-opacity hover:opacity-90"
          >
            Start a project
          </a>
          <Link
            href="/projects"
            className="text-h6sm inline-flex min-h-12 items-center justify-center rounded-full border border-zinc-500 px-8 py-3 text-white transition-colors hover:border-accent"
          >
            See our work
          </Link>
          <a
            href={rentalsHref}
            className="text-body-sm text-zinc-300 underline decoration-zinc-600 underline-offset-4 hover:text-white sm:ml-4"
          >
            Renting a PS5 or sim rig? →
          </a>
        </div>
      </div>
    </section>
  );
}
