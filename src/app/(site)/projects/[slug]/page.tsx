import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { notFound } from "next/navigation";
import { PageHeader } from "@/components/PageHeader";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { Photo, Chips } from "@/components/proof/MatchCards";
import { VideoPoster } from "@/components/works/VideoPoster";
import { works, getWork } from "@/lib/works";
import { allMatches, matchCards, matchNumber } from "@/lib/match-cards";
import { site } from "@/lib/site";

export function generateStaticParams() {
  return works.map((w) => ({ slug: w.slug }));
}

/** Strip HTML tags + decode the few entities we emit, then trim to ~160 chars. */
function workSummary(html: string): string {
  const text = html
    .replace(/<[^>]+>/g, " ")
    .replace(/&[a-z]+;|&#\d+;/gi, " ")
    .replace(/\s+/g, " ")
    .trim();
  return text.length > 160 ? `${text.slice(0, 157).trimEnd()}…` : text;
}

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const work = getWork(slug);
  if (!work) return { title: "Work" };

  const description =
    workSummary(work.content) || `${work.category} · ${work.client} · ${work.year}`;
  const url = `/projects/${work.slug}`;

  return pageMeta({
    title: work.title,
    description,
    path: url,
    image: work.mainImage,
    type: "article",
  });
}

export default async function ProjectDetailPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const work = getWork(slug);
  if (!work) notFound();

  const url = `${site.url}/projects/${work.slug}`;
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "CreativeWork",
        "@id": `${url}#work`,
        name: work.title,
        description: workSummary(work.content),
        url,
        image: [work.mainImage, work.hoverImage, ...work.gallery].map((src) => `${site.url}${src}`),
        dateCreated: work.year,
        genre: work.category,
        creator: { "@type": "Organization", name: site.name, url: site.url },
        about: { "@type": "Organization", name: work.client },
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: site.url },
          {
            "@type": "ListItem",
            position: 2,
            name: "Works",
            item: `${site.url}/projects`,
          },
          { "@type": "ListItem", position: 3, name: work.title, item: url },
        ],
      },
    ],
  };

  const m = matchCards[work.slug];
  const n = matchNumber(work.slug);
  const at = allMatches.findIndex((x) => x.slug === work.slug);
  const next = allMatches[(at + 1) % allMatches.length];
  // Three stories open with a YouTube embed. It becomes a poster that loads the player on press
  // (VideoPoster); the rest of the copy in works.ts is rendered unchanged. Any other embed is
  // named for screen readers and lazy-loaded on YouTube's no-cookie domain.
  const lead = work.content.match(/^<iframe[^>]*src="https:\/\/www\.youtube\.com\/embed\/([\w-]+)\?([^"]*)"[^>]*><\/iframe>/);
  const video = lead ? { id: lead[1], params: lead[2].replace(/&amp;/g, "&") } : null;
  const attr = work.title.replace(/&/g, "&amp;").replace(/"/g, "&quot;");
  const story = (lead ? work.content.slice(lead[0].length) : work.content)
    .replace(/<iframe /g, `<iframe title="Video: ${attr}" loading="lazy" `)
    .replace(/https:\/\/www\.youtube\.com\/embed\//g, "https://www.youtube-nocookie.com/embed/");
  // the hero is the main image, so the gallery starts after it instead of repeating it
  const gallery = [work.hoverImage, ...work.gallery];

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <article>
        <PageHeader
          path={
            <>
              <Link href="/projects" className="hover:text-accent">
                Works
              </Link>{" "}
              <span aria-hidden="true">/</span> Match {n}
            </>
          }
          title={work.title}
          meta={
            <span className="flex items-center gap-2">
              <span aria-hidden="true" className="size-1.5 rounded-full bg-volt" />
              Delivered
            </span>
          }
        >
          <p className="text-label-sm mt-4 text-zinc-500 md:mt-5">
            {m.client} · {m.years} · <span className="text-accent">{m.service}</span>
          </p>
        </PageHeader>

        {/* Hero: the case's main photo, graded like the match cards */}
        <div className="px-6 md:px-10">
          <div className="photo-develop shape-lg group relative mx-auto aspect-[4/3] max-w-[1600px] overflow-clip bg-zinc-900 sm:aspect-[16/9] lg:aspect-[21/9]">
            <Photo src={work.mainImage} alt={work.title} sizes="(max-width: 1600px) 100vw, 1600px" first />
            <Chips n={Number(n)} />
          </div>
        </div>

        {/* The match sheet beside the story: a dark panel on the light band, as the ops log does */}
        <section aria-label="The case" data-ground="light" className="mt-12 px-6 py-12 md:mt-16 md:px-10 md:py-20">
          <div className="mx-auto grid max-w-[1600px] gap-10 lg:grid-cols-12 lg:gap-16">
            <aside className="lg:col-span-4">
              <div data-ground="dark" className="hud-panel border border-zinc-800 bg-zinc-950 lg:sticky lg:top-28">
                <p className="text-label-xs flex items-center justify-between gap-4 border-b border-zinc-800 px-5 py-3 text-zinc-400">
                  <span className="flex items-center gap-2">
                    <span aria-hidden="true" className="size-1.5 bg-accent" />
                    Match sheet
                  </span>
                  <span>{n}/{String(allMatches.length).padStart(2, "0")}</span>
                </p>
                <dl className="divide-y divide-zinc-800">
                  <Meta label="Client" value={m.client} />
                  <Meta label="Year" value={m.years} />
                  <Meta label="Service" value={m.service} accent />
                  <Meta label="Format" value={m.format} />
                  <Meta label="Result" value={m.result} strong />
                </dl>
              </div>
            </aside>
            <div className="max-w-[760px] lg:col-span-8">
              {video && (
                <div className="mb-8">
                  <VideoPoster id={video.id} params={video.params} title={work.title} />
                </div>
              )}
              <div className="rich-text" dangerouslySetInnerHTML={{ __html: story }} />
            </div>
          </div>
        </section>

        {/* Gallery: a swipe strip on phones, a grid from md up */}
        <section aria-label="Gallery" className="px-6 py-12 md:px-10 md:py-20">
          <div className="mx-auto max-w-[1600px]">
            <p className="text-label-xs flex items-center justify-between text-zinc-500">
              <span>Gallery</span>
              <span>{gallery.length} photos</span>
            </p>
            <ul className="photo-strip -mx-6 mt-4 flex snap-x snap-mandatory gap-3 overflow-x-auto px-6 pb-2 [scrollbar-width:none] md:mx-0 md:mt-6 md:grid md:grid-cols-2 md:gap-5 md:overflow-visible md:px-0 md:pb-0">
              {gallery.map((src, i) => (
                <li
                  key={src}
                  className={`photo-develop shape-lg group relative w-[85%] shrink-0 snap-center overflow-clip bg-zinc-900 md:w-auto ${
                    i % 3 === 0 ? "aspect-[4/3] md:col-span-2 md:aspect-[16/9]" : "aspect-[4/3]"
                  }`}
                >
                  <Photo src={src} alt={`${work.title} ${i + 1}`} sizes="(max-width: 768px) 85vw, (max-width: 1600px) 50vw, 800px" scrim={false} />
                </li>
              ))}
            </ul>
          </div>
        </section>
      </article>

      {/* Next match: the /projects order, so the numbers agree */}
      <section aria-label="Next case" className="border-t border-zinc-800 px-6 py-10 md:px-10 md:py-14">
        <Link href={`/projects/${next.slug}`} className="group mx-auto flex max-w-[1600px] items-center gap-5 md:gap-8">
          <span className="photo-develop shape relative aspect-[4/3] w-24 shrink-0 overflow-clip bg-zinc-900 md:w-40">
            <Photo src={next.photo} alt="" sizes="160px" scrim={false} />
          </span>
          <span className="min-w-0 flex-1">
            <span className="text-label-xs block text-zinc-500">Next · Match {matchNumber(next.slug)}</span>
            <span className="display mt-2 block text-[clamp(18px,2.4vw,36px)] leading-[1.04] text-white transition-colors group-hover:text-accent">
              {next.event}
            </span>
            <span className="text-label-sm mt-2 block text-zinc-500">
              {next.client} · {next.years}
            </span>
          </span>
          <span aria-hidden="true" className="text-h3 text-accent transition-transform duration-300 group-hover:translate-x-1">
            →
          </span>
        </Link>
      </section>

      <EnquiryCTA
        service="works"
        page={`/projects/${work.slug}`}
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}

function Meta({ label, value, accent, strong }: { label: string; value: string; accent?: boolean; strong?: boolean }) {
  return (
    <div className="grid grid-cols-[5.5rem_minmax(0,1fr)] gap-3 px-5 py-3.5">
      <dt className="text-label-xs pt-0.5 text-zinc-500">{label}</dt>
      <dd className={`text-body-sm ${accent ? "text-accent" : strong ? "text-white" : "text-zinc-300"}`}>{value}</dd>
    </div>
  );
}
