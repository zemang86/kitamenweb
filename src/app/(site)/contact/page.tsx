import type { Metadata } from "next";
import { pageMeta } from "@/lib/seo";
import { PageHeader } from "@/components/PageHeader";
import { CopyEmail } from "@/components/contact/CopyEmail";
import { SocialIcon } from "@/components/SocialIcon";
import { site } from "@/lib/site";

const contactDescription =
  "Get in touch with KITAMEN. Engineer the next reality for your brand or event.";

export const metadata: Metadata = pageMeta({
  title: "Contact",
  description: contactDescription,
  path: "/contact",
});

const whatsappNumber = "+60 12-284 7011";

const faqs = [
  {
    q: "What does KITAMEN do?",
    a: "KITAMEN is a boutique esports agency based in Malaysia. We design and run structured esports experiences — from console and sim setups (PlayPod) to fully managed tournaments (PlaySuite) and bespoke, co-created activations (PlayLab) for brands, agencies, and institutions.",
  },
  {
    q: "Who does KITAMEN work with?",
    a: "Brands, agencies, and institutions. We've partnered with the likes of Media Prima, UNIFI, and Toyota, alongside Malaysian ministries and agencies — delivering 220+ esports events since 2015.",
  },
  {
    q: "What are PlayPod, PlaySuite, and PlayLab?",
    a: "They're our three core offerings. PlayPod is modular, plug-and-play console and sim setups. PlaySuite is competitive-ready, fully managed tournaments with broadcast support. PlayLab is a collaborative, custom-built experience designed around your specific goals.",
  },
  {
    q: "Where is KITAMEN based?",
    a: "We're based at 7A, Jalan Kristal K7/K, Seksyen 7, 40000 Shah Alam, Selangor, and run events nationwide across Malaysia.",
  },
  {
    q: "How do I start a project with KITAMEN?",
    a: "The fastest way is WhatsApp or email — send over your brief, event, or idea and we'll take it from there. We usually reply within 24 hours.",
  },
];

export default function ContactPage() {
  const faqJsonLd = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: faqs.map((f) => ({
      "@type": "Question",
      name: f.q,
      acceptedAnswer: { "@type": "Answer", text: f.a },
    })),
  };

  const mapHref = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
    `KITAMEN, ${site.address.street}, ${site.address.postalCode} ${site.address.locality}, ${site.address.region}`,
  )}`;
  const row = "grid gap-x-6 gap-y-3 px-5 py-5 md:grid-cols-[9rem_minmax(0,1fr)] md:px-6 md:py-6";
  const label = "text-label-sm flex items-baseline gap-3 text-zinc-500";
  const num = "text-data text-accent";

  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(faqJsonLd) }}
      />
      <PageHeader
        path="Contact"
        title="Talk To Us"
        meta={
          <span className="flex items-center gap-2">
            <span aria-hidden="true" className="size-1.5 rounded-full bg-volt" />
            Standing by
          </span>
        }
        lede={<>Have a brief, an event, or an idea worth building? We&rsquo;d love to hear it.</>}
      >
        <p className="text-label mt-5 text-zinc-500">
          Based in {site.address.locality}, {site.address.region} · We usually reply within 24 hours
        </p>
      </PageHeader>

      {/* The contact desk: a dark panel on the light band, one line per way to reach us */}
      <section aria-label="Ways to reach us" data-ground="light" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-10 lg:grid-cols-12 lg:items-end lg:gap-16">
          <h2 className="display text-[clamp(30px,3.5vw,54px)] leading-[1] text-ink lg:col-span-5">
            Engineer The
            <br />
            Next Reality
          </h2>

          <div data-ground="dark" className="hud-panel border border-zinc-800 bg-zinc-950 lg:col-span-7">
            <p className="text-label-xs flex items-center justify-between gap-4 border-b border-zinc-800 px-5 py-3 text-zinc-400 md:px-6">
              <span className="flex items-center gap-2">
                <span aria-hidden="true" className="live-dot h-2 w-2 rounded-full bg-accent" />
                Contact desk
              </span>
              <span>Lines open</span>
            </p>
            <div className="divide-y divide-zinc-900">
              <div className={row}>
                <p className={label}>
                  <span className={num}>01</span>WhatsApp
                </p>
                <a
                  href={site.talkToUs}
                  target="_blank"
                  rel="noreferrer"
                  className="group flex flex-wrap items-center justify-between gap-x-6 gap-y-3"
                >
                  <span className="display text-[clamp(18px,2vw,26px)] leading-tight text-white transition-colors group-hover:text-accent">
                    {whatsappNumber}
                  </span>
                  <span className="btn btn-primary">
                    Message us
                    <span aria-hidden="true" className="transition-transform duration-300 group-hover:translate-x-1">
                      →
                    </span>
                  </span>
                </a>
              </div>
              <div className={row}>
                <p className={label}>
                  <span className={num}>02</span>Email
                </p>
                <CopyEmail email={site.email} />
              </div>
              <div className={row}>
                <p className={label}>
                  <span className={num}>03</span>Studio
                </p>
                <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-3">
                  <address className="text-body not-italic text-zinc-300">
                    <span className="text-white">KITAMEN DOJO</span>
                    <br />
                    {site.address.street}
                    <br />
                    {site.address.postalCode} {site.address.locality}, {site.address.region}
                  </address>
                  <a
                    href={mapHref}
                    target="_blank"
                    rel="noreferrer"
                    className="text-label-sm group flex min-h-11 items-center gap-2 text-zinc-300 hover:text-white"
                  >
                    Open in Maps
                    <span aria-hidden="true" className="text-accent transition-transform duration-300 group-hover:translate-x-1">
                      ↗
                    </span>
                  </a>
                </div>
              </div>
              <div className={row}>
                <p className={label}>
                  <span className={num}>04</span>Follow
                </p>
                <div className="flex flex-wrap gap-2">
                  {site.social.map((s) => (
                    <a
                      key={s.label}
                      href={s.href}
                      target="_blank"
                      rel="noreferrer"
                      aria-label={s.label}
                      className="flex h-11 w-11 items-center justify-center border border-zinc-800 text-zinc-300 transition-colors shape-sm hover:border-accent hover:text-accent"
                    >
                      <SocialIcon label={s.label} />
                    </a>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Common questions (FAQPage schema reads these exact strings) */}
      <section aria-labelledby="common-questions" className="px-6 py-12 md:px-10 md:py-20">
        <div className="mx-auto grid max-w-[1600px] gap-8 lg:grid-cols-12 lg:gap-16">
          <h2 id="common-questions" className="display text-[clamp(22px,2.2vw,32px)] leading-[1.04] text-white lg:col-span-4">
            Common Questions
          </h2>
          <div className="divide-y divide-zinc-800 border-y border-zinc-800 lg:col-span-8">
            {faqs.map((f) => (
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
      </section>
    </>
  );
}
