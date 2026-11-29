"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { usePathname } from "next/navigation";
import { site } from "@/lib/site";
import { LiteToggle } from "@/components/experience/LiteToggle";
import { LOGO_PARTS, LOGO_VIEWBOX } from "@/components/brand/logo-paths";

// Desktop (≥1120px, the `nav:` breakpoint):
//   top of the homepage  → no wordmark (the hero's logo is the brand mark), all links showing.
//   anywhere else        → wordmark shows and the links collapse; the bar is logo · FX · Talk to us ·
//                          a menu button that slides the links back out (owner round 3, 2026-11-29).
// Below 1120px: wordmark, CTA and a burger that opens the full-screen list.
// Animation lives in globals.css (.nav-links, .nav-toggle).

export function Navigation() {
  const pathname = usePathname();
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false); // mobile sheet
  const [expanded, setExpanded] = useState<string | null>(null); // desktop: the path the links were opened on
  // Homepage, top of page: the hero's big logo is the brand mark, so the nav hides its
  // wordmark (and softens its CTA) until the visitor scrolls. One logo on screen, not two.
  const heroTop = pathname === "/" && !scrolled && !open;
  // Opening is remembered per path, so navigating away closes the links without an effect.
  const linksOpen = heroTop || expanded === pathname;

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Lock background scroll while the mobile menu is open
  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    return () => {
      document.body.style.overflow = "";
    };
  }, [open]);

  // Escape closes whichever menu is open
  useEffect(() => {
    if (!open && !expanded) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setOpen(false);
      setExpanded(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, expanded]);

  const linkClass = "text-label text-zinc-300 hover:text-accent";

  return (
    <header
      className={`fixed inset-x-0 top-0 z-50 transition-colors duration-300 ${
        scrolled || open
          ? "bg-[#0a0a0b]/95 backdrop-blur-md border-b border-zinc-800"
          : "bg-transparent"
      }`}
    >
      <nav className="mx-auto flex max-w-[1600px] items-center justify-between px-6 py-5 md:px-10">
        <Link
          href="/"
          className={`flex items-center py-2 transition-opacity duration-500 ${heroTop ? "opacity-0" : "opacity-100"}`}
          aria-label={site.name}
          onClick={() => setOpen(false)}
        >
          {/* the official vector wordmark, inline: no image request (it was a 5443px PNG) */}
          <svg viewBox={LOGO_VIEWBOX} aria-hidden="true" className="h-6 w-auto md:h-7">
            {LOGO_PARTS.map((p) => (
              <path key={p.id} d={p.d} fill={p.accent ? "#FF007F" : "#fff"} />
            ))}
          </svg>
        </Link>

        {/* Desktop */}
        <div className="hidden items-center gap-6 nav:flex">
          <div id="nav-links" className="nav-links" data-open={linksOpen} inert={!linksOpen}>
            <div style={{ "--n": site.nav.length - 1 } as React.CSSProperties}>
              {site.nav.map((item, i) =>
                item.external ? (
                  <a key={item.href} href={item.href} rel="noreferrer" className={linkClass} style={{ "--i": i } as React.CSSProperties}>
                    {item.label}
                  </a>
                ) : (
                  <Link key={item.href} href={item.href} className={linkClass} style={{ "--i": i } as React.CSSProperties}>
                    {item.label}
                  </Link>
                ),
              )}
            </div>
          </div>
          <LiteToggle />
          <a
            href={site.talkToUs}
            target="_blank"
            rel="noreferrer"
            className={`btn btn-sm ${heroTop ? "" : "btn-primary"}`}
          >
            Talk To Us
          </a>
          <button
            type="button"
            className="nav-toggle"
            data-shown={!heroTop}
            aria-label={linksOpen ? "Hide menu" : "Show menu"}
            aria-expanded={!heroTop && linksOpen}
            aria-controls="nav-links"
            tabIndex={heroTop ? -1 : 0}
            onClick={() => setExpanded((p) => (p === pathname ? null : pathname))}
          >
            <span aria-hidden="true">
              <i />
              <i />
              <i />
            </span>
          </button>
        </div>

        {/* Below 1120px: compact CTA + menu toggle */}
        <div className="flex items-center gap-3 nav:hidden">
          <a
            href={site.talkToUs}
            target="_blank"
            rel="noreferrer"
            className={`btn btn-sm px-3 ${heroTop ? "" : "btn-primary"}`}
          >
            Talk To Us
          </a>
          <button
            type="button"
            aria-label="Toggle menu"
            aria-expanded={open}
            className="-mr-2 flex h-11 w-11 flex-col items-center justify-center gap-1.5"
            onClick={() => setOpen((v) => !v)}
          >
            <span
              className={`h-0.5 w-6 bg-white transition-transform ${
                open ? "translate-y-2 rotate-45" : ""
              }`}
            />
            <span
              className={`h-0.5 w-6 bg-white transition-opacity ${
                open ? "opacity-0" : ""
              }`}
            />
            <span
              className={`h-0.5 w-6 bg-white transition-transform ${
                open ? "-translate-y-2 -rotate-45" : ""
              }`}
            />
          </button>
        </div>
      </nav>

      {/* Mobile menu */}
      {open && (
        <div className="border-t border-zinc-800 bg-[#0a0a0b] px-6 py-6 nav:hidden">
          <div className="flex flex-col gap-5">
            {site.nav.map((item) =>
              item.external ? (
                <a
                  key={item.href}
                  href={item.href}
                  rel="noreferrer"
                  className="text-h4 text-white"
                  onClick={() => setOpen(false)}
                >
                  {item.label}
                </a>
              ) : (
                <Link
                  key={item.href}
                  href={item.href}
                  className="text-h4 text-white"
                  onClick={() => setOpen(false)}
                >
                  {item.label}
                </Link>
              ),
            )}
            <a
              href={site.talkToUs}
              target="_blank"
              rel="noreferrer"
              className="btn btn-sm mt-2 w-fit"
            >
              Talk To Us
            </a>
            <LiteToggle className="w-fit" />
            <div className="mt-2 flex gap-5">
              {site.social.map((s) => (
                <a
                  key={s.label}
                  href={s.href}
                  target="_blank"
                  rel="noreferrer"
                  className="text-label text-zinc-400 hover:text-white"
                >
                  {s.label}
                </a>
              ))}
            </div>
          </div>
        </div>
      )}
    </header>
  );
}
