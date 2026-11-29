import Link from "next/link";
import { site } from "@/lib/site";
import { services, servicesHub } from "@/lib/services";
import { FooterLogo } from "@/components/FooterLogo";
import { HudClock } from "@/components/hero/HudClock";

// Footer in the 2027 system (owner round 3, 2026-11-29): the sign-off screen of the control room.
// Top rail (status + back to top) → contact and directory → the full-width vector wordmark inside
// the same viewfinder corners as the hero → bottom rail. Every fact is from src/lib/site.ts.

const phoneLabel = site.phone.replace(/^\+(\d{2})(\d{2})(\d{3})(\d{4})$/, "+$1 $2-$3 $4");
const whatsapp = `https://wa.me/${site.phone.replace(/\D/g, "")}`;
const company = site.nav.filter((n) => n.href !== "/services");

const colTitle = "text-label-sm text-zinc-500";
// py on phones: links are 20px of text, so the padding makes each one a 32px target
const colLink = "text-body-sm inline-block py-1.5 text-zinc-300 transition-colors hover:text-white md:py-0";
const colList = "mt-3 space-y-0.5 md:mt-4 md:space-y-3";
const corner = "absolute h-4 w-4 border-zinc-700";

export function Footer() {
  return (
    <footer className="relative overflow-hidden border-t border-zinc-800 bg-[#0a0a0b]">
      <div aria-hidden="true" className="hud-grid pointer-events-none absolute inset-0 opacity-60" />

      <div className="relative mx-auto max-w-[1600px] px-6 md:px-10">
        {/* Top rail */}
        <div className="text-label-sm flex items-center justify-between gap-6 border-b border-zinc-900 py-5 text-zinc-500">
          <p className="flex items-center gap-2">
            <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-volt" />
            Standing by <span className="hidden sm:inline">· awaiting your brief</span>
          </p>
          <a href="#top" className="-my-2 py-2 transition-colors hover:text-white">
            Back to top <span aria-hidden="true">↑</span>
          </a>
        </div>

        {/* Contact + directory */}
        <div className="grid grid-cols-2 gap-x-8 gap-y-9 py-10 md:gap-y-12 md:py-20 lg:grid-cols-12">
          <div className="col-span-2 lg:col-span-5">
            <p className={colTitle}>Contact</p>
            <a
              href={`mailto:${site.email}`}
              className="display mt-2 block w-fit py-2 text-[clamp(20px,2.25vw,34px)] leading-[1.05] text-white transition-colors hover:text-accent"
            >
              {site.email}
            </a>
            <a
              href={whatsapp}
              target="_blank"
              rel="noreferrer"
              className="text-h5 group mt-2 inline-flex items-center gap-3 py-2 text-zinc-300 transition-colors hover:text-white"
            >
              {phoneLabel} · WhatsApp
              <span aria-hidden="true" className="text-accent transition-transform duration-300 group-hover:translate-x-1">
                →
              </span>
            </a>
            <address className="text-body-sm mt-6 not-italic text-zinc-500 md:mt-8">
              KITAMEN DOJO
              <br />
              {site.address.street}
              <br />
              {site.address.postalCode} {site.address.locality}, {site.address.region}, Malaysia
            </address>
          </div>

          <nav aria-label="Services" className="col-span-2 sm:col-span-1 lg:col-span-3">
            <p className={colTitle}>Services</p>
            <ul className={colList}>
              {services.map((s) => (
                <li key={s.slug}>
                  <Link href={`/services/${s.slug}`} className={colLink}>
                    {s.name}
                  </Link>
                </li>
              ))}
              <li>
                <a href={servicesHub.rentalsHref} className={colLink}>
                  PS5, sim rig &amp; VR rentals
                </a>
              </li>
            </ul>
          </nav>

          <nav aria-label="Company" className="lg:col-span-2">
            <p className={colTitle}>Company</p>
            <ul className={colList}>
              {company.map((item) => (
                <li key={item.href}>
                  {item.external ? (
                    <a href={item.href} rel="noreferrer" className={colLink}>
                      {item.label}
                    </a>
                  ) : (
                    <Link href={item.href} className={colLink}>
                      {item.label}
                    </Link>
                  )}
                </li>
              ))}
            </ul>
          </nav>

          <div className="lg:col-span-2">
            <p className={colTitle}>Social</p>
            <ul className={colList}>
              {site.social.map((s) => (
                <li key={s.label}>
                  <a href={s.href} target="_blank" rel="noreferrer" className={colLink}>
                    {s.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Wordmark, framed like the hero's viewfinder */}
        <div className="relative px-4 py-6 md:px-8 md:py-12">
          <span aria-hidden="true" className={`${corner} left-0 top-0 border-l border-t`} />
          <span aria-hidden="true" className={`${corner} right-0 top-0 border-r border-t`} />
          <span aria-hidden="true" className={`${corner} bottom-0 left-0 border-b border-l`} />
          <span aria-hidden="true" className={`${corner} bottom-0 right-0 border-b border-r`} />
          <FooterLogo />
        </div>

        {/* Bottom rail */}
        <div className="text-label-xs flex flex-col items-start justify-between gap-3 py-6 text-zinc-500 md:flex-row md:items-center">
          <p>
            © {new Date().getFullYear()} KITAMEN · Esports events since {site.foundingDate}
          </p>
          <p>
            {site.address.locality}, Malaysia · <HudClock />
          </p>
        </div>
      </div>
    </footer>
  );
}
