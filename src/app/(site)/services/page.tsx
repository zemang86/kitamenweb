import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { site } from "@/lib/site";
import { services, servicesHub } from "@/lib/services";
import { CTASection } from "@/components/CTASection";

export const metadata: Metadata = pageMeta({
  title: servicesHub.metaTitle,
  description: servicesHub.metaDescription,
  path: "/services",
});

export default function ServicesHub() {
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "ItemList",
        name: "KITAMEN esports services",
        itemListElement: services.map((s, i) => ({
          "@type": "ListItem",
          position: i + 1,
          url: `${site.url}/services/${s.slug}`,
          name: s.name,
        })),
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: `${site.url}/` },
          { "@type": "ListItem", position: 2, name: "Services", item: `${site.url}/services` },
        ],
      },
    ],
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <section className="px-6 pb-20 pt-40 md:px-10 md:pt-48">
        <div className="mx-auto max-w-[1100px]">
          <h1 className="text-h2 text-white">{servicesHub.h1}</h1>
          <p className="text-body-lg mt-6 max-w-[760px] text-zinc-200">{servicesHub.intro}</p>
        </div>
      </section>

      <section className="px-6 pb-24 md:px-10">
        <ul className="mx-auto grid max-w-[1100px] grid-cols-1 gap-6 md:grid-cols-2">
          {services.map((s) => (
            <li key={s.slug}>
              <Link
                href={`/services/${s.slug}`}
                className="flex h-full flex-col rounded-2xl border border-zinc-800 p-8 transition-colors hover:border-accent"
              >
                {s.brand ? <p className="text-h6sm text-accent">{s.brand}</p> : null}
                <h2 className="text-h4 mt-3 text-white">{s.name}</h2>
                <p className="text-body mt-4 flex-1 text-zinc-300">{s.cardSummary}</p>
                <span className="text-h6sm mt-6 text-zinc-200">See how it works →</span>
              </Link>
            </li>
          ))}
        </ul>

        <p className="text-body mx-auto mt-12 max-w-[1100px] text-zinc-400">
          Looking for a PS5, console or racing-sim rental for a party or small event? Rentals are on the{" "}
          <a
            href={servicesHub.rentalsHref}
            className="text-zinc-200 underline decoration-zinc-600 underline-offset-4 hover:text-white"
          >
            KITAMEN rentals page
          </a>
          .
        </p>
      </section>

      <CTASection />
    </>
  );
}
