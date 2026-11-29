"use client";

import { useEffect, useState } from "react";
import { sendGAEvent } from "@next/third-parties/google";
import { site } from "@/lib/site";
import { StingerBand } from "@/components/stinger/StingerBand";

type EnquiryCTAProps = {
  /** Context label (service slug or "home"), sent with the GA4 event so we can see which page drives leads. */
  service: string;
  /** Page path for the GA4 event. */
  page: string;
  /** Prefilled WhatsApp message. */
  whatsappText: string;
  /** Sticky WhatsApp bar on mobile (service pages only). */
  sticky?: boolean;
  /** Chapter number shown in the NEXT / ON AIR bar ("05" on the homepage). Pages without numbered
   *  chapters leave it out. */
  chapter?: string;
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
  chapter,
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
      <section data-stinger={chapter ? `${chapter} Start a project` : "Start a project"} className="border-t border-zinc-800 px-6 py-16 md:px-10 md:py-32">
        <StingerBand />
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
              className="btn btn-primary px-8"
            >
              Get a quote on WhatsApp
            </a>
            <a
              href={`mailto:${site.email}?subject=${encodeURIComponent(`Enquiry: ${service}`)}`}
              onClick={() => track("cta_email", service, page)}
              className="btn px-8"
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
          // data-shown lifts the stinger's NEXT / ON AIR bar above this one (globals.css), or it
          // would sit on the WhatsApp button
          data-shown={footerVisible ? undefined : ""}
          className={`enquiry-sticky fixed inset-x-0 bottom-0 z-40 border-t border-zinc-800 bg-[#0a0a0b]/95 p-3 backdrop-blur transition-transform md:hidden ${
            footerVisible ? "translate-y-full" : ""
          }`}
        >
          <a
            href={wa}
            target="_blank"
            rel="noreferrer"
            onClick={() => track("cta_whatsapp", service, page)}
            className="btn btn-primary w-full"
          >
            Get a quote on WhatsApp
          </a>
        </div>
      ) : null}
    </>
  );
}
