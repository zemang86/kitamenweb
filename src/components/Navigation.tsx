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
// Below 1120px: wordmark, CTA and the same menu button, which opens a full-screen sheet.
// Animation lives in globals.css (.nav-links, .nav-toggle, .nav-sheet).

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

  // Widening past the breakpoint hides the sheet: close it too, or the page stays scroll-locked
  useEffect(() => {
    if (!open) return;
    const wide = window.matchMedia("(min-width: 70rem)");
    const onChange = () => wide.matches && setOpen(false);
    wide.addEventListener("change", onChange);
    return () => wide.removeEventListener("change", onChange);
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
        open
          ? "border-b border-zinc-800 bg-[#0a0a0b]"
          : scrolled
            ? "border-b border-zinc-800 bg-[#0a0a0b]/95 backdrop-blur-md"
            : "bg-transparent"
      }`}
    >
      <nav className="mx-auto flex max-w-[1600px] items-center justify-between px-6 py-5 md:px-10">
        <Link
          href="/"
          className={`mr-3 flex min-h-11 min-w-0 items-center transition-opacity duration-500 ${heroTop ? "opacity-0" : "opacity-100"}`}
          aria-label={site.name}
          onClick={() => setOpen(false)}
        >
          {/* the official vector wordmark, inline: no image request (it was a 5443px PNG) */}
          {/* sized by width so it can shrink: on a 360px phone the bar has no room for it at full size */}
          <svg viewBox={LOGO_VIEWBOX} aria-hidden="true" className="h-auto w-[166px] max-w-full md:w-[194px]">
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
          {/* the same menu button as desktop, at touch size */}
          <button
            type="button"
            className="nav-toggle"
            data-size="touch"
            aria-label={open ? "Close menu" : "Open menu"}
            aria-expanded={open}
            aria-controls="nav-sheet"
            onClick={() => setOpen((v) => !v)}
          >
            <span aria-hidden="true">
              <i />
              <i />
              <i />
            </span>
          </button>
        </div>
      </nav>

      {/* Below 1120px: the full-screen sheet. Always in the DOM (so it can animate out) and inert
          while closed. It hangs off the header rather than the viewport because the header's
          backdrop blur makes it the containing block for anything fixed inside it. */}
      <div id="nav-sheet" className="nav-sheet nav:hidden" data-open={open} inert={!open}>
        <div className="mx-auto flex min-h-full max-w-[1600px] flex-col px-6 pb-8 pt-2 md:px-10">
          <ul className="border-t border-zinc-800">
            {site.nav.map((item, i) => {
              const current = !item.external && (pathname === item.href || pathname.startsWith(`${item.href}/`));
              // the index sits above the label (the site's "(nn) eyebrow over a display heading"
              // pattern), which leaves the label the full width: "Knowledgebase" has to fit 320px
              const row = "block border-b border-zinc-800 py-3";
              const inner = (
                <>
                  <span className={`text-label-xs block ${current ? "text-accent" : "text-zinc-500"}`}>({String(i + 1).padStart(2, "0")})</span>
                  <span className="mt-1 flex items-baseline justify-between gap-3">
                    <span className={`display text-[clamp(24px,7.7vw,44px)] leading-none ${current ? "text-accent" : "text-white"}`}>{item.label}</span>
                    {item.external && <span aria-hidden="true" className="text-label text-zinc-500">↗</span>}
                  </span>
                </>
              );
              return (
                <li key={item.href} className="nav-sheet-row" style={{ "--i": i } as React.CSSProperties}>
                  {item.external ? (
                    <a href={item.href} rel="noreferrer" className={row} onClick={() => setOpen(false)}>
                      {inner}
                    </a>
                  ) : (
                    <Link href={item.href} className={row} aria-current={current ? "page" : undefined} onClick={() => setOpen(false)}>
                      {inner}
                    </Link>
                  )}
                </li>
              );
            })}
          </ul>
          <div className="nav-sheet-row mt-auto pt-8" style={{ "--i": site.nav.length } as React.CSSProperties}>
            <a href={site.talkToUs} target="_blank" rel="noreferrer" className="btn btn-primary w-full justify-center">
              Talk To Us
            </a>
            <div className="mt-6 flex flex-wrap items-center justify-between gap-x-6 gap-y-4">
              <div className="flex flex-wrap gap-x-5 gap-y-2">
                {site.social.map((s) => (
                  <a key={s.label} href={s.href} target="_blank" rel="noreferrer" className="text-label py-2 text-zinc-400 hover:text-white">
                    {s.label}
                  </a>
                ))}
              </div>
              <LiteToggle />
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
