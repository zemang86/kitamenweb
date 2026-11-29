import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { notFound } from "next/navigation";
import { PageHeader } from "@/components/PageHeader";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { Infobox } from "@/components/wiki/Infobox";
import {
  getWikiType,
  loadEntity,
  allEntityParams,
  entityJsonLd,
  breadcrumbJsonLd,
  type WikiTypeKey,
} from "@/lib/wiki";

export async function generateStaticParams() {
  return allEntityParams();
}

export const dynamicParams = false;

export async function generateMetadata({
  params,
}: {
  params: Promise<{ type: string; slug: string }>;
}): Promise<Metadata> {
  const { type, slug } = await params;
  const config = getWikiType(type);
  if (!config) return { title: "Wiki" };
  const mod = await loadEntity(config.key, slug);
  if (!mod) return { title: "Wiki" };

  const { meta } = mod;
  const url = `/wiki/${config.key}/${slug}`;
  return pageMeta({
    title: meta.title,
    description: meta.summary,
    path: url,
    image: meta.hero,
    type: "article",
  });
}

export default async function WikiEntity({
  params,
}: {
  params: Promise<{ type: string; slug: string }>;
}) {
  const { type, slug } = await params;
  const config = getWikiType(type);
  if (!config) notFound();
  const mod = await loadEntity(config.key, slug);
  if (!mod) notFound();

  const { default: Body, meta } = mod;
  const typeKey = config.key as WikiTypeKey;

  const jsonLd = [
    entityJsonLd(typeKey, slug, meta),
    breadcrumbJsonLd([
      { name: "Home", path: "" },
      { name: "Wiki", path: "/wiki" },
      { name: config.plural, path: `/wiki/${config.key}` },
      { name: meta.title, path: `/wiki/${config.key}/${slug}` },
    ]),
  ];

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
              <Link href="/wiki" className="hover:text-accent">
                Wiki
              </Link>{" "}
              <span aria-hidden="true">/</span>{" "}
              <Link href={`/wiki/${config.key}`} className="hover:text-accent">
                {config.plural}
              </Link>
            </>
          }
          title={meta.title}
          lede={meta.summary}
          // phones: the rail needs the room for the path; the infobox names the type anyway
          meta={<span className="max-sm:hidden">{config.label}</span>}
        />

        <div className="px-6 pb-16 pt-4 md:px-10 md:pb-24">
          <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-10 lg:grid-cols-12 lg:gap-16">
            {/* Body */}
            <div className="rich-text max-w-[760px] lg:order-1 lg:col-span-8">
              <Body />

              {meta.related?.length ? (
                <>
                  <h2>See also</h2>
                  <ul>
                    {meta.related.map((r) => (
                      <li key={r.href}>
                        <Link href={r.href}>{r.label}</Link>
                      </li>
                    ))}
                  </ul>
                </>
              ) : null}

              {meta.reading?.length ? (
                <>
                  <h2>From the KITAMEN blog</h2>
                  <ul>
                    {meta.reading.map((r) => (
                      <li key={r.href}>
                        <a href={r.href}>{r.label}</a>
                      </li>
                    ))}
                  </ul>
                </>
              ) : null}

              {meta.sources?.length ? (
                <>
                  <h2>Sources</h2>
                  <ul>
                    {meta.sources.map((s) => (
                      <li key={s.href}>
                        <a
                          href={s.href}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          {s.label}
                        </a>
                      </li>
                    ))}
                  </ul>
                </>
              ) : null}
            </div>

            {/* Infobox — appears first on mobile, right rail on desktop */}
            <div className="order-first lg:order-2 lg:col-span-4">
              <div className="lg:sticky lg:top-28">
                <Infobox meta={meta} type={config} />
              </div>
            </div>
          </div>
        </div>
      </article>

      <EnquiryCTA
        service="wiki"
        page={`/wiki/${config.key}/${slug}`}
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
