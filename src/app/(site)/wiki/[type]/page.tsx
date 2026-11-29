import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { notFound } from "next/navigation";
import { PageHeader } from "@/components/PageHeader";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { EntityCard } from "@/components/wiki/EntityCard";
import { site } from "@/lib/site";
import {
  WIKI_TYPES,
  getWikiType,
  listEntities,
  breadcrumbJsonLd,
} from "@/lib/wiki";

export function generateStaticParams() {
  return WIKI_TYPES.map((t) => ({ type: t.key }));
}

export const dynamicParams = false;

export async function generateMetadata({
  params,
}: {
  params: Promise<{ type: string }>;
}): Promise<Metadata> {
  const { type } = await params;
  const config = getWikiType(type);
  if (!config) return { title: "Wiki" };

  const title = `Malaysia Esports ${config.plural}`;
  return pageMeta({
    title,
    description: config.blurb,
    path: `/wiki/${config.key}`,
  });
}

export default async function WikiTypeIndex({
  params,
}: {
  params: Promise<{ type: string }>;
}) {
  const { type } = await params;
  const config = getWikiType(type);
  if (!config) notFound();

  const entities = await listEntities(config.key);

  const jsonLd = [
    breadcrumbJsonLd([
      { name: "Home", path: "" },
      { name: "Wiki", path: "/wiki" },
      { name: config.plural, path: `/wiki/${config.key}` },
    ]),
    {
      "@context": "https://schema.org",
      "@type": "CollectionPage",
      name: `Malaysia Esports ${config.plural}`,
      description: config.blurb,
      url: `${site.url}/wiki/${config.key}`,
    },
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
              <span aria-hidden="true">/</span> {config.plural}
            </>
          }
          title={config.plural}
          lede={config.blurb}
          meta={`${entities.length} entries`}
        />

        {/* dark cards on the light band, as the Works page does */}
        <section aria-label={`All ${config.plural}`} data-ground="light" className="px-6 py-10 md:px-10 md:py-16">
          <div className="mx-auto max-w-[1600px]">
            {entities.length ? (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:gap-5 lg:grid-cols-3">
                {entities.map(({ slug, meta }) => (
                  <EntityCard key={slug} type={config.key} slug={slug} meta={meta} />
                ))}
              </div>
            ) : (
              <p className="text-body text-ink-mute">No entries yet — check back soon.</p>
            )}
          </div>
        </section>
      </article>

      <EnquiryCTA
        service="wiki"
        page={`/wiki/${config.key}`}
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
