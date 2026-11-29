import Link from "next/link";
import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { site } from "@/lib/site";
import { services, servicesHub, serviceFrame } from "@/lib/services";
import { serviceImages } from "@/lib/service-images";
import { PageHeader } from "@/components/PageHeader";
import { EnquiryCTA } from "@/components/EnquiryCTA";
import { Photo } from "@/components/proof/MatchCards";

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
      <PageHeader path="Services" title={servicesHub.h1} lede={servicesHub.intro} meta={`${services.length} services`} />

      {/* The four services as dark cards on the light band, each with its controller part from the homepage */}
      <section aria-label="The services" data-ground="light" className="px-6 py-10 md:px-10 md:py-16">
        <div className="mx-auto max-w-[1600px]">
          <ul className="grid grid-cols-1 gap-4 md:grid-cols-2 md:gap-5">
            {services.map((s, i) => {
              const img = serviceImages[s.slug]?.hero;
              return (
                <li key={s.slug}>
                  <Link
                    href={`/services/${s.slug}`}
                    data-ground="dark"
                    className="shape-lg group flex h-full flex-col overflow-hidden border border-zinc-800 bg-zinc-950 transition-colors hover:border-zinc-600 focus-visible:border-accent focus-visible:outline-none"
                  >
                    <div className="relative aspect-[16/9] overflow-hidden">
                      {img ? <Photo src={img.src} alt={img.alt} sizes="(max-width: 768px) 100vw, 50vw" first={i === 0} /> : null}
                      <div className="absolute inset-x-0 top-0 flex items-center justify-between gap-3 p-4">
                        <span className="chip chip-plate">
                          {String(i + 1).padStart(2, "0")} · {serviceFrame[s.slug].part}
                        </span>
                        {s.brand ? <span className="chip chip-plate text-accent">{s.brand}</span> : null}
                      </div>
                    </div>
                    <div className="flex flex-1 flex-col p-6 md:p-8">
                      <h2 className="display text-[clamp(20px,1.9vw,28px)] leading-[1.06] text-white">{s.name}</h2>
                      <p className="text-body mt-3 flex-1 text-zinc-300">{s.cardSummary}</p>
                      <span className="text-label-sm mt-6 flex items-center gap-2 text-white">
                        See how it works
                        <span aria-hidden="true" className="text-accent transition-transform duration-300 group-hover:translate-x-1">
                          →
                        </span>
                      </span>
                    </div>
                  </Link>
                </li>
              );
            })}
          </ul>

          <p className="text-body mt-8 max-w-[760px] text-ink-soft md:mt-10">
            Looking for a PS5, console or racing-sim rental for a party or small event? Rentals are on the{" "}
            <a href={servicesHub.rentalsHref} className="text-ink underline decoration-line-strong underline-offset-4 hover:text-accent-ink">
              KITAMEN rentals page
            </a>
            .
          </p>
        </div>
      </section>

      <EnquiryCTA
        service="services"
        page="/services"
        whatsappText="Hi KITAMEN! We're planning an event. Type: ___ Date: ___ Location: ___ Budget range: ___"
      />
    </>
  );
}
