import Link from "next/link";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { pageMeta } from "@/lib/seo";
import { site } from "@/lib/site";
import { services, getService, serviceFrame } from "@/lib/services";
import { matchCards } from "@/lib/match-cards";
import { serviceImages } from "@/lib/service-images";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { PageHeader } from "@/components/PageHeader";
import { Photo } from "@/components/proof/MatchCards";

export function generateStaticParams() {
  return services.map((s) => ({ slug: s.slug }));
}

export const dynamicParams = false;

export async function generateMetadata({
  params,
}: {
  params: Promise<{ slug: string }>;
}): Promise<Metadata> {
  const { slug } = await params;
  const s = getService(slug);
  if (!s) return { title: "Services" };
  return pageMeta({
    title: s.metaTitle,
    description: s.metaDescription,
    path: `/services/${s.slug}`,
    image: serviceImages[s.slug]?.hero.src,
    imageAlt: serviceImages[s.slug]?.hero.alt,
  });
}

export default async function ServicePage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const s = getService(slug);
  if (!s) notFound();

  const url = `${site.url}/services/${s.slug}`;
  const images = serviceImages[s.slug];
  // the cards use the match-card facts (the same as /projects); the note is this page's own copy
  const cases = s.caseStudies.flatMap((c) => (matchCards[c.slug] ? [{ ...c, match: matchCards[c.slug] }] : []));

  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Service",
        "@id": `${url}#service`,
        name: s.name,
        serviceType: s.serviceType,
        description: s.intro,
        url,
        provider: { "@id": `${site.url}/#organization` },
        areaServed: { "@type": "Country", name: "Malaysia" },
        audience: { "@type": "Audience", audienceType: s.audiences.join(", ") },
        ...(s.brand ? { brand: { "@type": "Brand", name: s.brand } } : {}),
        ...(images
          ? { image: [images.hero, ...images.gallery].map((i) => `${site.url}${i.src}`) }
          : {}),
      },
      {
        "@type": "FAQPage",
        "@id": `${url}#faq`,
        mainEntity: s.faqs.map((f) => ({
          "@type": "Question",
          name: f.q,
          acceptedAnswer: { "@type": "Answer", text: f.a },
        })),
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: `${site.url}/` },
          { "@type": "ListItem", position: 2, name: "Services", item: `${site.url}/services` },
          { "@type": "ListItem", position: 3, name: s.name, item: url },
        ],
      },
    ],
  };

  const frame = serviceFrame[s.slug];
  const h2 = "display text-[clamp(22px,2.2vw,32px)] leading-[1.04]";

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />

      {/* Header: answer-first, the H1 and the intro are in the first paint (no fade) */}
      <PageHeader
        path={
          <>
            <Link href="/services" className="hover:text-accent">
              Services
            </Link>{" "}
            <span aria-hidden="true">/</span> {frame.short}
          </>
        }
        title={s.h1}
        lede={s.intro}
        meta={
          s.brand ? (
            <>
              <span className="max-sm:hidden">Delivered as </span>
              <span className="text-accent">{s.brand}</span>
            </>
          ) : undefined
        }
      />

      {images ? (
        <figure className="px-6 md:px-10">
          <div className="photo-develop shape-lg group relative mx-auto aspect-[4/3] max-w-[1600px] overflow-clip bg-zinc-900 sm:aspect-[16/9] lg:aspect-[21/9]">
            <Photo src={images.hero.src} alt={images.hero.alt} sizes="(max-width: 1600px) 100vw, 1600px" first scrim={false} />
          </div>
          {images.hero.caption ? (
            <figcaption className="text-label-xs mx-auto mt-3 max-w-[1600px] text-zinc-500">{images.hero.caption}</figcaption>
          ) : null}
        </figure>
      ) : null}

      {/* Light band: the proof as score tiles, then who it is for and what is included */}
      <section aria-label="At a glance" data-ground="light" className="mt-12 px-6 py-12 md:mt-16 md:px-10 md:py-20">
        <div className="mx-auto max-w-[1600px]">
          {s.proof.length ? (
            <dl className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              {s.proof.map((p) => (
                <div key={p.label} className="hud-panel flex flex-col border border-line bg-panel py-4 pl-[22px] pr-4 shadow-[inset_6px_0_0_var(--color-accent)]">
                  <dt className="text-label text-ink-mute">{p.label}</dt>
                  <dd className="display mt-2 text-[clamp(26px,3vw,44px)] leading-none text-ink">{p.value}</dd>
                  <dd className="text-body-sm mt-2 text-ink-faint">{p.context}</dd>
                </div>
              ))}
            </dl>
          ) : null}

          <div className="mt-12 grid gap-12 md:mt-16 lg:grid-cols-12">
            <section className="lg:col-span-4">
              <h2 className={`${h2} text-ink`}>Who it&rsquo;s for</h2>
              <ul className="mt-6 flex flex-wrap gap-2">
                {s.audiences.map((a) => (
                  <li key={a} className="text-body-sm shape-sm border border-line-strong px-3.5 py-2 text-ink">
                    {a}
                  </li>
                ))}
              </ul>
            </section>
            <section className="lg:col-span-8">
              <h2 className={`${h2} text-ink`}>What&rsquo;s included</h2>
              <ul className="mt-6 grid grid-cols-1 border-t border-line md:grid-cols-2 md:gap-x-10">
                {s.included.map((item) => (
                  <li key={item} className="text-body flex gap-3 border-b border-line py-3 text-ink-soft">
                    <span aria-hidden="true" className="text-accent-ink">+</span>
                    {item}
                  </li>
                ))}
              </ul>
            </section>
          </div>
        </div>
      </section>

      {/* Dark: how it works as a run sheet (the ops-log panel), then the photos */}
      <section aria-labelledby="how-it-works" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-8 lg:grid-cols-12 lg:gap-16">
          <div className="lg:col-span-4">
            <h2 id="how-it-works" className={`${h2} text-white lg:sticky lg:top-28`}>
              How it works
            </h2>
          </div>
          <div className="lg:col-span-8">
            <div className="hud-panel border border-zinc-800 bg-zinc-950">
              <p className="text-label-xs flex items-center justify-between gap-4 border-b border-zinc-800 px-5 py-3 text-zinc-400">
                <span className="flex items-center gap-2">
                  <span aria-hidden="true" className="size-1.5 bg-accent" />
                  Run sheet{s.brand ? ` · ${s.brand}` : ""}
                </span>
                <span>{s.process.length} steps</span>
              </p>
              <ol className="divide-y divide-zinc-900">
                {s.process.map((step, i) => (
                  <li key={step.title} className="grid grid-cols-[2.5rem_minmax(0,1fr)] gap-x-3 px-5 py-5 md:grid-cols-[3.5rem_minmax(0,1fr)] md:py-6">
                    <span className="text-data pt-0.5 text-accent">{String(i + 1).padStart(2, "0")}</span>
                    <div>
                      <h3 className="display text-[clamp(15px,1.25vw,18px)] leading-[1.15] text-white">{step.title}</h3>
                      <p className="text-body-sm mt-2 text-zinc-400">{step.body}</p>
                    </div>
                  </li>
                ))}
              </ol>
            </div>

            {images?.gallery.length ? (
              <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2 md:mt-8 md:gap-5">
                {images.gallery.map((img) => (
                  <figure key={img.src}>
                    <div className="photo-develop shape-lg group relative aspect-[3/2] overflow-clip bg-zinc-900">
                      <Photo src={img.src} alt={img.alt} sizes="(max-width: 640px) 100vw, (max-width: 1600px) 33vw, 520px" scrim={false} />
                    </div>
                    {img.caption ? <figcaption className="text-label-xs mt-3 text-zinc-500">{img.caption}</figcaption> : null}
                  </figure>
                ))}
              </div>
            ) : null}
          </div>
        </div>
      </section>

      {/* Light: recent work as match cards, each with why it is relevant here */}
      {cases.length ? (
        <section aria-labelledby="recent-work" data-ground="light" className="px-6 py-12 md:px-10 md:py-20">
          <div className="mx-auto grid max-w-[1600px] gap-6 lg:grid-cols-12 lg:gap-16">
            <h2 id="recent-work" className={`${h2} text-ink lg:col-span-4`}>
              Recent work
            </h2>
            {/* two or three cases per service: columns to match, so no slot is left empty */}
            <ul className={`grid grid-cols-1 gap-4 sm:grid-cols-2 md:gap-5 lg:col-span-8 ${cases.length === 3 ? "xl:grid-cols-3" : ""}`}>
              {cases.map(({ slug: cs, note, match }) => (
                <li key={cs}>
                  <Link
                    href={`/projects/${cs}`}
                    data-ground="dark"
                    className="shape-lg group grid h-full grid-cols-[104px_minmax(0,1fr)] overflow-hidden border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none sm:flex sm:flex-col"
                  >
                    <div className="relative overflow-hidden sm:aspect-[16/10]">
                      <Photo src={match.photo} alt={match.alt} sizes="(max-width: 640px) 104px, (max-width: 1024px) 50vw, 33vw" />
                    </div>
                    <div className="flex flex-1 flex-col p-4 sm:p-6">
                      <p className="text-label-sm text-zinc-500">
                        {match.client} · {match.years}
                      </p>
                      <h3 className="display mt-2 text-[clamp(16px,1.5vw,22px)] leading-[1.06] text-white">{match.event}</h3>
                      <p className="text-body-sm mt-3 text-zinc-300">{note}</p>
                      <p className="text-label-sm mt-auto flex items-center gap-2 pt-5 text-white max-sm:hidden">
                        View the case
                        <span aria-hidden="true" className="text-accent transition-transform duration-300 group-hover:translate-x-1">
                          →
                        </span>
                      </p>
                    </div>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>
      ) : null}

      {/* Dark: questions (FAQPage schema reads these exact strings), then further reading */}
      <section aria-labelledby="faq" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-12 lg:grid-cols-12 lg:gap-16">
          <div className="lg:col-span-7">
            <h2 id="faq" className={`${h2} text-white`}>
              Frequently asked questions
            </h2>
            <div className="mt-6 divide-y divide-zinc-800 border-y border-zinc-800 md:mt-8">
              {s.faqs.map((f) => (
                <details key={f.q} className="group">
                  <summary className="flex cursor-pointer list-none items-start justify-between gap-6 py-5 text-white marker:hidden hover:text-accent md:py-6 [&::-webkit-details-marker]:hidden">
                    <span className="display text-[clamp(15px,1.25vw,18px)] leading-[1.25]">{f.q}</span>
                    <span aria-hidden="true" className="text-h4 -mt-1 leading-none text-accent transition-transform duration-300 group-open:rotate-45">
                      +
                    </span>
                  </summary>
                  <p className="text-body -mt-1 max-w-[680px] pb-6 text-zinc-300">{f.a}</p>
                </details>
              ))}
            </div>
          </div>

          {s.reading.length ? (
            <section aria-labelledby="further-reading" className="lg:col-span-5">
              <h2 id="further-reading" className={`${h2} text-white`}>
                Further reading on the KITAMEN Knowledge Hub
              </h2>
              <ul className="mt-6 divide-y divide-zinc-800 border-y border-zinc-800 md:mt-8">
                {s.reading.map((r) => (
                  <li key={r.href}>
                    <a href={r.href} className="text-body flex items-center justify-between gap-6 py-4 text-zinc-200 hover:text-white">
                      {r.title}
                      <span aria-hidden="true" className="text-accent">
                        →
                      </span>
                    </a>
                  </li>
                ))}
              </ul>
            </section>
          ) : null}
        </div>
      </section>

      <EnquiryCTA service={s.slug} page={`/services/${s.slug}`} whatsappText={s.whatsappText} sticky />
    </>
  );
}
