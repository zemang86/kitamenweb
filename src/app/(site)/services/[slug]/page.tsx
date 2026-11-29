import Image from "next/image";
import Link from "next/link";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { pageMeta } from "@/lib/seo";
import { site } from "@/lib/site";
import { getWork } from "@/lib/works";
import { services, getService } from "@/lib/services";
import { serviceImages } from "@/lib/service-images";
import { EnquiryCTA } from "@/components/EnquiryCTA";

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
  const cases = s.caseStudies.map((c) => ({ ...c, work: getWork(c.slug) })).filter((c) => c.work);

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

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />

      {/* Hero: visible at first paint (no fade) — answer-first */}
      <section className="px-6 pb-16 pt-40 md:px-10 md:pt-48">
        <div className="mx-auto max-w-[1100px]">
          <nav aria-label="Breadcrumb" className="text-body-sm text-zinc-400">
            <Link href="/" className="hover:text-white">Home</Link>
            <span className="mx-2">/</span>
            <Link href="/services" className="hover:text-white">Services</Link>
          </nav>
          <h1 className="text-h2 mt-6 text-white">{s.h1}</h1>
          <p className="text-body-lg mt-6 max-w-[760px] text-zinc-200">{s.intro}</p>
          {s.brand ? (
            <p className="text-h6sm mt-6 text-zinc-400">
              Delivered as <span className="text-accent">{s.brand}</span>
            </p>
          ) : null}
        </div>
      </section>

      {images ? (
        <figure className="mx-auto max-w-[1100px] px-6 pb-16 md:px-10">
          <Image
            src={images.hero.src}
            alt={images.hero.alt}
            width={images.hero.width}
            height={images.hero.height}
            loading="eager"
            sizes="(min-width: 1100px) 1100px, 100vw"
            className="h-auto max-h-[620px] w-full rounded-2xl object-cover"
          />
          {images.hero.caption ? (
            <figcaption className="text-body-sm mt-3 text-zinc-400">{images.hero.caption}</figcaption>
          ) : null}
        </figure>
      ) : null}

      {/* Proof strip */}
      {s.proof.length ? (
        <section className="border-y border-zinc-800 px-6 py-12 md:px-10">
          <dl className="mx-auto grid max-w-[1100px] grid-cols-1 gap-8 sm:grid-cols-3">
            {s.proof.map((p) => (
              <div key={p.label}>
                <dt className="text-body-sm order-2 text-zinc-400">{p.label}</dt>
                <dd className="text-h3 mt-1 text-white">{p.value}</dd>
                <dd className="text-body-sm mt-1 text-zinc-500">{p.context}</dd>
              </div>
            ))}
          </dl>
        </section>
      ) : null}

      <div className="mx-auto max-w-[1100px] px-6 md:px-10">
        <section className="py-20">
          <h2 className="text-h3 text-white">Who it&rsquo;s for</h2>
          <ul className="mt-6 flex flex-wrap gap-3">
            {s.audiences.map((a) => (
              <li key={a} className="text-body-sm rounded-full border border-zinc-700 px-4 py-2 text-zinc-200">
                {a}
              </li>
            ))}
          </ul>
        </section>

        <section className="border-t border-zinc-800 py-20">
          <h2 className="text-h3 text-white">What&rsquo;s included</h2>
          <ul className="mt-8 grid grid-cols-1 gap-x-12 gap-y-4 md:grid-cols-2">
            {s.included.map((item) => (
              <li key={item} className="text-body flex gap-3 text-zinc-200">
                <span aria-hidden="true" className="text-accent">+</span>
                {item}
              </li>
            ))}
          </ul>
        </section>

        {images?.gallery.length ? (
          <section className="grid grid-cols-1 gap-6 border-t border-zinc-800 py-20 md:grid-cols-2">
            {images.gallery.map((img) => (
              <figure key={img.src}>
                <Image
                  src={img.src}
                  alt={img.alt}
                  width={img.width}
                  height={img.height}
                  sizes="(min-width: 768px) 520px, 100vw"
                  className="aspect-[3/2] h-auto w-full rounded-2xl object-cover"
                />
                {img.caption ? (
                  <figcaption className="text-body-sm mt-3 text-zinc-400">{img.caption}</figcaption>
                ) : null}
              </figure>
            ))}
          </section>
        ) : null}

        <section className="border-t border-zinc-800 py-20">
          <h2 className="text-h3 text-white">How it works</h2>
          <ol className="mt-8 grid grid-cols-1 gap-8 md:grid-cols-2">
            {s.process.map((step, i) => (
              <li key={step.title} className="rounded-2xl border border-zinc-800 p-6">
                <p className="text-h6sm text-accent">{String(i + 1).padStart(2, "0")}</p>
                <h3 className="text-h5 mt-3 text-white">{step.title}</h3>
                <p className="text-body mt-3 text-zinc-300">{step.body}</p>
              </li>
            ))}
          </ol>
        </section>

        {cases.length ? (
          <section className="border-t border-zinc-800 py-20">
            <h2 className="text-h3 text-white">Recent work</h2>
            <ul className="mt-8 grid grid-cols-1 gap-6 md:grid-cols-2">
              {cases.map(({ slug: cs, note, work }) => (
                <li key={cs}>
                  <Link
                    href={`/projects/${cs}`}
                    className="block rounded-2xl border border-zinc-800 p-6 transition-colors hover:border-accent"
                  >
                    <p className="text-h6sm text-zinc-400">
                      {work!.client} · {work!.year}
                    </p>
                    <h3 className="text-h5 mt-2 text-white">{work!.title}</h3>
                    <p className="text-body mt-3 text-zinc-300">{note}</p>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ) : null}

        <section className="border-t border-zinc-800 py-20">
          <h2 className="text-h3 text-white">Frequently asked questions</h2>
          <div className="mt-8 divide-y divide-zinc-800 border-y border-zinc-800">
            {s.faqs.map((f) => (
              <details key={f.q} className="group py-6">
                <summary className="text-h5 cursor-pointer list-none text-white marker:hidden">
                  {f.q}
                </summary>
                <p className="text-body mt-4 text-zinc-300">{f.a}</p>
              </details>
            ))}
          </div>
        </section>

        {s.reading.length ? (
          <section className="border-t border-zinc-800 py-20">
            <h2 className="text-h3 text-white">Further reading on the KITAMEN Knowledge Hub</h2>
            <ul className="mt-6 space-y-3">
              {s.reading.map((r) => (
                <li key={r.href}>
                  <a href={r.href} className="text-body text-zinc-200 underline decoration-zinc-600 underline-offset-4 hover:text-white">
                    {r.title}
                  </a>
                </li>
              ))}
            </ul>
          </section>
        ) : null}
      </div>

      <EnquiryCTA service={s.slug} page={`/services/${s.slug}`} whatsappText={s.whatsappText} sticky />
    </>
  );
}
