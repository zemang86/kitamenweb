"use client";

import { useEffect, useState } from "react";
import { sendGAEvent } from "@next/third-parties/google";
import { site } from "@/lib/site";

type EnquiryCTAProps = {
  /** Context label (service slug or "home"), sent with the GA4 event so we can see which page drives leads. */
  service: string;
  /** Page path for the GA4 event. */
  page: string;
  /** Prefilled WhatsApp message. */
  whatsappText: string;
  /** Sticky WhatsApp bar on mobile (service pages only). */
  sticky?: boolean;
};

function track(
  event: "cta_whatsapp" | "cta_email",
  service: string,
  page: string,
) {
  sendGAEvent("event", event, { service, page });
}

/** Enquiry block: one clear action (WhatsApp), email as the alternative, optional sticky bar on mobile. */
export function EnquiryCTA({
  service,
  page,
  whatsappText,
  sticky = false,
}: EnquiryCTAProps) {
  // Hide the sticky bar once the footer is on screen so it never covers the address row.
  const [footerVisible, setFooterVisible] = useState(false);
  useEffect(() => {
    const footer = document.querySelector("footer");
    if (!footer) return;
    const io = new IntersectionObserver(([e]) =>
      setFooterVisible(e.isIntersecting),
    );
    io.observe(footer);
    return () => io.disconnect();
  }, []);

  const wa = `https://wa.me/${site.phone.replace(/\D/g, "")}?text=${encodeURIComponent(whatsappText)}`;

  return (
    <>
      <section className="border-t border-zinc-800 px-6 py-24 md:px-10 md:py-32">
        <div className="mx-auto max-w-[900px] text-center">
          <h2 className="text-h2 text-zinc-100">
            Planning an event? Send us the basics.
          </h2>
          <ul className="text-body mx-auto mt-8 flex max-w-[640px] flex-col gap-2 text-zinc-300 sm:flex-row sm:justify-center sm:gap-8">
            <li>Date</li>
            <li>Audience &amp; venue</li>
            <li>Budget range</li>
          </ul>
          <div className="mt-10 flex flex-col items-center justify-center gap-4 sm:flex-row">
            <a
              href={wa}
              target="_blank"
              rel="noreferrer"
              onClick={() => track("cta_whatsapp", service, page)}
              className="text-h6sm inline-flex min-h-12 items-center rounded-full bg-accent-strong px-8 py-3 text-white transition-opacity hover:opacity-90"
            >
              Get a quote on WhatsApp
            </a>
            <a
              href={`mailto:${site.email}?subject=${encodeURIComponent(`Enquiry: ${service}`)}`}
              onClick={() => track("cta_email", service, page)}
              className="text-h6sm inline-flex min-h-12 items-center rounded-full border border-zinc-700 px-8 py-3 text-white transition-colors hover:border-accent"
            >
              Email {site.email}
            </a>
          </div>
          <p className="text-body-sm mt-8 text-zinc-400">
            Reply within 24h · Malaysia-wide · 220+ events since{" "}
            {site.foundingDate}
          </p>
        </div>
      </section>

      {/* Sticky mobile bar — service pages only */}
      {sticky ? (
        <div
          className={`fixed inset-x-0 bottom-0 z-40 border-t border-zinc-800 bg-black/95 p-3 backdrop-blur transition-transform md:hidden ${
            footerVisible ? "translate-y-full" : ""
          }`}
        >
          <a
            href={wa}
            target="_blank"
            rel="noreferrer"
            onClick={() => track("cta_whatsapp", service, page)}
            className="text-h6sm flex min-h-12 w-full items-center justify-center rounded-full bg-accent-strong text-white"
          >
            Get a quote on WhatsApp
          </a>
        </div>
      ) : null}
    </>
  );
}
