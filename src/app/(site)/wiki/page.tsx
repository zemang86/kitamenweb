import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { PageHeader } from "@/components/PageHeader";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { EntityCard } from "@/components/wiki/EntityCard";
import { WikiSearch } from "@/components/wiki/WikiSearch";
import {
  WIKI_TYPES,
  listEntities,
  searchIndex,
  breadcrumbJsonLd,
} from "@/lib/wiki";

const title = "Malaysia Esports Wiki";
const description =
  "KITAMEN's knowledge base on Malaysian esports — games, teams, players, tournaments and terminology, structured for quick answers.";

export const metadata: Metadata = pageMeta({
  title,
  description,
  path: "/wiki",
});

export default async function WikiHome() {
  const sections = await Promise.all(
    WIKI_TYPES.map(async (type) => ({
      type,
      entities: await listEntities(type.key),
    })),
  );

  const index = await searchIndex();

  const jsonLd = breadcrumbJsonLd([
    { name: "Home", path: "" },
    { name: "Wiki", path: "/wiki" },
  ]);

  const total = sections.reduce((n, sct) => n + sct.entities.length, 0);

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      <article>
        <PageHeader path="Wiki" title={title} lede={description} meta={`Knowledge Base · ${total} entries`}>
          <div className="mt-6 md:mt-8">
            <WikiSearch index={index} />
          </div>
        </PageHeader>

        {/* The six sections at a glance */}
        <nav aria-label="Wiki sections" data-ground="light" className="px-6 py-10 md:px-10 md:py-14">
          <ul className="mx-auto grid max-w-[1600px] grid-cols-2 gap-3 md:grid-cols-3 md:gap-4">
            {sections.map(({ type, entities }, i) => (
              <li key={type.key}>
                <Link
                  href={`/wiki/${type.key}`}
                  className="hud-panel group flex h-full flex-col border border-line bg-panel py-4 pl-[22px] pr-4 shadow-[inset_6px_0_0_var(--color-accent)] transition-colors hover:border-line-strong"
                >
                  <span className="text-label-xs text-ink-mute">{String(i + 1).padStart(2, "0")}</span>
                  {/* display-fit: normal width on phones, so "Organisations" fits a two-up tile */}
                  <span className="display display-fit mt-2 text-[clamp(14px,1.3vw,19px)] leading-[1.1] text-ink group-hover:text-accent-ink">
                    {type.plural}
                  </span>
                  <span className="text-label-xs mt-auto pt-3 text-ink-faint">{entities.length} entries</span>
                </Link>
              </li>
            ))}
          </ul>
        </nav>

        {sections.map(({ type, entities }, i) => (
          <section key={type.key} aria-labelledby={`wiki-${type.key}`} className="border-b border-zinc-800 px-6 py-12 last:border-b-0 md:px-10 md:py-16">
            <div className="mx-auto grid max-w-[1600px] gap-6 lg:grid-cols-12 lg:gap-16">
              <div className="lg:col-span-4">
                <p className="text-label text-zinc-500">
                  (<span className="text-accent">{String(i + 1).padStart(2, "0")}</span>)
                </p>
                <h2 id={`wiki-${type.key}`} className="display mt-3 text-[clamp(22px,2.2vw,32px)] leading-[1.04] text-white">
                  {type.plural}
                </h2>
                <p className="text-body-sm mt-3 max-w-[400px] text-zinc-500">{type.blurb}</p>
                {entities.length ? (
                  <Link href={`/wiki/${type.key}`} className="btn btn-sm group mt-6">
                    All {type.plural}{" "}
                    <span aria-hidden="true" className="text-accent transition-transform duration-300 group-hover:translate-x-1">
                      →
                    </span>
                  </Link>
                ) : null}
              </div>

              {entities.length ? (
                // phones show two per section (the tiles above and "All …" do the rest); all four stay in the HTML
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:col-span-8 max-sm:[&>*:nth-child(n+3)]:hidden">
                  {entities.slice(0, 4).map(({ slug, meta }) => (
                    <EntityCard key={slug} type={type.key} slug={slug} meta={meta} />
                  ))}
                </div>
              ) : (
                <p className="text-body-sm text-zinc-500 lg:col-span-8">No entries yet.</p>
              )}
            </div>
          </section>
        ))}
      </article>

      <EnquiryCTA
        service="wiki"
        page="/wiki"
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
